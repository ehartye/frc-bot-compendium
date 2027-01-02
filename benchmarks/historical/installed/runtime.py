"""Installed plugin runner. Inputs are private disposable projects, never saved robot projects."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib

HERE = Path(__file__).resolve().parent
KEY = "FRC_EXAMPLE_PROVIDER"
VERSION = "0.233.1"
ASSIGNMENTS = HERE / "assignments.json"


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def save(file, value):
    with file.open("x", encoding="utf-8", newline="\n") as stream:
        print(json.dumps(value, ensure_ascii=False, indent=2), file=stream)


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def provider(root):
    return root / "provider/tools/discovery.py"


def config(folder, arm):
    # Reproduce Codex host injection without editing the user's host policy.
    env = os.environ.copy()
    env.pop(KEY, None)
    if arm in ("C", "D"):
        policy = tomllib.loads((folder / "policy.toml").read_text(encoding="utf-8"))
        path = policy["shell_environment_policy"]["set"][KEY]
        if path != provider(folder.parent).as_posix():
            raise ValueError("Unexpected provider")
        env[KEY] = path
    return env


def redact(value, folder, plugin):
    for path, label in [(folder, "$PROJECT"), (plugin, "$PLUGIN"),
                        (folder.parent, "$PROJECTS"), (Path.home(), "$HOME")]:
        for variant in [str(path).replace("\\", "\\\\"), str(path), path.as_posix()]:
            value = value.replace(variant, label)
    return value


def execute(folder, plugin, arm, action, args, source=None, project=False):
    out = folder / "runtime"
    ident = f"{len(list(out.glob('*.receipt.json'))) + 1:02}-{action}"
    command = ["node", *map(str, args)]
    run = subprocess.run(command, cwd=folder if project else plugin, env=config(folder, arm),
                         capture_output=True, encoding="utf-8", timeout=120)
    try:
        result = json.loads(run.stdout)
    except ValueError:
        result = {"stdout": redact(run.stdout, folder, plugin)}
    file = out / (ident + ".json")
    save(file, result)
    receipt = dict(command=[redact(x, folder, plugin) for x in command],
                   cwd="$PROJECT" if project else "$PLUGIN", exit=run.returncode,
                   error=redact(run.stderr, folder, plugin), output=sha(file),
                   provider="private host policy" if arm in ("C", "D") else "unset")
    if source:
        copy = out / (ident + ".input.json")
        copy.write_bytes(source.read_bytes())
        receipt["input"] = sha(copy)
    save(out / (ident + ".receipt.json"), receipt)
    print(file.name, run.returncode, result.get("status", ""), receipt["error"], flush=True)
    if action in ("lookup", "control"):
        print(result.get("reason"), [(x["id"], x["retrieval"], x.get("fallback"))
                                    for x in result["examples"]])
    return run.returncode, result


def prepare(root, plugin):
    if read(plugin / "plugin.json")["version"] != VERSION:
        raise ValueError("Wrong installed plugin")
    for key, row in read(ASSIGNMENTS).items():
        folder = root / key
        folder.mkdir()
        arm = row["arm"]
        if arm == "A":
            continue
        subprocess.run(["git", "init", "-q", str(folder / "robot")], check=True)
        (folder / "runtime").mkdir()
        (folder / "installation.txt").write_text(str(plugin), encoding="utf-8")
        if arm in ("C", "D"):
            (folder / "policy.toml").write_text(
                f'[shell_environment_policy.set]\n{KEY} = "{provider(root).as_posix()}"\n',
                encoding="utf-8")
        skills = ["project-setup", "conceptual-design"]
        if arm in ("C", "D"):
            skills.append("compendium")
        scripts = ["project-layout", "kickoff-checkpoints", "concept-bot", "concept-examples"]
        if arm in ("C", "D"):
            scripts.append("design-fit")
        files = ["plugin.json", *[f"skills/frc-{s}/SKILL.md" for s in skills],
                 *[f"scripts/{s}.mjs" for s in scripts]]
        save(folder / "runtime/installation.json", dict(
            version=VERSION, node=subprocess.check_output(["node", "-v"], text=True).strip(),
            python=sys.version.split()[0], hashes={f: sha(plugin / f) for f in files}))
        def run(action, args):
            code, result = execute(folder, plugin, arm, action, args)
            if code:
                raise ValueError(result)
            return result
        run("init", ["scripts/project-layout.mjs", "init", folder / "robot"])
        run("gate", ["scripts/kickoff-checkpoints.mjs", "status", "--dir", folder / "robot/kickoff", "--diff"])
        if arm == "B":
            check = run("control", ["scripts/concept-examples.mjs", "--before", "2027",
                                    "--job", "acquire", "--task", "intake loose pieces",
                                    "--piece", "foam ball", "--constraint", "floor pickup"])
            if check.get("reason") != "No FRC_EXAMPLE_PROVIDER configured":
                raise ValueError("Unexpected provider in control")
        if arm == "D":
            run("capabilities", ["scripts/design-fit.mjs", "capabilities"])


COMPILE = """import {readFileSync} from 'node:fs';
import {compileConceptBot} from './scripts/concept-bot.mjs';
console.log(JSON.stringify(compileConceptBot(JSON.parse(readFileSync(process.argv[1],'utf8')))))"""


def participant(folder, action, *args):
    arm = read(folder / "brief.json")["arm"]
    allowed = {"compile": "BCD", "lookup": "CD", "fit": "CD", "suggest": "D", "sweep": "D"}
    if arm not in tuple(allowed[action]):
        raise ValueError("Action unavailable")
    plugin = Path((folder / "installation.txt").read_text(encoding="utf-8"))
    if plugin != Path.home() / ".codex/plugins/cache/agent-frc-marketplace/agent-frc" / VERSION:
        raise ValueError("Expected trusted installation")
    source = None
    if action == "lookup":
        job, task, piece, constraint = args
        command = ["scripts/concept-examples.mjs", "--before", "2027", "--job", job,
                   "--task", task, "--piece", piece, "--constraint", constraint]
    else:
        name, = args
        source = (folder / name).resolve()
        if not source.is_relative_to(folder) or source.suffix != ".json":
            raise ValueError("Use local JSON")
        if action == "compile":
            command = ["--input-type=module", "-e", COMPILE, source]
        else:
            plan = read(source)
            if plan["request"]["before"] != 2027:
                raise ValueError("Use before 2027")
            if action != "sweep" and (set(plan) != {"request", "candidate"} or "model" in plan["request"]):
                raise ValueError("Supply a task-only plan")
            if action == "sweep" and "robustness" not in plan["project"]:
                raise ValueError("Include robustness bounds")
            command = ["scripts/design-fit.mjs", "suggest" if action == "suggest" else "conceptual", source]
    return execute(folder, plugin, arm, action, command, source)[0]


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "prepare":
        prepare(*(Path(arg).resolve() for arg in args))
    elif mode == "archive":
        from runtime_archive import archive
        archive(*(Path(arg).resolve() for arg in args))
    else:
        sys.exit(participant(Path(mode).resolve(), *args))
