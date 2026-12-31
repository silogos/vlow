"""Finding Node.js and FFmpeg. An agent often runs commands without the user's shell settings, so a program that is installed can be missing from PATH."""
import os
import re
import shutil
import subprocess
from pathlib import Path

NODE = 22  # the oldest version HyperFrames works with
NEEDED = ("node", "npx", "ffmpeg", "ffprobe", "yt-dlp")
USUAL = ("/opt/homebrew/bin", "/usr/local/bin", "/opt/local/bin", "~/.local/bin", "~/.volta/bin", "~/.asdf/shims", "~/.local/share/mise/shims", "/snap/bin",
         "C:/Program Files/nodejs", "C:/ffmpeg/bin")
VERSIONS = ("~/.nvm/versions/node/*/bin", "~/.local/share/fnm/node-versions/*/installation/bin", "~/Library/Application Support/fnm/node-versions/*/installation/bin")


def numbers(text):
    m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", text)
    return tuple(map(int, m.groups())) if m else (0, 0, 0)


def managed():
    """Folders of Node.js versions kept by nvm or fnm, newest first."""
    found = []
    for pattern in VERSIONS:
        home, _, rest = pattern.partition("/*/")
        try:
            found += [d / rest for d in Path(home).expanduser().iterdir() if shutil.which("npx", path=str(d / rest))]
        except OSError:
            pass
    return sorted(found, key=lambda d: numbers(str(d)), reverse=True)


def extend():
    """Add the usual folders to PATH for programs that are missing from it. What is on PATH already keeps its place."""
    for name in NEEDED:
        if not shutil.which(name):
            folders = [str(Path(f).expanduser()) for f in USUAL] + ([str(f) for f in managed()] if name in ("node", "npx") else [])
            hit = next((f for f in folders if shutil.which(name, path=f)), None)
            if hit:
                os.environ["PATH"] = os.environ.get("PATH", os.defpath) + os.pathsep + hit


def version():
    try:
        return numbers(subprocess.run([shutil.which("node") or "node", "--version"], capture_output=True, text=True, timeout=20).stdout)
    except (OSError, subprocess.SubprocessError):
        return (0, 0, 0)


def node():
    """What is wrong with Node.js, or None. An old one gives way to a newer one kept by nvm or fnm, for this command only."""
    if not shutil.which("npx"):
        return f"Node.js was not found, on PATH or in the usual folders. HyperFrames needs version {NODE} or newer. Installed somewhere else? Add its folder to PATH."
    now = version()
    if now[0] < NODE:
        newer = next((f for f in managed() if numbers(str(f))[0] >= NODE), None)
        if not newer:
            return f"Node.js {'.'.join(map(str, now))} is too old: HyperFrames needs version {NODE} or newer."
        os.environ["PATH"] = str(newer) + os.pathsep + os.environ.get("PATH", os.defpath)
    return None
