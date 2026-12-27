import json
import os
import subprocess
import sys

req = json.load(sys.stdin)
name = req["name"]
listed = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout.splitlines()
if not any(line.startswith(name + " ") for line in listed):
    sys.exit(f"this Mac has no voice \"{name}\". Voices here: say -v '?'. More can be downloaded in System Settings > Accessibility > Spoken Content.")
raw = req["out"] + ".aiff"
cmd = ["say", "-v", name, "-o", raw]
if req.get("rate"):
    cmd += ["-r", str(req["rate"])]
done = subprocess.run(cmd + ["--", req["text"]], capture_output=True, text=True)
if done.returncode:
    sys.exit(done.stderr or "say failed")
os.replace(raw, req["out"])
