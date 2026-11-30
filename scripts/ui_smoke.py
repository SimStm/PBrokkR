"""UI smoke test: drives the web app in headless Edge (or Chrome) over the DevTools protocol.

No extra packages: a minimal WebSocket client (standard library) talks CDP. Checks, in order:
  1. the page loads an upload and a preset and renders the first preview;
  2. moving a slider (normal strength) fires /api/run and changes the viewport pixels;
  3. switching the mesh changes the viewport;
  4. Shift + drag on the viewport moves the light (the azimuth/elevation sliders follow);
  5. "Save" in the preset box writes a preset file;
  6. "Export full resolution" writes the maps.
The server runs in-process with temporary presets and output folders. A screenshot after the interaction goes to
out/app/screenshots/ui_smoke.png. Exit code 0 when every check passes.

    .venv\\Scripts\\python scripts\\ui_smoke.py
"""
import base64
import hashlib
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import server  # noqa: E402

PHOTO = (r"G:\_Projetos\Unity\Driver2Driving\Driver2Driving\Assets\ArcadeWeatherPhysics\Samples\Demo\Reef\Textures"
         r"\AWPReef_Rock_Source.png")
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


class WebSocket:
    """Just enough RFC 6455 for CDP: client handshake, masked text frames out, unfragmented frames in."""

    def __init__(self, url):
        assert url.startswith("ws://")
        host_port, path = url[5:].split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=120)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n"
                           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
                          .encode())
        response = b""
        while b"\r\n\r\n" not in response:
            response += self.sock.recv(4096)
        if b" 101 " not in response.split(b"\r\n", 1)[0]:
            raise RuntimeError(f"websocket handshake failed: {response[:200]!r}")
        self.buffer = response.split(b"\r\n\r\n", 1)[1]

    def _recv_exact(self, n):
        while len(self.buffer) < n:
            chunk = self.sock.recv(1 << 20)
            if not chunk:
                raise ConnectionError("websocket closed")
            self.buffer += chunk
        data, self.buffer = self.buffer[:n], self.buffer[n:]
        return data

    def send(self, text):
        payload = text.encode()
        header = bytearray([0x81])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < 1 << 16:
            header += bytes([0x80 | 126]) + struct.pack(">H", length)
        else:
            header += bytes([0x80 | 127]) + struct.pack(">Q", length)
        mask = os.urandom(4)
        self.sock.sendall(bytes(header) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def recv(self):
        message = b""
        while True:
            first, second = self._recv_exact(2)
            length = second & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._recv_exact(8))[0]
            payload = self._recv_exact(length)
            opcode = first & 0x0F
            if opcode == 0x8:
                raise ConnectionError("websocket closed by peer")
            if opcode in (0x1, 0x2, 0x0):
                message += payload
                if first & 0x80:
                    return message.decode()


