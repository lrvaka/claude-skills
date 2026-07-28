---
name: diagrams
description: >-
  Create clean, precise explanatory diagrams and figures — flowcharts, how-it-works
  steps, side-by-side comparisons, numbered sequences, bar/scatter charts, scales, and
  stat tiles — by authoring them in HTML/CSS and rendering to a crisp WebP/PNG image
  with a headless browser. The browser owns layout (flexbox/grid), so alignment and
  spacing never drift the way hand-placed SVG coordinates do. Use this whenever the user
  wants a diagram, figure, infographic, explanatory graphic, comparison visual, chart, or
  process illustration for a blog post, article, doc, README, or slide — especially when
  the output should be a shareable image file. Strongly prefer this over hand-coding SVG
  path/coordinate math for any explanatory diagram. Triggers on: "diagram", "make a
  figure", "how-it-works graphic", "comparison chart", "flowchart", "infographic",
  "explanatory visual", "render a diagram to an image".
---

# Diagrams: author in HTML/CSS, render to an image

## The core idea (why this beats hand-drawn SVG)
Hand-placing SVG coordinates (`x="128" y="64"`) means *you* solve geometry — and it
drifts: labels overlap, boxes misalign, one edit shifts everything. Instead, **describe
the structure in HTML and let the browser's layout engine solve position** (flexbox,
grid, percentages). You say "three cards in a row with arrows between them"; the engine
centers, spaces, and aligns them perfectly, every time. Then screenshot it to a crisp,
small WebP. The result: diagrams that stay aligned, restyle from a few CSS variables, and
ship as ordinary image files.

## Workflow
1. **Pick the component** that matches the idea (process → Flow, compare → Cards, scale →
   Spectrum, magnitudes → Bars, etc.). See `references/components.md` for the catalogue
   with copy-paste snippets and an intent→component table.
2. **Write one HTML file.** Link the theme and drop in the component:
   ```html
   <!doctype html><html><head><meta charset="utf-8">
   <link rel="stylesheet" href="diagram-theme.css"></head><body>
     <div class="diagram">
       <div class="title">Your takeaway as the title</div>
       <!-- component from references/components.md -->
     </div>
   </body></html>
   ```
   Copy `assets/diagram-theme.css` next to your HTML (or link it by path). `assets/example-flow.html`
   is a complete, ready-to-render template — start from it.
3. **Render to an image:**
   ```bash
   python <skill>/scripts/render_diagram.py mydiagram.html            # -> mydiagram.webp
   python <skill>/scripts/render_diagram.py mydiagram.html --out assets/how-x-works.webp
   ```
   It shoots at 2x (retina), captures on a transparent background, and writes WebP.
4. **Look at the render before you use it — this is a required step, not optional.** These
   defects live in the picture, not the HTML, so reading the source won't catch them. Open
   the output image and scan for:
   - **Overlapping or touching text** — a caption colliding with (or kissing the edge of) a
     card, or two elements crowding. (The #1 offender; a flow-connector label is fine *if*
     it has clear space — the theme sizes the connector so it wraps and stays clear.)
   - Text **clipped** at a container edge, or overflowing its box.
   - **Misalignment** — rows/columns not lining up, one card taller than its neighbours.
   - Labels **too small to read** at normal size, or a bar/point whose size contradicts its number.
   - Anything **overlapping** or visually cramped.
   If any appear, fix the HTML and re-render. A diagram isn't done until you've *seen* it clean.
5. **Use the image** — reference the `.webp` in the article/doc, or preview it to the user.

## Design rules that keep diagrams good
- **One idea per diagram.** Two ideas → two diagrams. Crowding kills clarity.
- **Title = the takeaway, not the topic.** "Why leverage cuts both ways" beats "Leverage".
- **Charts are data-driven, never eyeballed.** A bar's `height:63%` or a point's `left:60%`
  is computed from the real number. That's the whole point — layout is *derived*, so it's
  honest and it can't drift.
- **Semantic color only.** Green = good/safe, red = risk/bad, accent = the item in focus.
  Everything else stays neutral so the eye lands where it should.
- **Keep the card ~900px wide** (the `.diagram` default) so text reads well at 2x.

## Branding / theming
The theme is intentionally neutral. To match a brand, **override the CSS variables in
`:root`** — that's the entire customization surface, because every component reads from
those tokens:
```css
:root{
  --accent:#e40775; --accent-soft:#ffe3f1;      /* brand color */
  --sans:'Manrope',system-ui,sans-serif;         /* brand font (add an @import/@font-face) */
  --radius:12px;                                  /* sharper or rounder */
}
```
Keep a per-brand theme file (e.g. `brand-theme.css`) that redefines these, link it after
`diagram-theme.css`, and every diagram in that project inherits the look. This is how one
component library dresses many brands.

## Dependencies
`render_diagram.py` needs **Playwright + Chromium** (one-time):
```bash
pip install playwright && playwright install chromium
```
WebP conversion uses macOS `sips`, falling back to Pillow, falling back to keeping the PNG.
If a project already has a Playwright-equipped Python (many do), use that interpreter.

## Files
- `scripts/render_diagram.py` — HTML → WebP/PNG renderer (2x, transparent bg).
- `assets/diagram-theme.css` — the brand-neutral design system + component library.
- `assets/example-flow.html` — a complete worked example; copy it to start.
- `references/components.md` — catalogue: intent→component table + snippet for every component.
