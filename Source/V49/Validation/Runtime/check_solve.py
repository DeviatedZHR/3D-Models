"""Prove that independent re-solving and previewing a retargeted back.bin is lossless."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import threading
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
from check import Test, HEADER, HERE, V49, execute, preview
sys.modules['serve'] = preview
sys.path.insert(0, str(V49 / "Runtime"))
import preview_solve


class TestOverlay(Test, preview_solve.Overlay):
    def do_GET(self):
        if urlsplit(self.path).path == '/__solve':
            html = HEADER + (HERE/'solve.html').read_text('utf-8')
            data = json.dumps(self.server.comparison, ensure_ascii=True)
            return self.emit(html.replace('INJECT', data).encode('utf-8'), 'text/html')
        super().do_GET()


def test(folder, track):
    files, overlay, extra = preview_solve.build_overlay(folder, track.stem, track)
    # Do not reuse a stale track even if the correct file exists on disk.
    try:
        preview_solve.build_overlay(folder, track.stem, V49/'Motion/Clips/seat.bin')
    except ValueError as e:
        assert 'do not match' in str(e)
    else:
        raise ValueError('Mismatched track accepted')
    values = {}
    for suffix in ['', '-body', '-pose', '-collision', '-caps']:
        base = files['/assets/lab/back' + suffix + '.gz'].read_bytes()
        variant = overlay['/assets/trial/' + extra + suffix + '.gz']
        payload = lambda raw: gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw
        values[suffix[1:] or 'motion'] = payload(base) == payload(variant)
    source = json.loads((folder/'report.json').read_bytes())
    with ThreadingHTTPServer(('127.0.0.1',0), TestOverlay) as server:
        server.files, server.overlay = files, overlay
        server.comparison = dict(extra=extra, matchingPackets=values, rejectedWrongTrack=True,
                                 solverInputs=source['inputs_sha256'],
                                 motionSHA256=source['clips'][track.stem]['motion_sha256'])
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            execute(server, 'solve')
        finally:
            server.shutdown()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('result', type=Path)
    p.add_argument('motion', type=Path)
    args = p.parse_args()
    test(args.result, args.motion)

