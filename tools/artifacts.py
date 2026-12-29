"""Private, content-addressed inventory of compendium study material."""
import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit, urlunsplit

import compendium

HOME = compendium.ROOT / "local/phase5/library"


def canonical(url):
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname or p.username is not None:
        raise ValueError("expected a public HTTP(S) URL without credentials")
    host = f"[{p.hostname}]" if ":" in p.hostname else p.hostname
    if p.port is not None and p.port != {"http": 80, "https": 443}[p.scheme]:
        host += f":{p.port}"
    if host in ("youtube.com", "www.youtube.com", "youtu.be"):
        match = re.fullmatch(r"/([\w-]{11})", p.path) if host == "youtu.be" else (
            re.search(r"(?:^|&)v=([\w-]{11})(?:&|$)", p.query) if p.path == "/watch" else None)
        if match:
            return "https://www.youtube.com/watch?v=" + match[1]
    return urlunsplit((p.scheme, host, p.path or "/", p.query, ""))


def references(robot, examples):
    ids = defaultdict(list)
    for example in examples:
        for url in example["sources"]:
            ids[url].append(example["id"])
    for key, s in robot["sources"].items():
        yield s["url"], dict(robot=robot["id"], src=key, kind="source", examples=ids[s["url"]], **s)
    for kind, assets in robot["assets"].items():
        for asset in assets:
            s = robot["sources"][asset["src"]]
            ref = dict(robot=robot["id"], category=kind, cited_url=s["url"],
                       cited_publisher=s["publisher"], **asset)
            # A withheld asset has only the source of the refusal.
            yield asset.get("url", s["url"]), ref
            if asset.get("img") and asset["img"] != asset["url"]:
                yield asset["img"], dict(ref, category="preview")


def inventory(manifest, refs):
    for entry in manifest.values():
        entry["refs"] = []
    for url, ref in refs:
        entry = manifest.setdefault(canonical(url), dict(
            refs=[], versions=[], failures=[], license="unknown", redistribution="link-only"))
        entry["refs"].append(ref)
        entry["host"] = urlsplit(url).hostname


def clipping_index(directory):
    """Index metadata of immutable private Markdown captures, never copy the vault."""
    index = defaultdict(list)
    for path in sorted(directory.glob("*.md")):
        if not path.resolve().is_relative_to(directory.resolve()):
            continue
        with path.open("rb") as stream:
            head = stream.read(8192).decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
        if not head.startswith("---\n"):
            continue
        fields = dict(re.findall(r"^([\w-]+): +(.*?) *$", head.partition("\n---\n")[0], re.M))
        url = fields.get("source", "").strip("\"'")
        if fields.get("citation-status", "").strip("\"'") in {"restricted", "retired", "quarantined"}:
            continue
        if url.startswith(("http://", "https://")) and re.fullmatch("[0-9a-f]{64}", fields.get("source-hash", "")):
            try:
                index[canonical(url)].append((path, fields))
            except ValueError:
                continue
    return index


def thread(url):
    return re.fullmatch(r"https?://(?:www\.)?chiefdelphi\.com/t/(?:(?!\d+/)[^/?]+/)?(\d+)(?:/\d+)?/?(?:\?.*)?", url)


def link_clippings(manifest, directory):
    index = clipping_index(directory)
    topics = defaultdict(list)
    for url, files in index.items():
        if m := thread(url):
            topics[m[1]].extend(files)
    digests = {}
    for url, entry in manifest.items():
        # Reconcile pointers against the selected directory, including withdrawals.
        entry["versions"] = [v for v in entry["versions"] if v["match"] == "file"]
        if not entry["refs"]:
            continue
        files = index.get(url)
        match = "url"
        if not files and (m := thread(url)):
            files = topics[m[1]]
            match = "same-topic"
        for path, fields in files or []:
            if path not in digests:
                digests[path] = digest(path)
            add_version(entry, dict(path=str(path.resolve()), format="text/markdown",
                                    extraction=fields.get("extraction", "unspecified"),
                                    sha256=digests[path], accessed=fields.get("created"),
                                    source_hash=fields.get("source-hash"), match=match,
                                    captured_url=fields["source"].strip("\"'"),
                                    fidelity=fields.get("fidelity", "unknown")))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def add_version(entry, version):
    for item in entry["versions"]:
        if item["sha256"] == version["sha256"]:
            item.update(version)
            return
    entry["versions"].append(version)


