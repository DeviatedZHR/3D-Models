"""Review one solver result without replacing the reference clips or web caches."""
from __future__ import annotations

from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
import argparse
import gzip
import hashlib
import json
import re
import struct
import sys
import threading
import webbrowser
import numpy as np

sys.dont_write_bytecode = True
import serve

ROOT = serve.ROOT
LAYOUTS = ("body", "shorts")
KEYS = ("caps", "pose", "collision", "body")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_binding(path):
    raw = gzip.decompress(path.read_bytes())
    if raw[:8] != b"KFB7" + struct.pack("<I", 156) or raw[8:24] != hashlib.sha256(raw[24:]).digest()[:16]:
        raise ValueError("Invalid web anatomy header")
    sizes = {}
    offset = 24
    for name in LAYOUTS:
        n, triangles = struct.unpack_from("<II", raw, offset)
        sizes[name] = n
        offset += 8
        with np.load(ROOT / "Physics/Anatomy" / (name + ".npz"), allow_pickle=False) as geom:
            if (len(geom["pos"]), len(geom["faces"])) != (n, triangles):
                raise ValueError("Body topology changed: " + name)
            for attr, dtype in [("pos", "<f4"), ("faces", "<u4"), ("ids", "u1"), ("weights", "<f4")]:
                block = geom[attr].astype(dtype).tobytes()
                if block != raw[offset:offset + len(block)]:
                    raise ValueError(f"Regenerate the web binding first: {name}.{attr}")
                offset += len(block)
        offset += 8 * n + 4 * triangles
    if offset != len(raw):
        raise ValueError("Trailing body data")
    return raw[8:24], sizes


def packet(path, frames, layout, sizes):
    # Same sparse KFD7 format as V48. Units 10 micrometres, XYZ in world axes.
    arrays, counts = [], []
    with np.load(path, allow_pickle=False) as data:
        for name in LAYOUTS:
            n = sizes[name]
            ids = data.get(name + "_idx", np.arange(n)).astype("<u4").reshape(-1)
            x = data[name]
            if (len(ids) != len(np.unique(ids)) or (len(ids) and ids.max() >= n)
                    or x.shape != (frames, len(ids), 3) or not np.isfinite(x).all()):
                raise ValueError(f"Invalid sparse correction: {name}")
            q = np.rint(x * 1e5) if x.dtype.kind == "f" else x
            if q.min(initial=0) < -32768 or q.max(initial=0) > 32767:
                raise ValueError("Displacement outside the KFD7 range")
            use = np.any(q != 0, axis=(0, 2))
            counts.append(int(use.sum()))
            block = q[:, use].astype("<i2").tobytes()
            arrays.extend([ids[use].tobytes(), block, bytes(-len(block) % 4)])
    header = b"KFD7" + struct.pack("<3I", frames, *counts) + layout
    return gzip.compress(header + b"".join(arrays), compresslevel=5, mtime=0)


def build_overlay(folder, clip, motion=None):
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_-]{0,63}", clip) or clip == "legacy":
        raise ValueError("Use one non-historical action ID")
    files = serve.resolve_files()
    folder = Path(folder).resolve(strict=True)
    record = json.loads((folder / "report.json").read_bytes())
    info = record["clips"][clip]
    frame_count = info["frames"]
    if info["clip"] != clip or info["fps"] != 24 or frame_count < 2:
        raise ValueError("Expected one validated 24 Hz solver entry")
    for key in ("Physics/Anatomy/body.npz", "Physics/Anatomy/shorts.npz", "Physics/Anatomy/rings.npz",
                "Model/Web/static-full.json", "Model/Web/character-static.glb.gz", "Physics/props.json"):
        if sha((ROOT / key).read_bytes()) != record["inputs_sha256"][key]:
            raise ValueError("Solver input changed: " + key)
    layout, sizes = check_binding(files["/assets/anatomy.gz"])
    motion = Path(motion) if motion else ROOT / "Motion/Clips" / (clip + ".bin")
    track = motion.read_bytes()
    if sha(track) != info["motion_sha256"] or len(track) != frame_count * 156 * 7 * 4:
        raise ValueError("Track and solver result do not match")

    def product(rel):
        path = (folder / rel).resolve(strict=True)
        if not path.is_relative_to(folder) or sha(path.read_bytes()) != info["output_sha256"][rel]:
            raise ValueError("Solver output changed: " + rel)
        return path

    catalog_key = "/assets/trial/clips.json"
    catalog = json.loads(files[catalog_key].read_bytes())
    new_id = "preview-" + clip
    if any(row["id"] == new_id for group in ("trial", "lab", "cross", "moves")
           for row in json.loads(files[f"/assets/{group}/clips.json"].read_bytes())):
        raise ValueError("Action ID collision")
    catalog.insert(0, dict(id=new_id, frames=frame_count, label="重算 · " + clip,
                           fps=24, split="extra", sourceLabel="独立求解 / PREVIEW",
                           sourceDetail="加载本次求解的姿态、接触及身体位移。可切换基础蒙皮核对。",
                           parts=list(KEYS), sha256=info["motion_sha256"]))
    prefix = "/assets/trial/" + new_id
    dynamic = {
        catalog_key: json.dumps(catalog, ensure_ascii=False).encode("utf-8"),
        prefix + ".gz": gzip.compress(track, compresslevel=5, mtime=0),
        prefix + "-body.gz": packet(product(f"Anatomy/Delta/{clip}.npz"), frame_count, layout, sizes),
    }
    for name in ("caps", "pose", "collision"):
        data = product(f"SolverOutput/{clip}-{name}.gz").read_bytes()
        gzip.decompress(data)
        dynamic[prefix + "-" + name + ".gz"] = data
    return files, dynamic, new_id


class Overlay(serve.LocalHandler):
    def serve_path(self, body):
        name = urlsplit(self.path).path
        blob = self.server.overlay.get(name)
        if blob is None:
            return super().serve_path(body)
        port = self.server.server_port
        if self.headers.get("Host", "").lower() not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return self.send_error(403)
        self.send_response(200)
        self.send_header("Content-Length", str(len(blob)))
        self.send_header("Content-Type", "application/json; charset=utf-8" if name.endswith(".json") else "application/octet-stream")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(blob)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path, help="Output directory of Physics/solve.py")
    parser.add_argument("--clip", required=True, help="Solver clip ID, e.g. back")
    parser.add_argument("--motion", type=Path, help="Custom .bin used by the solver")
    parser.add_argument("--port", default=8770, type=int)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    files, dynamic, extra = build_overlay(args.result, args.clip, args.motion)
    print("In-memory preview:", extra, sum(map(len, dynamic.values())), "bytes", flush=True)
    if args.check:
        return
    with ThreadingHTTPServer(("127.0.0.1", args.port), Overlay) as server:
        server.files, server.overlay = files, dynamic
        url = f"http://127.0.0.1:{server.server_port}/lab.html?clip={extra}"
        print(url, flush=True)
        if not args.no_browser:
            threading.Timer(.35, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
