# SVG Edit Cheat Sheet

Every panel of the mat is a hand-written SVG. SVG is text: open it in any editor, change
the text, save, commit. You do not need Figma or Illustrator.

---

## 1. Anatomy of a panel

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 200">
  <defs>
  <style>
    @font-face { font-family: 'JetBrains Mono'; font-weight: 400; font-style: normal;
                 src: url(data:font/woff2;base64,...) format('woff2'); }
  </style>
    <pattern id="panelGrid" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M 12 0 L 0 0 0 12" fill="none" stroke="#142e1f" stroke-width="0.4"/>
    </pattern>
  </defs>

  <rect width="1200" height="200" fill="#0a1f14"/>
  <rect width="1200" height="200" fill="url(#panelGrid)"/>

  <text x="64" y="44" font-family="'JetBrains Mono', monospace" font-size="22"
        fill="#7cb342" letter-spacing="3" opacity="0.95">HOW I WORK</text>
  ...
</svg>
```

| Attribute | Meaning |
|---|---|
| `viewBox="0 0 1200 200"` | the canvas: always **1200** wide, height per panel |
| `width="100%"` in `README.md` | stretches to the README column |
| `x="64"` | the one true side inset (left and right) |

Leave the `@font-face` line alone. It is a base64 font; editing it by hand breaks the file.

---

## 2. Change text

Find the `<text>` node and change what is between `>` and `</text>`:

```xml
<text x="64" y="134" font-family="'JetBrains Mono', monospace" font-size="20"
      fill="#aed581" letter-spacing="0" opacity="1.0">Pixel-obsessed. If spacing is off by 2px, I notice.</text>
```

House rules for copy:

- No `+` bullet prefixes and no em dashes. Write plain sentences.
- Body type is `font-size="20"` at a 38px line pitch: `y="96"`, `134`, `172`, `210`.
- Keep `x="64"`. The right edge of the widest line should stay under `1136`.
- If a line grows, keep the pitch; if it needs a second line, add a full `<text>` node
  rather than wrapping inside one node.
- After adding or removing a line, resize the panel height (see §6).

`&` must be written as `&amp;`.

---

## 3. Change progress bars (`currently_cutting.svg`)

Each WIP box is a `<g transform="translate(x, 87)">` holding the title, two body lines and
a progress bar. The boxes are 300px wide at `x = 64`, `450`, `836`, with 86px gutters:

```
64 + 300 + 86 + 300 + 86 + 300 + 64 = 1200
```

The bar track is 220px wide, the fill is a percentage of it:

```xml
<rect x="0" y="44" width="220" height="7" rx="3" fill="#0f2e1c" stroke="#1a3d2a" stroke-width="1"/>
<rect x="0" y="44" width="172" height="7" rx="3" fill="#7cb342" opacity="0.7"/>
<text x="228" y="51" font-family="'JetBrains Mono', monospace" font-size="10" fill="#7cb342">78%</text>
```

| Want | Fill width | Label |
|---|---|---|
| 100% | 220 | `100%` |
| 88% | 194 | `88%` |
| 78% | 172 | `78%` |
| 50% | 110 | `50%` |
| 35% | 77 | `35%` |

Fill = `round(percent / 100 × 220)`. Change the label to match.

The dashed cut lines above each box are four `<line>` nodes from the box's `x` to `x + 300`
(horizontal runs `y="80"` and `y="152"`, verticals from `y="72"` to `y="152"`).

---

## 4. Change colours

The palette is inline hex, matching everywhere:

| Token | Hex | Use |
|---|---|---|
| base | `#0a1f14` | background |
| grid | `#142e1f` | 12×12 hairline grid |
| accent | `#7cb342` | titles, rules, filled bars |
| text | `#e8f5e9` | headings inside panels |
| text soft | `#aed581` | body copy |
| track | `#0f2e1c` | progress track |
| border | `#1a3d2a` | outlines |

Search and replace across `assets/*.svg` to retheme, then bump `?v=` for every file you
touched.

---

## 5. Change the background texture

One pattern, one rect. The pattern is identical in every content panel:

```xml
<pattern id="panelGrid" width="12" height="12" patternUnits="userSpaceOnUse">
  <path d="M 12 0 L 0 0 0 12" fill="none" stroke="#142e1f" stroke-width="0.4"/>
</pattern>
```

```xml
<rect width="1200" height="{PANEL_HEIGHT}" fill="#0a1f14"/>
<rect width="1200" height="{PANEL_HEIGHT}" fill="url(#panelGrid)"/>
```

Do not add a second coarser grid (`majorGrid` was removed for exactly this reason). The
header and `registration.svg` keep their own ruler treatment on purpose.

---

## 6. Add a new panel

1. Copy the nearest existing panel, for example
   `cp assets/how_i_work.svg assets/shipping_log.svg`.
2. Keep `viewBox="0 0 1200 {height}"` and set both background rects to the same height.
3. Replace the copy, keep `x="64"`, `font-size="20"` and the 38px pitch.
4. Height = last text baseline + ~28. Example: baselines at 96/134/172 → height `200`.
5. Embed only the weights the panel actually uses. Regular only unless a
   `font-weight="bold"` appears in the file.
6. Add it to the stacking `<div>` in `README.md`:

   ```html
   <img src="assets/shipping_log.svg?v=1" width="100%" alt="Shipping Log"/>
   ```

   No `<br />`, no blank line, no `<p>` inside the div.
7. Validate before committing:

   ```bash
   python3 -c "import xml.etree.ElementTree as E; E.parse('assets/shipping_log.svg')"
   ```

---

## 7. Cache busting

GitHub's camo proxy caches by full URL. When a file's bytes change, bump its `?v=` in
`README.md` (currently `?v=8` on the four regenerated panels, older values elsewhere, see
`SETUP_v2.md` §6). Files whose bytes did not change keep their value.

---

## 8. Things that break the mat

| Symptom | Cause |
|---|---|
| gap between panels | `<br />`, a blank line, or a `<p>` inside the stacking div |
| one panel scaled differently | `viewBox` width is not `1200` |
| text in the wrong mono face | `@font-face` block edited or removed, or a glyph missing from the subset |
| image will not refresh | `?v=` not bumped on that file |
| bars spill past a WIP box | fill width > 220, or label moved past `x="228"` |
| panel looks hollow at the bottom | height not reduced after removing a line |

---

*Measure twice. Cut once. Ship always.*
