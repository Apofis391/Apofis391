#!/usr/bin/env python3
"""Build the animated contribution card (assets/activity-*.svg).

Third-party streak services only ever see public activity, so work done in
private repositories and organizations disappears from them. This script asks
the GitHub GraphQL API with a token that belongs to the profile owner, which
returns private contributions as well, and renders the card itself.

    GITHUB_TOKEN   PAT of the profile owner (private contributions included).
                   Without it the script falls back to the public contributions
                   page, which only shows public activity.
    GH_USER        login to build the card for (default: Apofis391)

Usage:
    python .github/scripts/build-activity.py
"""

from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets"

USER = os.environ.get("GH_USER") or "Apofis391"
TOKEN = os.environ.get("GITHUB_TOKEN") or ""
UA = "profile-readme-activity-card"

FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
EASE = "cubic-bezier(.16,.84,.44,1)"

THEMES = {
    "light": {
        "canvas": "#FFFFFF",
        "surface": "#F5F5F7",
        "text": "#1D1D1F",
        "muted": "#86868B",
        "line": "#D2D2D7",
        "accent": "#0071E3",
        "scale": ["#EBEDF0", "#C6E0FF", "#80B8FF", "#3D8EFF", "#0071E3"],
    },
    "dark": {
        "canvas": "#0D1117",
        "surface": "#111318",
        "text": "#F5F5F7",
        "muted": "#86868B",
        "line": "#2C2F36",
        "accent": "#2997FF",
        "scale": ["#161B22", "#0B3A66", "#0F5AA3", "#1A7AE0", "#2997FF"],
    },
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------
QUERY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    createdAt
    contributionsCollection(from:$from, to:$to) {
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def graphql(variables: dict) -> dict:
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": UA,
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def from_api(today: dt.date) -> tuple[dict[dt.date, int], int, str]:
    """Return {day: count}, private contribution count, source label."""
    first = graphql({
        "login": USER,
        "from": f"{today.year}-01-01T00:00:00Z",
        "to": today.isoformat() + "T23:59:59Z",
    })
    created = dt.datetime.fromisoformat(first["createdAt"].replace("Z", "+00:00")).date()

    days: dict[dt.date, int] = {}
    private = 0

    def absorb(user: dict) -> None:
        nonlocal private
        col = user["contributionsCollection"]
        private += col.get("restrictedContributionsCount") or 0
        for week in col["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[dt.date.fromisoformat(day["date"])] = day["contributionCount"]

    absorb(first)
    for year in range(created.year, today.year):
        absorb(graphql({
            "login": USER,
            "from": f"{year}-01-01T00:00:00Z",
            "to": f"{year}-12-31T23:59:59Z",
        }))

    label = "public + private contributions" if private else "public contributions"
    return days, private, label


DAY_RE = re.compile(
    r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[\d-]+)"')
TIP_RE = re.compile(
    r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>')


def from_public_page(today: dt.date) -> tuple[dict[dt.date, int], int, str]:
    """Fallback: scrape the public contributions page (public activity only)."""
    days: dict[dt.date, int] = {}
    for year in range(today.year - 4, today.year + 1):
        url = (f"https://github.com/users/{USER}/contributions"
               f"?from={year}-01-01&to={year}-12-31")
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                html = r.read().decode("utf-8", "replace")
        except urllib.error.URLError:
            continue
        ids = {cid: date for date, cid in DAY_RE.findall(html)}
        for cid, text in TIP_RE.findall(html):
            if cid not in ids:
                continue
            head = text.strip().split(" ", 1)[0]
            count = 0 if head.lower() == "no" else int(head.replace(",", ""))
            days[dt.date.fromisoformat(ids[cid])] = count
    return days, 0, "public contributions"


# --------------------------------------------------------------------------
# stats
# --------------------------------------------------------------------------
def streaks(days: dict[dt.date, int], today: dt.date) -> tuple[int, int, dt.date | None]:
    if not days:
        return 0, 0, None

    # current streak: today may still be empty without breaking it
    current = 0
    cursor = today
    if days.get(today, 0) == 0:
        cursor = today - dt.timedelta(days=1)
    while days.get(cursor, 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)

    longest = run = 0
    day = min(days)
    last = max(days)
    while day <= last:
        run = run + 1 if days.get(day, 0) > 0 else 0
        longest = max(longest, run)
        day += dt.timedelta(days=1)

    first_active = min((d for d, c in days.items() if c > 0), default=None)
    return current, longest, first_active


def level(count: int) -> int:
    if count <= 0:
        return 0
    if count < 3:
        return 1
    if count < 6:
        return 2
    if count < 10:
        return 3
    return 4


# --------------------------------------------------------------------------
# render
# --------------------------------------------------------------------------
def card(t: dict, days: dict[dt.date, int], today: dt.date, source: str) -> str:
    w, h = 1000, 268
    cell, gap = 11, 3
    step = cell + gap
    cols = 53

    # grid ends on the Saturday of the current week
    end = today + dt.timedelta(days=6 - ((today.weekday() + 1) % 7))
    start = end - dt.timedelta(days=cols * 7 - 1)

    grid_w = cols * step - gap
    gx = (w - grid_w) / 2
    gy = 134

    total_all = sum(days.values())
    year_total = sum(c for d, c in days.items() if start <= d <= end)
    current, longest, first_active = streaks(days, today)

    cells, month_labels = [], []
    seen_month = -1
    for col in range(cols):
        for row in range(7):
            day = start + dt.timedelta(days=col * 7 + row)
            if day > today:
                continue
            lvl = level(days.get(day, 0))
            delay = col * 0.013 + row * 0.01
            cells.append(
                f'<rect class="c l{lvl}" x="{gx + col * step:.1f}" y="{gy + row * step}" '
                f'width="{cell}" height="{cell}" rx="2.5" '
                f'style="animation-delay:{delay:.2f}s"/>'
            )
        first = start + dt.timedelta(days=col * 7)
        if first.month != seen_month and first.day <= 7:
            seen_month = first.month
            month_labels.append(
                f'<text x="{gx + col * step:.1f}" y="{gy - 10}" font-family="{FONT}" '
                f'font-size="10" fill="{t["muted"]}">{MONTHS[first.month - 1]}</text>'
            )

    legend_x = gx + grid_w - 5 * step - 34
    legend = "".join(
        f'<rect x="{legend_x + i * step:.1f}" y="{gy + 7 * step + 8}" width="{cell}" '
        f'height="{cell}" rx="2.5" fill="{t["scale"][i]}"/>'
        for i in range(5)
    )

    since = first_active.strftime("%b %d, %Y") if first_active else "—"
    stats = [
        (f"{total_all:,}", "Total contributions", f"{since} – present"),
        (f"{current}", "Current streak", "days in a row"),
        (f"{longest}", "Longest streak", "days in a row"),
        (f"{year_total:,}", "Last 12 months", source),
    ]
    blocks = []
    for i, (value, label, sub) in enumerate(stats):
        cx = w / 8 + i * (w / 4)
        blocks.append(f"""
    <g class="rise" style="animation-delay:{0.08 * i:.2f}s">
      <text x="{cx:.0f}" y="54" text-anchor="middle" font-family="{FONT}" font-size="30"
            font-weight="700" fill="{t['text']}" letter-spacing="-0.8">{value}</text>
      <text x="{cx:.0f}" y="76" text-anchor="middle" font-family="{FONT}" font-size="12"
            font-weight="600" fill="{t['text']}">{label}</text>
      <text x="{cx:.0f}" y="94" text-anchor="middle" font-family="{FONT}" font-size="10.5"
            fill="{t['muted']}">{sub}</text>
    </g>""")

    seps = "".join(
        f'<line x1="{w / 4 * i:.0f}" y1="34" x2="{w / 4 * i:.0f}" y2="92" '
        f'stroke="{t["line"]}"/>'
        for i in (1, 2, 3)
    )

    scale_css = "".join(
        f".l{i} {{ fill: {c} }}\n    " for i, c in enumerate(t["scale"])
    )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="img" aria-label="{total_all} total contributions, current streak {current} days, longest streak {longest} days, {year_total} in the last 12 months ({source})">
  <title>GitHub contributions — {source}</title>
  <style>
    {scale_css}.c {{ opacity: 0; transform-box: fill-box; transform-origin: center;
          transform: scale(.4); animation: pop .5s {EASE} forwards; }}
    @keyframes pop {{ to {{ opacity: 1; transform: scale(1) }} }}

    .rise {{ opacity: 0; transform: translateY(12px); animation: rise .8s {EASE} forwards; }}
    @keyframes rise {{ to {{ opacity: 1; transform: translateY(0) }} }}

    .l4 {{ animation: pop .5s {EASE} forwards, glow 3.2s ease-in-out infinite 1.6s; }}
    @keyframes glow {{ 0%,100% {{ filter: none }} 50% {{ filter: brightness(1.35) }} }}

    @media (prefers-reduced-motion: reduce) {{
      .c, .rise, .l4 {{ animation: none; opacity: 1; transform: none }}
    }}
  </style>

  <rect width="{w}" height="{h}" rx="18" fill="{t['surface']}"/>
  <text x="26" y="28" font-family="{FONT}" font-size="12" font-weight="600"
        fill="{t['muted']}" letter-spacing="0.6">GITHUB ACTIVITY</text>
  <text x="{w - 26}" y="28" text-anchor="end" font-family="{FONT}" font-size="11"
        fill="{t['muted']}">{source} · updated {today.isoformat()}</text>
  {seps}
  {''.join(blocks)}
  <line x1="26" y1="112" x2="{w - 26}" y2="112" stroke="{t['line']}"/>
  {''.join(month_labels)}
  {''.join(cells)}
  <text x="{legend_x - 10:.1f}" y="{gy + 7 * step + 18}" text-anchor="end"
        font-family="{FONT}" font-size="10" fill="{t['muted']}">Less</text>
  {legend}
  <text x="{legend_x + 5 * step + 4:.1f}" y="{gy + 7 * step + 18}"
        font-family="{FONT}" font-size="10" fill="{t['muted']}">More</text>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none"
        stroke="{t['line']}"/>
</svg>
"""


def main() -> int:
    today = dt.date.today()
    try:
        if TOKEN:
            days, private, source = from_api(today)
            print(f"GraphQL: {len(days)} days, {private} private contributions")
        else:
            print("No GITHUB_TOKEN — falling back to the public contributions page.")
            days, private, source = from_public_page(today)
    except Exception as exc:  # noqa: BLE001 - never fail the profile build
        print(f"Could not read contributions ({exc}); keeping the existing card.")
        return 0

    if not days:
        print("No contribution data; keeping the existing card.")
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    for name, tokens in THEMES.items():
        path = OUT / f"activity-{name}.svg"
        path.write_text(card(tokens, days, today, source).strip() + "\n", encoding="utf-8")
        print(f"  assets/{path.name}")
    print(f"Total {sum(days.values()):,} contributions · source: {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
