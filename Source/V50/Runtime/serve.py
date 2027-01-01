"""Local Three.js preview for the split model, motion clips and cached deformations."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_PORT = 8769
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".glsl": "text/plain; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".webp": "image/webp",
    ".txt": "text/plain; charset=utf-8",
    ".md": "text/plain; charset=utf-8",
}


def safe_relative(key: str) -> bool:
    return (key and not key.startswith("/") and "\\" not in key and ":" not in key
            and all(x not in ("", ".", "..") for x in key.split("/")))


def resolve_files() -> dict[str, Path]:
    """Construct an explicit allowlist. Never expose a project directory listing."""
    files = {}
    for filename in HERE.rglob("*"):
        if not filename.is_file():
            continue
        rel = filename.relative_to(HERE)
        if not (rel.parts[0] in ("src", "vendor", "Credits")
                or len(rel.parts) == 1 and filename.suffix.lower() in (".html", ".css", ".js", ".png")):
            continue
        path = filename.resolve(strict=True)
        if not path.is_relative_to(HERE):
            raise ValueError(f"Runtime file outside preview: {rel}")
        files["/" + rel.as_posix()] = path

    route_map = json.loads((HERE / "routes.json").read_text("utf-8-sig"))
    for key, target in route_map.items():
        if not safe_relative(key) or not safe_relative(target):
            raise ValueError(f"Invalid asset path: {key}")
        path = (ROOT / PurePosixPath(target)).resolve(strict=True)
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Outside asset roots: {target}")
        if path.relative_to(ROOT).parts[0] not in ("Model", "Motion", "Rig", "Cache", "Physics"):
            raise ValueError(f"Unexpected asset directory: {target}")
        if path.suffix.lower() not in (".json", ".gz", ".png", ".webp", ".bin", ".glb", ".jpg"):
            raise ValueError(f"Unexpected asset type: {target}")
        files["/assets/" + key] = path

    for page in ("lab", "body", "index", "mascot"):
        if f"/{page}.html" not in files:
            raise FileNotFoundError(page + ".html")
    files["/"] = files["/lab.html"]
    return files


def check_catalog(files: dict[str, Path]) -> dict:
    ids = set()
    frames = 0
    for folder in ("lab", "cross", "moves", "trial"):
        path = "/assets/" + folder + "/"
        data = json.loads(files[path + "clips.json"].read_text("utf-8-sig"))
        for clip in data:
            key = clip["id"]
            if key in ids or not safe_relative(key) or clip["frames"] < 1:
                raise ValueError(f"Invalid or duplicate action ID: {key}")
            ids.add(key)
            for postfix in [""] + ["-" + part for part in clip["parts"]]:
                file = path + key + postfix + ".gz"
                if file not in files or not files[file].stat().st_size:
                    raise FileNotFoundError(file)
            frames += clip["frames"]
    return {"actions": len(ids), "frames": frames, "assets": sum(k.startswith("/assets/") for k in files)}


class LocalHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_HEAD(self):
        self.serve_path(False)

    def do_GET(self):
        self.serve_path(True)

    def serve_path(self, body):
        port = self.server.server_port
        if self.headers.get("Host", "").lower() not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            self.send_error(403)
            return
        key = unquote(urlsplit(self.path).path)
        if key == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        target = self.server.files.get(key)
        if target is None or not target.is_file() or target.resolve() != target:
            self.send_error(404)
            return
        suffix = target.suffix.lower()
        self.send_response(200)
        self.send_header("Content-Length", str(target.stat().st_size))
        self.send_header("Content-Type", TYPES.get(suffix, "application/octet-stream"))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            try:
                with target.open("rb") as source:
                    shutil.copyfileobj(source, self.wfile, 256 * 1024)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass


def run(host="127.0.0.1", port=DEFAULT_PORT, open_browser=True):
    if host != "127.0.0.1":
        raise ValueError("Local preview only")
    files = resolve_files()
    report = check_catalog(files)
    with ThreadingHTTPServer((host, port), LocalHandler) as server:
        server.files = files
        url = f"http://{host}:{server.server_port}/lab.html"
        print(f'V50   {report["actions"]} clips   {report["frames"]} frames   {url}', flush=True)
        if open_browser:
            threading.Timer(0.35, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--check", action="store_true")
    opts = parser.parse_args()
    try:
        if opts.check:
            print(json.dumps(check_catalog(resolve_files())))
        else:
            run(port=opts.port, open_browser=not opts.no_browser)
    except OSError as exc:
        sys.exit(f"Local preview unavailable: {exc}")
