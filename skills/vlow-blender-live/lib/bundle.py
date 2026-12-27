"""Rebundles three-extras.min.js, after the three.min.js of vlow-threejs changed. Downloads nothing: needs a node_modules folder that already has `three` and `esbuild`.

  python3 skills/vlow-blender-live/lib/bundle.py <node_modules folder> [path of esbuild]

The result is one plain script with window.THREE_EXTRAS. It uses the THREE of vlow-threejs, so both must have the same version.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

if len(sys.argv) not in (2, 3):
    sys.exit(__doc__)
modules, here = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent
esbuild = sys.argv[2] if len(sys.argv) == 3 else str(modules / ".bin" / "esbuild")
version = json.loads((modules / "three" / "package.json").read_text(encoding="utf-8"))["version"]
core = re.search(r"/\* three ([\d.]+)", (here.parents[1] / "vlow-threejs" / "lib" / "three.min.js").read_text(encoding="utf-8")[:400])[1]
if version != core:
    sys.exit(f"vlow-threejs has three {core}, this folder has {version}. Update vlow-threejs/lib/three.min.js first, with its own bundle.py.")
WANTED = {"loaders/GLTFLoader": "GLTFLoader", "loaders/HDRLoader": "HDRLoader", "environments/RoomEnvironment": "RoomEnvironment",
          "postprocessing/Pass": "FullScreenQuad", "postprocessing/UnrealBloomPass": "UnrealBloomPass"}
with tempfile.TemporaryDirectory() as t:
    entry, core = Path(t) / "entry.js", Path(t) / "three.js"
    core.write_text("module.exports = globalThis.THREE;\n", encoding="utf-8")
    entry.write_text("".join(f"export {{ {name} }} from {json.dumps(str(modules / 'three/examples/jsm' / (file + '.js')))};\n" for file, name in WANTED.items()), encoding="utf-8")
    bundle = subprocess.run([esbuild, str(entry), "--bundle", "--minify", "--format=iife", "--global-name=THREE_EXTRAS", f"--alias:three={core}", "--legal-comments=none"],
                            check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip()
(here / "three-extras.min.js").write_text(f"""/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */
/* three {version}: {', '.join(WANTED.values())}, bundled by bundle.py. Needs three.min.js of vlow-threejs, whose folder has the licence text. */
(function (root, factory) {{ if (typeof define === 'function' && define.amd) define([], factory); root.THREE_EXTRAS = factory(); }})(this, function () {{
{bundle}
return THREE_EXTRAS;
}});
""", encoding="utf-8")
print(f"three-extras {version}: {(here / 'three-extras.min.js').stat().st_size // 1024} KB")
