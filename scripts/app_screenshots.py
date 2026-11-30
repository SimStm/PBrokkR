"""Screenshots of the web app with a headless Edge or Chrome (no extra Python packages).

Starts the server in-process, uploads each case through the API, opens the page with URL options (?upload=,
?preset=, ?mode=, ?lang=, ?m_<macro>=, ?help=, ?panel=) and lets the browser's --screenshot capture it. Writes
JPG (quality 85, at most 1600 px wide) to Driver2Driving/Captures/pbrgen/ui_v2/ and a PNG copy to
out/app/screenshots/.

    .venv/Scripts/python scripts/app_screenshots.py
"""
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

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
ROCK = os.path.join(AWP, r"Samples\Demo\Reef\Textures\AWPReef_Rock_Source.png")
FOAM = os.path.join(AWP, r"Defaults\Textures\AWPFoamMatHeight.png")
CAPTURES = os.path.join(D2D, r"Captures\pbrgen\ui_v2")
CASES = [
    ("simple_rock_photo", ROCK, "photo_rock",
     "mode=simple&lang=pt&m_relief_depth=1.4&m_crevices=0.8&mesh=plane&tiling=2&az=150&el=20"),
    ("advanced_help_popover", ROCK, "photo_rock",
     "mode=advanced&lang=pt&m_relief_depth=1.4&help=normal_strength&panel=light&mesh=sphere&tiling=2&az=150&el=30"),
    ("simple_foam_mat", FOAM, "foam_mat", "mode=simple&lang=pt&panel=mesh&mesh=plane&tiling=2&az=120&el=18"),
]
WINDOW = (1600, 900)
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def rendered(path):
    """Headless --screenshot sometimes fires before the first preview arrives: the viewport is then flat."""
    if not os.path.isfile(path):
        return False
    image = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    h, w = image.shape
    return float(image[h // 4:h * 3 // 4, int(w * 0.35):int(w * 0.6)].std()) > 4.0


def upload(base, path):
    with open(path, "rb") as fh:
        req = urllib.request.Request(base + "/api/upload", data=fh.read(), method="POST",
                                     headers={"X-Filename": os.path.basename(path)})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.loads(response.read())


def main():
    browser = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not browser:
        print("no Edge or Chrome found")
        return 1
    httpd = server.make_server(0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    png_dir = os.path.join(ROOT, "out", "app", "screenshots")
    os.makedirs(png_dir, exist_ok=True)
    os.makedirs(CAPTURES, exist_ok=True)
    profile = os.path.join(ROOT, ".cache", "browser-profile")
    try:
        for name, path, preset, view in CASES:
            info = upload(base, path)
            url = f"{base}/?upload={info['id']}&preset={preset}&{view}"
            target = os.path.join(png_dir, name + ".png")
            for attempt in range(1, 4):
                subprocess.run([browser, "--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader",
                                "--enable-unsafe-swiftshader", "--hide-scrollbars", f"--user-data-dir={profile}",
                                f"--window-size={WINDOW[0]},{WINDOW[1]}", "--virtual-time-budget=20000",
                                f"--screenshot={target}", url], check=False, timeout=180,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if rendered(target):
                    break
            image = Image.open(target).convert("RGB")
            if image.width > 1600:
                image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
            jpg = os.path.join(CAPTURES, name + ".jpg")
            image.save(jpg, quality=85)
            print(name, "->", jpg, "ok" if rendered(target) else "EMPTY VIEWPORT", f"(attempt {attempt})")
    finally:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
