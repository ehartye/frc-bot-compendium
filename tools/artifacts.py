"""Private, content-addressed inventory of compendium study material."""
import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, urlunsplit

import compendium

HOME = compendium.ROOT / "local/phase5/library"
TODAY = date.today().isoformat()


def canonical(url):
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname or p.username is not None:
        raise ValueError("expected a public HTTP(S) URL without credentials")
    host = p.hostname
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
        if url.startswith(("http://", "https://")):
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
                                    sha256=digests[path], accessed=fields.get("created"),
                                    source_hash=fields.get("source-hash"), match=match,
                                    captured_url=fields["source"].strip("\"'"),
                                    fidelity=fields.get("fidelity", "unknown")))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def add_version(entry, version):
    if version not in entry["versions"]:
        entry["versions"].append(version)


def save(manifest, home):
    home.mkdir(exist_ok=True, parents=True)
    tmp = home / "manifest.tmp"
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(home / "manifest.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clippings", type=Path)
    args = parser.parse_args()
    path = HOME / "manifest.json"
    manifest = compendium.load(path) if path.exists() else {}
    seasons = compendium.seasons()
    inventory(manifest, (ref for r in compendium.robots().values()
                         for ref in references(r, compendium.examples(r, seasons[r["season"]]))))
    if args.clippings:
        link_clippings(manifest, args.clippings)
    save(manifest, HOME)
    active = [e for e in manifest.values() if e["refs"]]
    print(len(active), "URLs,", sum(bool(e["versions"]) for e in active), "with related material")


if __name__ == "__main__":
    main()

