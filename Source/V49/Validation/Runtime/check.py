"""V48 vs V49 parity test: all vertex inputs, plus WebGL framebuffer samples.

Run with python -B -X utf8 Validation/Runtime/check.py. The browser profile and
all generated files stay in V49. Use --smoke for a shorter subset.
"""
import argparse
import base64
import html
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
V49 = HERE.parents[1]
V48 = V49.parent / "V48" / "Site"
spec = importlib.util.spec_from_file_location("preview49", V49 / "Runtime/serve.py")
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)
EDGE = Path(os.environ.get("EDGE_EXE", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"))
SCRATCH = V49 / "Temp" / "Runtime"
GATE = b"if(!window.finished && performance.now()-tick<315000)keep()"
HEADER = """<!doctype html><meta charset="utf-8"><title>V49 validation</title><body><script>
const tick=performance.now()
window.keep=()=>{const s=document.createElement('script');s.src='/__gate';s.onload=()=>s.remove();document.head.append(s)}
keep()
function finish(obj){if(!window.finished){window.finished=true;document.body.textContent='TESTDATA'+JSON.stringify(obj)+'TESTEND'}}
function fail(e){finish({error:String(e?.stack||e)})}
window.onerror=(m,u,l,c,e)=>fail(e||m)
window.addEventListener('unhandledrejection',e=>fail(e.reason))
</script>"""
FOOTER = """<script src="/__check.js"></script>
<script>evaluate('/ref/','/',SMOKE).then(finish).catch(fail)</script></body>"""


class Test(preview.LocalHandler):
    def do_GET(self):
        p = urlsplit(self.path).path
        self.server.seen.add(p)
        if p in ("/__check.js", "/__compare", "/__ui") or (p.endswith(".gz") and "-" not in p.rsplit('/',1)[-1] and p.startswith("/assets/")):
            print("GET", p, flush=True)
        if p == "/__gate":
            time.sleep(.1)
            self.emit(GATE)
        elif p == "/__check.js":
            self.emit((HERE / "compare.js").read_bytes())
        elif p == "/__compare":
            page = HEADER + FOOTER.replace('SMOKE', json.dumps(self.server.smoke))
            self.emit(page.encode(), "text/html")
        elif p == "/__ui":
            page = HEADER + (HERE / "ui.html").read_text("utf-8")
            self.emit(page.encode(), "text/html")
        else:
            super().do_GET()

    def emit(self, data, mime="text/javascript"):
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)


def execute(server, key):
    url = f"http://127.0.0.1:{server.server_port}/__{key}"
    server.seen = set()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if not SCRATCH.resolve().is_relative_to(V49):
        raise ValueError(SCRATCH)
    with tempfile.TemporaryDirectory(prefix="edge-", dir=SCRATCH, ignore_cleanup_errors=True) as profile:
        proc = subprocess.run(["pwsh", "-NoProfile", "-File", str(HERE/"edge.ps1"),
                               url, profile, str(EDGE)], timeout=360)
        body = (Path(profile)/"stdout.log").read_text("utf-8-sig", errors="replace")
        if ">TESTDATA" not in body or "TESTEND</body>" not in body:
            print("DOM tail:", body[-650:])
            print("stderr tail:", (Path(profile)/"stderr.log").read_text("utf-8", errors="replace")[-1300:])
            raise RuntimeError(f"Edge test {key} failed with exit code {proc.returncode}")
        data = json.loads(html.unescape(body.split(">TESTDATA", 1)[1].split("TESTEND")[0]))
        if data.get("error"):
            raise RuntimeError(data["error"])
        page_files = sorted(p for p in server.seen if p.startswith("/assets/"))
        data["requestedAssets"] = page_files
        data["oldReferenceRequests"] = [p for p in page_files if p.startswith(("/assets/v46/", "/assets/v47/"))]
        if data["oldReferenceRequests"]:
            data["pass"] = False
        data["browser"] = EDGE.name
        out = ("smoke" if key == "compare" and server.smoke else key)
        if "contact" in data:
            (HERE / (out + ".png")).write_bytes(base64.b64decode(data.pop("contact"), validate=True))
        (HERE / (out + ".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False), "utf-8")
        print(out, {k: v for k, v in data.items() if k not in ("framesCompared", "rawBuffers", "requestedAssets", "catalog")}, flush=True)
        if not data["pass"]:
            raise ValueError("Comparison failed: " + out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--ui-only", action="store_true")
    parser.add_argument("--no-ui", action="store_true")
    args = parser.parse_args()
    routes = preview.resolve_files()
    print("V49 production catalog", preview.check_catalog(routes), flush=True)
    if not args.ui_only:
        for name in ("assets", "src", "vendor"):
            for file in (V48 / name).rglob("*"):
                if file.is_file() and file.resolve().is_relative_to(V48):
                    routes["/ref/" + file.relative_to(V48).as_posix()] = file.resolve()
        assert "/ref/src/MotionLab.js" in routes
    with ThreadingHTTPServer(("127.0.0.1", 0), Test) as server:
        server.files = routes
        server.smoke = args.smoke
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            if not args.ui_only:
                execute(server, "compare")
            if not args.no_ui:
                execute(server, "ui")
        finally:
            server.shutdown()
