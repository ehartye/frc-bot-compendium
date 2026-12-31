"""Small public projections of the CLI's reviewed piece and motion evidence."""
import json
from types import SimpleNamespace

import calibration
import design_fit
import envelopes
import motion
from compendium import ROOT


def task_rows(example, season, grade):
    # Ask candidate for every field at build time. Only the observed side
    # survives. Users supply targets and tolerances at runtime.
    task = dict.fromkeys(design_fit.NUMERIC, 1) | dict.fromkeys(design_fit.TEXT, "x")
    for kind in envelopes.FIELDS:
        if kind in design_fit.FUNCTIONS:
            if design_fit.FUNCTIONS[kind] not in example["functions"]:
                continue
        elif not design_fit.TYPES[kind].intersection(example["type_ids"]):
            continue
        pieces = [] if kind in ("drive", "climber") else example["pieces"]
        for piece in pieces or [{}]:
            row = design_fit.candidate(kind, example, piece, season, task, {}, grade)
            yield dict(kind=kind, piece=row["piece"], fields={
                field: {key: comp[key] for key in ("actual", "basis", "sources")}
                for field, comp in sorted(row["comparisons"].items())
            })


def catalog(examples, seasons):
    metrics = {
        key: dict(unit=unit, note=motion.requirements(SimpleNamespace(
            motion="performance", metric=key, target=1))[1]["assumptions"])
        for key, (unit, _) in motion.PERFORMANCE.items()
    }
    for key, label in motion.CONTROL_LABELS.items():
        metrics[key]["category"] = label
    for key, unit in zip(motion.FIELDS["launch"] + motion.FIELDS["lift"], ("m", "m/s", "deg", "m", "s"), strict=True):
        metrics.setdefault(key, dict(unit=unit, note="Check reference point, load and timing against the original test."))
    rows = []
    for e in examples:
        if e["kind"] != "mechanism":
            continue
        evidence = e["engineering"].get("evidence", {})
        grade = evidence.get("grade")
        observations = {}
        for mode in motion.FIELDS:
            for key, values in motion.measurements(e, mode, include_evidence=True).items():
                if mode == "launch" and "deliver" not in e["functions"] and not (
                        "position" in e["functions"] and key == "shot-distance"):
                    continue
                if mode == "lift" and "position" not in e["functions"]:
                    continue
                # Format the website copy without changing provider claims or citations.
                observations[key] = [
                    dict(o, fact=dict(o["fact"], text=motion.observation_text(o["fact"])))
                    for o in values
                ]
        tasks = list(task_rows(e, seasons[e["season"]], grade))
        # A retaining guide or transfer path can inform intake packaging without
        # demonstrating pickup. Keep those references outside similarity scoring.
        if (grade == "E" and not tasks and e["pieces"]
                and {"retain", "transfer"}.intersection(e["functions"])):
            tasks = [dict(kind="intake", piece=p["id"], fields={}, layoutOnly=True) for p in e["pieces"]]
        if grade == "E" and not tasks and "structure" in e["functions"]:
            tasks = [dict(kind="drive", piece=None, fields={}, layoutOnly=True)]
        if not (tasks or observations):
            continue
        rows.append(dict(id=e["id"], name=e["name"], team=e["team"], season=e["season"],
                         types=e["type_ids"], functions=e["functions"], pieces=[p["id"] for p in e["pieces"]],
                         grade=grade, reason=evidence.get("reason"), sources=e["sources"],
                         tasks=tasks, observations=observations))
        if grade == "E":
            rows[-1]["layout"] = e["facts"][evidence["facts"][0]]
    return dict(rows=rows, metrics=metrics, tests=envelopes.TESTS,
                calibration=calibration.report(grades="ABCDE")["families"],
                needs={k: v.split() for k, v in envelopes.NEEDS.items()},
                text=sorted(design_fit.TEXT), numeric=sorted(design_fit.NUMERIC),
                presets={kind: json.loads((ROOT / "docs" / "fit" / f"{kind}.json").read_text(encoding="utf-8"))
                         for kind in envelopes.FIELDS})