class Page:
    def __init__(self, ws_url):
        self.ws = WebSocket(ws_url)
        self.next_id = 0

    def call(self, method, **params):
        self.next_id += 1
        self.ws.send(json.dumps({"id": self.next_id, "method": method, "params": params}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("id") == self.next_id:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']}")
                return message.get("result", {})

    def eval(self, expression):
        result = self.call("Runtime.evaluate", expression=expression, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in result:
            raise RuntimeError(f"JS error in {expression[:80]!r}: {result['exceptionDetails']}")
        return result["result"].get("value")

    def wait(self, expression, timeout=60.0, what=None):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.eval(expression):
                return
            time.sleep(0.2)
        raise TimeoutError(f"timed out waiting for {what or expression}")

    def mouse(self, kind, x, y, modifiers=0, buttons=0, button="none"):
        self.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, modifiers=modifiers, button=button,
                  buttons=buttons, clickCount=1 if kind == "mousePressed" else 0)


CANVAS_HASH = ("(() => { const c = document.getElementById('viewport'); return c.toDataURL('image/png').length + ':' "
               "+ c.toDataURL('image/png').slice(-4000); })()")


def canvas_hash(page):
    page.eval("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    return hashlib.sha1(page.eval(CANVAS_HASH).encode()).hexdigest()[:12]


def main():
    browser = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not browser:
        print("no Edge or Chrome found")
        return 1
    tmp = tempfile.mkdtemp(prefix="pbrgen-ui-")
    presets = os.path.join(tmp, "presets")
    shutil.copytree(os.path.join(ROOT, "presets"), presets)
    httpd = server.make_server(0, out_root=os.path.join(tmp, "app"), presets_dir=presets)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        debug_port = probe.getsockname()[1]
    with open(PHOTO, "rb") as fh:
        request = urllib.request.Request(base + "/api/upload", data=fh.read(), method="POST",
                                         headers={"X-Filename": os.path.basename(PHOTO)})
    info = json.loads(urllib.request.urlopen(request, timeout=120).read())
    process = subprocess.Popen([browser, "--headless=new", f"--remote-debugging-port={debug_port}",
                                "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--hide-scrollbars",
                                f"--user-data-dir={os.path.join(tmp, 'profile')}", "--window-size=1800,1000",
                                f"{base}/?upload={info['id']}&preset=photo_rock&tiling=2"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")

    try:
        targets = []
        for _ in range(100):
            try:
                targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json", timeout=2).read())
                if any(t.get("type") == "page" for t in targets):
                    break
            except OSError:
                pass
            time.sleep(0.2)
        page = Page(next(t for t in targets if t.get("type") == "page")["webSocketDebuggerUrl"])
        page.wait("window.pbrgen && window.pbrgen.done >= 1", 120, "first preview")
        runs_before = httpd.state.run_count
        first = canvas_hash(page)
        check("page loads upload + preset and renders", runs_before >= 1,
              f"{runs_before} run(s), preset photo_rock, canvas {first}")

        # 2. Slider: set the range input and fire 'input' as a drag would.
        done = page.eval("window.pbrgen.done")
        page.eval("""(() => { const r = [...document.querySelectorAll('.control')]
            .find(c => c.title.startsWith('Slope multiplier')).querySelector('input[type=range]');
            r.value = 14; r.dispatchEvent(new Event('input', {bubbles: true})); return r.value; })()""")
        page.wait(f"window.pbrgen.done > {done}", 60, "preview after slider")
        after_slider = canvas_hash(page)
        cached = page.eval("document.getElementById('stats').textContent")
        check("slider fires /api/run and changes the viewport",
              httpd.state.run_count > runs_before and after_slider != first,
              f"runs {runs_before} -> {httpd.state.run_count}, canvas {first} -> {after_slider}, "
              f"normal_strength={page.eval('window.pbrgen.state.params.normal_strength')}, "
              f"stats say '{cached[cached.find('cached'):].strip()}'")

        # 3. Mesh switch.
        page.eval("(() => { const m = document.getElementById('mesh'); m.value = 'sphere'; "
                  "m.dispatchEvent(new Event('change')); })()")
        after_mesh = canvas_hash(page)
        check("mesh switch changes the viewport", after_mesh != after_slider, f"canvas -> {after_mesh}")

        # 4. Shift + drag with real mouse events on the canvas.
        before = page.eval("[+document.getElementById('light-azimuth').value, "
                           "+document.getElementById('light-elevation').value]")
        box = page.eval("(() => { const r = document.getElementById('viewport').getBoundingClientRect(); "
                        "return [r.left + r.width / 2, r.top + r.height / 2]; })()")
        x, y = box
        page.mouse("mouseMoved", x, y, modifiers=8)
        page.mouse("mousePressed", x, y, modifiers=8, buttons=1, button="left")
        for step in range(1, 11):
            page.mouse("mouseMoved", x + step * 12, y + step * 6, modifiers=8, buttons=1, button="left")
        page.mouse("mouseReleased", x + 120, y + 60, modifiers=8, button="left")
        after = page.eval("[+document.getElementById('light-azimuth').value, "
                          "+document.getElementById('light-elevation').value]")
        after_light = canvas_hash(page)
        check("shift + drag moves the light", after != before and after_light != after_mesh,
              f"azimuth/elevation {before} -> {after}")

        # 5. Save a preset through the preset box.
        page.eval("(() => { document.getElementById('preset-name').value = 'ui_smoke'; "
                  "document.getElementById('preset-save').click(); })()")
        preset_path = os.path.join(presets, "ui_smoke.json")
        page.wait("[...document.getElementById('preset-list').options].some(o => o.value === 'ui_smoke')", 30,
                  "preset list refresh")
        saved = json.load(open(preset_path, encoding="utf-8")) if os.path.isfile(preset_path) else {}
        check("save preset via the UI", saved.get("normal_strength") == 14.0 and "output_prefix" not in saved,
              f"{preset_path} normal_strength={saved.get('normal_strength')}")

        # 6. Export.
        page.eval("document.getElementById('export').click()")
        page.wait("document.getElementById('export-result').textContent.includes('→')", 120, "export")
        export_dir = os.path.join(tmp, "app", "exports", info["stem"])
        files = sorted(os.listdir(export_dir)) if os.path.isdir(export_dir) else []
        expected = {f"{info['stem']}_{s}.png" for s in ("Height", "Normal", "AO", "Roughness", "MaskMap", "Albedo")}
        check("export writes the maps", expected <= set(files) and f"{info['stem']}_params.json" in files,
              f"{len(files)} files in {export_dir}")

        shot = page.call("Page.captureScreenshot", format="png")
        target = os.path.join(ROOT, "out", "app", "screenshots", "ui_smoke.png")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(base64.b64decode(shot["data"]))
        print("screenshot:", target)
        errors = page.eval("document.getElementById('error').hidden ? '' : document.getElementById('error').textContent")
        check("no error shown in the UI", not errors, errors)
    finally:
        process.terminate()
        try:
            process.wait(10)
        except subprocess.TimeoutExpired:
            process.kill()
        httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{sum(results)}/{len(results)} checks passed")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
