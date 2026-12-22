"""UI smoke test: drives the web app in headless Edge (or Chrome) over the DevTools protocol.

No extra packages: a minimal WebSocket client (standard library) talks CDP. Checks, in order:
  1. the page loads an upload and a preset (simple mode, Portuguese) and renders the first preview;
  2. web/macros.js in the browser gives the same results as tests/fixtures/macro_cases.json (Python);
  3. simple mode: moving "relief depth" fires /api/run, changes the viewport and sets normal_strength;
  4. simple mode: moving "roughness" fires /api/run and changes the roughness map;
  5. "Ver no avançado" switches to advanced mode and shows only the parameters the macro moves;
  6. advanced mode: the search box filters the parameters; 7. a help popover opens with the Portuguese text;
  8. an advanced slider (normal strength) fires /api/run and changes the viewport;
  9. switching the mesh changes the viewport; 10. Shift + drag on the viewport moves the light;
 11. the save dialog (name + category) writes a material into the library, with its thumbnail and a card;
 12. "Exportar" writes the maps into <library>/exports/<prefix>, then is disabled until something changes;
     engine profile, profile thumbnails, texture pack (.pbrpack) and the procedural card;
 13. the shell: menu bar, command palette, layout presets, a border that pushes its neighbours, a tab docked on a
     window edge, a layout saved by name; the areas (one layout each, keys 1 2 3), the light theme (readable text),
     Preferences in tabs; 14. at 1280 px wide nothing scrolls sideways, in any area;
 15. the language switch turns the UI to English;
 16. the automatic draft: written after an edit, brought back from the welcome window with its image after the server
     forgot its uploads, cleared by a save; the welcome window continues the last material and can be turned off.
The server runs in-process with temporary presets and output folders. A screenshot after the interaction goes to
out/app/screenshots/ui_smoke.png. Exit code 0 when every check passes.

    .venv/Scripts/python scripts/ui_smoke.py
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

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
PHOTO = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics", "Samples", "Demo", "Reef", "Textures",
                     "AWPReef_Rock_Source.png")
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


LOCK = os.path.join(tempfile.gettempdir(), "pbrgen-ui-browser.lock")


def stop_browser(process):
    """Ends the browser and every child process it started. terminate() alone ends only the first process on
    Windows: the renderer / GPU children of a headless Edge stayed alive and piled up run after run."""
    if process.poll() is None:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            process.terminate()
        try:
            process.wait(10)
        except subprocess.TimeoutExpired:
            process.kill()


def pid_alive(pid):
    if sys.platform == "win32":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, check=False)
        return str(pid) in out.stdout
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def take_lock():
    """One browser-driving script at a time (this one or app_screenshots.py): False when another one is running."""
    try:
        with open(LOCK, encoding="utf-8") as fh:
            other = int(fh.read().strip() or 0)
        if other and other != os.getpid() and pid_alive(other):
            return False
    except (OSError, ValueError):
        pass
    with open(LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    return True


def release_lock():
    try:
        os.remove(LOCK)
    except OSError:
        pass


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
        shown = self.eval("(document.getElementById('error') || {}).textContent || ''")
        raise TimeoutError(f"timed out waiting for {what or expression}" + (f" (the page shows: {shown})" if shown else ""))

    def mouse(self, kind, x, y, modifiers=0, buttons=0, button="none"):
        self.call("Input.dispatchMouseEvent", type=kind, x=x, y=y, modifiers=modifiers, button=button,
                  buttons=buttons, clickCount=1 if kind == "mousePressed" else 0)


CANVAS_HASH = ("(() => { const c = document.getElementById('viewport'); return c.toDataURL('image/png').length + ':' "
               "+ c.toDataURL('image/png').slice(-4000); })()")


def canvas_hash(page):
    page.eval("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    return hashlib.sha1(page.eval(CANVAS_HASH).encode()).hexdigest()[:12]


def start_fake_feedback_api():
    """A local stand-in for the feedback API (PBROKKR_FEEDBACK_URL): records the bodies, answers 201."""
    import http.server
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802 - http.server's name
            seen.append(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0))))
            body = b'{"_id": "smoke"}'
            self.send_response(201)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    api = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=api.serve_forever, daemon=True).start()
    os.environ["PBROKKR_FEEDBACK_URL"] = f"http://127.0.0.1:{api.server_address[1]}/feedbacks"
    return seen, api


def main():
    browser = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not browser:
        print("no Edge or Chrome found")
        return 1
    if not take_lock():
        print("another UI script is driving a browser: wait for it to finish (one browser at a time)")
        return 1
    tmp = tempfile.mkdtemp(prefix="pbrgen-ui-")
    presets = os.path.join(tmp, "presets")
    shutil.copytree(os.path.join(ROOT, "presets"), presets)
    httpd = server.make_server(0, out_root=os.path.join(tmp, "app"), presets_dir=presets)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    feedback_seen, fake_api = start_fake_feedback_api()  # the real feedback API is never called by the smoke test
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
                                f"{base}/?upload={info['id']}&preset=photo_rock&tiling=2&mode=simple&lang=pt"],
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

        # 2. Macro parity in the browser.
        with open(os.path.join(ROOT, "tests", "fixtures", "macro_cases.json"), encoding="utf-8") as fh:
            cases = json.load(fh)["cases"]
        got = page.eval(f"JSON.stringify({json.dumps(cases)}.map(c => "
                        "window.pbrgen.effectiveParams(c.base, c.overrides, c.macros)))")
        # Compare values, not text: JSON from JS writes 6 where Python wrote 6.0.
        mismatches = [c["name"] for c, g in zip(cases, json.loads(got)) if g != c["expected"]]
        check("macros.js in the browser matches the Python fixture", not mismatches,
              f"{len(cases)} cases, mismatches: {mismatches or 'none'}")

        # 3. Simple mode: relief depth.
        base_strength = page.eval("window.pbrgen.state.base.normal_strength")
        done = page.eval("window.pbrgen.done")
        page.eval("""(() => { const r = document.querySelector('[data-macro=relief_depth] input[type=range]');
            r.value = 2.5; r.dispatchEvent(new Event('input', {bubbles: true})); })()""")
        page.wait(f"window.pbrgen.done > {done}", 60, "preview after relief macro")
        after_relief = canvas_hash(page)
        strength = page.eval("window.pbrgen.state.params.normal_strength")
        check("simple: relief depth fires /api/run, changes the viewport and the normal strength",
              httpd.state.run_count > runs_before and after_relief != first and strength == base_strength * 2.5,
              f"runs {runs_before} -> {httpd.state.run_count}, canvas {first} -> {after_relief}, "
              f"normal_strength {base_strength} -> {strength}")

        # 4. Simple mode: roughness changes the roughness map.
        rough = ("window.pbrgen.state.lastResult.maps.roughness.length + ':' + "
                 "window.pbrgen.state.lastResult.maps.roughness.slice(-200)")
        rough_before = page.eval(rough)
        runs = httpd.state.run_count
        done = page.eval("window.pbrgen.done")
        page.eval("""(() => { const r = document.querySelector('[data-macro=roughness] input[type=range]');
            r.value = -0.8; r.dispatchEvent(new Event('input', {bubbles: true})); })()""")
        page.wait(f"window.pbrgen.done > {done}", 60, "preview after roughness macro")
        rough_after = page.eval(rough)
        span = page.eval("[window.pbrgen.state.params.roughness_min, window.pbrgen.state.params.roughness_max]")
        check("simple: roughness fires /api/run and changes the roughness map",
              httpd.state.run_count > runs and rough_after != rough_before,
              f"runs {runs} -> {httpd.state.run_count}, roughness min/max {span}")

        # 5. "Ver no avançado".
        page.eval("document.querySelector('[data-macro=relief_depth] .foot .link').click()")
        shown = page.eval("""[...document.querySelectorAll('.control')]
            .filter(c => !c.hidden && !c.closest('details').hidden).map(c => c.dataset.key).sort()""")
        expected_keys = sorted(["normal_strength", "ao_strength", "cavity_strength", "curvature_strength"])
        badges = page.eval("[...document.querySelectorAll('.control .badge')].filter(b => !b.hidden).length")
        check("'Ver no avançado' shows the parameters the macro moved",
              page.eval("window.pbrgen.state.mode") == "advanced" and shown == expected_keys and badges >= 4,
              f"shown {shown}, {badges} macro badges")

        # 6. Advanced: search.
        page.eval("""(() => { const s = document.getElementById('param-search'); s.value = 'rachadura';
            s.dispatchEvent(new Event('input')); })()""")
        found = page.eval("""[...document.querySelectorAll('.control')]
            .filter(c => !c.hidden && !c.closest('details').hidden).map(c => c.dataset.key)""")
        check("advanced: search filters the parameters", "photo_crevice_strength" in found and len(found) <= 5,
              f"'rachadura' -> {found}")
        page.eval("""(() => { const s = document.getElementById('param-search'); s.value = '';
            s.dispatchEvent(new Event('input')); })()""")

        # 7. Advanced: help popover.
        page.eval("document.querySelector('.control[data-key=normal_strength] .help-btn').click()")
        help_text = page.eval("(() => { const h = document.querySelector('.control[data-key=normal_strength] .help'); "
                              "return h.hidden ? '' : h.textContent; })()")
        check("advanced: help opens with text, affected maps, range, tip and default",
              "Multiplicador da inclinação" in help_text and "Faixa típica" in help_text and "Dica" in help_text,
              help_text[:90])

        # 8. Advanced slider.
        done = page.eval("window.pbrgen.done")
        page.eval("""(() => { const r = document.querySelector('.control[data-key=normal_strength] input[type=range]');
            r.value = 14; r.dispatchEvent(new Event('input', {bubbles: true})); return r.value; })()""")
        page.wait(f"window.pbrgen.done > {done}", 60, "preview after slider")
        after_slider = canvas_hash(page)
        cached = page.eval("document.getElementById('stats').textContent")
        check("advanced: slider fires /api/run and changes the viewport", after_slider != after_relief,
              f"canvas {after_relief} -> {after_slider}, "
              f"normal_strength={page.eval('window.pbrgen.state.params.normal_strength')}, "
              f"stats say '{cached[cached.find('cache'):].strip()}'")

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

        # 5. Save the material through the save dialog: a name and a category (a folder of the library).
        library = os.path.join(tmp, "app", "library")
        page.eval("(window.pbrgen.workspace.saveMaterialAs(), 1)")
        page.wait("!!document.getElementById('save-category')", 30, "save dialog")
        chips = page.eval("document.querySelectorAll('#save-dialog .cat-chip').length")
        page.eval("""(() => { const n = document.getElementById('save-name'); n.value = 'ui_smoke';
            n.dispatchEvent(new Event('input')); const c = document.getElementById('save-category'); c.value = 'rock';
            c.dispatchEvent(new Event('input')); })()""")
        where = page.eval("document.querySelector('#save-dialog .path').textContent")
        page.eval("document.getElementById('save-go').click()")
        page.wait("!!document.querySelector('.lib-card[data-path$=\"rock/ui_smoke.json\"] img')", 60, "library card")
        page.eval("window.pbrgen.workspace.setArea('library')")  # thumbnails load once their card is on screen
        page.wait("(() => { const i = document.querySelector('.lib-card[data-path$=\"rock/ui_smoke.json\"] img'); "
                  "return i && i.complete && i.naturalWidth > 0; })()", 60, "material thumbnail")
        page.eval("window.pbrgen.workspace.setArea('material')")
        material_path = os.path.join(library, "materials", "rock", "ui_smoke.json")
        saved = json.load(open(material_path, encoding="utf-8")) if os.path.isfile(material_path) else {}
        thumbs_on_disk = [f for _, _, names in os.walk(os.path.join(library, "thumbnails")) for f in names]
        check("save dialog writes the material into its category, with a thumbnail",
              saved.get("normal_strength") == 14.0 and saved.get("$material", {}).get("name") == "ui_smoke"
              and where.endswith("materials/rock/ui_smoke.json") and chips >= 5 and bool(thumbs_on_disk)
              and page.eval("document.title").startswith("ui_smoke"),
              f"{material_path}, {chips} category suggestions, thumbnails {thumbs_on_disk}")

        # 6. Export.
        page.eval("document.getElementById('export').click()")
        page.wait("document.getElementById('export-result').textContent.includes('→')", 120, "export")
        export_dir = os.path.join(library, "exports", info["stem"])
        files = sorted(os.listdir(export_dir)) if os.path.isdir(export_dir) else []
        expected = {f"{info['stem']}_{s}.png" for s in ("Height", "Normal", "AO", "Roughness", "MaskMap", "Albedo")}
        check("export writes the maps", expected <= set(files) and f"{info['stem']}_params.json" in files,
              f"{len(files)} files in {export_dir}")
        page.wait("window.pbrgen.state.exportFresh === true", 30, "export marked fresh")
        check("nothing changed since the export: the export buttons are disabled",
              page.eval("document.getElementById('export').disabled && document.getElementById('export-go').disabled "
                        "&& !document.getElementById('export-fresh').hidden"))

        # 6b. Engine profile: the select lists the engine's files, locks the convention, and the export writes them.
        page.eval("(() => { const s = document.getElementById('export-profile'); s.value = 'unreal'; "
                  "s.dispatchEvent(new Event('change')); })()")
        page.wait("document.getElementById('export-files').textContent.includes('_ORM.png')", 60, "profile files")
        listed = page.eval("[...document.getElementById('export-files').children].map(li => li.textContent)")
        locked = page.eval("document.getElementById('export-convention').disabled && "
                           "document.getElementById('export-convention').value === 'directx'")
        page.wait("!document.getElementById('export').disabled", 30, "export enabled again after a change")
        page.eval("document.getElementById('export').click()")
        stem = info["stem"]
        page.wait(f"document.getElementById('export-result').textContent.includes('T_{stem}_ORM.png')", 120,
                  "profile export")
        files = sorted(os.listdir(export_dir))
        engine_files = {f"T_{stem}_{s}.png" for s in ("BC", "N", "ORM", "H")} | {f"{stem}_IMPORT_NOTES.md"}
        check("engine profile lists, locks and exports its files",
              locked and engine_files <= set(files) and f"T_{stem}_ORM.png" in listed, f"listed {listed}")

        # 6c. Thumbnails: the "profile files" toggle shows the files the profile writes.
        page.eval("document.querySelector('#thumb-source [data-source=profile]').click()")
        page.wait("[...document.querySelectorAll('#thumbs .thumb')].some(t => t.dataset.file && "
                  "t.dataset.file.endsWith('_ORM.png'))", 60, "profile thumbnails")
        thumbs = page.eval("[...document.querySelectorAll('#thumbs .thumb')].map(t => t.dataset.file)")
        page.eval("document.querySelector('#thumb-source [data-source=pipeline]').click()")
        back = page.eval("[...document.querySelectorAll('#thumbs .thumb')].map(t => t.dataset.map)")
        check("thumbnails toggle between pipeline maps and profile files",
              thumbs == [f"T_{stem}_{s}.png" for s in ("BC", "N", "ORM", "H")] and "height" in back, f"{thumbs}")
        page.eval("(() => { const s = document.getElementById('export-profile'); s.value = 'standalone'; "
                  "s.dispatchEvent(new Event('change')); })()")

        # 6c2. Texture pack: the labelled field (with its help from /api/params) adds <prefix>.pbrpack to the export.
        page.wait("!document.getElementById('export').disabled", 30, "export enabled after the profile change")
        page.eval("document.getElementById('field-texpack_enabled').click()")
        page.wait("document.getElementById('export-files').textContent.includes('.pbrpack')", 30, "pack in the list")
        page.eval("document.querySelector('.field-row[data-key=texpack_kind] .help-btn').click()")
        pack_help = page.eval("(document.querySelector('.field-row[data-key=texpack_kind] + .help') || {}).textContent || ''")
        page.eval("document.getElementById('export-go').click()")
        page.wait(f"document.getElementById('export-result').textContent.includes('{stem}.pbrpack')", 120, "pack export")
        check("texture pack: explained field, listed and exported",
              os.path.isfile(os.path.join(export_dir, f"{stem}.pbrpack")) and len(pack_help) > 40,
              f"help '{pack_help[:60]}'")
        page.eval("document.getElementById('field-texpack_enabled').click()")

        # 6d. Procedural card: generates without an upload; a new seed gives another height.
        runs = page.eval("window.pbrgen.done")
        page.eval("document.querySelector('#kind-cards [data-kind=procedural]').click()")
        page.wait(f"window.pbrgen.done > {runs} && window.pbrgen.state.lastResult.full_size === 1024", 120,
                  "procedural run")
        first = page.eval("window.pbrgen.state.lastResult.maps.height")
        panel = page.eval("!document.getElementById('proc-panel').hidden && "
                          "document.querySelectorAll('#proc-sliders .proc-slider').length")
        runs = page.eval("window.pbrgen.done")
        page.eval("(() => { const s = document.getElementById('proc-seed'); s.value = '4321'; "
                  "s.dispatchEvent(new Event('change')); })()")
        page.wait(f"window.pbrgen.done > {runs}", 120, "procedural reseed")
        second = page.eval("window.pbrgen.state.lastResult.maps.height")
        seed = page.eval("window.pbrgen.state.params.proc_seed")
        check("procedural card generates, and a new seed changes the height",
              bool(first) and panel and first != second and seed == 4321,
              f"sliders {panel}, seed {seed}, height changed {first != second}")
        runs = page.eval("window.pbrgen.done")
        page.eval("document.querySelector('#kind-cards [data-kind=photo]').click()")
        page.wait(f"window.pbrgen.done > {runs}", 120, "back to the photo")

        # 13. The shell: menus, palette, layouts, borders, edge docking.
        page.eval("window.pbrgen.workspace.shell.run('layout.default')")
        menus = page.eval("[...document.querySelectorAll('#menubar .menu-button')].map(b => b.textContent)")
        page.eval("document.querySelector('#menubar .menu-button').click()")
        items = page.eval("[...document.querySelectorAll('.menu-popup .menu-item')].map(i => i.dataset.command)")
        page.eval("window.pbrgen.workspace.shell.closeMenu()")
        page.eval("document.dispatchEvent(new KeyboardEvent('keydown', {key: 'k', ctrlKey: true, bubbles: true}))")
        page.wait("!!document.getElementById('palette')", 10, "command palette")
        page.eval("""(() => { const i = document.querySelector('#palette input'); i.value = 'classic';
            i.dispatchEvent(new Event('input')); })()""")
        found = page.eval("[...document.querySelectorAll('#palette .palette-item')].map(i => i.dataset.command)")
        groups_before = page.eval("document.querySelectorAll('.dock-group').length")
        page.eval("document.querySelector('#palette .palette-item').click()")
        page.wait("!document.getElementById('palette')", 10, "palette closed")
        groups_classic = page.eval("document.querySelectorAll('.dock-group').length")
        check("menu bar, command palette and layout presets",
              len(menus) == 4 and "openImage" in items and "save" in items and found == ["layout.classic"]
              and groups_before == 4 and groups_classic == 6,
              f"menus {menus}, palette 'classic' -> {found}, tab groups {groups_before} -> {groups_classic}")
        page.eval("window.pbrgen.workspace.shell.run('layout.default')")

        cells = ("[...document.querySelector('#dock > .dock-split').children]"
                 ".filter(e => e.classList.contains('dock-cell')).map(c => Math.round(c.getBoundingClientRect().width))")
        before = page.eval(cells)
        gx, gy = page.eval("(() => { const r = document.querySelector('#dock > .dock-split > .dock-gutter')"
                           ".getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()")
        page.mouse("mouseMoved", gx, gy)
        page.mouse("mousePressed", gx, gy, buttons=1, button="left")
        for step in range(1, 21):
            page.mouse("mouseMoved", gx + step * 60, gy, buttons=1, button="left")
        page.mouse("mouseReleased", gx + 1200, gy, button="left")
        pushed = page.eval(cells)
        total = sum(pushed)
        check("a dragged border pushes the neighbouring panels (none below 8%)",
              pushed[0] > before[0] and pushed[1] < before[1] and pushed[2] < before[2]
              and min(pushed) >= 0.075 * total, f"{before} -> {pushed}")
        page.eval("window.pbrgen.workspace.shell.run('layout.default')")

        tx, ty = page.eval("(() => { const r = document.querySelector('.dock-tab[data-panel=maps]')"
                           ".getBoundingClientRect(); return [r.left + 20, r.top + r.height / 2]; })()")
        dock_box = page.eval("(() => { const r = document.getElementById('dock').getBoundingClientRect(); "
                             "return [r.left, r.top, r.width, r.height]; })()")
        page.mouse("mouseMoved", tx, ty)
        page.mouse("mousePressed", tx, ty, buttons=1, button="left")
        for step in range(1, 11):
            page.mouse("mouseMoved", tx + (dock_box[0] + 4 - tx) * step / 10, ty + (dock_box[1] + dock_box[3] / 2 - ty) * step / 10,
                       buttons=1, button="left")
        highlighted = page.eval("(() => { const h = document.querySelector('.dock-drop'); const r = h.getBoundingClientRect(); "
                                "return h.hidden ? null : [Math.round(r.height), Math.round(r.left)]; })()")
        page.mouse("mouseReleased", dock_box[0] + 4, dock_box[1] + dock_box[3] / 2, button="left")
        maps_box = page.eval("(() => { const r = document.querySelector('.dock-tab[data-panel=maps]').closest('.dock-group')"
                             ".getBoundingClientRect(); return [Math.round(r.left), Math.round(r.height)]; })()")
        check("a tab dropped on the left window edge takes the whole side",
              maps_box[0] == round(dock_box[0]) and abs(maps_box[1] - dock_box[3]) <= 1
              and highlighted and abs(highlighted[0] - dock_box[3]) <= 2, f"highlight {highlighted}, maps group {maps_box}")

        page.eval("window.pbrgen.workspace.shell.run('layoutSave')")
        page.wait("!!document.querySelector('dialog.dlg input')", 10, "layout name prompt")
        page.eval("(() => { document.querySelector('dialog.dlg input').value = 'smoke'; "
                  "document.querySelector('dialog.dlg button.primary').click(); })()")
        layout_path = os.path.join(library, "layouts", "smoke.json")
        page.wait("window.pbrgen.workspace.savedLayouts.some(l => l.name === 'smoke')", 30, "saved layout listed")
        layout_file = json.load(open(layout_path, encoding="utf-8")) if os.path.isfile(layout_path) else {}
        page.eval("window.pbrgen.workspace.shell.run('layout.default')")
        check("a layout saved by name is a JSON file in the library",
              layout_file.get("format") == "pbrgen-layout" and layout_file.get("layout", {}).get("kind") == "split",
              layout_path)

        # 13c. Areas: the title bar and the keys 1 2 3 switch the panels; each area keeps its own layout.
        panels = "[...document.querySelectorAll('#dock .dock-tab')].map(t => t.dataset.panel)"
        key = ("(k, on) => (on || document.body).dispatchEvent(new KeyboardEvent('keydown', {key: k, bubbles: true}))")
        material_panels = page.eval(panels)
        page.eval("document.querySelector('#area-switch [data-area=library]').click()")
        library_panels = page.eval(panels)
        page.eval(f"({key})('3')")
        export_panels = page.eval(panels)
        page.eval("window.pbrgen.workspace.shell.run('panel.log')")  # closed here, and only here
        page.eval(f"({key})('1', document.getElementById('export-prefix'))")  # typed in a field: not a shortcut
        still = page.eval("window.pbrgen.state.area")
        page.eval(f"({key})('1')")
        back = page.eval(panels)
        page.eval(f"({key})('3')")
        export_again = page.eval(panels)
        page.eval("window.pbrgen.workspace.shell.run('resetLayout')")
        export_reset = page.eval(panels)
        page.eval(f"({key})('1')")
        check("areas: title bar and keys switch, each area keeps its layout, reset is per area",
              library_panels == ["library", "viewport"] and export_panels == ["export", "viewport", "log"]
              and still == "export" and back == material_panels and export_again == ["export", "viewport"]
              and export_reset == export_panels, f"library {library_panels}, export {export_panels} -> {export_again}")

        # 13d. Light theme: the page follows, and its text colours stay readable (WCAG contrast 4.5) in both themes.
        contrast = """(() => {
          const probe = document.body.appendChild(document.createElement('i'));
          const rgb = (v) => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color.match(/[\\d.]+/g).slice(0, 3).map(Number); };
          const lum = (c) => { const [r, g, b] = c.map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
                               return .2126 * r + .7152 * g + .0722 * b; };
          const low = ['--text', '--text-2', '--muted', '--accent', '--macro', '--warn', '--error', '--ok'].map(v => {
            const [a, b] = [lum(rgb(v)), lum(rgb('--panel'))].sort((x, y) => y - x);
            return [v, +((a + .05) / (b + .05)).toFixed(2)]; }).filter(([, ratio]) => ratio < 4.5);
          const panel = lum(rgb('--panel')); probe.remove();
          return { theme: document.documentElement.dataset.theme, panel, low, view: window.pbrgen.viewer.scene.background.getHex() }; })()"""
        dark = page.eval(contrast)
        page.eval("document.getElementById('theme-switch').click()")
        light = page.eval(contrast)
        check("light theme: page and 3D background change, text is readable in both themes",
              dark["theme"] == "dark" and light["theme"] == "light" and light["panel"] > 0.8 > dark["panel"]
              and light["view"] != dark["view"] and not dark["low"] and not light["low"],
              f"low contrast: dark {dark['low']}, light {light['low']}")

        # 13e. Preferences: four tabs, no sideways scroll, density applies at once, the other Forge apps are listed.
        page.eval("window.pbrgen.workspace.shell.run('preferences')")
        page.wait("!!document.getElementById('prefs-dialog')", 10, "preferences")
        page.eval("document.querySelector('[data-pref=density] [data-value=compact]').click()")
        tab_height = page.eval("document.querySelector('.dock-tabs').offsetHeight")
        page.eval("document.querySelector('[data-pref=density] [data-value=normal]').click()")
        tabs = page.eval("[...document.querySelectorAll('#prefs-dialog [data-tab]')].map(t => t.dataset.tab)")
        wide = []
        for tab in tabs:
            page.eval(f"document.querySelector('#prefs-dialog [data-tab={tab}]').click()")
            if tab == "apps":
                page.wait("!!document.querySelector('#prefs-apps .app-row, #prefs-apps p:not(.small)')", 60, "Forge apps")
            if page.eval("(b => b.scrollWidth > b.clientWidth)(document.querySelector('#prefs-dialog .dlg-body'))"):
                wide.append(tab)
        page.eval("document.getElementById('prefs-close').click()")
        check("preferences: tabs, compact density, Forge apps",
              tabs == ["general", "library", "apps", "panels"] and tab_height == 28 and not wide,
              f"tabs {tabs}, compact tab bar {tab_height} px, too wide: {wide or 'none'}")
        page.eval("document.getElementById('theme-switch').click()")

        # 13b. Help > Leave feedback: the form checks its fields, then posts through the local server to a fake API.
        page.eval("window.pbrgen.workspace.shell.run('feedback')")
        page.wait("!!document.getElementById('fb-send')", 10, "feedback dialog")
        options = page.eval("document.querySelectorAll('#fb-type option').length")
        page.eval("document.getElementById('fb-more').click()")
        extra_shown = page.eval("!document.getElementById('fb-extra').hidden")
        # the form fits its dialog (no sideways scroll) and names no host
        fits = page.eval("(() => { const b = document.querySelector('#feedback-dialog .dlg-body'); "
                         "return b.scrollWidth <= b.clientWidth && !b.textContent.includes('zapbot'); })()")
        page.eval("document.getElementById('fb-name').value = ''; document.getElementById('fb-send').click()")
        page.wait("!document.getElementById('fb-note').hidden", 10, "feedback refusal")
        refused = page.eval("document.getElementById('fb-note').textContent")
        page.eval("""(() => {
          const set = (id, v) => { const n = document.getElementById(id); n.value = v; n.dispatchEvent(new Event('input')); };
          set('fb-name', 'Smoke'); set('fb-email', 'smoke@example.com'); set('fb-comment', 'UI smoke test');
          set('fb-liked', 'the stars');
          document.getElementById('fb-type').value = 'feature';
          document.querySelectorAll('#fb-stars .star')[4].click();
          document.getElementById('fb-send').click();
        })()""")
        page.wait("!document.getElementById('feedback-dialog')", 20, "feedback sent")
        sent = feedback_seen[0] if feedback_seen else {}
        check("feedback: Help menu dialog validates, then sends through the local server",
              options == 6 and extra_shown and fits and bool(refused) and sent.get("rating") == 5
              and sent.get("type") == "feature" and sent.get("liked") == "the stars" and sent.get("origin") == "pbrokkr",
              f"{options} kinds, fits {fits}, refusal '{refused}', sent {sorted(sent)}")

        # 14. 1280 px wide: no horizontal scroll.
        page.call("Emulation.setDeviceMetricsOverride", width=1280, height=800, deviceScaleFactor=1, mobile=False)
        page.eval("new Promise(r => setTimeout(r, 300))")
        measures = {}
        for area in ("library", "export", "material"):
            page.eval(f"window.pbrgen.workspace.setArea('{area}')")
            measures[area] = page.eval("[document.documentElement.scrollWidth, document.documentElement.clientWidth, "
                                       "document.getElementById('topbar').scrollWidth, "
                                       "document.getElementById('topbar').clientWidth]")
        check("1280 px wide: no horizontal scroll", all(w[0] <= w[1] and w[2] <= w[3] for w in measures.values()),
              f"page and top bar (content/box) {measures}")

        # 15. Language switch.
        page.eval("document.querySelector('#lang-switch[data-lang=en]').click()")
        title = page.eval("document.querySelector('#step-adjust h2').textContent")
        help_en = page.eval("document.querySelector('.control[data-key=normal_strength] .help').textContent")
        check("language switch turns the UI to English", "Adjust" in title and "Slope multiplier" in help_en,
              f"step title '{title}'")

        # 16. Draft and welcome window. Clearing the uploads is what a server restart does to an opened image.
        draft = httpd.state.library.draft
        page.eval("""(() => { const r = document.querySelector('[data-macro=relief_depth] input[type=range]');
            r.value = 1.7; r.dispatchEvent(new Event('input', {bubbles: true})); })()""")
        marked = page.eval("!document.getElementById('unsaved').hidden")
        deadline = time.time() + 20
        while time.time() < deadline and (draft(True).get("document") or {}).get("macros", {}).get("relief_depth") != 1.7:
            time.sleep(0.2)
        httpd.state.uploads.clear()
        page.call("Page.navigate", url=f"{base}/?lang=pt")
        page.wait("!!document.querySelector('#welcome-dialog .welcome-cards button')", 60, "welcome window")
        offered = page.eval("!document.querySelector('[data-welcome=recover]').disabled")
        recent = page.eval("[...document.querySelectorAll('#welcome-dialog [data-recent]')].map(b => b.dataset.recent)")
        page.eval("document.querySelector('[data-welcome=recover]').click()")
        page.wait("window.pbrgen.done >= 1", 60, "preview of the recovered draft")
        recovered = page.eval("[window.pbrgen.state.macros.relief_depth, window.pbrgen.state.upload?.stem, "
                              "window.pbrgen.state.dirty, window.pbrgen.state.material?.name]")
        check("draft: written after an edit and recovered, image included, after a server restart",
              marked and offered and "ui_smoke" in recent and recovered == [1.7, info["stem"], True, "ui_smoke"],
              f"recent {recent}, recovered {recovered}")
        page.eval("window.pbrgen.workspace.shell.run('save')")
        page.wait("!window.pbrgen.state.dirty && !!document.querySelector('.toast.ok')", 60, "material saved")
        deadline = time.time() + 10
        while time.time() < deadline and draft()["exists"]:
            time.sleep(0.1)
        cleared = not draft()["exists"]
        page.call("Page.navigate", url=f"{base}/?lang=pt")
        page.wait("!!document.querySelector('#welcome-dialog .welcome-cards button')", 60, "welcome window again")
        last = page.eval("document.querySelector('[data-welcome=continue] small').textContent")
        page.eval("document.getElementById('welcome-show').click()")
        page.eval("document.querySelector('[data-welcome=continue]').click()")
        page.wait("window.pbrgen.done >= 1", 60, "preview of the last material")
        continued = page.eval("[window.pbrgen.state.material?.name, window.pbrgen.state.dirty]")
        page.call("Page.navigate", url=f"{base}/?lang=en")
        page.wait("!!window.pbrgen?.workspace && !!document.querySelector('.lib-card')", 60, "page without the welcome window")
        page.eval("new Promise(r => setTimeout(r, 500))")
        hidden = page.eval("!document.getElementById('welcome-dialog')")
        check("a save clears the draft; the welcome window continues the last material and can be turned off",
              cleared and last == "ui_smoke" and continued == ["ui_smoke", False] and hidden,
              f"last '{last}', continued {continued}, hidden when off {hidden}")
        page.eval("window.pbrgen.workspace.openMaterial({example: 'proc_bubbles'})")
        page.wait("window.pbrgen.done >= 1", 60, "example")

        shot = page.call("Page.captureScreenshot", format="png")
        target = os.path.join(ROOT, "out", "app", "screenshots", "ui_smoke.png")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(base64.b64decode(shot["data"]))
        print("screenshot:", target)
        errors = page.eval("document.getElementById('error').hidden ? '' : document.getElementById('error').textContent")
        check("no error shown in the UI", not errors, errors)
    finally:
        stop_browser(process)
        httpd.shutdown()
        fake_api.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
        release_lock()
    print(f"{sum(results)}/{len(results)} checks passed")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
