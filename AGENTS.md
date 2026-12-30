# Project rules: the cutting-mat profile

Standing instructions for anyone (human or agent) editing this repo. When a correction
repeats, it belongs here first, then gets applied repo-wide.

---

## 1. Show, don't tell

The drawing carries the meaning; the text only says what a drawing cannot.

- If the geometry already states it, cut the label. The calendar used to announce
  `252 CONTRIBUTIONS · 69 ACTIVE DAYS · 3D STREAK · LAST 365 DAYS` above a grid that
  already showed exactly that. It is gone, and so are the `LESS` / `MORE` legend words.
- No decorative status chrome: `[ READY ]`, `→ all systems go`, `FORM v2.1 / 2026`,
  `CUTTING MAT 100×30 CM`. Rulers, ticks and the grid stay, because they are the mat;
  slogans taped onto it do not. The registration marks went when the registration panel
  went: chrome that only decorates the edges goes with its panel.
- One idea per panel. A panel that needs a caption to be understood is not finished.
- Data labels (month names, weekday names, ruler ticks) are geometry, not captions. They
  stay; sentences about the data do not.
- No words inside a figure. A tile that wants to be clicked draws the object (a hairline
  isometric case with a handle) and then names the action outside the drawing, three words
  at most: `click to open`. Never `Click me.`, never a sentence, never an arrow.
- Nothing that repeats across panels.

## 2. His voice

- First person, plain, a little casual. He says "that dude", "tippy toes", "loose ends
  bug me". Write like that, not like a résumé.
- No em dashes, no `+` bullet prefixes, no ALL CAPS shouting, no buzzwords
  ("leverage", "passionate about", "results-driven").
- Short beats over long clauses. One clause per thought beats three stacked with commas.
- Humour is allowed when it is dry and self-aware. Never forced.
- Keep his own words when he gives them. Polish, do not rewrite.

## 3. Geometry (non-negotiable)

| Rule | Value |
|---|---|
| viewBox width | `1200` (the two tiles are the only exception: `600×600`) |
| the row under the header | two 600×600 tiles on one line: `calendar.svg` left, `portfolio.svg` right, each with a dashed cut outline. The portfolio tile is wrapped in `<a href="https://hds-portfolio-website.vercel.app/">` in the README; no whitespace between the two `<img>` tags |
| tile type | the tiles set type larger than the full-width panels so they survive a phone. Portfolio tile: 56px bold `#e8f5e9` title, 42px `#aed581` `click to open`, no URL line, and a hairline isometric figure scaled to 0.86 instead of copy. Calendar labels 13px |
| side inset | `64px`, nothing past `1136`. Panel text is **centred**, not left justified: `x="600"` for full-width panels, `x="300"` inside a 600-wide tile |
| background | `#0a1f14` base rect, one `12×12` grid `#142e1f` `stroke-width="0.4"` |
| panel title | `y="44"`, 22px, `letter-spacing="3"`, `#7cb342`; rule `64→320` at `y="60"` |
| body text | 20px `#aed581`, 38px line pitch (96, 134, 172, 210, 248) |
| bottom padding | last baseline + 28 |
| stacking | one `<div align="center" style="line-height:0;">`, sibling `<img>` only, no `<br />`, no `<p>` inside |
| fonts | embedded 400 only; add 700 only where `font-weight="bold"` actually appears |
| cache-bust | bump `?v=` only on files whose bytes changed |

Width budget: JetBrains Mono at 20px is exactly 12px per character, so a line may be
**89 characters** at most (`64 + 12n ≤ 1136`).

## 4. Process

- **Repeated correction → rule.** The second time the same class of fix comes up, write it
  into this file before touching the files again, then sweep the whole repo for the rest
  of that class in one pass. Two examples already earned their place: *strip decorative
  labels* (§1) and *delete assets you stop referencing* below.
- **No orphans.** Removing a section removes its divider and its SVG from `assets/`, the
  cache-bust table, the tree in `SETUP_v2.md`, and any section of `SVG_EDIT_CHEAT_SHEET.md`
  that taught how to edit it.
- **Options before copy.** Offer two or three wordings before rewriting text that was
  already approved. When he picks one, that line is settled; do not silently reword it in a
  later pass, flag it instead.
- **Never hand-edit generated files.** `assets/calendar.svg` comes from
  `python3 scripts/calendar.py`; edit the script. `assets/portfolio.svg` is hand written.
- **Look at it.** Every change ends with a render: build the README stack at 1200px in
  headless Chromium, then assert no page-background rows anywhere in the stack, ink starting
  at x≈64, and nothing past x=1136. A panel that only "should" line up has not been checked.
- **Docs move with the code.** Tree, cache-bust table and cheat sheet are part of the
  change, not a follow-up.

## 5. Where things live

```
README.md                  the stack, nothing else
SETUP_v2.md                structure, geometry contract, calendar flow
SVG_EDIT_CHEAT_SHEET.md    how to edit a panel by hand
AGENTS.md                  this file: copy voice + process
scripts/calendar.py        generator for assets/calendar.svg
assets/                    1200-wide panels, fonts
reference/                 local only, git-ignored
```
