import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

req = json.load(sys.stdin)
if not req.get("source"):
    sys.exit("set \"source\" to a .py or .blend file")
if req["format"] not in ("mp4", "png"):
    sys.exit("formats for Blender: mp4 or png")
back = req.get("background") or req["colors"]["card"]
if back != "scene" and not re.fullmatch(r"#[0-9A-Fa-f]{6}", back):
    sys.exit("background must be like #FFFFFF, or \"scene\"")
clear = req["format"] == "png" and bool(req.get("transparent"))
req["cutout"] = clear or back != "scene"
source, here = Path(req["source"]).resolve(), Path(__file__).resolve().parent
work = Path(tempfile.mkdtemp(prefix="blender-"))
try:
    req.update(source=str(source), frames=str(work / "f"))
    (work / "request.json").write_text(json.dumps(req), encoding="utf-8")
    first = [str(source)] if source.suffix == ".blend" else ["--factory-startup"]
    cmd = [req["programs"]["blender"], "-b", *first, "--python-exit-code", "1", "--python", str(here / "inside_blender.py"), "--", str(work / "request.json")]
    done = subprocess.run(cmd, capture_output=True, text=True)
    frames = sorted(work.glob("f*.png"))
    if done.returncode or not frames:
        sys.exit("Blender failed:\n" + (done.stdout + done.stderr)[-1200:])
    size = f"{req['width'] // 2 * 2}x{req['height'] // 2 * 2}"
    paint = f"color=0x{back[1:]}:s={size}:r={req['fps']},format=rgb24[b];[b][0:v]overlay=shortest=1:format=rgb"
    if req["format"] == "png":
        if clear or back == "scene":
            shutil.move(str(frames[0]), req["out"])
        else:
            done = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(frames[0]), "-filter_complex", paint, "-frames:v", "1", req["out"]], capture_output=True, text=True)
            if done.returncode:
                sys.exit(done.stderr)
    else:
        tv = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
        look = ["-vf", tv] if back == "scene" else ["-filter_complex", f"{paint},{tv}"]
        done = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(req["fps"]), "-start_number", "1", "-i", str(work / "f%04d.png"), *look,
                               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                               "-c:v", "libx264", "-crf", "16", "-g", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", req["out"]], capture_output=True, text=True)
        if done.returncode:
            sys.exit(done.stderr)
finally:
    shutil.rmtree(work, ignore_errors=True)
