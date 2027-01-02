"""Freeze submitted bytes, then generate the next stage in a scratch directory."""
from pathlib import Path
import shutil
import sys

from packets import HERE, STAGES, collect, encode, fingerprint, hashes, main, read, rebuild, save


def archive(stage, dest):
    batch = rebuild(dest / "outputs", stage)
    live = {name: read(dest / "inputs" / f"{name}.txt") for name in batch}
    if live != batch or fingerprint(batch) != read(HERE / f"{stage}-inputs.json"):
        raise ValueError("Packet mismatch")
    collect(batch, dest / "outputs")
    records = hashes(dest / "outputs", batch)
    raw = HERE / "raw"
    raw.mkdir(exist_ok=True)
    for name in records:
        if Path(name).suffix not in (".txt", ".locks", ".queries"):
            raise ValueError(name)
        if (raw / name).exists() and (raw / name).read_bytes() != (dest / "outputs" / name).read_bytes():
            raise ValueError(f"Changed record {name}")
        shutil.copyfile(dest / "outputs" / name, raw / name)
    save(HERE / f"{stage}-outputs.json", encode(records))
    if stage != STAGES[-1]:
        following = STAGES[STAGES.index(stage)+1]
        main(following, dest)
        save(HERE / f"{following}-inputs.json", encode(fingerprint(rebuild(raw, following))))


if __name__ == "__main__":
    archive(sys.argv[1], Path(sys.argv[2]))
