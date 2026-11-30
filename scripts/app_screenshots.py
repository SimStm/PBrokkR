"""Screenshots of the web app with a headless Edge or Chrome (no extra Python packages).

Starts the server in-process, uploads each case through the API, opens the page with ?upload=&preset= and lets
the browser's --screenshot capture it. Writes PNGs to out/app/screenshots/.

    .venv\\Scripts\\python scripts\\app_screenshots.py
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

AWP = r"G:\_Projetos\Unity\Driver2Driving\Driver2Driving\Assets\ArcadeWeatherPhysics"
CASES = [
    ("rock_photo_plane", os.path.join(AWP, r"Samples\Demo\Reef\Textures\AWPReef_Rock_Source.png"), "photo_rock",
     "mesh=plane&tiling=2&az=150&el=20"),
    ("rock_photo_sphere", os.path.join(AWP, r"Samples\Demo\Reef\Textures\AWPReef_Rock_Source.png"), "photo_rock",
     "mesh=sphere&tiling=2&az=150&el=30"),
    ("foam_mat_plane", os.path.join(AWP, r"Defaults\Textures\AWPFoamMatHeight.png"), "foam_mat",
     "mesh=plane&tiling=2&az=120&el=18"),
]
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def rendered(path):
    """Headless --screenshot sometimes fires before the first preview arrives: the viewport is then flat."""
    if not os.path.isfile(path):
        return False
    image = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    h, w = image.shape
    return float(image[h // 4:h * 3 // 4, w // 3:w * 2 // 3].std()) > 4.0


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
    out_dir = os.path.join(ROOT, "out", "app", "screenshots")
    os.makedirs(out_dir, exist_ok=True)
    profile = os.path.join(ROOT, ".cache", "browser-profile")
    try:
        for name, path, preset, view in CASES:
            info = upload(base, path)
            url = f"{base}/?upload={info['id']}&preset={preset}&{view}"
            target = os.path.join(out_dir, name + ".png")
            for attempt in range(1, 4):
                subprocess.run([browser, "--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader",
                                "--enable-unsafe-swiftshader", "--hide-scrollbars", f"--user-data-dir={profile}",
                                "--window-size=1800,1000", "--virtual-time-budget=20000",
                                f"--screenshot={target}", url], check=False, timeout=180,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if rendered(target):
                    break
            print(name, "->", target, "ok" if rendered(target) else "EMPTY VIEWPORT", f"(attempt {attempt})")
    finally:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
