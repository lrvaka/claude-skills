#!/usr/bin/env python3
"""
render_diagram.py — turn an HTML/CSS diagram into a crisp WebP (or PNG).

Why author diagrams in HTML/CSS and screenshot them: the browser owns layout
(flexbox/grid), so alignment, centering, and spacing can't drift the way they do
when you hand-place SVG coordinates. You describe *structure*; the engine solves
*position*. Rendered at 2x for retina crispness and saved as WebP (small, fast).

Usage:
    python render_diagram.py diagram.html                      # -> diagram.webp (next to the html)
    python render_diagram.py diagram.html --out out/x.webp     # explicit path
    python render_diagram.py diagram.html --scale 2 --scheme light --selector .diagram

Notes:
    - Captures the <body> box by default (its padding leaves room for the card
      shadow) on a transparent background, so the diagram drops onto any page cleanly.
    - Pass --selector to capture a specific element instead of the whole body.
    - WebP via macOS `sips`, else Pillow, else it keeps the PNG.

Requires Playwright + Chromium:  pip install playwright  &&  playwright install chromium
"""
import argparse, asyncio, pathlib, subprocess, sys


async def _shoot(html, png, scale, scheme, selector):
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        sys.exit("Playwright not installed. Run:  pip install playwright && playwright install chromium")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(device_scale_factor=scale, color_scheme=scheme,
                              viewport={"width": 1600, "height": 1000})
        await pg.goto(pathlib.Path(html).resolve().as_uri(), wait_until="networkidle")
        try:                                    # let any web fonts settle before the shot
            await pg.evaluate("document.fonts.ready")
        except Exception:
            pass
        await pg.wait_for_timeout(150)
        el = await pg.query_selector(selector)
        if el is None:
            await b.close()
            sys.exit(f"selector not found: {selector!r}")
        await el.screenshot(path=str(png), omit_background=True)
        await b.close()


def _to_webp(png, webp, quality):
    r = subprocess.run(["sips", "-s", "format", "webp", "-s", "formatOptions", str(quality),
                        str(png), "--out", str(webp)], capture_output=True, text=True)
    if r.returncode == 0 and webp.exists():
        return True
    try:                                            # Pillow fallback (cross-platform)
        from PIL import Image
        Image.open(png).save(webp, "WEBP", quality=quality, method=6)
        return True
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--out", help="output image (default: <html>.webp beside the input)")
    ap.add_argument("--scale", type=int, default=2, help="device pixel ratio (2 = retina)")
    ap.add_argument("--scheme", default="light", choices=["light", "dark"])
    ap.add_argument("--selector", default="body", help="element to capture (e.g. .diagram)")
    ap.add_argument("--quality", type=int, default=90)
    ap.add_argument("--png", action="store_true", help="keep PNG, skip WebP conversion")
    a = ap.parse_args()
    html = pathlib.Path(a.html)
    if not html.exists():
        sys.exit(f"not found: {html}")
    out = (pathlib.Path(a.out) if a.out else html.with_suffix(".webp")).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    png = out.with_suffix(".png")
    asyncio.run(_shoot(html, png, a.scale, a.scheme, a.selector))
    if a.png:
        print(f"✓ {png}  ({png.stat().st_size // 1024} KB, {a.scale}x PNG)")
        return
    if _to_webp(png, out, a.quality):
        png.unlink(missing_ok=True)
        print(f"✓ {out}  ({out.stat().st_size // 1024} KB, {a.scale}x)")
    else:
        print(f"✓ {png}  (WebP conversion unavailable — kept PNG)")


if __name__ == "__main__":
    main()
