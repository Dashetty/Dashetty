#!/usr/bin/env python3
"""Generate the workbench panel: two months of contributions, and how I work.

The panel is two cut squares side by side on the mat. The left square is the
last nine weeks of contributions (no headline, no totals, no legend words: the
grid says it). The right square is the HOW I WORK copy. The copy lives here
because this file is the single source for the panel.
"""

import base64
import datetime as dt
import os
import re
import urllib.request

USERNAME = "Dashetty"
OUTPUT = os.path.join(os.path.dirname(__file__), "..", "assets", "workbench.svg")
ENDPOINT = f"https://github.com/users/{USERNAME}/contributions"

PALETTE = {
    "bg": "#0a1f14",
    "grid": "#142e1f",
    "accent": "#7cb342",
    "text": "#e8f5e9",
    "soft": "#aed581",
}
LEVELS = ["#0f2e1c", "#1c4d30", "#2e7d4f", "#4d9b66", "#7cb342"]
FONTS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")

# canvas and tiles
W, H = 1200, 600
TILE = 600          # each square
INSET = 64          # text inset inside a tile
CUT_INSET = 16      # dashed cut outline sits this far inside the tile

# calendar geometry (left square)
WEEKS = 9           # rolling window: the last nine week-columns
PITCH = 50
CELL = 42
GAP = 8
MONTH_NAMES = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

# right square
TITLE = "HOW I ACTUALLY WORK"

HOW_I_WORK = [
    "Loose ends bug me,",
    "so I finish things.",
    "Off by 2px?",
    "I notice it.",
]

# right-square type: sized to read on a phone and to fill the square
TITLE_SIZE = 32
BODY_SIZE = 40
LINE_STEP = 62


def font_face_400():
    """Embed only Regular (400) JetBrains Mono: nothing here is bold."""
    path = os.path.join(FONTS_DIR, "jetbrainsmono-400.woff2")
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return (
        f"    @font-face {{ font-family: 'JetBrains Mono'; font-weight: 400; "
        f"font-style: normal; src: url(data:font/woff2;base64,{b64}) format('woff2'); }}\n"
    )


