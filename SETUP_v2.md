# Cutting Mat Profile: Setup and Maintenance

The GitHub profile (`Dashetty/Dashetty`) is one continuous SVG "cutting mat". Every
section is a full-width image that stacks with **no gap** between panels.

---

## 1. Repo layout

```
.
├── README.md                  # stacks the SVGs, nothing else
├── SETUP_v2.md                # this file
├── SVG_EDIT_CHEAT_SHEET.md    # how to edit an SVG by hand
├── AGENTS.md                  # copy voice, geometry contract, process rules
├── .gitignore                 # keeps reference/ and Python cache out of git
├── .github/workflows/
│   └── calendar.yml           # daily refresh of the calendar tile
├── scripts/
│   └── calendar.py            # generates assets/calendar.svg
└── assets/
    ├── fonts/
    │   ├── jetbrainsmono-400.woff2   # subset, embedded in every panel
    │   ├── jetbrainsmono-700.woff2   # subset, only where bold is used
    │   ├── jetbrainsmono-subset.woff2
    │   ├── JetBrainsMono.ttf         # full face, source for new subsets
    │   └── OFL.txt                   # SIL OFL 1.1
    ├── v2_header.svg            # 1200×400   banner + ruler
    ├── calendar.svg             # 600×600    generated, never hand-edited
    └── portfolio.svg            # 600×600    the clickable square
```

`reference/` is a local-only design reference (not published) and is git-ignored.

---

## 2. How the README stacks panels

```html
<div align="center" style="line-height:0;">
<img src="assets/v2_header.svg?v=3" width="100%" alt="Hardeep Dilip Shetty: Measure twice, cut once, ship always"/>
<img src="assets/calendar.svg?v=1" width="50%" alt="Contribution calendar, last two months"/><a href="https://hds-portfolio-website.vercel.app/"><img src="assets/portfolio.svg?v=4" width="50%" alt="Portfolio"/></a>
</div>
```

- One `<div align="center" style="line-height:0;">` holds every panel.
  `line-height:0` removes the inline text line box, so panels butt up exactly.
- **No `<br />`** between panels. A line break reintroduces a text line box and a
  visible gap.
- The two 600×600 tiles share one line: `width="50%"` each, with **no whitespace between
  the closing `/>` and the next `<`**. Any newline there shows up as a gap.
- The portfolio tile is the only clickable one: `<a href="...">` wraps the `<img>`. An SVG
  loaded through `<img>` cannot carry its own link, so the link lives in the README.
- `width="100%"` on every full-width image. The stack ends on the two tiles: there is no footer strip and no badge row.
- The collapsed "Spec Sheet" `<details>` block at the bottom is the plain-text fallback.

---

## 3. Panel contract

Every full-width panel follows the same rules, so they render at one scale and line up:

| Rule | Value |
|---|---|
| viewBox width | `1200` (the two tiles are the only exception: `600×600`) |
| display width | `width="100%"` in the README |
| side inset | `64px` left and right; text is centred, not left justified |
| background | `#0a1f14` base rect filling the full viewBox |
| texture | one `12×12` grid pattern, nothing else |
| title baseline | `y="44"`, `font-size="22"`, `letter-spacing="3"`, fill `#7cb342` |
| title rule | `y="60"`, `x1="64"` → `x2="320"`, stroke `#7cb342`, opacity `0.5` |
| body | `font-size="20"`, fill `#aed581`, 38px line pitch (96, 134, 172, ...) |
| bottom padding | ~28px below the last baseline |

A 1000-wide panel must never be re-added: at `width="100%"` it scales 1.2× against the
rest of the mat and every edge stops matching.

### The shared background texture

```xml
<pattern id="panelGrid" width="12" height="12" patternUnits="userSpaceOnUse">
  <path d="M 12 0 L 0 0 0 12" fill="none" stroke="#142e1f" stroke-width="0.4"/>
</pattern>
```

```xml
<rect width="1200" height="200" fill="#0a1f14"/>
<rect width="1200" height="200" fill="url(#panelGrid)"/>
```

Do not add a second, coarser grid. The header keeps its own ruler treatment because it is
a drawing instrument, not a content panel.

### Palette

| Token | Hex | Use |
|---|---|---|
| base | `#0a1f14` | panel background |
| grid | `#142e1f` | 12×12 hairline grid |
| accent | `#7cb342` | titles, rules, ticks |
| text | `#e8f5e9` | primary text |
| text soft | `#aed581` | body text |
| card | `#0f2e1c` | quiet fills (empty calendar cells) |
| border | `#1a3d2a` | outlines |

