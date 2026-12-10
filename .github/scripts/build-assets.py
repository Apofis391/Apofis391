#!/usr/bin/env python3
"""Build the animated SVG assets used by the profile README.

Every asset is generated twice (light / dark) so the README can switch with
<picture><source media="(prefers-color-scheme: dark)" ...>.

Usage:
    python .github/scripts/build-assets.py
"""

from __future__ import annotations

import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets"

THEMES = {
    "light": {
        "canvas": "#FFFFFF",
        "surface": "#F5F5F7",
        "panel": "#FFFFFF",
        "text": "#1D1D1F",
        "muted": "#86868B",
        "line": "#D2D2D7",
        "accent": "#0071E3",
        "accent2": "#5E5CE6",
        "accent3": "#06B6D4",
        "ok": "#1DA462",
        "glow": "0.18",
        "dots": "0.55",
    },
    "dark": {
        "canvas": "#0D1117",
        "surface": "#111318",
        "panel": "#161B22",
        "text": "#F5F5F7",
        "muted": "#86868B",
        "line": "#2C2F36",
        "accent": "#2997FF",
        "accent2": "#7D7AFF",
        "accent3": "#22D3EE",
        "ok": "#3FB950",
        "glow": "0.30",
        "dots": "0.75",
    },
}

FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'SF Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

EASE = "cubic-bezier(.16,.84,.44,1)"


