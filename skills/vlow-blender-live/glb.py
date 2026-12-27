"""What is inside a GLB file: names of objects, materials, animations and cameras to use in a scene, and what may go wrong. Needs nothing but Python.

  python3 skills/vlow-blender-live/glb.py <file.glb> [more names than 40: all]
"""
import json
import struct
import sys
from pathlib import Path


def read(path):
    data = Path(path).read_bytes()
    if data[:4] != b"glTF" or struct.unpack("<I", data[4:8])[0] != 2:
        sys.exit(f"{path} is not a GLB file of version 2. Export it as glTF Binary (.glb)")
    size, kind = struct.unpack("<I4s", data[12:20])
    if kind != b"JSON":
        sys.exit(f"{path} is damaged: it does not start with its description")
    return json.loads(data[20:20 + size]), len(data)


def main(path, limit):
    d, size = read(path)
    nodes, access = d.get("nodes", []), d.get("accessors", [])
    corners = sum(access[p["indices"] if "indices" in p else p["attributes"]["POSITION"]]["count"] for n in nodes if "mesh" in n for p in d["meshes"][n["mesh"]]["primitives"])
    print(f"{path}: {size / 1e6:.1f} MB, {corners // 3:,} triangles drawn, {len(d.get('images', []))} pictures")

    def row(title, names):
        names = list(dict.fromkeys(names))
        if names:
            print(f"  {title:<11}" + ", ".join(names[:limit]) + (f", and {len(names) - limit} more (add: all)" if len(names) > limit else ""))

    row("objects", [n.get("name", "?") for n in nodes if "camera" not in n])
    row("cameras", [n.get("name", "?") for n in nodes if "camera" in n])
    row("materials", [m.get("name", "?") for m in d.get("materials", [])])
    row("animations", [f"{a.get('name', '?')} ({max((access[s['input']].get('max', [0])[0] for s in a['samplers']), default=0):.2f}s)" for a in d.get("animations", [])])
    row("own values", [f"{k}={v if len(str(v)) < 60 else str(v)[:50] + '...'}" for k, v in (d["scenes"][d.get("scene", 0)].get("extras") or {}).items()])
    for need, what in (("KHR_draco_mesh_compression", "Draco"), ("EXT_meshopt_compression", "Meshopt"), ("KHR_texture_basisu", "KTX2 pictures")):
        if need in d.get("extensionsRequired", []):
            print(f"  ! compressed with {what}, which the scene cannot open. Export it again without compression, for example through Blender")
    if size > 30e6:
        print("  ! large: the scene waits for it before every preview. Use smaller pictures, fewer triangles, or copies() for repeated objects")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], 10 ** 6 if "all" in sys.argv[2:] else 40)