---

## 4. Fonts

JetBrains Mono (SIL OFL 1.1) is embedded as base64 `@font-face` inside each SVG, so the
mat renders identically everywhere instead of falling back to a system mono.

- **Regular (400) only** in every content panel without bold: `calendar.svg`.
- **Regular + Bold (700)** only where `font-weight="bold"` or `700` is actually used:
  `v2_header.svg`, `portfolio.svg`. Everywhere else the 700 block was stripped.
- Text always sets `font-family="'JetBrains Mono', monospace"` so it matches.

If a new glyph is introduced, regenerate the subsets from `assets/fonts/JetBrainsMono.ttf`
(fontTools subset → woff2) and re-inject the `@font-face` block. Otherwise that character
falls back to the system mono.

---

## 5. The two squares

The row under the header is a pair of 600×600 tiles sitting side by side, each outlined
with a dashed cut line (`16..584` in its own coordinates).

**`assets/calendar.svg` is generated. Never edit it by hand.**

```bash
python3 scripts/calendar.py
```

The last **nine week-columns** (63 days ending this week, aligned to Sunday). 42px cells,
8px gaps, 13px month labels over the columns, 13px weekday labels in the gutter, the block
centred in the square. There is deliberately **no headline, no totals, no streak line and
no `LESS`/`MORE` legend**: the grid and its five-step ramp say it. Weekday and month
labels are data, not captions, and stay.

Data comes from `https://github.com/users/Dashetty/contributions` (public HTML, no auth).
Every `<td>` is read independently for `data-date` and `data-level`, so attribute order
does not matter; a missing date simply draws no cell.

`.github/workflows/calendar.yml` runs the script **daily at 03:00 UTC** (plus
`workflow_dispatch`), with a `refresh-calendar` concurrency group. If the SVG changed, the
bot commits it, runs `git pull --rebase` and pushes.

**`assets/portfolio.svg` is hand authored.** The tile carries a hairline isometric drawing
of a portfolio case, lid propped open, drawn as one stroke in four weights (silhouette 0.6,
creases 0.32, inner wall 0.22, and the handle bright in `#aed581`, the one mark the eye
should start at). The case body is a 190×110×46 box in a 2:1 isometric projection, the lid
rotates 55° about the hinge, and plates are filled with the ground colour so the grid never
shows through them. The read-out sits outside the drawing, centred on the tile:
`PORTFOLIO` at 56px bold in `#e8f5e9` above the rule (matching the header name's scale on a
phone), then under the case `click to open` at 42px in `#aed581`. The URL was dropped from
the tile (it lives in the `<a href>` and the Spec Sheet). The drawing is scaled to `0.86` and
centred on `(300, 310)`. Text edits are plain text edits, geometry is plain path data.

---

## 6. Cache busting

GitHub serves images through the camo proxy, keyed by URL. Bump the `?v=` query string
**only on files whose bytes changed**:

| File | Current |
|---|---|
| `v2_header.svg` | `?v=3` |
| `calendar.svg` | `?v=1` |
| `portfolio.svg` | `?v=4` |

The next edit to a file takes the next integer for that file.

---

## 7. Publishing checklist

1. Edit or regenerate the panel.
2. Bump that panel's `?v=` in `README.md`.
3. Validate the SVG: `python3 -c "import xml.etree.ElementTree as E; E.parse('assets/NAME.svg')"`.
4. Confirm the panel is `viewBox="0 0 1200 ..."` (or `0 0 600 600` for a tile) and uses the
   shared 12×12 grid.
5. Commit, push, then open `https://github.com/Dashetty` and check the seam above and
   below the panel.

---

## 8. Troubleshooting

**A gap appeared between two panels.** A `<br />`, an empty line, a wrapping `<p>`, or
whitespace between the two 50% tiles crept into the stacking `<div>`. Panels must be
sibling `<img>` tags inside the single `line-height:0` div, touching.

**A panel looks zoomed compared to its neighbours.** Its viewBox width is not `1200`, or
the tile is not `600×600`.

**Text renders in a different mono face.** The `@font-face` block was dropped from that
SVG, or the glyph is missing from the embedded subset.

**An image did not update after a push.** The `?v=` value did not change for that file.

**The calendar is stale.** The workflow commits `assets/calendar.svg`; either the run
failed (check Actions) or the camo cache needs the `?v=` bump.

---

*Measure twice. Cut once. Ship always.*
