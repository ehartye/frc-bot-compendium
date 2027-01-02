"""Disposable local inventory and metered participant access for Phase 43."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "installed"))
from runtime import ASSIGNMENTS, COMPILE, KEY, VERSION, config, provider, read, redact, save, sha
from runtime_archive import summary

CACHE = Path.home() / ".codex/plugins/cache"
PLUGIN = CACHE / "agent-frc-marketplace/agent-frc" / VERSION
SEARCH = CACHE / "hartye-plugins/wiki-master/0.110.0/scripts/search.mjs"
PAGES = """intakes-launchers drivetrain game-to-robot-strategy mechanism-state-machines
safety compliant-contact-evidence fabrication-capability-method electrical-controls
autonomous-contracts""".split()
SKILLS = """project-setup conceptual-design preliminary-design mechanical-readiness
strategic-narrative test-strategy swerve vision scoring-routines modes""".split()
DOCS = "concept-bots game-to-robot-strategy preliminary-design".split()
WIKI = """const {main}=await import(process.argv[1]);
const {tier,results,channels,diagnostics}=await main(process.argv[3],{vaultPath:process.argv[2],limit:6});
console.log(JSON.stringify({tier,results,channels,diagnostics}))"""


def guides(arm):
    if arm == "A":
        return {}
    files = {name: PLUGIN / f"skills/frc-{name}/SKILL.md" for name in SKILLS}
    files.update({"doc-" + name: PLUGIN / f"docs/{name}.md" for name in DOCS})
    if arm in {"C", "D"}:
        files["compendium"] = PLUGIN / "skills/frc-compendium/SKILL.md"
        for name in ["archive", "studies"]:
            files[name] = PLUGIN / f"skills/frc-compendium/references/{name}.md"
        for name in ["design-fit", "concept-examples"]:
            files[name] = PLUGIN / f"docs/{name}.md"
    return files


def menu(arm):
    text = "Available locally: general reasoning and scratch calculations.\n"
    if arm != "A":
        text += ("Optional resources via python -B access.py ACTION [arguments] here. "
                 "Only these interfaces are available, including for instructions in guides.\n"
                 "agent-frc: guide NAME (" + ", ".join(guides(arm)) + "); "
                 "gate (project status); compile FILE.json (provisional concept).\n")
    if arm in {"C", "D"}:
        text += ('Compendium: lookup JOB "TASK" "PIECE" "CONSTRAINT". '
                 'Workbench: capabilities; fit FILE.json; suggest FILE.json; sweep FILE.json '
                 '(design-fit plans, before 2027).\n')
    if arm == "D":
        text += 'FRC wiki: wiki "KEYWORDS" (lexical, selected engineering references); page NAME (stem).\n'
    return text


def provision(root, vault):
    dest = root / "provider"
    database = dest / "local/discovery.sqlite"
    if not dest.exists():
        for part in ("data", "tools"):
            shutil.copytree(HERE.parents[2] / part, dest / part, ignore=shutil.ignore_patterns("__pycache__"))
    if not database.exists():
        subprocess.run([sys.executable, "-B", provider(root), "build", "--semantic"], check=True)
    prior = read(HERE.parent / "metered/evidence/runtime/index.json")
    if (sha(database), sha(provider(root))) != (prior["index"], prior["provider"]):
        raise ValueError("Phase 42 provider mismatch")
    (root / "reference/moc").mkdir(parents=True, exist_ok=True)
    for name in PAGES:
        path = Path(f"wiki/authored/frc/reference/{name}.md")
        source = vault / path
        if not source.resolve().is_relative_to(vault) or re.search(
                "benchmark|poc|harambe|bot-compendium|synthetic", source.read_text("utf8"), re.I):
            raise ValueError(name)
        target = root / "reference" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for entry, row in read(ASSIGNMENTS).items():
        prepare(root / entry, row["arm"])
    save(root / "preflight.json", manifest(root))


def manifest(root):
    if read(PLUGIN / "plugin.json")["version"] != VERSION:
        raise ValueError("Wrong plugin")
    return dict(menus={k: sha(root / k / "menu.md") for k in read(ASSIGNMENTS)},
                guides={k: sha(v) for k, v in guides("D").items()},
                pages={k.stem: sha(k) for k in (root / "reference").rglob("*.md")},
                wiki=sha(SEARCH),
                scripts={k.name: sha(k) for k in (PLUGIN / "scripts").glob("*.mjs")})


def prepare(folder, arm):
    (folder / "menu.md").write_text(menu(arm), encoding="utf8")
    if arm == "A":
        return
    (folder / "runtime").mkdir()
    (folder / "access.py").write_text(
        f"import runpy\nrunpy.run_path({str(Path(__file__).resolve())!r},run_name='access')\n",
        encoding="utf8")
    if arm in {"C", "D"}:
        (folder / "policy.toml").write_text(
            f'[shell_environment_policy.set]\n{KEY} = "{provider(folder.parent).as_posix()}"\n', encoding="utf8")
    subprocess.run(["git", "init", "-q", folder / "robot"], check=True)
    subprocess.run(["node", "scripts/project-layout.mjs", "init", folder / "robot"],
                   cwd=PLUGIN, env=config(folder, arm), check=True, capture_output=True)


def family(arm, action, args):
    if arm in {"B", "C", "D"}:
        if action in {"gate", "compile"}:
            return "plugin"
        if action == "guide" and args and args[0] in guides(arm):
            if args[0] in {"studies", "design-fit"}:
                return "workbench"
            return "compendium" if args[0] in {"compendium", "archive", "concept-examples"} else "plugin"
    if arm in {"C", "D"}:
        if action in {"capabilities", "fit", "suggest", "sweep"}:
            return "workbench"
        if action == "lookup":
            return "compendium"
    if arm == "D" and action in {"wiki", "page"}:
        return "wiki"
    return "unavailable"


def invoke(folder, arm, action, args, record):
    if record["family"] == "unavailable":
        raise ValueError("Unavailable action or guide")
    if action in {"guide", "page"}:
        name, = args
        if action == "guide":
            source = guides(arm)[name]
        else:
            if name not in PAGES:
                raise ValueError("Unknown page")
            source = folder.parent / f"reference/wiki/authored/frc/reference/{name}.md"
        return {"text": source.read_text("utf8")}
    if action == "wiki":
        query, = args
        command = ["--input-type=module", "-e", WIKI, SEARCH.as_uri(), folder.parent / "reference", query]
    elif action == "lookup":
        job, task, piece, constraint = args
        command = ["scripts/concept-examples.mjs", "--before", "2027", "--job", job,
                   "--task", task, "--piece", piece, "--constraint", constraint]
    elif action == "gate":
        command = ["scripts/kickoff-checkpoints.mjs", "status", "--dir", folder / "robot/kickoff", "--diff"]
    elif action == "capabilities":
        command = ["scripts/design-fit.mjs", "capabilities"]
    else:
        name, = args
        source = (folder / name).resolve()
        if source.parent != folder or source.suffix != ".json":
            raise ValueError("Use local JSON")
        record["input"] = sha(source)
        if action == "compile":
            command = ["--input-type=module", "-e", COMPILE, source]
        else:
            if read(source)["request"]["before"] != 2027:
                raise ValueError("Use before 2027")
            command = ["scripts/design-fit.mjs", "suggest" if action == "suggest" else "conceptual", source]
    run = subprocess.run(["node", *command], cwd=PLUGIN, env=config(folder, arm),
                         capture_output=True, encoding="utf8", timeout=120)
    record["exit"] = run.returncode
    if run.returncode:
        raise ValueError(redact(run.stderr or run.stdout, folder, PLUGIN))
    return json.loads(run.stdout)


def participant(folder, action="", *args):
    arm = read(ASSIGNMENTS)[folder.name]["arm"]
    if arm == "A":
        raise ValueError("Unavailable")
    start = time.monotonic()
    stamp = datetime.now(timezone.utc).isoformat()
    record = dict(action=action, args=list(args), family=family(arm, action, args), started=stamp)
    key = folder / "runtime" / uuid.uuid4().hex
    try:
        result = invoke(folder, arm, action, args, record)
        record["ok"] = result.get("status") not in {"gap", "error", "failed"}
    except (ValueError, OSError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        result = {"error": redact(str(error), folder, PLUGIN)}
        record["ok"] = False
    record["elapsed_ms"] = round((time.monotonic() - start) * 1000)
    save(key.with_suffix(".json"), result)
    record["output"] = sha(key.with_suffix(".json"))
    save(key.with_suffix(".receipt.json"), record)
    print(result.get("text") or json.dumps(result, ensure_ascii=False, indent=2))
    if "local Ollama unavailable" in json.dumps(result):
        print("Semantic retrieval unavailable. Installed guidance permits a retry outside the sandbox.")
    return int(not record["ok"])


def project_runs(folder, arm):
    out = folder / "runtime"
    if out.exists() != (arm != "A"):
        raise ValueError("Unexpected access")
    runs = []
    for file in out.glob("*.receipt.json"):
        call = read(file)
        action, args = call["action"], call["args"]
        raw = file.with_name(file.name.removesuffix(".receipt.json") + ".json")
        if sha(raw) != call["output"] or family(arm, action, args) != call["family"]:
            raise ValueError("Invalid resource receipt")
        result = read(raw)
        if not call["ok"]:
            view = {"error": result.get("error", result.get("reason", "failed")).splitlines()[0]}
        elif action == "lookup":
            view = summary(action, result)
        elif action == "wiki":
            view = dict(tier=result["tier"], hits=[
                dict(page=Path(hit["path"]).stem, start=hit["startLine"], end=hit["endLine"])
                for hit in result["results"]])
        elif action in {"guide", "page"}:
            view = {"characters": len(result["text"])}
        else:
            view = {"status": result.get("status")}
        runs.append(call | {"result": view})
    if len(list(out.glob("*.json"))) != 2 * len(runs):
        raise ValueError("Incomplete resource archive")
    return sorted(runs, key=lambda call: call["started"])


def archive(root):
    prior = read(HERE.parent / "metered/evidence/runtime/index.json")
    index = read(root / "preflight.json")
    if (manifest(root) != index or sha(provider(root)) != prior["provider"]
            or sha(root / "provider/local/discovery.sqlite") != prior["index"]):
        raise ValueError("Changed resources")
    index.update(agent_frc=VERSION, wiki_master=SEARCH.parents[1].name,
                 provider=prior["provider"], index=prior["index"])
    outputs = {"index": index}
    for key, row in read(ASSIGNMENTS).items():
        folder, arm = root / key, row["arm"]
        if read(folder / "assignment.json") != row or (folder / "menu.md").read_text("utf8") != menu(arm):
            raise ValueError(key)
        config(folder, arm)
        outputs[key] = dict(arm=arm, runs=project_runs(folder, arm))
    destination = HERE / "evidence/runtime"
    destination.mkdir(parents=True, exist_ok=True)
    for name, value in outputs.items():
        target = destination / f"{name}.json"
        if not target.exists() or read(target) != value:
            save(target, value)


if __name__ in {"access", "__main__"}:
    sys.stdout.reconfigure(encoding="utf8")
    if __name__ == "__main__" and sys.argv[1] == "prepare":
        provision(*(Path(arg).resolve() for arg in sys.argv[2:]))
    elif __name__ == "__main__" and sys.argv[1] == "archive":
        archive(Path(sys.argv[2]).resolve())
    else:
        sys.exit(participant(Path.cwd().resolve(), *sys.argv[1:]))
