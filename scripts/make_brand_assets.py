"""Build the PBrokkR icons and logo variants from the source logo files.

A development tool (Pillow only)::

    .venv/Scripts/python scripts/make_brand_assets.py

Sources (transparent PNG, as made by the owner): ``docs/brand/source/pbrokkr-icon.png`` (the anvil emblem, 1:1),
``pbrokkr-wordmark.png`` (the lettering) and ``pbrokkr-logo.png`` (emblem + lettering). Outputs:

* ``docs/brand/``: trimmed logos for the README;
* ``web/``: ``favicon.ico`` (16, 32, 48), ``icon-192.png``, ``icon-512.png`` and ``apple-touch-icon.png`` (opaque);
* ``web/brand/``: the icon, the wordmark and the logo for the top bar and the About dialog;
* ``packaging/``: ``pbrokkr.ico`` and ``pbrokkr.icns`` for the released programs (``packaging/pbrokkr.spec``);
* ``docs/site/public/brand/``: the icon for the documentation site (favicon and navigation bar).

Mirrors AskrGarden's ``scripts/make_brand_assets.py``, except that every logo is used as drawn: transparent, with no
outline or background added (owner's decision, 2026-12-04).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "brand" / "source"
DOCS = ROOT / "docs" / "brand"
WEB = ROOT / "web"
BRAND = WEB / "brand"
PACKAGING = ROOT / "packaging"
SITE = ROOT / "docs" / "site" / "public" / "brand"
INK = (21, 23, 27)  # dark background of the opaque touch icon


def trim(im: Image.Image, pad: float = 0.02) -> Image.Image:
    """Crop to the visible pixels, plus a margin of ``pad`` times the longer side."""
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop(box)
    m = round(max(im.size) * pad)
    out = Image.new("RGBA", (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0))
    out.paste(im, (m, m))
    return out


def square(im: Image.Image) -> Image.Image:
    side = max(im.size)
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return out


def fit(im: Image.Image, height: int | None = None, width: int | None = None) -> Image.Image:
    if height:
        width = round(im.width * height / im.height)
    else:
        height = round(im.height * width / im.width)
    return im.resize((width, height), Image.LANCZOS)


def save(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=True)
    print(path.relative_to(ROOT).as_posix(), im.size)


def main() -> None:
    icon = square(trim(Image.open(SRC / "pbrokkr-icon.png").convert("RGBA"), 0.03))
    word = trim(Image.open(SRC / "pbrokkr-wordmark.png").convert("RGBA"))
    logo = trim(Image.open(SRC / "pbrokkr-logo.png").convert("RGBA"))

    # README / docs
    save(fit(icon, width=512), DOCS / "pbrokkr-icon.png")
    save(fit(logo, width=1600), DOCS / "pbrokkr-logo.png")
    save(fit(word, width=1600), DOCS / "pbrokkr-wordmark.png")

    # app icons: the emblem alone; small sizes get a touch of sharpening after the downscale
    def at(n: int) -> Image.Image:
        small = icon.resize((n, n), Image.LANCZOS)
        return small.filter(ImageFilter.UnsharpMask(radius=0.6, percent=60, threshold=0)) if n <= 64 else small

    at(48).save(WEB / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[at(16), at(32)])
    print("web/favicon.ico")
    save(at(192), WEB / "icon-192.png")
    save(at(512), WEB / "icon-512.png")
    touch = Image.new("RGBA", (180, 180), INK + (255,))  # iOS draws transparency as black
    touch.alpha_composite(icon.resize((164, 164), Image.LANCZOS), (8, 8))
    save(touch.convert("RGB"), WEB / "apple-touch-icon.png")

    # app: top bar (icon 34 px, wordmark 26 px high, 3x for sharp screens) and About dialog
    save(at(128), BRAND / "pbrokkr-icon.png")
    save(fit(word, height=84), BRAND / "pbrokkr-wordmark.png")
    save(fit(logo, width=1200), BRAND / "pbrokkr-logo.png")

    # documentation site
    save(at(256), SITE / "pbrokkr-icon.png")

    # released programs (packaging/pbrokkr.spec)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    at(256).save(PACKAGING / "pbrokkr.ico", sizes=[(n, n) for n in sizes], append_images=[at(n) for n in sizes[:-1]])
    print("packaging/pbrokkr.ico")
    at(512).save(PACKAGING / "pbrokkr.icns")
    print("packaging/pbrokkr.icns")


if __name__ == "__main__":
    main()
