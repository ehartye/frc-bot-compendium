"""Public evidence projection for the installed benchmark."""
from pathlib import Path

from runtime import ASSIGNMENTS, config, provider, read, save, sha


def summary(action, result):
    """Keep enough to verify the run without publishing team names, URLs or studies."""
    if action == "lookup":
        keys = ("query", "reason", "status")
        return {**{k: result[k] for k in keys if k in result},
                "hits": [{k: item[k] for k in ("season", "retrieval", "fallback") if k in item}
                         for item in result.get("examples", [])]}
    if action in {"fit", "sweep"}:
        view = {k: result[k] for k in ("status", "candidate", "reason") if k in result}
        view["coverage"] = [{k:v for k,v in item.items() if k != "id"} for item in result.get("coverage", [])]
        if search := result.get("search"):
            view["search"] = {k: search.get(k) for k in ("metric", "direction", "eligible")}
            view["search"]["rows"] = [
                {k: row[k] for k in ("index", "status", "value", "margin", "failed", "frontier")
                 if k in row} | {"stress": row.get("stress", {}).get("status")}
                for row in search["rows"]]
            view["search"]["robustness"] = {
                k: search["robustness"][k] for k in
                ("samplesPerCase", "screened", "nominalLeader", "largestReserve")
                if k in search.get("robustness", {})}
        return view
    return result


def collect(folder, arm):
    out = folder / "runtime"
    if arm == "A":
        if out.exists() or (folder / "robot").exists():
            raise ValueError("Unexpected runtime")
        return {"arm": arm, "runs": []}
    plugin = Path((folder / "installation.txt").read_text(encoding="utf-8"))
    config(folder, arm)
    install = read(out / "installation.json")
    for name, digest in install["hashes"].items():
        if sha(plugin / name) != digest:
            raise ValueError("Installed plugin changed")
    runs = []
    for file in sorted(out.glob("*.receipt.json")):
        key = file.name.split(".")[0]
        action = key.split("-", 1)[1]
        receipt = read(file)
        raw = out / (key + ".json")
        if receipt["output"] != sha(raw):
            raise ValueError(f"Output changed: {key}")
        record = dict(id=key, receipt=receipt, result=summary(action, read(raw)))
        if "input" in receipt:
            source = out / (key + ".input.json")
            if sha(source) != receipt["input"]:
                raise ValueError(f"Input changed: {key}")
            record["input"] = read(source)
        runs.append(record)
    return {"arm": arm, "installation": install, "runs": runs}


def archive(root, destination):
    import sqlite3

    destination.mkdir(parents=True, exist_ok=True)
    database = root / "provider/local/discovery.sqlite"
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
        model, digest = db.execute("SELECT name,digest FROM model").fetchone()
        total, = db.execute("SELECT count(*) FROM embedding").fetchone()
    report = dict(model=model, digest=digest, embeddings=total, index=sha(database),
                  provider=sha(provider(root)), build="python -B tools/discovery.py build --semantic")
    probe = root / "probe/semantic.json"
    if probe.exists():
        report["preflight"] = summary("lookup", read(probe))
    outputs = {"index": report}
    for key, row in read(ASSIGNMENTS).items():
        outputs[key] = collect(root / key, row["arm"])
    for key, content in outputs.items():
        file = destination / f"{key}.json"
        if file.exists() and read(file) == content:
            continue
        save(file, content)
