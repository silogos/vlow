"""Rebundles three.min.js, for example for a new version. Downloads nothing: needs a node_modules folder that already has `three` and `esbuild`.

  python3 skills/vlow-threejs/lib/bundle.py <node_modules folder>

The result is one plain script with window.THREE. The licence header and UMD wrapper let the HyperFrames checker recognise it as a library.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)
modules, here = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent
three, core = modules / "three", modules / "three" / "build" / "three.module.js"
version = json.loads((three / "package.json").read_text(encoding="utf-8"))["version"]
with tempfile.TemporaryDirectory() as t:
    entry = Path(t) / "entry.js"
    entry.write_text(f"export * from {json.dumps(str(core))};\nexport {{ RoundedBoxGeometry }} from {json.dumps(str(three / 'examples/jsm/geometries/RoundedBoxGeometry.js'))};\n", encoding="utf-8")
    bundle = subprocess.run([str(modules / ".bin" / "esbuild"), str(entry), "--bundle", "--minify", "--format=iife", "--global-name=THREE", f"--alias:three={core}", "--legal-comments=none"],
                         check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip()
(here / "three.min.js").write_text(f"""/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */
/* three {version} and RoundedBoxGeometry, bundled by bundle.py */
(function (root, factory) {{ if (typeof define === 'function' && define.amd) define([], factory); root.THREE = factory(); }})(this, function () {{
{bundle}
return THREE;
}});
""", encoding="utf-8")
shutil.copyfile(three / "LICENSE", here / "LICENSE")
print(f"three {version}: {(here / 'three.min.js').stat().st_size // 1024} KB")
