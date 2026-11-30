#!/usr/bin/env python3
"""Generate a mat-themed contribution calendar SVG for a GitHub profile."""

import base64
import datetime as dt
import os
import re
import urllib.request

USERNAME = "Dashetty"
OUTPUT = os.path.join(os.path.dirname(__file__), "..", "assets", "contributions.svg")
ENDPOINT = f"https://github.com/users/{USERNAME}/contributions"

PALETTE = {
    "bg": "#0a1f14",
    "grid": "#142e1f",
    "accent": "#7cb342",
    "text": "#e8f5e9",
}
LEVELS = ["#0f2e1c", "#1c4d30", "#2e7d4f", "#4d9b66", "#7cb342"]
FONTS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")

CELL = 16
GAP = 4
PITCH = CELL + GAP
MONTH_NAMES = [
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]


def font_face_400():
    """Embed only Regular (400) JetBrains Mono — 700 is unused in this SVG."""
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


def parse_total(html):
    patterns = [
        r"js-contribution-activity-description[^>]*>\s*([\d,]+)",
        r"([\d,]+)\s+contributions?\s+in the last year",
    ]
    for pat in patterns:
        match = re.search(pat, html, re.IGNORECASE)
        if match:
            return int(match.group(1).replace(",", ""))
    return None


def compute_streaks(days):
    dates = sorted(days)
    active_days = sum(1 for v in days.values() if v > 0)

    longest = cur = 0
    for d in dates:
        if days[d] > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    current = 0
    idx = len(dates) - 1
    if idx >= 0 and days[dates[idx]] == 0:
        idx -= 1
    while idx >= 0 and days[dates[idx]] > 0:
        current += 1
        idx -= 1

    return active_days, current, longest


def build_svg(days, total):
    if not days:
        raise SystemExit("No contribution data parsed")

    dates = sorted(days)
    first = dates[0]
    first_sunday = first - dt.timedelta(days=(first.weekday() + 1) % 7)

    grid = {}
    for d, level in days.items():
        week = (d - first_sunday).days // 7
        row = (d.weekday() + 1) % 7
        grid[(week, row)] = level

    n_weeks = max(w for w, _ in grid) + 1
    cal_width = n_weeks * PITCH - GAP
    left = (1200 - cal_width) // 2 + 12
    top = 56
    height = top + 7 * PITCH + 46

    months = []
    seen_ym = set()
    for w in range(n_weeks):
        d = first_sunday + dt.timedelta(weeks=w)
        ym = (d.year, d.month)
        if ym not in seen_ym and (d.day <= 7 or w == 0):
            months.append((left + w * PITCH, MONTH_NAMES[d.month]))
            seen_ym.add(ym)

    cells = "\n".join(
        f'  <rect x="{left + week * PITCH}" y="{top + row * PITCH}" '
        f'width="{CELL}" height="{CELL}" rx="2" class="c{level}"/>'
        for (week, row), level in sorted(grid.items())
    )

    weekday_labels = "\n".join(
        f'  <text x="{left - 12}" y="{top + row * PITCH + CELL - 2}" '
        f'class="lbl" text-anchor="end" opacity="0.75">{label}</text>'
        for row, label in [(0, "Sun"), (1, "Mon"), (3, "Wed"), (5, "Fri")]
    )

    month_labels = "\n".join(
        f'  <text x="{x}" y="{top - 10}" class="lbl" opacity="0.8">{name}</text>'
        for x, name in months
    )

    leg_cell = 14
    leg_step = leg_cell + GAP
    leg_total_w = 4 * leg_step + leg_cell
    leg_x = 600 - leg_total_w // 2
    leg_y = top + 7 * PITCH + 16
    legend = "\n".join(
        f'  <rect x="{leg_x + i * leg_step}" y="{leg_y}" width="{leg_cell}" '
        f'height="{leg_cell}" rx="2" class="c{i}"/>'
        for i in range(len(LEVELS))
    )

    active_days, cur_streak, max_streak = compute_streaks(days)
    parts = []
    if total is not None:
        parts.append(f"{total:,} CONTRIBUTIONS")
    parts.append(f"{active_days} ACTIVE DAYS")
    parts.append(
        f"{cur_streak}D STREAK" if cur_streak > 0 else f"{max_streak}D BEST STREAK"
    )
    stats_line = " · ".join(parts) + " · LAST 365 DAYS"

    level_css = "\n".join(f"    .c{i} {{ fill: {c}; }}" for i, c in enumerate(LEVELS))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}">
  <defs>
    <pattern id="contribGrid" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M 12 0 L 0 0 0 12" fill="none" stroke="{PALETTE["grid"]}" stroke-width="0.4"/>
    </pattern>
  </defs>
  <style>
{font_face_400()}    .lbl {{ font-family: 'JetBrains Mono', monospace; font-size: 11px; fill: {PALETTE["accent"]}; }}
    .hdr {{ font-family: 'JetBrains Mono', monospace; font-size: 12px; fill: {PALETTE["accent"]}; letter-spacing: 2px; }}
{level_css}
  </style>

  <rect width="1200" height="{height}" fill="{PALETTE["bg"]}"/>
  <rect width="1200" height="{height}" fill="url(#contribGrid)"/>

  <text x="600" y="26" class="hdr" text-anchor="middle" opacity="0.85">{stats_line}</text>
  <line x1="360" y1="36" x2="840" y2="36" stroke="{PALETTE["accent"]}" stroke-width="1" opacity="0.25"/>

{month_labels}
{weekday_labels}
{cells}

  <text x="{leg_x - 10}" y="{leg_y + leg_cell - 2}" class="lbl" text-anchor="end" opacity="0.7">LESS</text>
{legend}
  <text x="{leg_x + leg_total_w + 10}" y="{leg_y + leg_cell - 2}" class="lbl" text-anchor="start" opacity="0.7">MORE</text>
</svg>
"""


def main():
    html = fetch_html()
    days = parse_days(html)
    total = parse_total(html)
    out = os.path.abspath(OUTPUT)
    svg = build_svg(days, total)
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {out} ({len(days)} days, total={total})")


if __name__ == "__main__":
    main()