def resolve_duplicates(manifest):
    """Follow a capture tool's verified content match across different URLs."""
    captures = {v["source_hash"]: v for entry in manifest.values() for v in entry["versions"]
                if v["match"] in ("url", "same-topic")}
    for entry in manifest.values():
        for sha, accessed in entry.get("duplicates", {}).items():
            if original := captures.get(sha):
                add_version(entry, dict(original, match="source-hash", confirmed=accessed))


def store_file(path, home):
    """Write an opaque object once, even if two publishers supply the same bytes."""
    objects = home / "objects"
    objects.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=objects, delete_on_close=False) as temp:
        with path.open("rb") as stream:
            shutil.copyfileobj(stream, temp)
        temp.close()
        staged = Path(temp.name)
        if not staged.stat().st_size:
            raise ValueError("empty download")
        sha = digest(staged)
        target = objects / sha
        if not target.exists():
            staged.replace(target)
        elif digest(target) != sha:
            raise ValueError("stored object has changed")
        return sha, target


def ingest(manifest, ledger, home):
    """Import explicit local downloads and failed attempts, without opening URLs."""
    for line in ledger.read_text(encoding="utf-8-sig").splitlines():
        row = json.loads(line)
        url = canonical(row["url"])
        if url not in manifest or not manifest[url]["refs"]:
            raise ValueError(f"not in current inventory: {url}")
        entry = manifest[url]
        accessed = date.fromisoformat(row["accessed"]).isoformat()
        try:
            if row.get("error"):
                raise ValueError(row["error"])
            if "source_hash" in row:
                if not re.fullmatch("[0-9a-f]{64}", row["source_hash"]):
                    raise ValueError("invalid duplicate source hash")
                entry.setdefault("duplicates", {})[row["source_hash"]] = accessed
                continue
            path = (ledger.parent / row["file"]).resolve()
            if not path.is_relative_to(ledger.resolve().parent) or not path.is_file():
                raise ValueError("missing file or outside input directory")
            sha, target = store_file(path, home)
            add_version(entry, dict(path=str(target.resolve()), sha256=sha, accessed=accessed,
                                    publisher=row["publisher"], format=row["format"],
                                    license=row.get("license", "unknown"), match="file",
                                    captured_url=row.get("resolved_url", row["url"])))
        except (OSError, ValueError) as exc:
            failure = dict(accessed=accessed, error=str(exc))
            if failure not in entry["failures"]:
                entry["failures"].append(failure)


def verify(manifest):
    checked = {}
    for entry in manifest.values():
        for version in entry["versions"]:
            path = Path(version["path"])
            if path not in checked:
                checked[path] = digest(path)
            if checked[path] != version["sha256"]:
                raise ValueError(f"content changed: {path}")
    return len(checked)


def save(manifest, home):
    home.mkdir(exist_ok=True, parents=True)
    tmp = home / "manifest.tmp"
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(home / "manifest.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clippings", type=Path)
    parser.add_argument("--ingest", type=Path, help="private JSON Lines download ledger")
    parser.add_argument("--find", help="robot ID, example ID or URL")
    parser.add_argument("--verify", action="store_true", help="check captured file digests")
    args = parser.parse_args()
    path = HOME / "manifest.json"
    manifest = compendium.load(path) if path.exists() else {}
    seasons = compendium.seasons()
    inventory(manifest, (ref for r in compendium.robots().values()
                         for ref in references(r, compendium.examples(r, seasons[r["season"]]))))
    if args.clippings:
        if not args.clippings.is_dir():
            parser.error("clippings directory does not exist")
        link_clippings(manifest, args.clippings)
    if args.ingest:
        ingest(manifest, args.ingest, HOME)
    resolve_duplicates(manifest)
    if args.verify:
        verify(manifest)
    save(manifest, HOME)
    if args.find:
        for url, entry in manifest.items():
            if url == args.find or any(args.find in (r["robot"], r.get("url"), *r.get("examples", []))
                                       for r in entry["refs"]):
                print(json.dumps(dict(url=url, **entry)))
        return
    active = [e for e in manifest.values() if e["refs"]]
    print(len(active), "URLs,", sum(not e["versions"] for e in active), "without captures,",
          sum(bool(e["failures"]) for e in active), "with failure history")
    for match in ("url", "same-topic", "source-hash", "file"):
        print(match, sum(any(v["match"] == match for v in e["versions"]) for e in active))


if __name__ == "__main__":
    main()