def fetch_html():
    req = urllib.request.Request(ENDPOINT, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def parse_days(html):
    """Order-independent parsing of GitHub's contribution table cells."""
    days = {}
    for tag in re.findall(r"<td\b[^>]*>", html):
        date_m = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        level_m = re.search(r'data-level="([0-4])"', tag)
        if date_m and level_m:
            days[dt.date.fromisoformat(date_m.group(1))] = int(level_m.group(1))
    return days


def window(days):
    """The last WEEKS week-columns, aligned to Sunday, ending this week."""
    end = max(days)
    last_sunday = end - dt.timedelta(days=(end.weekday() + 1) % 7)
    first_sunday = last_sunday - dt.timedelta(weeks=WEEKS - 1)
    return first_sunday, last_sunday


def calendar_svg(days):
    first_sunday, _ = window(days)

    grid = {}
    for d, level in days.items():
        week = (d - first_sunday).days // 7
        row = (d.weekday() + 1) % 7
        if 0 <= week < WEEKS:
            grid[(week, row)] = level

    grid_w = WEEKS * PITCH - GAP
    grid_h = 7 * PITCH - GAP
    label_w = 30
    block_w = label_w + grid_w
    x0 = INSET + (TILE - 2 * INSET - block_w) // 2
    grid_left = x0 + label_w
    grid_top = (TILE - (grid_h + 22)) // 2 + 22

    months, seen = [], set()
    for w in range(WEEKS):
        d = first_sunday + dt.timedelta(weeks=w)
        ym = (d.year, d.month)
        if ym not in seen:
            months.append((grid_left + w * PITCH, MONTH_NAMES[d.month]))
            seen.add(ym)

    cells = "\n".join(
        f'  <rect x="{grid_left + week * PITCH}" y="{grid_top + row * PITCH}" '
        f'width="{CELL}" height="{CELL}" rx="3" class="c{level}"/>'
        for (week, row), level in sorted(grid.items())
    )
    weekdays = "\n".join(
        f'  <text x="{grid_left - 6}" y="{grid_top + row * PITCH + CELL - 13}" '
        f'class="lbl" text-anchor="end" opacity="0.75">{label}</text>'
        for row, label in [(0, "Sun"), (1, "Mon"), (3, "Wed"), (5, "Fri")]
    )
    month_labels = "\n".join(
        f'  <text x="{x}" y="{grid_top - 12}" class="lbl" opacity="0.8">{name}</text>'
        for x, name in months
    )
    return f"{month_labels}\n{weekdays}\n{cells}"


def how_i_work_svg():
    x = TILE + TILE // 2            # centre of the right-hand square
    cap = 26              # cap height of the 32px title
    rule_gap = 18         # title baseline -> rule
    line_gap = 44         # rule -> first body baseline
    tail = 8              # descender room
    mass = cap + rule_gap + line_gap + (len(HOW_I_WORK) - 1) * LINE_STEP + tail
    start = (TILE - mass) // 2
    title_y = start + cap
    first_line = title_y + rule_gap + line_gap
    lines = "\n".join(
        f'  <text x="{x}" y="{first_line + i * LINE_STEP}" class="body" text-anchor="middle">{t}</text>'
        for i, t in enumerate(HOW_I_WORK)
    )
    return (
        f'  <text x="{x}" y="{title_y}" class="title" text-anchor="middle">{TITLE}</text>\n'
        f'  <line x1="{x - 128}" y1="{title_y + rule_gap}" x2="{x + 128}" y2="{title_y + rule_gap}" '
        f'stroke="{PALETTE["accent"]}" stroke-width="2" opacity="0.5"/>\n'
        f"{lines}"
    )


def build_svg(days):
    if not days:
        raise SystemExit("No contribution data parsed")

    level_css = "\n".join(f"    .c{i} {{ fill: {c}; }}" for i, c in enumerate(LEVELS))
    cut = (
        f'  <rect x="{CUT_INSET}" y="{CUT_INSET}" width="{TILE - 2 * CUT_INSET}" '
        f'height="{TILE - 2 * CUT_INSET}" rx="3" fill="none" stroke="{PALETTE["accent"]}" '
        f'stroke-width="1.2" stroke-dasharray="7 5" opacity="0.35"/>\n'
        f'  <rect x="{TILE + CUT_INSET}" y="{CUT_INSET}" width="{TILE - 2 * CUT_INSET}" '
        f'height="{TILE - 2 * CUT_INSET}" rx="3" fill="none" stroke="{PALETTE["accent"]}" '
        f'stroke-width="1.2" stroke-dasharray="7 5" opacity="0.35"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
  <defs>
    <pattern id="panelGrid" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M 12 0 L 0 0 0 12" fill="none" stroke="{PALETTE["grid"]}" stroke-width="0.4"/>
    </pattern>
  </defs>
  <style>
{font_face_400()}    .lbl {{ font-family: 'JetBrains Mono', monospace; font-size: 13px; fill: {PALETTE["accent"]}; }}
    .title {{ font-family: 'JetBrains Mono', monospace; font-size: {TITLE_SIZE}px; fill: {PALETTE["accent"]}; letter-spacing: 2px; }}
    .body {{ font-family: 'JetBrains Mono', monospace; font-size: {BODY_SIZE}px; fill: {PALETTE["soft"]}; }}
{level_css}
  </style>

  <rect width="{W}" height="{H}" fill="{PALETTE["bg"]}"/>
  <rect width="{W}" height="{H}" fill="url(#panelGrid)"/>

{cut}

{calendar_svg(days)}

{how_i_work_svg()}
</svg>
"""


def main():
    days = parse_days(fetch_html())
    out = os.path.abspath(OUTPUT)
    with open(out, "w", encoding="utf-8") as f:
        f.write(build_svg(days))
    first_sunday, _ = window(days)
    print(f"wrote {out} ({len(days)} days fetched, window from {first_sunday})")


if __name__ == "__main__":
    main()
