"""External tools for voice, SFX, music and visuals. One tool = one folder in the vlow-tools skill: tools/<kind>/<name>/.

The tools that ship with the studio are examples. Any other program, service or agent can take their place, in two ways:
save its files where `studio.py needs <project>` says, or describe it in a tool.json. The contract is in README.md in that folder:
a JSON request comes in on stdin (or as {placeholders} in "run"), and the tool writes the file at request["out"].
"""
import json
import os
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from .paths import TOOLS, WORK

ROOT = TOOLS
KINDS = ("voice", "sfx", "music", "visual")
MANUAL = {"voice": "recordings", "sfx": "file", "music": "file", "visual": "file"}  # the choice that takes finished files from anywhere


class ToolError(Exception):
    pass


def names(kind):
    return sorted(p.parent.name for p in (ROOT / kind).glob("*/tool.json"))


def load(kind, name):
    path = ROOT / kind / str(name) / "tool.json"
    if name not in names(kind):
        raise ToolError(f"there is no {kind} tool \"{name}\". Choices: {', '.join(names(kind))}")
    tool = json.loads(path.read_text(encoding="utf-8"))
    return {"name": name, "kind": kind, "dir": path.parent, "paid": False, "online": None, "manual": False, "needs": {}, **tool}


def program(spec):
    """"blender|/other/path" -> the first path that exists. The variable BLENDER=... wins over all of them."""
    options = spec.split("|")
    own = os.environ.get(options[0].upper().replace("-", "_"))
    return next((hit for hit in map(shutil.which, ([own] if own else []) + options) if hit), None)


@lru_cache
def python(modules):
    """The Python for tools: the one in .venv of the studio folder, or else the one running studio.py. -> (path, modules it lacks)"""
    test = "import sys, importlib.util as u; print(*[m for m in sys.argv[1:] if not u.find_spec(m)])"
    best = None
    for path in (WORK / ".venv/bin/python", WORK / ".venv/Scripts/python.exe", Path(sys.executable)):
        if path.is_file():
            r = subprocess.run([str(path), "-c", test, *modules], capture_output=True, text=True)
            lack = modules if r.returncode else tuple(r.stdout.split())
            if not lack:
                return str(path), ()
            best = best or (str(path), lack)
    return best or (sys.executable, modules)


def missing(tool):
    """What this tool still lacks before it can be used."""
    needs, out = tool["needs"], []
    if needs.get("os") and not sys.platform.startswith(needs["os"]):
        out.append(f"only for {needs['os']}")
    out += [f"program {p.split('|')[0]}" for p in needs.get("program", []) if not program(p)]
    out += [f"variable {e}" for e in needs.get("env", []) if not os.environ.get(e)]
    if any("{python}" in a for a in tool.get("run", [])):
        packages = needs.get("python", {})
        out += [f"Python package {packages[mod]}" for mod in python(tuple(packages))[1]] if packages else []
    return out


def require(tool):
    lack = missing(tool)
    if lack:
        hint = f"\n  {tool['setup']}" if tool.get("setup") else ""
        others = [load(tool["kind"], n) for n in names(tool["kind"])]
        ready = [t["name"] for t in sorted(others, key=lambda t: t["manual"]) if not t["paid"] and not missing(t)]
        hint += f"\n  Ready now: {', '.join(ready)}. Choose one with: python3 studio.py config <project> {tool['kind']}={ready[0]}" if ready else ""
        if tool["name"] != MANUAL[tool["kind"]]:
            hint += f"\n  Or use any other tool: python3 studio.py config <project> {tool['kind']}={MANUAL[tool['kind']]}, then save its files where this says: python3 studio.py needs <project>"
        raise ToolError(f"the {tool['kind']} tool \"{tool['name']}\" is not ready, missing: {', '.join(lack)}{hint}")


def run(tool, request, cwd):
    """Run a tool. -> JSON from the last line of stdout, or {}"""
    require(tool)
    out = Path(request["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    request = {"kind": tool["kind"], **request, "programs": {p.split("|")[0]: program(p) for p in tool["needs"].get("program", [])}}
    known = {**request, **request["programs"], "python": python(tuple(tool["needs"].get("python", {})))[0]}
    cmd = [str(tool["dir"] / a) if a.startswith(("./", "../")) else re.sub(r"\{([\w-]+)\}", lambda m: str(known.get(m[1], m[0])), a) for a in tool["run"]]
    unset = [k for a in tool["run"] for k in re.findall(r"\{([\w-]+)\}", a) if k in tool.get("options", {}) and k not in known]
    if unset:
        raise ToolError(f"the {tool['kind']} tool {tool['name']} needs a value for: {', '.join(unset)}. Set it with python3 studio.py config <project>")
    try:
        r = subprocess.run(cmd, input=json.dumps(request, ensure_ascii=False), capture_output=True, text=True, encoding="utf-8", cwd=cwd)
    except OSError as e:
        raise ToolError(f"the tool {tool['name']} could not be started: {e}")
    if r.returncode:
        raise ToolError(f"the tool {tool['name']} failed:\n{(r.stderr or r.stdout).strip()[-1500:]}")
    if not out.exists() or not out.stat().st_size:
        raise ToolError(f"the tool {tool['name']} finished without producing a file")
    lines = r.stdout.strip().splitlines()
    try:
        answer = json.loads(lines[-1]) if lines else {}
        return answer if isinstance(answer, dict) else {}
    except json.JSONDecodeError:
        return {}


def ask_paid(jobs, yes):
    """jobs: [(tool, description)]. Paid tools do not run without --yes."""
    paid = [f"  {t['name']}: {what}" for t, what in jobs if t["paid"]]
    if paid and not yes:
        raise ToolError("this step uses a paid service and has not run:\n" + "\n".join(paid)
                        + "\n  If the account owner agrees, repeat the command with --yes")
    for name in sorted({t["online"] for t, _ in jobs if t["online"]}):
        print(f"  sending data to {name}")
