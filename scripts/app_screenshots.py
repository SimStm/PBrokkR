"""Screenshots of the web app with a headless Edge or Chrome (no extra Python packages).

Starts the server in-process, uploads each case's image through the API (procedural cases need none), opens the page
with URL options (?upload=, ?preset=, ?mode=, ?lang=, ?profile=, ?m_<macro>=, ?help=, ?panel=) and lets the
browser's --screenshot capture it. Writes JPG (quality 85, at most 1600 px wide) to
Driver2Driving/Captures/pbrgen/ui_v2/, a PNG copy to out/app/screenshots/, and with --docs the README images in
docs/images/ (each kept under 300 KB). The interface is in English in every case: one picture serves the pages in both
languages. --only takes case names, to redo some of them.

    .venv/Scripts/python scripts/app_screenshots.py [--docs] [--only welcome,library_light]
"""
import io as std_io
import json
import os
import subprocess
import sys
import threading
import urllib.request

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import server  # noqa: E402
from ui_smoke import release_lock, stop_browser, take_lock  # noqa: E402  (same folder: one browser at a time)

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
ROCK = os.path.join(AWP, r"Samples\Demo\Reef\Textures\AWPReef_Rock_Source.png")
FOAM = os.path.join(AWP, r"Defaults\Textures\AWPFoamMatHeight.png")
CAPTURES = os.path.join(D2D, r"Captures\pbrgen\ui_v2")
DOCS = os.path.join(ROOT, "docs", "images")
SITE_IMAGES = os.path.join(ROOT, "docs", "site", "public", "images")
DOCS_MAX_BYTES = 290 * 1000  # "under 300 KB" in both KB and KiB
# name, input (None = procedural), preset, view options, window size, crop box (None = whole), README file name
CASES = [
    ("simple_rock_photo", ROCK, "photo_rock",
     "area=material&show=adjust&mode=simple&lang=en&m_relief_depth=1.4&m_crevices=0.8&mesh=plane&tiling=2&az=150&el=20",
     (1600, 900), None, "app_simple_rock_photo.jpg"),
    ("advanced_help_popover", ROCK, "photo_rock",
     "area=material&show=adjust&mode=advanced&lang=en&m_relief_depth=1.4&help=normal_strength&panel=light&mesh=sphere"
     "&tiling=2&az=150&el=30", (1600, 900), None, "app_advanced_help.jpg"),
    ("simple_foam_mat", FOAM, "foam_mat",
     "area=material&show=adjust&mode=simple&lang=en&panel=mesh&mesh=plane&tiling=2&az=120&el=18",
     (1600, 900), None, "app_simple_foam_mat.jpg"),
    ("procedural_foam_mix", None, "proc_foam_mix",
     "area=material&show=input&mode=simple&lang=en&mesh=plane&tiling=2&az=140&el=22",
     (1600, 900), None, "app_procedural_card.jpg"),
    ("export_engine_profile", ROCK, "photo_rock",
     "area=export&mode=simple&lang=en&profile=unreal&mesh=plane&az=150&el=20",
     (1600, 1100), None, "app_export_profiles.jpg"),
    ("layout_classic", ROCK, "photo_rock", "layout=classic&mode=simple&lang=en&mesh=plane&tiling=2&az=150&el=20",
     (1600, 900), None, "app_layout_classic.jpg"),
    ("layout_compare", ROCK, "photo_rock", "layout=compare&mode=simple&lang=en&mesh=plane&tiling=2&az=150&el=20",
     (1600, 900), None, "app_layout_compare.jpg"),
    ("command_palette", ROCK, "photo_rock",
     "area=material&show=adjust&mode=simple&lang=en&mesh=plane&tiling=2&az=150&el=20&cmd=palette",
     (1600, 900), None, "app_command_palette.jpg"),
    ("save_material_dialog", ROCK, "photo_rock",
     "area=material&show=adjust&mode=simple&lang=en&mesh=plane&tiling=2&az=150&el=20&cmd=saveAs",
     (1600, 900), None, "app_save_material.jpg"),
    ("english_ui", ROCK, "photo_rock",
     "area=material&show=adjust&mode=simple&lang=en&m_relief_depth=1.4&mesh=sphere&tiling=2&az=150&el=25",
     (1600, 900), None, "app_english.jpg"),
    ("welcome", ROCK, "photo_rock", "area=material&lang=en&welcome=1", (1600, 900), None, "app_welcome.jpg"),
    ("library_light", ROCK, "photo_rock", "area=library&theme=light&lang=en&mesh=sphere&tiling=2&az=150&el=25",
     (1600, 900), None, "app_library_light.jpg"),
    ("preferences", ROCK, "photo_rock", "area=material&lang=en&cmd=preferences",
     (1600, 900), None, "app_preferences.jpg"),
]
# Materials saved into the run's library first, so the Library panel of every screenshot shows real cards.
LIBRARY = [("rock", "Reef rock", ROCK, "photo_rock"), ("foam", "Foam mat", FOAM, "foam_mat"),
           ("procedural", "Bubbles", None, "proc_bubbles"), ("procedural", "Ropes", None, "proc_ropes"),
           ("procedural", "Foam mix", None, "proc_foam_mix")]
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def rendered(path, crop=None, view=""):
    """Headless --screenshot sometimes fires before the first preview arrives: the viewport is then flat.
    The Library area has its viewport on the right, the others in the middle."""
    if not os.path.isfile(path):
        return False
    image = Image.open(path).convert("L")
    if crop:
        return True
    data = np.asarray(image, dtype=np.float32)
    h, w = data.shape
    left, right = (0.68, 0.93) if "area=library" in view else (0.35, 0.6)
    return float(data[h // 4:h * 3 // 4, int(w * left):int(w * right)].std()) > 4.0


def upload(base, path):
    with open(path, "rb") as fh:
        req = urllib.request.Request(base + "/api/upload", data=fh.read(), method="POST",
                                     headers={"X-Filename": os.path.basename(path)})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.loads(response.read())


def save_docs(image, name):
    """JPG under DOCS_MAX_BYTES: quality 85 first, then lower."""
    for quality in (85, 80, 75, 70, 65, 60):
        buffer = std_io.BytesIO()
        image.save(buffer, "JPEG", quality=quality)
        if buffer.tell() <= DOCS_MAX_BYTES:
            break
    for folder in (DOCS, SITE_IMAGES):  # the README and the documentation site show the same screenshots
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(buffer.getvalue())
    return os.path.join(DOCS, name), buffer.tell(), quality


def main(argv):
    docs = "--docs" in argv
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv[:-1] else [case[0] for case in CASES]
    unknown = set(only) - {case[0] for case in CASES}
    if unknown:
        print(f"unknown case: {', '.join(sorted(unknown))}")
        return 1
    browser = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not browser:
        print("no Edge or Chrome found")
        return 1
    if not take_lock():
        print("another UI script is driving a browser: wait for it to finish (one browser at a time)")
        return 1
    # out_root: the library of this run is out/app/library, never the user's own <Documents>/PBrokkR.
    httpd = server.make_server(0, out_root=os.path.join(ROOT, "out", "app"))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    png_dir = os.path.join(ROOT, "out", "app", "screenshots")
    os.makedirs(png_dir, exist_ok=True)
    os.makedirs(CAPTURES, exist_ok=True)
    profile = os.path.join(ROOT, ".cache", "browser-profile")
    try:
        for category, name, path, preset in LIBRARY:
            with urllib.request.urlopen(f"{base}/api/presets/{preset}", timeout=60) as response:
                preset_params = json.loads(response.read())["params"]
            body = {"category": category, "name": name, "overwrite": True, "params": preset_params,
                    "upload_id": upload(base, path)["id"] if path else None}
            request = urllib.request.Request(base + "/api/materials/save", data=json.dumps(body).encode(),
                                             method="POST", headers={"Content-Type": "application/json"})
            urllib.request.urlopen(request, timeout=120).read()
        for name, path, preset, view, window, crop, docs_name in CASES:
            if name not in only:
                continue
            upload_part = f"upload={upload(base, path)['id']}&" if path else ""
            url = f"{base}/?{upload_part}preset={preset}&{view}"
            target = os.path.join(png_dir, name + ".png")
            for attempt in range(1, 4):
                process = subprocess.Popen(
                    [browser, "--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader",
                     "--enable-unsafe-swiftshader", "--hide-scrollbars", f"--user-data-dir={profile}",
                     f"--window-size={window[0]},{window[1]}", "--virtual-time-budget=20000",
                     f"--screenshot={target}", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                try:
                    process.wait(180)
                except subprocess.TimeoutExpired:
                    pass
                finally:
                    stop_browser(process)  # the whole process tree, before the next browser starts
                if rendered(target, crop, view):
                    break
            image = Image.open(target).convert("RGB")
            if crop:
                image = image.crop(crop)
            if image.width > 1600:
                image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
            jpg = os.path.join(CAPTURES, name + ".jpg")
            image.save(jpg, quality=85)
            line = f"{name} -> {jpg} {'ok' if rendered(target, crop, view) else 'EMPTY VIEWPORT'} (attempt {attempt})"
            if docs and docs_name:
                doc_path, size, quality = save_docs(image, docs_name)
                line += f"; docs {doc_path} {size // 1024} KB q{quality}"
            print(line)
    finally:
        httpd.shutdown()
        release_lock()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
