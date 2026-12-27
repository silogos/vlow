import json
import subprocess
import sys
import tempfile
from pathlib import Path

req = json.load(sys.stdin)
if not req.get("source"):
    sys.exit("set \"source\" to a .py or .blend file")
if req["format"] != "glb":
    sys.exit("this tool makes glb only. For mp4 or png use the tool blender")
if req.setdefault("clips", "scene") not in ("scene", "actions"):
    sys.exit("clips must be scene or actions")
source, here = Path(req["source"]).resolve(), Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="blender-") as work:
    req.update(source=str(source), out=str(Path(req["out"]).resolve()), notes=str(Path(work) / "notes.json"), live=str(here.parents[3] / "vlow-blender-live" / "kit"))
    request = Path(work) / "request.json"
    request.write_text(json.dumps(req), encoding="utf-8")
    first = [str(source)] if source.suffix == ".blend" else ["--factory-startup"]
    cmd = [req["programs"]["blender"], "-b", *first, "--python-exit-code", "1", "--python", str(here / "inside_blender.py"), "--", str(request)]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode or not Path(req["out"]).is_file():
        sys.exit("Blender failed:\n" + (done.stdout + done.stderr)[-1200:])
    print(json.dumps({"notes": json.loads(Path(req["notes"]).read_text(encoding="utf-8"))}, ensure_ascii=False))
