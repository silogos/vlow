import json
import subprocess
import sys
from pathlib import Path

req = json.load(sys.stdin)
if not req.get("source"):
    sys.exit("set \"source\" to the .json file that describes the person")
if req["format"] != "glb":
    sys.exit("this tool makes glb only")
script = Path(__file__).resolve().parents[4] / "vlow-gnm" / "scripts" / "person.py"
done = subprocess.run([sys.executable, "-B", str(script), req["source"], req["out"]], capture_output=True, text=True, encoding="utf-8", errors="replace")
if done.returncode:
    sys.exit(done.stderr[-1200:] or "the person could not be made")
print(json.dumps({"notes": [x[2:] for x in done.stdout.splitlines() if x.startswith("! ")]}, ensure_ascii=False))