def write(name: str, svg: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    path.write_text(svg.strip() + "\n", encoding="utf-8")
    print(f"  {path.relative_to(OUT.parent)}  ({len(svg)} bytes)")


# --------------------------------------------------------------------------
# hero banner
# --------------------------------------------------------------------------
def hero(t: dict) -> str:
    w, h = 1000, 268

    # soft twinkling dot grid
    dots = []
    i = 0
    for y in range(28, h - 20, 26):
        for x in range(24, w - 10, 26):
            delay = ((x * 7 + y * 13) % 40) / 10
            dots.append(
                f'<circle class="dot" cx="{x}" cy="{y}" r="1" '
                f'style="animation-delay:-{delay}s"/>'
            )
            i += 1
    dot_grid = "".join(dots)

    title = "Apofis391"
    underline_len = 296

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="img" aria-label="Apofis391 — Computer Science Engineer and Full Stack Developer">
  <title>Apofis391 — Computer Science Engineer · Full Stack Developer</title>
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['surface']}"/>
      <stop offset="1" stop-color="{t['canvas']}"/>
    </linearGradient>
    <radialGradient id="blobA" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow']}"/>
      <stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blobB" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{t['accent2']}" stop-opacity="{t['glow']}"/>
      <stop offset="1" stop-color="{t['accent2']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blobC" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{t['accent3']}" stop-opacity="{t['glow']}"/>
      <stop offset="1" stop-color="{t['accent3']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"    stop-color="{t['text']}"/>
      <stop offset="0.42" stop-color="{t['accent']}"/>
      <stop offset="0.58" stop-color="{t['accent2']}"/>
      <stop offset="1"    stop-color="{t['text']}"/>
      <animateTransform attributeName="gradientTransform" type="translate"
                        values="-1 0; 1 0; -1 0" dur="9s" repeatCount="indefinite"/>
    </linearGradient>

    <linearGradient id="rule" gradientUnits="userSpaceOnUse" x1="56" y1="0" x2="{56 + underline_len}" y2="0">
      <stop offset="0" stop-color="{t['accent']}"/>
      <stop offset="1" stop-color="{t['accent2']}"/>
    </linearGradient>

    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"   stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{t['accent']}" stop-opacity="0.5"/>
      <stop offset="1"   stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>

    <filter id="soft" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="42"/>
    </filter>

    <clipPath id="frame">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18"/>
    </clipPath>
  </defs>

  <style>
    .dot {{ fill: {t['muted']}; opacity: 0; animation: twinkle 5s ease-in-out infinite; }}
    @keyframes twinkle {{ 0%,100% {{ opacity: 0 }} 50% {{ opacity: .{t['dots'][2:]} }} }}

    .blob {{ animation: drift 18s ease-in-out infinite alternate; }}
    .blob.b {{ animation-duration: 23s; animation-delay: -6s; }}
    .blob.c {{ animation-duration: 15s; animation-delay: -11s; }}
    @keyframes drift {{
      from {{ transform: translate(-40px, -10px) }}
      to   {{ transform: translate(70px, 26px) }}
    }}

    .rise {{ opacity: 0; transform: translateY(16px); animation: rise .95s {EASE} forwards; }}
    @keyframes rise {{ to {{ opacity: 1; transform: translateY(0) }} }}

    .draw {{ stroke-dasharray: {underline_len}; stroke-dashoffset: {underline_len};
             animation: draw 1.3s {EASE} .45s forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0 }} }}

    .caret {{ animation: blink 1.15s steps(1, end) infinite; }}
    @keyframes blink {{ 0%,49% {{ opacity: 1 }} 50%,100% {{ opacity: 0 }} }}

    .pulse {{ transform-box: fill-box; transform-origin: center;
              animation: pulse 2.4s ease-out infinite; }}
    @keyframes pulse {{
      0%   {{ transform: scale(1);   opacity: .55 }}
      70%  {{ transform: scale(3.4); opacity: 0 }}
      100% {{ transform: scale(3.4); opacity: 0 }}
    }}

    .scan {{ animation: scan 8s ease-in-out infinite; }}
    @keyframes scan {{
      0%        {{ transform: translateX(-420px) }}
      55%, 100% {{ transform: translateX(1020px) }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      .dot, .blob, .rise, .draw, .caret, .pulse, .scan {{ animation: none }}
      .rise {{ opacity: 1; transform: none }}
      .draw {{ stroke-dashoffset: 0 }}
      .dot  {{ opacity: .4 }}
    }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="{w}" height="{h}" fill="url(#sky)"/>
    <g filter="url(#soft)">
      <circle class="blob a" cx="150" cy="70"  r="150" fill="url(#blobA)"/>
      <circle class="blob b" cx="860" cy="200" r="170" fill="url(#blobB)"/>
      <circle class="blob c" cx="520" cy="30"  r="130" fill="url(#blobC)"/>
    </g>
    <g>{dot_grid}</g>

    <!-- status chip -->
    <g class="rise" style="animation-delay:.05s">
      <rect x="56" y="44" width="186" height="26" rx="13"
            fill="{t['panel']}" stroke="{t['line']}"/>
      <circle class="pulse" cx="72" cy="57" r="3.5" fill="{t['ok']}"/>
      <circle cx="72" cy="57" r="3.5" fill="{t['ok']}"/>
      <text x="86" y="61" font-family="{MONO}" font-size="11" fill="{t['muted']}"
            letter-spacing="0.4">open to collaboration</text>
    </g>

    <!-- name -->
    <text class="rise" style="animation-delay:.14s" x="54" y="140"
          font-family="{FONT}" font-size="60" font-weight="700"
          letter-spacing="-1.6" fill="url(#ink)">{title}</text>
    <rect class="caret" x="{54 + 300}" y="108" width="4" height="40" rx="2" fill="{t['accent']}"/>

    <!-- underline -->
    <path class="draw" d="M56 160 H{56 + underline_len}" stroke="url(#rule)"
          stroke-width="3" stroke-linecap="round" fill="none"/>

    <!-- role -->
    <text class="rise" style="animation-delay:.3s" x="56" y="196"
          font-family="{FONT}" font-size="19" font-weight="600" fill="{t['text']}">
      Computer Science Engineer · Full Stack Developer
    </text>
    <text class="rise" style="animation-delay:.42s" x="56" y="222"
          font-family="{FONT}" font-size="14" fill="{t['muted']}">
      Universidad UTE · Pichincha, Ecuador · building business systems end to end
    </text>

    <!-- light sweep -->
    <g class="scan">
      <rect x="0" y="0" width="380" height="{h}" fill="url(#sweep)" opacity="0.5"/>
    </g>

    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18"
          fill="none" stroke="{t['line']}"/>
  </g>
</svg>
"""


# --------------------------------------------------------------------------
# metrics strip
# --------------------------------------------------------------------------
METRICS = [
    ("12", "systems built", 0.72),
    ("6", "languages", 0.60),
    ("4", "database engines", 0.40),
    ("102", "automated tests", 0.85),
    ("18", "db schemas", 0.55),
]


def metrics(t: dict) -> str:
    w, h = 1000, 150
    cols = len(METRICS)
    cw = w / cols
    r = 30.0
    circ = 2 * 3.141592653589793 * r

    cards = []
    for i, (value, label, ratio) in enumerate(METRICS):
        cx = cw * i + cw / 2
        cy = 62
        off = circ * (1 - ratio)
        delay = 0.12 * i
        cards.append(
            f"""
    <g class="rise" style="animation-delay:{delay:.2f}s">
      <circle cx="{cx:.1f}" cy="{cy}" r="{r}" fill="none" stroke="{t['line']}" stroke-width="4"/>
      <circle class="ring" cx="{cx:.1f}" cy="{cy}" r="{r}" fill="none" stroke="url(#rg)"
              stroke-width="4" stroke-linecap="round"
              transform="rotate(-90 {cx:.1f} {cy})"
              style="stroke-dasharray:{circ:.1f};animation-delay:{delay + 0.2:.2f}s;--to:{off:.1f}"/>
      <text x="{cx:.1f}" y="{cy + 7}" text-anchor="middle" font-family="{FONT}"
            font-size="22" font-weight="700" fill="{t['text']}">{value}</text>
      <text x="{cx:.1f}" y="{cy + 54}" text-anchor="middle" font-family="{FONT}"
            font-size="12" fill="{t['muted']}" letter-spacing="0.2">{label}</text>
    </g>"""
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="img" aria-label="{', '.join(f'{v} {l}' for v, l, _ in METRICS)}">
  <title>{', '.join(f'{v} {l}' for v, l, _ in METRICS)}</title>
  <defs>
    <linearGradient id="rg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['accent']}"/>
      <stop offset="1" stop-color="{t['accent2']}"/>
    </linearGradient>
  </defs>
  <style>
    .rise {{ opacity: 0; transform: translateY(14px); animation: rise .8s {EASE} forwards; }}
    @keyframes rise {{ to {{ opacity: 1; transform: translateY(0) }} }}
    .ring {{ stroke-dashoffset: {circ:.1f}; animation: fill 1.4s {EASE} forwards; }}
    @keyframes fill {{ to {{ stroke-dashoffset: var(--to) }} }}
    @media (prefers-reduced-motion: reduce) {{
      .rise {{ animation: none; opacity: 1; transform: none }}
      .ring {{ animation: none; stroke-dashoffset: var(--to) }}
    }}
  </style>
  {''.join(cards)}
</svg>
"""


# --------------------------------------------------------------------------
# divider
# --------------------------------------------------------------------------
def divider(t: dict) -> str:
    w, h = 1000, 16
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="presentation" aria-hidden="true">
  <defs>
    <linearGradient id="base" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"    stop-color="{t['line']}" stop-opacity="0"/>
      <stop offset="0.5"  stop-color="{t['line']}"/>
      <stop offset="1"    stop-color="{t['line']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="spark">
      <stop offset="0"   stop-color="{t['accent']}"/>
      <stop offset="0.4" stop-color="{t['accent']}" stop-opacity="0.45"/>
      <stop offset="1"   stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    .trav {{ animation: trav 6s linear infinite; }}
    @keyframes trav {{ from {{ transform: translateX(-120px) }} to {{ transform: translateX({w + 120}px) }} }}
    @media (prefers-reduced-motion: reduce) {{ .trav {{ animation: none; opacity: 0 }} }}
  </style>
  <rect x="0" y="{h / 2 - 0.5}" width="{w}" height="1" fill="url(#base)"/>
  <g class="trav">
    <ellipse cx="0" cy="{h / 2}" rx="110" ry="5" fill="url(#spark)"/>
    <circle cx="0" cy="{h / 2}" r="2.5" fill="{t['accent']}"/>
  </g>
</svg>
"""


# --------------------------------------------------------------------------
# stack marquee
# --------------------------------------------------------------------------
ROW_A = [
    "Java 25", "Spring Boot", "Python", "Django 5.2", "PHP", "Laravel",
    "TypeScript", "Angular 21", "React", "Vue", "Node.js", "C#", "Tailwind",
]
ROW_B = [
    "SQL Server", "PostgreSQL", "MySQL", "Redis", "SQLite", "Docker", "Nginx",
    "Cloudflare", "Windows Server 2022", "Linux", "GitHub Actions", "Ollama", "DeepSeek",
]


def _pills(items: list[str], t: dict, y: int) -> tuple[str, float]:
    x = 0.0
    out = []
    for name in items:
        pw = 24 + 7.15 * len(name)
        out.append(
            f'<g transform="translate({x:.1f},0)">'
            f'<rect x="0" y="{y}" width="{pw:.1f}" height="32" rx="16" '
            f'fill="{t["panel"]}" stroke="{t["line"]}"/>'
            f'<text x="{pw / 2:.1f}" y="{y + 21}" text-anchor="middle" '
            f'font-family="{FONT}" font-size="13" font-weight="500" '
            f'fill="{t["text"]}">{name}</text></g>'
        )
        x += pw + 12
    return "".join(out), x


def stack(t: dict) -> str:
    w, h = 1000, 104
    a, wa = _pills(ROW_A, t, 8)
    b, wb = _pills(ROW_B, t, 56)
    dur_a = wa / 55
    dur_b = wb / 48

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="img" aria-label="Stack: {', '.join(ROW_A + ROW_B)}">
  <title>Stack: {', '.join(ROW_A + ROW_B)}</title>
  <defs>
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"    stop-color="white" stop-opacity="0"/>
      <stop offset="0.07" stop-color="white" stop-opacity="1"/>
      <stop offset="0.93" stop-color="white" stop-opacity="1"/>
      <stop offset="1"    stop-color="white" stop-opacity="0"/>
    </linearGradient>
    <mask id="edges">
      <rect width="{w}" height="{h}" fill="url(#fade)"/>
    </mask>
  </defs>
  <style>
    .mA {{ animation: runA {dur_a:.1f}s linear infinite; }}
    .mB {{ animation: runB {dur_b:.1f}s linear infinite; }}
    @keyframes runA {{ from {{ transform: translateX(0) }} to {{ transform: translateX(-{wa:.1f}px) }} }}
    @keyframes runB {{ from {{ transform: translateX(-{wb:.1f}px) }} to {{ transform: translateX(0) }} }}
    @media (prefers-reduced-motion: reduce) {{ .mA, .mB {{ animation: none }} }}
  </style>
  <g mask="url(#edges)">
    <g class="mA">{a}<g transform="translate({wa:.1f},0)">{a}</g></g>
    <g class="mB">{b}<g transform="translate({wb:.1f},0)">{b}</g></g>
  </g>
</svg>
"""


# --------------------------------------------------------------------------
# footer
# --------------------------------------------------------------------------
def footer(t: dict) -> str:
    w, h = 1000, 120
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"
     role="img" aria-label="Build to understand. Understand to solve.">
  <title>Build to understand. Understand to solve.</title>
  <defs>
    <linearGradient id="wave1" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0.45"/>
      <stop offset="1" stop-color="{t['accent2']}" stop-opacity="0.45"/>
    </linearGradient>
    <linearGradient id="wave2" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['accent3']}" stop-opacity="0.3"/>
      <stop offset="1" stop-color="{t['accent']}" stop-opacity="0.3"/>
    </linearGradient>
    <clipPath id="fclip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  </defs>
  <style>
    .w1 {{ animation: slide 14s linear infinite; }}
    .w2 {{ animation: slide 9s linear infinite reverse; }}
    @keyframes slide {{ from {{ transform: translateX(0) }} to {{ transform: translateX(-500px) }} }}
    .rise {{ opacity: 0; animation: rise 1s {EASE} .2s forwards; }}
    @keyframes rise {{ to {{ opacity: 1 }} }}
    @media (prefers-reduced-motion: reduce) {{
      .w1, .w2 {{ animation: none }} .rise {{ animation: none; opacity: 1 }}
    }}
  </style>
  <g clip-path="url(#fclip)">
    <rect width="{w}" height="{h}" fill="{t['surface']}"/>
    <g class="w1">
      <path d="M0 86 q125 -26 250 0 t250 0 t250 0 t250 0 t250 0 V{h} H0 Z" fill="url(#wave1)"/>
    </g>
    <g class="w2">
      <path d="M0 98 q125 22 250 0 t250 0 t250 0 t250 0 t250 0 V{h} H0 Z" fill="url(#wave2)"/>
    </g>
    <text class="rise" x="{w / 2}" y="46" text-anchor="middle" font-family="{FONT}"
          font-size="20" font-weight="700" fill="{t['text']}" letter-spacing="-0.4">
      Build to understand. Understand to solve.
    </text>
    <text class="rise" style="animation-delay:.45s" x="{w / 2}" y="70" text-anchor="middle"
          font-family="{MONO}" font-size="12" fill="{t['muted']}">
      github.com/Apofis391
    </text>
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{t['line']}"/>
  </g>
</svg>
"""


BUILDERS = {
    "hero": hero,
    "metrics": metrics,
    "divider": divider,
    "stack": stack,
    "footer": footer,
}


def main() -> None:
    print("Building animated README assets...")
    for name, builder in BUILDERS.items():
        for theme, tokens in THEMES.items():
            write(f"{name}-{theme}.svg", builder(tokens))
    print("Done.")


if __name__ == "__main__":
    main()
