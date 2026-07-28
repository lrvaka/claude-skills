# Component catalogue

Every diagram is one `.diagram` card (title + optional subtitle + body + optional note).
Pick the body component that matches the *idea*, then fill it with content. All positions
are solved by flexbox/grid or by data-driven percentages — never hand-place pixels.

Wrapper — always start here:
```html
<div class="diagram">
  <div class="title">How a limit order fills</div>
  <div class="sub">The order rests on the book until price reaches it</div>
  <!-- body component goes here -->
  <div class="note">Illustrative — not real market data.</div>
</div>
```

## Pick by intent
| Idea to show | Component | Class |
|---|---|---|
| A process / how-it-works (3–5 stages, left→right) | Flow | `.flow` |
| A linear sequence of numbered steps on a track | Steps | `.steps` |
| Two (or three) things compared side by side | Cards | `.row` + `.card` |
| Where something sits on a scale (low↔high) | Spectrum | `.spectrum` |
| Magnitudes compared (a bar chart) | Bars | `.bars` |
| Two variables / positioning (a scatter) | Plot | `.plot-wrap` |
| A single headline number | Stat | `.stat` |
| The one-line takeaway at the bottom | Band | `.band` |

## Flow — process with arrows
A connector can carry an optional short caption via `.al` (the theme gives the arrow its
own spaced column, so the caption wraps and stays clear of the cards). Use it when a 1–2
word transition helps ("get approved", "funds arrive"); keep it short and drop any that
crowd. Bare arrows are also fine when the transition is obvious.
```html
<div class="flow">
  <div class="fcard"><div class="fnum">1</div><div class="ft">Place order</div><div class="fd">You set a price below market.</div></div>
  <div class="arrow"><span class="al">rests on book</span>→</div>
  <div class="fcard"><div class="fnum">2</div><div class="ft">Price arrives</div><div class="fd">Market drops to your level.</div></div>
  <div class="arrow">→</div>
  <div class="fcard"><div class="fnum">3</div><div class="ft">Fills</div><div class="fd">You’re filled at your price or better.</div></div>
</div>
```

## Steps — numbered nodes on a track
```html
<div class="steps">
  <div class="st"><div class="sn">1</div><div class="sl">Open account</div></div>
  <div class="st"><div class="sn">2</div><div class="sl">Fund it</div></div>
  <div class="st"><div class="sn">3</div><div class="sl">Place a trade</div></div>
  <div class="st"><div class="sn">4</div><div class="sl">Manage risk</div></div>
</div>
```

## Cards — side-by-side compare
Use `.badge.g` / `.badge.b` (green/red) and `.h.g` / `.h.b` for a good/bad contrast.
```html
<div class="row">
  <div class="card">
    <div class="chead"><div class="badge g">✓</div><div class="h g">Cold wallet</div></div>
    <div class="muted">Keys offline. Safer for long-term holdings.</div>
  </div>
  <div class="card">
    <div class="chead"><div class="badge b">!</div><div class="h b">Hot wallet</div></div>
    <div class="muted">Keys online. Convenient, more exposed.</div>
  </div>
</div>
```

## Spectrum — position on a scale
Add `hi` to the highlighted node.
```html
<div class="spectrum">
  <div class="ends"><span>Lower risk</span><span>Higher risk</span></div>
  <div class="track">
    <div class="sp"><div class="nm">Savings</div><div class="dot"></div></div>
    <div class="sp"><div class="nm">Bonds</div><div class="dot"></div></div>
    <div class="sp hi"><div class="nm">Stocks</div><div class="dot"></div></div>
    <div class="sp"><div class="nm">Crypto</div><div class="dot"></div></div>
  </div>
</div>
```

## Bars — magnitudes (set `height:<pct>%` per fill)
The number IS the height. Compute the percentage from your data; don't eyeball it.
```html
<div class="bars">
  <div class="bar"><div class="val">2.1%</div><div class="fill" style="height:35%"></div><div class="cat">Q1</div></div>
  <div class="bar"><div class="val">3.8%</div><div class="fill" style="height:63%"></div><div class="cat">Q2</div></div>
  <div class="bar"><div class="val">6.0%</div><div class="fill" style="height:100%"></div><div class="cat">Q3</div></div>
</div>
```

## Plot — 2D scatter (place by `left:<x>%` / `bottom:<y>%`)
```html
<div class="plot-wrap">
  <div class="ylab">Reward →</div>
  <div class="plot">
    <div class="g gv" style="left:50%"></div><div class="g gh" style="top:50%"></div>
    <div class="pt g" style="left:25%;bottom:30%"></div><div class="pl" style="left:28%;bottom:30%">Bonds</div>
    <div class="pt w" style="left:60%;bottom:62%"></div><div class="pl" style="left:63%;bottom:62%">Stocks</div>
    <div class="pt b" style="left:85%;bottom:88%"></div><div class="pl" style="left:66%;bottom:88%">Crypto</div>
  </div>
  <div class="corner"></div>
  <div class="axends"><span>Low</span><span>Risk →</span><span>High</span></div>
</div>
```

## Stat — headline number
```html
<div class="row">
  <div class="stat"><div class="k">Avg spread</div><div class="u">EUR/USD</div><div class="big">0.6 pips</div></div>
  <div class="stat"><div class="k">Leverage</div><div class="u">retail max</div><div class="big">1:30</div></div>
</div>
```

## Band — bottom takeaway
```html
<div class="band"><b>The point:</b><div class="f">A limit order trades a guaranteed price for a chance it never fills.</div></div>
```

## Composition tips
- **No overlapping or touching text.** Captions (like flow-connector labels) are welcome
  when short and they fit, but nothing may collide with or touch another element. The
  usual cause is absolutely-positioned `white-space:nowrap` text with no room to wrap —
  give it a sized container with padding/gap so it wraps and keeps clear, or shorten it.
- One idea per diagram. If you're cramming two, make two diagrams.
- Title states the takeaway, not the topic ("Why leverage cuts both ways" > "Leverage").
- Keep the card ~900px wide (the `.diagram` default) so text sizes read well at 2x.
- Semantic color only: green = good/safe, red = risk/bad, accent = the thing in focus.
- For charts, compute bar heights / point positions from real numbers in the markup —
  the whole point of this approach is that layout is *derived*, not eyeballed.
