"""Generate the complete self-hosted animated monochrome editorial SVG suite for Jackson Kalle / Kalle LLC (2027).

Single source of truth:
  - design/tokens.json    (locked Kalle LLC monochrome palette, type, radii, motion)
  - design/telemetry.json (native GitHub API snapshot synced via design/sync_telemetry.py)

Every SVG plate enforces:
  - Strict XML validity
  - Zero external URLs, zero <script> tags, zero third-party runtimes
  - Locked obsidian/bone monochrome palette (#0A0A09 -> #F4F1E9)
  - Pure ASCII numeric indexing (zero section-symbol glyphs)
  - Calm architectural CSS @keyframes with @media (prefers-reduced-motion: reduce)
"""

from __future__ import annotations

import html
import json
import math
from pathlib import Path
import re
import textwrap
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "design" / "tokens.json"
TELEMETRY_PATH = ROOT / "design" / "telemetry.json"
ASSETS_DIR = ROOT / "assets"

TOKENS = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
TELEMETRY = (
    json.loads(TELEMETRY_PATH.read_text(encoding="utf-8"))
    if TELEMETRY_PATH.exists()
    else {
        "username": "jackkalle",
        "synced_wat": "2026-12-09 12:00 WAT",
        "source": "LOCAL SNAPSHOT",
        "public_repos": 137,
        "original_repos": 9,
        "followers": 4,
        "total_stars": 26,
        "total_forks": 1,
        "active_languages": 3,
        "languages": [
            {"name": "TypeScript", "count": 5, "pct": 71.4},
            {"name": "Python", "count": 1, "pct": 14.3},
            {"name": "JavaScript", "count": 1, "pct": 14.3},
        ],
        "activity_series": [1, 0, 1, 2, 0, 1, 1, 0, 2, 1, 3, 2, 0, 1, 2, 4, 2, 3, 5, 1, 2, 1, 4, 2],
        "featured_repos": [],
    }
)

BG = TOKENS["color"]["ground"]["bg"]
BG2 = TOKENS["color"]["ground"]["bg2"]
BG3 = TOKENS["color"]["ground"]["bg3"]
INK = TOKENS["color"]["ink"]["primary"]
INK70 = TOKENS["color"]["ink"]["secondaryHex"]
INK45 = TOKENS["color"]["ink"]["mutedHex"]
INK25 = TOKENS["color"]["ink"]["faintHex"]
LINE = TOKENS["color"]["line"]["defaultHex"]
LINE_SOFT = TOKENS["color"]["line"]["softHex"]
LINE_STRONG = TOKENS["color"]["line"]["strongHex"]

FONT_DISPLAY = TOKENS["typography"]["display"]["family"]
FONT_MONO = TOKENS["typography"]["mono"]["family"]

ICONS: dict[str, str] = {
    "shield": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6l7-3z"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="1.5"/><path d="M8 11V7a4 4 0 018 0v4"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
    "scale": '<path d="M12 3v18M6 7h12M6 7l-3.5 7a3.5 3.5 0 007 0L6 7zM18 7l-3.5 7a3.5 3.5 0 007 0L18 7z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "branch": '<circle cx="6" cy="6" r="2.3"/><circle cx="6" cy="18" r="2.3"/><circle cx="18" cy="9" r="2.3"/><path d="M6 8.3V15.7M6 15.7C6 12 9 10 12 10h3.3"/>',
    "file": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M9.5 12h5M9.5 15.5h5"/>',
    "database": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5V18c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8V5.5"/><path d="M4.5 11.8c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.3 3.8 5.4 3.8 8.5s-1.3 6.2-3.8 8.5c-2.5-2.3-3.8-5.4-3.8-8.5S9.5 5.8 12 3.5z"/>',
    "stack": '<rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" height="7" rx="1"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "mail": '<rect x="3.5" y="5.5" width="17" height="13" rx="1.5"/><path d="M4 6.5l8 6.5 8-6.5"/>',
    "activity": '<path d="M3 12h4l2.5-6 4 12 2.5-6H21"/>',
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def icon_svg(name: str, x: float, y: float, size: float = 16, color: str = INK70) -> str:
    scale = size / 24.0
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.4f})" '
        f'fill="none" stroke="{color}" stroke-width="1.4" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f"{ICONS[name]}</g>"
    )


def crosshair(
    cx: float,
    cy: float,
    size: float = 12,
    color: str = INK45,
    opacity: float = 0.55,
    cls: str = "",
) -> str:
    half = size / 2.0
    class_attr = f' class="{cls}"' if cls else ""
    return (
        f'<g stroke="{color}" stroke-width="1" opacity="{opacity}"{class_attr}>'
        f'<line x1="{cx - half:.1f}" y1="{cy:.1f}" x2="{cx + half:.1f}" y2="{cy:.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{cy - half:.1f}" x2="{cx:.1f}" y2="{cy + half:.1f}"/>'
        f"</g>"
    )


def seal_group(
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    text_r: float,
    ring_text: str,
    center_top: str,
    center_bottom: str,
    path_id: str,
    font_size: float = 8.0,
    letter_spacing: float = 2.3,
    with_radar: bool = False,
) -> str:
    ticks = []
    for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
        x1 = cx + dx * (outer_r + 4)
        y1 = cy + dy * (outer_r + 4)
        x2 = cx + dx * (outer_r + 10)
        y2 = cy + dy * (outer_r + 10)
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK25}" stroke-width="1"/>'
        )
    reticle_r = inner_r - 11
    radar_svg = ""
    if with_radar:
        radar_svg = (
            f'<g class="seal-radar" style="transform-origin: {cx:.1f}px {cy:.1f}px;">'
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - reticle_r + 2:.1f}" stroke="{LINE_STRONG}" stroke-width="1"/>'
            f'<circle cx="{cx:.1f}" cy="{cy - reticle_r + 2:.1f}" r="2.2" fill="{INK}" opacity="0.85"/>'
            f"</g>"
        )
    return f"""  <g>
    {''.join(ticks)}
    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{outer_r:.1f}" fill="{BG2}" stroke="{LINE_STRONG}" stroke-width="1"/>
    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{inner_r:.1f}" fill="none" stroke="{LINE_SOFT}" stroke-width="1"/>
    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{reticle_r:.1f}" fill="none" stroke="{LINE}" stroke-width="0.8" stroke-dasharray="2 5" class="seal-reticle" style="transform-origin: {cx:.1f}px {cy:.1f}px;"/>
    {radar_svg}
    <g class="seal-spin" style="transform-origin: {cx:.1f}px {cy:.1f}px;">
      <path id="{path_id}" d="M {cx:.1f},{cy:.1f} m -{text_r:.1f},0 a {text_r:.1f},{text_r:.1f} 0 1,1 {text_r * 2:.1f},0 a {text_r:.1f},{text_r:.1f} 0 1,1 -{text_r * 2:.1f},0" fill="none"/>
      <text font-family="{esc(FONT_MONO)}" font-size="{font_size}" fill="{INK45}" letter-spacing="{letter_spacing}">
        <textPath href="#{path_id}" startOffset="0%">{esc(ring_text)}</textPath>
      </text>
    </g>
    <text x="{cx:.1f}" y="{cy - 3:.1f}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="11.5" fill="{INK}" letter-spacing="0.8">{esc(center_top)}</text>
    <text x="{cx:.1f}" y="{cy + 13:.1f}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.5" fill="{INK45}" letter-spacing="1.6">{esc(center_bottom)}</text>
  </g>"""


def wire_box(
    x: float,
    y: float,
    w: float,
    h: float,
    code: str,
    title: str,
    sub: str,
    emphasis: bool = False,
    cls: str = "",
) -> str:
    fill = BG3 if emphasis else BG2
    stroke = LINE_STRONG if emphasis else LINE
    pulse_bar = (
        f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{w - 2:.1f}" height="1.5" fill="{INK}" class="{cls}"/>'
        if cls
        else ""
    )
    return (
        f"<g>"
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        f"{pulse_bar}"
        f'<text x="{x + 14:.1f}" y="{y + 21:.1f}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.2">{esc(code)}</text>'
        f'<text x="{x + 14:.1f}" y="{y + 43:.1f}" font-family="{esc(FONT_DISPLAY)}" font-size="14" font-weight="500" fill="{INK}">{esc(title)}</text>'
        f'<text x="{x + 14:.1f}" y="{y + 61:.1f}" font-family="{esc(FONT_MONO)}" font-size="9.2" fill="{INK45}">{esc(sub)}</text>'
        f"</g>"
    )


def animated_arrow_h(x1: float, x2: float, y: float, cls: str = "pkt-h") -> str:
    return (
        f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{LINE}" stroke-width="1"/>'
        f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1.3" stroke-dasharray="6 26" class="{cls}"/>'
        f'<path d="M {x2 - 5:.1f},{y - 3.5:.1f} L {x2:.1f},{y:.1f} L {x2 - 5:.1f},{y + 3.5:.1f}" fill="none" stroke="{INK70}" stroke-width="1"/>'
    )


# ---------------------------------------------------------------------------
# 00. PLATE FINISHING: ROUNDED BENTO EDGES, FEATHERED BLEND, SKELETON REVEAL
# Motion timing follows gsap-skills conventions translated to CSS, because
# GitHub strips <script> from READMEs: expo.out = cubic-bezier(0.16,1,0.3,1),
# 0.9s entrances, short staggers, reduced-motion fallbacks to the final state.
# ---------------------------------------------------------------------------
EXPO_OUT = "cubic-bezier(0.16,1,0.3,1)"

GH_MARK = (
    "M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49"
    "-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82"
    ".72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15"
    "-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82"
    " 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48"
    " 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"
)


def bento(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = BG2,
    gap: float = 6.0,
    r: float = 14.0,
    stroke: str = LINE,
    specular: bool = True,
) -> str:
    """Inset rounded bento cell: uniform gutters, curved corners, hairline stroke, specular top lip."""
    bx, by, bw, bh = x + gap, y + gap, w - 2 * gap, h - 2 * gap
    lip = ""
    if specular and bw > 48:
        lip = (
            f'<line x1="{bx + r:.1f}" y1="{by + 0.75:.1f}" x2="{bx + bw - r:.1f}" y2="{by + 0.75:.1f}" '
            f'stroke="{INK}" stroke-width="0.75" opacity="0.14"/>'
        )
    return (
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
        f'rx="{r:.0f}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        f"{lip}"
    )


def micro_sig(x: float, y: float, tag: str = "JK // 27") -> str:
    """Micro brand signature mark: hairline registration pill + JK mono stamp."""
    pw = max(52, int(len(tag) * 5.6 + 14))
    return (
        f'<g opacity="0.72">'
        f'<rect x="{x - pw:.1f}" y="{y - 11:.1f}" width="{pw}" height="15" rx="7.5" fill="{BG}" stroke="{LINE}" stroke-width="0.8"/>'
        f'<text x="{x - pw / 2.0:.1f}" y="{y - 1:.1f}" text-anchor="middle" font-family="{esc(FONT_MONO)}" '
        f'font-size="7.5" fill="{INK45}" letter-spacing="1.0">{esc(tag)}</text></g>'
    )


def monogram(x: float, y: float, s: float = 22.0) -> str:
    """Kalle LLC brand signature mark: JK monogram in a rounded registration tile."""
    return (
        f'<g><rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="6" fill="{BG3}" stroke="{LINE_STRONG}" stroke-width="1"/>'
        f'<line x1="{x + 4:.1f}" y1="{y + 1.2:.1f}" x2="{x + s - 4:.1f}" y2="{y + 1.2:.1f}" stroke="{INK}" stroke-width="0.7" opacity="0.24"/>'
        f'<line x1="{x + 4:.1f}" y1="{y + s - 4.5:.1f}" x2="{x + s - 4:.1f}" y2="{y + s - 4.5:.1f}" stroke="{LINE}" stroke-width="1"/>'
        f'<text x="{x + s / 2:.1f}" y="{y + s / 2 + 2.6:.1f}" text-anchor="middle" font-family="{esc(FONT_MONO)}" '
        f'font-size="{s * 0.40:.1f}" font-weight="600" fill="{INK}" letter-spacing="0.4">JK</text></g>'
    )


def finalize(svg: str, frame: bool = True, skeleton_mode: bool = True, glass_delay: float = 2.4) -> str:
    """Apply smooth feathered bento edges, procedural film noise, diagonal glass reflection, and skeleton reveal."""
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    w, h = float(m.group(1)), float(m.group(2))
    is_chip = h <= 48 and w < 400
    r = 22.0 if is_chip else (18.0 if h >= 140 else (14.0 if h >= 60 else 12.0))
    inset = 2.0 if is_chip else 3.0
    blur_sd = 0.8 if is_chip else 2.4

    # Remove legacy sharp outer stroke; gradient feathered glass frame replaces it
    svg = re.sub(
        r'(<rect x="0\.5" y="0\.5"[^>]*?) stroke="#[0-9A-Fa-f]{6}" stroke-width="1"/>',
        r"\1/>",
        svg,
        count=1,
    )
    # Soften every internal sharp corner to curved bento geometry
    svg = svg.replace('rx="2"', 'rx="8"')

    sheen_w = max(140.0, w * 0.24)
    sheen_travel = w + sheen_w * 2.2
    glass_dur = 9.5 if w >= 900 else 7.8

    skel_css = ""
    if skeleton_mode:
        skel_css = f"""
      @keyframes plateIn {{ 0% {{ opacity: 0; transform: translateY(7px); }} 100% {{ opacity: 1; transform: translateY(0px); }} }}
      @keyframes skelOut {{ 0%, 44% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
      @keyframes skelShine {{ 0% {{ transform: translateX(0px) skewX(-20deg); }} 100% {{ transform: translateX({w + 380:.0f}px) skewX(-20deg); }} }}
      .plate-in {{ animation: plateIn 0.88s {EXPO_OUT} 0.36s both; }}
      .skel {{ opacity: 0; animation: skelOut 1.18s {EXPO_OUT} both; pointer-events: none; }}
      .skel-shine {{ animation: skelShine 1.05s {EXPO_OUT} both; }}
"""
    else:
        skel_css = f"""
      @keyframes plateIn {{ 0% {{ opacity: 0; transform: translateY(4px); }} 100% {{ opacity: 1; transform: translateY(0px); }} }}
      .plate-in {{ animation: plateIn 0.65s {EXPO_OUT} 0.08s both; }}
"""

    css = f"""{skel_css}
      @keyframes glassReflect {{
        0%, 62% {{ transform: translateX(-{sheen_w * 1.4:.0f}px) skewX(-24deg); opacity: 0; }}
        68% {{ opacity: 1; }}
        92% {{ opacity: 1; }}
        100% {{ transform: translateX({sheen_travel:.0f}px) skewX(-24deg); opacity: 0; }}
      }}
      .glass-sheen {{ animation: glassReflect {glass_dur:.1f}s {EXPO_OUT} {glass_delay:.1f}s infinite; pointer-events: none; }}
      @media (prefers-reduced-motion: reduce) {{
        .skel, .glass-sheen {{ display: none !important; }}
        .plate-in {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
      }}
    """
    svg = svg.replace("</style>", css + "</style>", 1)

    noise_defs = ""
    noise_rect = ""
    if not is_chip:
        noise_defs = f"""
    <filter id="filmNoise" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>"""
        noise_rect = f'<rect x="0" y="0" width="{w:.0f}" height="{h:.0f}" filter="url(#filmNoise)" opacity="0.045"/>'

    defs = f"""{noise_defs}
    <filter id="plateFeather" filterUnits="userSpaceOnUse" x="-16" y="-16" width="{w + 32:.0f}" height="{h + 32:.0f}">
      <feGaussianBlur stdDeviation="{blur_sd:.1f}"/>
    </filter>
    <mask id="plateMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{w:.0f}" height="{h:.0f}">
      <rect x="{inset}" y="{inset}" width="{w - 2 * inset:.1f}" height="{h - 2 * inset:.1f}" rx="{r:.0f}" fill="#ffffff" filter="url(#plateFeather)"/>
    </mask>
    <linearGradient id="plateEdge" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{INK}" stop-opacity="0.26"/>
      <stop offset="18%" stop-color="{LINE_STRONG}" stop-opacity="0.85"/>
      <stop offset="70%" stop-color="{LINE}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{LINE_SOFT}" stop-opacity="0.2"/>
    </linearGradient>
    <linearGradient id="topSpecular" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{INK}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{INK}" stop-opacity="0.22"/>
      <stop offset="50%" stop-color="{INK}" stop-opacity="0.34"/>
      <stop offset="78%" stop-color="{INK}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="glassGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{INK}" stop-opacity="0"/>
      <stop offset="38%" stop-color="{INK}" stop-opacity="0.035"/>
      <stop offset="50%" stop-color="{INK}" stop-opacity="0.085"/>
      <stop offset="62%" stop-color="{INK}" stop-opacity="0.035"/>
      <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="skelGlow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{INK}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{INK}" stop-opacity="0.075"/>
      <stop offset="55%" stop-color="{INK}" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="edgeFadeBot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{BG}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{BG}" stop-opacity="0.55"/>
    </linearGradient>
  """
    svg = svg.replace("</defs>", defs + "</defs>\n  <g mask=\"url(#plateMask)\">\n  <g class=\"plate-in\">", 1)

    skeleton = ""
    if skeleton_mode:
        bars = ""
        if h >= 140:
            y0 = h * 0.22
            bars = (
                f'<rect x="36" y="{y0:.1f}" width="{w * 0.24:.1f}" height="10" rx="5" fill="{BG2}"/>'
                f'<rect x="36" y="{y0 + 26:.1f}" width="{w * 0.44:.1f}" height="9" rx="4.5" fill="{BG2}"/>'
                f'<rect x="36" y="{y0 + 46:.1f}" width="{w * 0.34:.1f}" height="9" rx="4.5" fill="{BG2}"/>'
                f'<rect x="{w * 0.56:.1f}" y="{h * 0.18:.1f}" width="{w * 0.38:.1f}" height="{h * 0.62:.1f}" rx="14" fill="{BG2}"/>'
            )
        elif h >= 36:
            bars = f'<rect x="28" y="{h / 2 - 4:.1f}" width="{w * 0.36:.1f}" height="8" rx="4" fill="{BG2}"/>'
        skeleton = (
            f'<g class="skel"><rect x="0" y="0" width="{w:.0f}" height="{h:.0f}" fill="{BG}"/>{bars}'
            f'<rect x="-320" y="0" width="320" height="{h:.0f}" fill="url(#skelGlow)" class="skel-shine"/></g>'
        )

    glass_sheen = f'<rect x="0" y="0" width="{sheen_w:.0f}" height="{h:.0f}" fill="url(#glassGrad)" class="glass-sheen"/>'
    frame_svg = ""
    if frame:
        fx = inset + 1.5
        fw = w - 2 * fx
        fh = h - 2 * fx
        fr = max(6.0, r - 1.5)
        frame_svg = (
            f'<rect x="{fx:.1f}" y="{fx:.1f}" width="{fw:.1f}" height="{fh:.1f}" rx="{fr:.1f}" '
            f'fill="none" stroke="url(#plateEdge)" stroke-width="1"/>'
            f'<line x1="{fx + fr:.1f}" y1="{fx + 0.5:.1f}" x2="{fx + fw - fr:.1f}" y2="{fx + 0.5:.1f}" '
            f'stroke="url(#topSpecular)" stroke-width="1"/>'
        )
    idx = svg.rfind("</svg>")
    return (
        svg[:idx]
        + f"  </g>\n  {noise_rect}\n  {glass_sheen}\n  {skeleton}\n  {frame_svg}\n  </g>\n</svg>\n"
    )


def chip_width(label: str) -> int:
    return int(round(52 + len(label) * 7.4 + 42))


def build_link_chip(kind: str, label: str, slug: str, delay: float) -> str:
    """Clickable monochrome glass contact chip with crisp vector icon, mono label, and outbound arrow."""
    w, h = chip_width(label), 44
    cx, cy = 24.0, 22.0
    if kind == "github":
        icon = f'<g transform="translate({cx - 8:.1f},{cy - 8:.1f})"><path d="{GH_MARK}" fill="{INK}"/></g>'
    else:
        icon = icon_svg(kind, cx - 8, cy - 8, 16, INK)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">
  <defs>
    <style>
      @keyframes chipSweep_{slug} {{
        0% {{ transform: translateX(-48px); opacity: 0; }}
        15% {{ opacity: 0.9; }}
        85% {{ opacity: 0.9; }}
        100% {{ transform: translateX({w + 8}px); opacity: 0; }}
      }}
      .sweep-{slug} {{ animation: chipSweep_{slug} 7.2s {EXPO_OUT} {delay:.1f}s infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .sweep-{slug} {{ animation: none !important; opacity: 0; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  <rect x="0" y="3.2" width="44" height="1.1" fill="{INK}" class="sweep-{slug}"/>
  <circle cx="{cx}" cy="{cy}" r="13.5" fill="{BG2}" stroke="{LINE_STRONG}" stroke-width="1"/>
  {icon}
  <text x="48" y="26.2" font-family="{esc(FONT_MONO)}" font-size="11.8" fill="{INK}" letter-spacing="0.3">{esc(label)}</text>
  <path d="M {w - 27} 26.5 L {w - 19} 18.5 M {w - 25} 18.5 H {w - 19} V 24.5" fill="none" stroke="{INK45}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


def build_portfolio_bento() -> str:
    """Asymmetric 5-tile portfolio bento grid (7/5 top row + 5/3.5/3.5 bottom row) with micro brand signatures."""
    w, h = 1200, 412
    # Header bar y=0..46, Row 1 y=52..224 (h=172), Row 2 y=224..398 (h=174)
    # Row 1: Tile 1 (x=10..700, w=690), Tile 2 (x=700..1190, w=490)
    # Row 2: Tile 3 (x=10..500, w=490), Tile 4 (x=500..845, w=345), Tile 5 (x=845..1190, w=345)

    # Mini sparkline bars for Tile 1 (Enterprise Ops)
    spark_heights = [16, 24, 19, 32, 28, 38, 34, 44, 40, 48]
    spark_svg = "".join(
        f'<rect x="{510 + i * 16}" y="{186 - sh}" width="8" height="{sh}" rx="3" fill="{INK if i >= 7 else LINE_STRONG}" opacity="{0.85 if i >= 7 else 0.55}"/>'
        for i, sh in enumerate(spark_heights)
    )

    # Mini routed grid visual for Tile 2 (Mop Marine)
    marine_svg = (
        f'<g stroke="{LINE_STRONG}" stroke-width="1" fill="none">'
        f'<rect x="1038" y="128" width="48" height="24" rx="6" fill="{BG}"/>'
        f'<rect x="1108" y="128" width="48" height="24" rx="6" fill="{BG}"/>'
        f'<rect x="1073" y="168" width="48" height="24" rx="6" fill="{BG3}"/>'
        f'<path d="M1062 152 V160 H1097 V168 M1132 152 V160 H1097"/>'
        f"</g>"
        f'<circle cx="1097" cy="180" r="2.5" fill="{INK}" class="pb-dot pd-1"/>'
    )

    # Mini radar concentric rings for Tile 5 (NAFDAS)
    radar_svg = (
        f'<circle cx="1136" cy="348" r="24" fill="none" stroke="{LINE}" stroke-width="0.9"/>'
        f'<circle cx="1136" cy="348" r="14" fill="none" stroke="{LINE_STRONG}" stroke-width="0.9"/>'
        f'<circle cx="1136" cy="348" r="3" fill="{INK}"/>'
        f'<circle cx="1136" cy="348" r="4" fill="none" stroke="{INK}" stroke-width="1" class="nafdas-rip"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Asymmetric Portfolio Bento Grid across five Kalle LLC engineering domains">
  <defs>
    <style>
      @keyframes pbPulse {{
        0%, 100% {{ opacity: 0.14; }}
        10%, 22% {{ opacity: 0.95; }}
        34% {{ opacity: 0.14; }}
      }}
      @keyframes nafdasRip {{
        0% {{ r: 4; opacity: 0.9; }}
        100% {{ r: 24; opacity: 0; }}
      }}
      .pb-bar, .pb-dot {{ animation: pbPulse 12.5s {EXPO_OUT} infinite; }}
      .pd-0 {{ animation-delay: 0s; }}
      .pd-1 {{ animation-delay: 2.5s; }}
      .pd-2 {{ animation-delay: 5.0s; }}
      .pd-3 {{ animation-delay: 7.5s; }}
      .pd-4 {{ animation-delay: 10.0s; }}
      .nafdas-rip {{ animation: nafdasRip 2.8s {EXPO_OUT} infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .pb-bar, .pb-dot, .nafdas-rip {{ animation: none !important; }}
        .pb-bar, .pb-dot {{ opacity: 0.35; }}
        .nafdas-rip {{ opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{BG}" stroke="{LINE}" stroke-width="1"/>

  <!-- Top Portfolio Chrome -->
  <text x="26" y="30" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK70}" letter-spacing="1.5">PORTFOLIO BENTO  /  ASYMMETRIC SOLUTION SHOWCASE</text>
  {micro_sig(w - 22, 31, "JK // PORTFOLIO 27")}

  <!-- ROW 1: TILE 1 (7-col span, x=10..700) -->
  {bento(10, 48, 690, 174, BG3, gap=6, r=14, stroke=LINE_STRONG)}
  <rect x="34" y="54.2" width="52" height="1.6" rx="0.8" fill="{INK}" class="pb-bar pd-0"/>
  <rect x="34" y="72" width="112" height="19" rx="9.5" fill="{INK}"/>
  <text x="90" y="84.5" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.2" font-weight="600" fill="{BG}" letter-spacing="1.0">ACTIVE DELIVERY</text>
  {micro_sig(676, 86, "JK // 01")}
  <text x="34" y="124" font-family="{esc(FONT_DISPLAY)}" font-size="22" font-weight="500" fill="{INK}" letter-spacing="-0.4">Enterprise Operations &amp; Automation</text>
  <text x="34" y="150" font-family="{esc(FONT_DISPLAY)}" font-size="13" fill="{INK70}">Integrated POS, bakery, hospitality, studio, inventory, and</text>
  <text x="34" y="169" font-family="{esc(FONT_DISPLAY)}" font-size="13" fill="{INK45}">financial reconciliation systems with strict role accountability.</text>
  <text x="34" y="198" font-family="{esc(FONT_MONO)}" font-size="9.2" fill="{INK45}" letter-spacing="1.0">POS  ·  INVENTORY  ·  HOSPITALITY  ·  ASSETS  ·  DASHBOARDS</text>
  {spark_svg}

  <!-- ROW 1: TILE 2 (5-col span, x=700..1190) -->
  {bento(700, 48, 490, 174, BG2, gap=6, r=14)}
  <rect x="724" y="54.2" width="46" height="1.6" rx="0.8" fill="{INK}" class="pb-bar pd-1"/>
  <rect x="724" y="72" width="118" height="19" rx="9.5" fill="{BG}" stroke="{LINE_STRONG}" stroke-width="0.9"/>
  <text x="783" y="84.5" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.2" fill="{INK70}" letter-spacing="0.9">PLATFORM DIRECTION</text>
  {micro_sig(1166, 86, "JK // 02")}
  <text x="724" y="122" font-family="{esc(FONT_DISPLAY)}" font-size="19.5" font-weight="500" fill="{INK}" letter-spacing="-0.3">Mop Marine Operations</text>
  <text x="724" y="147" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">Oil &amp; gas, maritime, mining, and</text>
  <text x="724" y="166" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">commodities ops, procurement &amp; HSE.</text>
  <text x="724" y="198" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}" letter-spacing="0.9">MARITIME · PROCUREMENT · HSE · HR</text>
  {marine_svg}

  <!-- ROW 2: TILE 3 (5-col span, x=10..500) -->
  {bento(10, 222, 490, 176, BG2, gap=6, r=14)}
  <rect x="34" y="228.2" width="46" height="1.6" rx="0.8" fill="{INK}" class="pb-bar pd-2"/>
  <rect x="34" y="246" width="76" height="19" rx="9.5" fill="{BG}" stroke="{LINE_STRONG}" stroke-width="0.9"/>
  <text x="72" y="258.5" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.2" fill="{INK70}" letter-spacing="0.9">RESEARCH</text>
  {micro_sig(476, 260, "JK // 03")}
  <text x="34" y="296" font-family="{esc(FONT_DISPLAY)}" font-size="19.5" font-weight="500" fill="{INK}" letter-spacing="-0.3">Forensics, Intelligence &amp; Audit</text>
  <text x="34" y="322" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">Identity risk graphs, incident reconstruction, and financial</text>
  <text x="34" y="341" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">auditability engineered with mandatory human review gates.</text>
  <text x="34" y="372" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}" letter-spacing="0.9">LAWFUL BASIS  ·  CHAIN OF CUSTODY  ·  HUMAN REVIEW</text>

  <!-- ROW 2: TILE 4 (3.5-col span, x=500..845) -->
  {bento(500, 222, 345, 176, BG2, gap=6, r=14)}
  <rect x="524" y="228.2" width="40" height="1.6" rx="0.8" fill="{INK}" class="pb-bar pd-3"/>
  <rect x="524" y="246" width="84" height="19" rx="9.5" fill="{BG}" stroke="{LINE_STRONG}" stroke-width="0.9"/>
  <text x="566" y="258.5" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.2" fill="{INK70}" letter-spacing="0.9">INITIATIVE</text>
  {micro_sig(822, 260, "JK // 04")}
  <text x="524" y="296" font-family="{esc(FONT_DISPLAY)}" font-size="19" font-weight="500" fill="{INK}" letter-spacing="-0.3">MedSynse Health</text>
  <text x="524" y="322" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">Digital medical access with</text>
  <text x="524" y="341" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">privacy-conscious clinical flows.</text>
  <text x="524" y="372" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}" letter-spacing="0.9">HEALTHCARE · WEB &amp; MOBILE</text>

  <!-- ROW 2: TILE 5 (3.5-col span, x=845..1190) -->
  {bento(845, 222, 345, 176, BG2, gap=6, r=14)}
  <rect x="869" y="228.2" width="40" height="1.6" rx="0.8" fill="{INK}" class="pb-bar pd-4"/>
  <rect x="869" y="246" width="84" height="19" rx="9.5" fill="{BG}" stroke="{LINE_STRONG}" stroke-width="0.9"/>
  <text x="911" y="258.5" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.2" fill="{INK70}" letter-spacing="0.9">INITIATIVE</text>
  {micro_sig(1166, 260, "JK // 05")}
  <text x="869" y="296" font-family="{esc(FONT_DISPLAY)}" font-size="19" font-weight="500" fill="{INK}" letter-spacing="-0.3">NAFDAS Safety</text>
  <text x="869" y="322" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">Fire detection, live alarm</text>
  <text x="869" y="341" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">telemetry &amp; clear escalation.</text>
  <text x="869" y="372" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}" letter-spacing="0.9">SENSORS · TELEMETRY · SAFETY</text>
  {radar_svg}
</svg>
"""


# ---------------------------------------------------------------------------
# 01. KINETIC HERO MASTHEAD (Upgrade 4)
# ---------------------------------------------------------------------------
def build_hero_masthead() -> str:
    w, h = 1200, 472
    grid_lines = []
    coord_labels = []
    for i in range(1, 8):
        x = i * (w / 8.0)
        grid_lines.append(f'<line x1="{x:.1f}" y1="50" x2="{x:.1f}" y2="358"/>')
        coord_labels.append(
            f'<text x="{x + 4:.1f}" y="63" font-family="{esc(FONT_MONO)}" font-size="8" fill="{INK25}" opacity="0.6">0{i}</text>'
        )
    for j in range(1, 4):
        y = 50 + j * (308 / 4.0)
        grid_lines.append(f'<line x1="0" y1="{y:.1f}" x2="{w}" y2="{y:.1f}"/>')

    repo_count = f"{int(TELEMETRY.get('public_repos', 137))}"
    stats = [
        ("06", "PRACTICE PILLARS", "Accountability to Practical AI"),
        ("07", "DELIVERY GATES", "Discovery to Continuous Evidence"),
        ("08", "CORE PRINCIPLES", "Security & Auditability by Design"),
        (repo_count, "PUBLIC REPOSITORIES", "Live GitHub Record · WAT"),
    ]
    stat_blocks = []
    for idx, (num, label, sub) in enumerate(stats):
        x0 = idx * 300
        stat_blocks.append(bento(x0 + 6, 358, 288, 108, BG2, gap=5, r=12))
        stat_blocks.append(
            f'<rect x="{x0 + 34}" y="363.2" width="36" height="1.5" rx="0.75" fill="{INK}" class="stat-tick st-{idx}"/>'
            f'<text x="{x0 + 34}" y="405" font-family="{esc(FONT_MONO)}" font-size="29" font-weight="400" fill="{INK}" letter-spacing="-0.6">{esc(num)}</text>'
            f'<text x="{x0 + 34}" y="427" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.35">{esc(label)}</text>'
            f'<text x="{x0 + 34}" y="445" font-family="{esc(FONT_DISPLAY)}" font-size="11" fill="{INK25}">{esc(sub)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Jackson Kalle — Systems Architect, Security &amp; Digital Forensics Engineer, Enterprise Automation Strategist">
  <defs>
    <style>
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes spinSeal {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinReverse {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes radarSweep {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes progressSweep {{
        0% {{ transform: translateX(-160px); opacity: 0; }}
        10% {{ opacity: 0.9; }}
        90% {{ opacity: 0.9; }}
        100% {{ transform: translateX(1200px); opacity: 0; }}
      }}
      @keyframes gridScan {{
        0% {{ transform: translateX(-200px); opacity: 0; }}
        10% {{ opacity: 1; }}
        90% {{ opacity: 1; }}
        100% {{ transform: translateX(1220px); opacity: 0; }}
      }}
      @keyframes lineRise {{
        0% {{ transform: translateY(34px); opacity: 0; }}
        100% {{ transform: translateY(0px); opacity: 1; }}
      }}
      @keyframes fadeSettle {{
        0% {{ opacity: 0; transform: translateY(8px); }}
        100% {{ opacity: 1; transform: translateY(0px); }}
      }}
      @keyframes xhairBreathe {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 0.85; }} }}
      @keyframes statCycle {{
        0%, 100% {{ opacity: 0.14; }}
        12%, 24% {{ opacity: 0.95; }}
        36% {{ opacity: 0.14; }}
      }}
      .status-dot {{ animation: pulseDot 2.6s ease-in-out infinite; }}
      .seal-spin {{ animation: spinSeal 34s linear infinite; }}
      .seal-reticle {{ animation: spinReverse 52s linear infinite; }}
      .seal-radar {{ animation: radarSweep 12s linear infinite; }}
      .top-sweep {{ animation: progressSweep 10.5s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .grid-beam {{ animation: gridScan 14s linear infinite; }}
      .hero-l1 {{ animation: lineRise 0.9s cubic-bezier(0.16,1,0.3,1) 0.70s both; }}
      .hero-l2 {{ animation: lineRise 0.9s cubic-bezier(0.16,1,0.3,1) 0.82s both; }}
      .hero-sub {{ animation: fadeSettle 0.9s cubic-bezier(0.16,1,0.3,1) 0.98s both; }}
      .hero-cta {{ animation: fadeSettle 0.9s cubic-bezier(0.16,1,0.3,1) 1.12s both; }}
      .xh-a {{ animation: xhairBreathe 6s ease-in-out infinite; }}
      .xh-b {{ animation: xhairBreathe 6s ease-in-out 3s infinite; }}
      .stat-tick {{ animation: statCycle 10s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .st-0 {{ animation-delay: 0s; }}
      .st-1 {{ animation-delay: 2.5s; }}
      .st-2 {{ animation-delay: 5.0s; }}
      .st-3 {{ animation-delay: 7.5s; }}
      @media (prefers-reduced-motion: reduce) {{
        .status-dot, .seal-spin, .seal-reticle, .seal-radar, .top-sweep, .grid-beam,
        .hero-l1, .hero-l2, .hero-sub, .hero-cta, .xh-a, .xh-b, .stat-tick {{
          animation: none !important;
          transform: none !important;
          opacity: 1 !important;
        }}
        .top-sweep, .grid-beam {{ opacity: 0 !important; }}
        .stat-tick {{ opacity: 0.35 !important; }}
      }}
    </style>
    <radialGradient id="gridMaskGrad" cx="50%" cy="38%" r="62%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9"/>
      <stop offset="55%" stop-color="#ffffff" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beamGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{INK}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{INK}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>
    </linearGradient>
    <mask id="gridMask">
      <rect x="0" y="50" width="{w}" height="308" fill="url(#gridMaskGrad)"/>
    </mask>
    <clipPath id="heroClip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/>
    </clipPath>
    <clipPath id="lineClip1">
      <rect x="40" y="116" width="840" height="66"/>
    </clipPath>
    <clipPath id="lineClip2">
      <rect x="40" y="176" width="840" height="68"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>

  <g clip-path="url(#heroClip)">
    <!-- Architectural Grid + Sweeping Coordinate Beam -->
    <g stroke="{LINE_SOFT}" stroke-width="1" mask="url(#gridMask)">
      {''.join(grid_lines)}
    </g>
    {''.join(coord_labels)}
    <rect x="0" y="50" width="180" height="308" fill="url(#beamGrad)" class="grid-beam"/>

    <!-- Topbar / Governance Nav Stamp -->
    <rect x="1" y="1" width="{w - 2}" height="48" fill="{BG2}"/>
    <line x1="0" y1="49" x2="{w}" y2="49" stroke="{LINE_SOFT}" stroke-width="1"/>
    <rect x="0" y="48.5" width="144" height="1.5" fill="{INK}" class="top-sweep"/>

    {monogram(44, 13.5, 22)}
    <text x="78" y="29" font-family="{esc(FONT_DISPLAY)}" font-size="13.5" font-weight="600" fill="{INK}" letter-spacing="0.4">KALLE LLC<tspan dx="12" font-family="{esc(FONT_MONO)}" font-size="9.5" font-weight="400" fill="{INK45}" letter-spacing="1.5">SYSTEMS ARCHITECTURE</tspan></text>

    <circle cx="784" cy="25.5" r="3" fill="{INK}" class="status-dot"/>
    <text x="795" y="29.5" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.2">ACTIVE</text>
    <text x="1156" y="29.5" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.0">2027 EDITION  ·  AFRICA / LAGOS · WAT</text>

    <!-- Corner Crosshairs -->
    {crosshair(22, 68, cls="xh-a")}
    {crosshair(w - 22, 68, cls="xh-b")}
    {crosshair(22, 340, cls="xh-b")}
    {crosshair(w - 22, 340, cls="xh-a")}

    <!-- Choreographed Editorial Headline Block -->
    <text x="44" y="104" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK45}" letter-spacing="1.9">SYSTEMS ARCHITECT  ·  SECURITY &amp; DIGITAL FORENSICS  ·  ENTERPRISE AUTOMATION</text>

    <g clip-path="url(#lineClip1)">
      <text x="44" y="170" font-family="{esc(FONT_DISPLAY)}" font-size="56" font-weight="500" fill="{INK}" letter-spacing="-1.8" class="hero-l1">Jackson Kalle.</text>
    </g>
    <g clip-path="url(#lineClip2)">
      <text x="44" y="228" font-family="{esc(FONT_DISPLAY)}" font-size="56" font-weight="500" fill="{INK45}" letter-spacing="-1.8" class="hero-l2">Responsibility, engineered.</text>
    </g>

    <g class="hero-sub">
      <text x="44" y="268" font-family="{esc(FONT_DISPLAY)}" font-size="15.5" font-weight="400" fill="{INK70}">Designing secure, accountable, and automation-driven digital systems that help organisations</text>
      <text x="44" y="291" font-family="{esc(FONT_DISPLAY)}" font-size="15.5" font-weight="400" fill="{INK70}">operate with clear visibility, verifiable processes, and dependable operational control.</text>
    </g>

    <g class="hero-cta">
      <rect x="44" y="314" width="188" height="28" rx="2" fill="{INK}"/>
      <text x="138" y="332" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" font-weight="500" fill="{BG}" letter-spacing="1.3">KALLE.LLC · NIGERIA</text>
      <rect x="244" y="314" width="332" height="28" rx="2" fill="none" stroke="{LINE_STRONG}" stroke-width="1"/>
      <text x="410" y="332" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK70}" letter-spacing="1.15">ACCOUNTABILITY · SECURITY · FORENSICS · AI</text>
    </g>

    <!-- Twin-Ring Rotating Seal + Orbital Radar Sweep -->
{seal_group(
    cx=1036,
    cy=204,
    outer_r=78,
    inner_r=62,
    text_r=68.5,
    ring_text="KALLE LLC · SYSTEMS ARCHITECTURE · 2027 RECORD · ",
    center_top="2027",
    center_bottom="KALLE LLC",
    path_id="heroSealPath",
    font_size=8.0,
    letter_spacing=2.5,
    with_radar=True,
)}

    <!-- Bottom 4-Column Bento Stats Strip -->
    {''.join(stat_blocks)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 02. LIVE ANIMATED AUDIT-TRAIL TERMINAL PLATE (Upgrade 3A)
# ---------------------------------------------------------------------------
def build_audit_stream() -> str:
    w, h = 1200, 276
    rows = [
        ("09:14:02 WAT", "usr:ops_lead", "APPROVE_PO", "inv#4092 -> LOCKED", "ROLE:FIN_DIR", "sha256:8f4a..c91e", "VERIFIED"),
        ("09:14:19 WAT", "svc:pos_sync", "RECONCILE", "batch#88 delta=0.00", "POLICY:AUTO_V2", "sha256:3c91..77b0", "VERIFIED"),
        ("09:15:04 WAT", "usr:sec_eng", "REVOKE_KEY", "token#19 -> EXPIRED", "MFA:HARDWARE", "sha256:e20d..54a2", "VERIFIED"),
        ("09:15:41 WAT", "svc:forensic", "SEAL_SNAP", "case#104 chain=VALID", "WORM:APPEND", "sha256:a71b..08f4", "VERIFIED"),
        ("09:16:12 WAT", "usr:sys_arch", "VERIFY_DR", "rto=PASS backup=OK", "GATE:06_OBS", "sha256:9d5e..31d7", "VERIFIED"),
    ]
    cols_x = [30, 152, 290, 418, 608, 766, 1084]
    headers = ["TIMESTAMP", "INITIATOR", "ACTION", "STATE DELTA", "AUTHORITY", "EVIDENCE HASH", "STATUS"]

    head_svg = "".join(
        f'<text x="{cx}" y="64" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK45}" letter-spacing="1.2">{h_lbl}</text>'
        for cx, h_lbl in zip(cols_x, headers)
    )

    row_svg = []
    for idx, row in enumerate(rows):
        y0 = 76 + idx * 32
        row_svg.append(
            f'<rect x="14" y="{y0}" width="{w - 28}" height="28" rx="2" fill="{BG3}" class="row-hi rh-{idx}"/>'
            f'<line x1="14" y1="{y0 + 30}" x2="{w - 14}" y2="{y0 + 30}" stroke="{LINE_SOFT}" stroke-width="1"/>'
        )
        for c_i, val in enumerate(row):
            col = INK if c_i in (2, 6) else (INK70 if c_i in (1, 3, 4) else INK45)
            row_svg.append(
                f'<text x="{cols_x[c_i]}" y="{y0 + 18}" font-family="{esc(FONT_MONO)}" font-size="10.2" fill="{col}" class="row-txt rt-{idx}">{esc(val)}</text>'
            )

    delays = "\n".join(
        f"      .rh-{i} {{ animation-delay: {i * 2.2:.1f}s; }}\n      .rt-{i} {{ animation-delay: {i * 2.2:.1f}s; }}"
        for i in range(len(rows))
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Accountability Audit Stream demonstrating Initiator, Action, State Delta, Authority, SHA-256 Evidence Hash, and Verification">
  <defs>
    <style>
      @keyframes rowScan {{
        0%, 100% {{ opacity: 0; }}
        5%, 18% {{ opacity: 0.9; }}
        26% {{ opacity: 0; }}
      }}
      @keyframes rowFocus {{
        0%, 100% {{ opacity: 0.58; }}
        5%, 18% {{ opacity: 1; }}
        26% {{ opacity: 0.58; }}
      }}
      @keyframes blinkCursor {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes liveDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      .row-hi {{ animation: rowScan 11s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .row-txt {{ animation: rowFocus 11s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .term-cur {{ animation: blinkCursor 1.1s steps(1) infinite; }}
      .stream-dot {{ animation: liveDot 2.4s ease-in-out infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .row-hi, .row-txt, .term-cur, .stream-dot {{ animation: none !important; }}
        .row-hi {{ opacity: 0; }}
        .rh-0 {{ opacity: 0.7; }}
        .row-txt {{ opacity: 0.9; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  <rect x="1" y="1" width="{w - 2}" height="38" fill="{BG2}"/>
  <line x1="0" y1="39" x2="{w}" y2="39" stroke="{LINE_SOFT}" stroke-width="1"/>
  <text x="30" y="24" font-family="{esc(FONT_MONO)}" font-size="10.2" fill="{INK70}" letter-spacing="1.4">GOVERNANCE MODEL  /  ACCOUNTABILITY EVENT LEDGER (ILLUSTRATIVE TRACE)</text>
  <circle cx="918" cy="20" r="2.8" fill="{INK}" class="stream-dot"/>
  <text x="929" y="24" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.2">WORM APPEND-ONLY  ·  SHA-256 CHAIN</text>

  {head_svg}
  <line x1="14" y1="73" x2="{w - 14}" y2="73" stroke="{LINE}" stroke-width="1"/>
  {''.join(row_svg)}

  <rect x="1" y="240" width="{w - 2}" height="35" fill="{BG2}"/>
  <line x1="0" y1="240" x2="{w}" y2="240" stroke="{LINE}" stroke-width="1"/>
  <text x="30" y="261" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK70}" letter-spacing="1.1">&gt; CHAIN VERIFIED  ·  6 ATTRIBUTION FIELDS PER MUTATION</text>
  <rect x="424" y="251.5" width="7" height="11" fill="{INK}" class="term-cur"/>
  <text x="{w - 30}" y="261" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK25}" letter-spacing="1.0">WHO · WHAT · WHEN · AUTHORITY · EVIDENCE · FOLLOW-UP</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 03. LIVE SELF-HOSTED GITHUB TELEMETRY PLATE (Upgrade 1)
# ---------------------------------------------------------------------------
def build_live_telemetry() -> str:
    w, h = 1200, 290
    synced = str(TELEMETRY.get("synced_wat", "SYNCED"))
    source = str(TELEMETRY.get("source", "GITHUB API"))
    pub_repos = int(TELEMETRY.get("public_repos", 137))
    total_stars = int(TELEMETRY.get("total_stars", 26))
    orig_repos = int(TELEMETRY.get("original_repos", 9))
    series: list[int] = list(TELEMETRY.get("activity_series", [1] * 24)) or [1] * 24
    languages: list[dict] = list(TELEMETRY.get("languages", []))[:4]

    # Left column KPIs (x=0..250)
    kpis = [
        (f"{pub_repos}", "PUBLIC REPOSITORIES", "GitHub owned & forked"),
        (f"{total_stars:02d}", "REPOSITORY STARS", "Across public repos"),
        (f"{orig_repos:02d}", "ORIGINAL SOURCES", "Non-fork repositories"),
    ]
    kpi_svg = []
    for idx, (val, lbl, sub) in enumerate(kpis):
        y0 = 50 + idx * 76
        if idx > 0:
            kpi_svg.append(f'<line x1="28" y1="{y0}" x2="232" y2="{y0}" stroke="{LINE_SOFT}" stroke-width="1"/>')
        kpi_svg.append(
            f'<text x="32" y="{y0 + 34}" font-family="{esc(FONT_MONO)}" font-size="25" fill="{INK}" letter-spacing="-0.5">{esc(val)}</text>'
            f'<text x="32" y="{y0 + 51}" font-family="{esc(FONT_MONO)}" font-size="8.8" fill="{INK45}" letter-spacing="1.25">{esc(lbl)}</text>'
            f'<text x="32" y="{y0 + 65}" font-family="{esc(FONT_DISPLAY)}" font-size="10.2" fill="{INK25}">{esc(sub)}</text>'
        )

    # Center column waveform (x=250..830, plot area x=284..796, y=94..234)
    px0, px1 = 284.0, 796.0
    py_top, py_bot = 98.0, 234.0
    max_val = max(max(series), 1)
    n = len(series)
    pts = []
    for i, val in enumerate(series):
        x = px0 + (i / max(1, n - 1)) * (px1 - px0)
        y = py_bot - (val / max_val) * (py_bot - py_top)
        pts.append((x, y))

    # Build smooth polyline & area polygon
    poly_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_str = f"{px0:.1f},{py_bot:.1f} " + poly_str + f" {px1:.1f},{py_bot:.1f}"
    path_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    # Approximate total polyline length for stroke-dashoffset animation
    total_len = 0.0
    for i in range(1, len(pts)):
        total_len += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
    total_len = max(120.0, total_len)

    grid_ticks = []
    for g in range(4):
        gy = py_top + g * ((py_bot - py_top) / 3.0)
        grid_ticks.append(f'<line x1="{px0:.1f}" y1="{gy:.1f}" x2="{px1:.1f}" y2="{gy:.1f}" stroke="{LINE_SOFT}" stroke-width="1" stroke-dasharray="2 4"/>')

    # Data nodes on peaks
    dot_svg = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{BG}" stroke="{INK70}" stroke-width="1"/>'
        for (x, y), val in zip(pts, series)
        if val > 0
    )
    last_x, last_y = pts[-1]

    # Right column language bars (x=830..1190)
    lang_svg = []
    bar_max_w = 296.0
    for idx, lang in enumerate(languages):
        ly = 104 + idx * 44
        name = str(lang.get("name", "Other"))
        pct = float(lang.get("pct", 0.0))
        bw = max(6.0, (pct / 100.0) * bar_max_w)
        lang_svg.append(
            f'<text x="860" y="{ly}" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK70}" letter-spacing="0.6">{esc(name)}</text>'
            f'<text x="1156" y="{ly}" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}">{pct:.1f}%</text>'
            f'<rect x="860" y="{ly + 10}" width="{bar_max_w:.1f}" height="4" rx="2" fill="{BG3}"/>'
            f'<rect x="860" y="{ly + 10}" width="{bw:.1f}" height="4" rx="2" fill="{INK if idx == 0 else INK70}" class="lang-bar lb-{idx}"/>'
        )
    lb_delays = "\n".join(f"      .lb-{i} {{ animation-delay: {0.8 + i * 0.18:.2f}s; }}" for i in range(len(languages)))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Live Self-Hosted GitHub Telemetry for jackkalle">
  <defs>
    <style>
      @keyframes drawWave {{
        0% {{ stroke-dashoffset: {total_len:.1f}; }}
        100% {{ stroke-dashoffset: 0; }}
      }}
      @keyframes waveRunner {{
        0% {{ stroke-dashoffset: {total_len + 48:.1f}; opacity: 0.2; }}
        15% {{ opacity: 1; }}
        85% {{ opacity: 1; }}
        100% {{ stroke-dashoffset: 0; opacity: 0.2; }}
      }}
      @keyframes beaconRing {{
        0% {{ r: 3; opacity: 0.9; }}
        100% {{ r: 13; opacity: 0; }}
      }}
      @keyframes barGrow {{
        0% {{ transform: scaleX(0); }}
        100% {{ transform: scaleX(1); }}
      }}
      @keyframes syncBlink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      .wave-base {{ stroke-dasharray: {total_len:.1f}; animation: drawWave 1.6s cubic-bezier(0.16,0.84,0.32,1) 0.6s both; }}
      .wave-pulse {{ stroke-dasharray: 48 {total_len:.1f}; animation: waveRunner 6.5s linear infinite; }}
      .beacon-ring {{ animation: beaconRing 2.6s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .lang-bar {{ transform-box: fill-box; transform-origin: left center; animation: barGrow 1.1s cubic-bezier(0.16,0.84,0.32,1) both; }}
      .sync-dot {{ animation: syncBlink 2.6s ease-in-out infinite; }}
{lb_delays}
      @media (prefers-reduced-motion: reduce) {{
        .wave-base, .wave-pulse, .beacon-ring, .lang-bar, .sync-dot {{ animation: none !important; }}
        .wave-base {{ stroke-dashoffset: 0 !important; }}
        .wave-pulse, .beacon-ring {{ opacity: 0 !important; }}
        .lang-bar {{ transform: none !important; }}
      }}
    </style>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{INK}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{INK}" stop-opacity="0.01"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  <rect x="1" y="1" width="{w - 2}" height="38" fill="{BG2}"/>
  <line x1="0" y1="39" x2="{w}" y2="39" stroke="{LINE_SOFT}" stroke-width="1"/>
  {icon_svg("activity", 20, 12, 15, INK70)}
  <text x="44" y="24" font-family="{esc(FONT_MONO)}" font-size="10.2" fill="{INK70}" letter-spacing="1.4">LIVE GITHUB TELEMETRY  /  @JACKKALLE</text>
  <circle cx="752" cy="20" r="2.8" fill="{INK}" class="sync-dot"/>
  <text x="763" y="24" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.1">SYNCED {esc(synced)}</text>
  <text x="1176" y="24" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK25}" letter-spacing="1.1">{esc(source)}</text>

  <!-- 3 Inset Rounded Bento Telemetry Containers -->
  {bento(10, 44, 240, 236, BG2, gap=6, r=14)}
  {bento(250, 44, 580, 236, BG2, gap=6, r=14)}
  {bento(830, 44, 360, 236, BG2, gap=6, r=14)}

  <!-- Left KPIs -->
  {''.join(kpi_svg)}

  <!-- Center Activity Waveform -->
  <text x="284" y="74" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.4">RECENT REPOSITORY ACTIVITY CADENCE (24 BUCKETS)</text>
  <text x="796" y="74" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}" letter-spacing="1.0">PEAK {max_val}</text>
  {''.join(grid_ticks)}
  <polygon points="{area_str}" fill="url(#areaGrad)"/>
  <path d="{path_d}" fill="none" stroke="{LINE_STRONG}" stroke-width="1.5" class="wave-base"/>
  <path d="{path_d}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" class="wave-pulse"/>
  {dot_svg}
  <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3" fill="{INK}"/>
  <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3" fill="none" stroke="{INK}" stroke-width="1" class="beacon-ring"/>
  <line x1="{px0:.1f}" y1="{py_bot:.1f}" x2="{px1:.1f}" y2="{py_bot:.1f}" stroke="{LINE}" stroke-width="1"/>
  <text x="{px0:.1f}" y="256" font-family="{esc(FONT_MONO)}" font-size="8.8" fill="{INK25}">T-24</text>
  <text x="{(px0 + px1) / 2:.1f}" y="256" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.8" fill="{INK25}">SELF-HOSTED NATIVE GITHUB ACTION</text>
  <text x="{px1:.1f}" y="256" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="8.8" fill="{INK45}">LATEST</text>

  <!-- Right Language Distribution -->
  <text x="860" y="74" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.4">PRIMARY LANGUAGE SHARE</text>
  {''.join(lang_svg)}
  {micro_sig(1162, 263, "JK // TELEMETRY")}
</svg>
"""


# ---------------------------------------------------------------------------
# 04. CLICKABLE ANIMATED REPOSITORY SHOWCASE CARDS (Upgrade 2)
# ---------------------------------------------------------------------------
def build_repo_card(idx: int, repo: dict) -> str:
    w, h = 590, 174
    name = str(repo.get("name", "repository"))
    lang = str(repo.get("language", "Systems"))
    stars = int(repo.get("stars", 0))
    forks = int(repo.get("forks", 0))
    updated = str(repo.get("updated", "ACTIVE"))
    raw_desc = str(repo.get("description") or repo.get("fallback") or "")
    # Clean wrap to 2 lines max (<= 62 chars per line)
    wrapped = textwrap.wrap(raw_desc, width=60)
    line1 = wrapped[0] if wrapped else ""
    line2 = wrapped[1] if len(wrapped) > 1 else ""
    if len(wrapped) > 2:
        line2 = (line2[:57].rstrip(" ,.;") + "...") if len(line2) > 57 else (line2 + "...")

    lang_w = max(56, int(len(lang) * 6.8 + 18))
    delay = idx * 1.8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Repository jackkalle/{esc(name)} — {esc(lang)}">
  <defs>
    <style>
      @keyframes cardSweep_{idx} {{
        0% {{ transform: translateX(-110px); opacity: 0; }}
        15% {{ opacity: 0.9; }}
        85% {{ opacity: 0.9; }}
        100% {{ transform: translateX(610px); opacity: 0; }}
      }}
      @keyframes arrowNudge {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(3px); }}
      }}
      @keyframes repoDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.28; }} }}
      .c-sweep {{ animation: cardSweep_{idx} 8.5s cubic-bezier(0.16,0.84,0.32,1) {delay:.1f}s infinite; }}
      .c-arrow {{ animation: arrowNudge 3.2s ease-in-out {delay:.1f}s infinite; }}
      .c-dot {{ animation: repoDot 2.8s ease-in-out {delay:.1f}s infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .c-sweep, .c-arrow, .c-dot {{ animation: none !important; }}
        .c-sweep {{ opacity: 0 !important; }}
      }}
    </style>
    <clipPath id="rcClip_{idx}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  <g clip-path="url(#rcClip_{idx})">
    <rect x="0" y="3.5" width="96" height="1.4" fill="{INK}" class="c-sweep"/>

    <!-- Top meta row -->
    <circle cx="28" cy="28" r="2.6" fill="{INK}" class="c-dot"/>
    <text x="40" y="31.5" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.2">0{idx + 1}  /  PUBLIC REPOSITORY</text>

    <rect x="{w - lang_w - 24}" y="19" width="{lang_w}" height="19" rx="9.5" fill="{BG2}" stroke="{LINE_STRONG}" stroke-width="0.9"/>
    <text x="{w - lang_w / 2.0 - 24:.1f}" y="31.5" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK70}" letter-spacing="0.8">{esc(lang)}</text>

    <!-- Repo Name -->
    <text x="26" y="66" font-family="{esc(FONT_DISPLAY)}" font-size="19" font-weight="500" fill="{INK}" letter-spacing="-0.3"><tspan fill="{INK45}" font-weight="400">jackkalle / </tspan>{esc(name)}</text>

    <!-- Description -->
    <text x="26" y="92" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK70}">{esc(line1)}</text>
    <text x="26" y="111" font-family="{esc(FONT_DISPLAY)}" font-size="12.5" fill="{INK45}">{esc(line2)}</text>

    <!-- Rounded Footer Bento Strip -->
    {bento(10, 126, w - 20, 40, BG2, gap=4, r=10)}
    <text x="28" y="150" font-family="{esc(FONT_MONO)}" font-size="9.2" fill="{INK45}" letter-spacing="1.0">STARS {stars:02d}  ·  FORKS {forks:02d}  ·  UPDATED {esc(updated)}</text>
    <g class="c-arrow">
      <text x="{w - 28}" y="150" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.2" fill="{INK}" letter-spacing="1.1">OPEN REPO -&gt;</text>
    </g>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 05. FIVE DEDICATED ANIMATED SYSTEM WIREFRAME BLUEPRINTS (Upgrade 3B)
# ---------------------------------------------------------------------------
def build_sys_wireframe(
    slug: str,
    header_left: str,
    header_right: str,
    left_nodes: list[str],
    stages: list[tuple[str, str, str, bool]],
    radar_mode: bool = False,
) -> str:
    w, h = 1200, 232
    left_svg = []
    n_left = len(left_nodes)
    slot_h = 30
    gap_y = 10
    total_h = n_left * slot_h + (n_left - 1) * gap_y
    start_y = 40 + (h - 40 - total_h) / 2.0

    bus_x = 246.0
    mid_y = 40 + (h - 40) / 2.0
    for idx, lbl in enumerate(left_nodes):
        y0 = start_y + idx * (slot_h + gap_y)
        cy = y0 + slot_h / 2.0
        radar_el = ""
        if radar_mode:
            radar_el = (
                f'<circle cx="52" cy="{cy:.1f}" r="2.5" fill="{INK}"/>'
                f'<circle cx="52" cy="{cy:.1f}" r="3" fill="none" stroke="{INK}" stroke-width="1" class="rad-ring rr-{idx}"/>'
            )
            txt_x = 68
        else:
            txt_x = 46
        left_svg.append(
            f'<rect x="32" y="{y0:.1f}" width="188" height="{slot_h}" rx="2" fill="{BG2}" stroke="{LINE}" stroke-width="1"/>'
            f"{radar_el}"
            f'<text x="{txt_x}" y="{cy + 3.5:.1f}" font-family="{esc(FONT_MONO)}" font-size="9.2" fill="{INK70}" letter-spacing="1.0">{esc(lbl)}</text>'
            f'<line x1="220" y1="{cy:.1f}" x2="{bus_x:.1f}" y2="{cy:.1f}" stroke="{LINE}" stroke-width="1"/>'
            f'<line x1="220" y1="{cy:.1f}" x2="{bus_x:.1f}" y2="{cy:.1f}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="5 22" class="pkt-in pi-{idx}"/>'
        )
    y_first = start_y + slot_h / 2.0
    y_last = start_y + (n_left - 1) * (slot_h + gap_y) + slot_h / 2.0
    bus_svg = (
        f'<line x1="{bus_x:.1f}" y1="{y_first:.1f}" x2="{bus_x:.1f}" y2="{y_last:.1f}" stroke="{LINE_STRONG}" stroke-width="1"/>'
        + animated_arrow_h(bus_x, 282.0, mid_y, "pkt-h")
    )

    # Distribute 4 stages cleanly across x=282..1168 (width=886)
    n_stages = len(stages)
    gap_x = 28.0
    box_w = (886.0 - gap_x * (n_stages - 1)) / n_stages
    box_h = 84.0
    box_y = mid_y - box_h / 2.0

    stage_svg = []
    for idx, (code, title, sub, emph) in enumerate(stages):
        bx = 282.0 + idx * (box_w + gap_x)
        stage_svg.append(wire_box(bx, box_y, box_w, box_h, code, title, sub, emphasis=emph, cls=f"st-bar sb-{idx}"))
        if idx < n_stages - 1:
            stage_svg.append(animated_arrow_h(bx + box_w, bx + box_w + gap_x, mid_y, f"pkt-h ph-{idx}"))

    delays = "\n".join(
        f"      .sb-{i} {{ animation-delay: {i * 1.8:.1f}s; }}\n      .ph-{i} {{ animation-delay: {i * 0.5:.1f}s; }}"
        for i in range(n_stages)
    )
    in_delays = "\n".join(
        f"      .pi-{i} {{ animation-delay: {i * 0.45:.2f}s; }}\n      .rr-{i} {{ animation-delay: {i * 0.8:.1f}s; }}"
        for i in range(n_left)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(header_left)}">
  <defs>
    <style>
      @keyframes pktFlow_{slug} {{
        0% {{ stroke-dashoffset: 32; opacity: 0.25; }}
        50% {{ opacity: 1; }}
        100% {{ stroke-dashoffset: 0; opacity: 0.25; }}
      }}
      @keyframes stagePulse_{slug} {{
        0%, 100% {{ opacity: 0.1; }}
        12%, 28% {{ opacity: 0.95; }}
        42% {{ opacity: 0.1; }}
      }}
      @keyframes radarRipple_{slug} {{
        0% {{ r: 3; opacity: 0.9; }}
        100% {{ r: 12; opacity: 0; }}
      }}
      .pkt-h, .pkt-in {{ animation: pktFlow_{slug} 2.6s linear infinite; }}
      .st-bar {{ animation: stagePulse_{slug} 7.2s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .rad-ring {{ animation: radarRipple_{slug} 2.4s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
{delays}
{in_delays}
      @media (prefers-reduced-motion: reduce) {{
        .pkt-h, .pkt-in, .st-bar, .rad-ring {{ animation: none !important; }}
        .pkt-h, .pkt-in, .rad-ring {{ opacity: 0 !important; }}
        .st-bar {{ opacity: 0.35 !important; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  <rect x="1" y="1" width="{w - 2}" height="38" fill="{BG2}"/>
  <line x1="0" y1="39" x2="{w}" y2="39" stroke="{LINE_SOFT}" stroke-width="1"/>
  <text x="32" y="24" font-family="{esc(FONT_MONO)}" font-size="10.2" fill="{INK70}" letter-spacing="1.4">{esc(header_left)}</text>
  <text x="{w - 32}" y="24" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.1">{esc(header_right)}</text>
  {crosshair(20, 52, 10, INK45, 0.5)}
  {crosshair(w - 20, 52, 10, INK45, 0.5)}
  {''.join(left_svg)}
  {bus_svg}
  {''.join(stage_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# 06. EXISTING CORE SECTION PLATES (TOPLINES, CAPABILITIES, SOLUTIONS, ETC.)
# ---------------------------------------------------------------------------
def build_topline(icon_name: str, left_label: str, right_ref: str, slug: str, duration: float = 9.5) -> str:
    w, h = 1200, 40
    left_end = 44 + len(left_label) * 7.8 + 18
    right_start = w - 20 - len(right_ref) * 7.8 - 18
    span = max(80.0, right_start - left_end)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(left_label)} {esc(right_ref)}">
  <defs>
    <style>
      @keyframes ruleScan_{slug} {{
        0% {{ transform: translateX(0px); opacity: 0; }}
        12% {{ opacity: 0.85; }}
        88% {{ opacity: 0.85; }}
        100% {{ transform: translateX({span - 44:.1f}px); opacity: 0; }}
      }}
      .scan-{slug} {{ animation: ruleScan_{slug} {duration:.1f}s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .scan-{slug} {{ animation: none !important; opacity: 0; }}
      }}
    </style>
    <clipPath id="clip_{slug}">
      <rect x="{left_end:.1f}" y="16" width="{span:.1f}" height="8"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE_SOFT}" stroke-width="1"/>
  {icon_svg(icon_name, 16, 12, 15, INK45)}
  <text x="40" y="23.5" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK45}" letter-spacing="1.4">{esc(left_label)}</text>
  <line x1="{left_end:.1f}" y1="20" x2="{right_start:.1f}" y2="20" stroke="{LINE}" stroke-width="1"/>
  <g clip-path="url(#clip_{slug})">
    <rect x="{left_end:.1f}" y="19.25" width="44" height="1.5" fill="{INK}" class="scan-{slug}"/>
  </g>
  <text x="{w - 18}" y="23.5" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK45}" letter-spacing="1.2">{esc(right_ref)}</text>
</svg>
"""


def build_capabilities_grid() -> str:
    w, h = 1200, 384
    items = [
        ("scale", "01.1", "01 / ACCOUNTABILITY", "Operational Accountability",
         "Move from informal handoffs to structured", "workflows, role hierarchies, approval trails,", "and evidence-backed management oversight."),
        ("branch", "01.2", "02 / AUTOMATION", "Enterprise Automation",
         "Connect finance, inventory, POS, assets, and", "staff workflows. Examine controls and failure", "points first, then automate with governance."),
        ("shield", "01.3", "03 / SECURITY", "Security-First Engineering",
         "Threat modelling, least-privilege IAM, API", "hardening, secrets management, and recovery", "planning built in as architectural defaults."),
        ("file", "01.4", "04 / FORENSICS", "Digital Forensics & Integrity",
         "Evidence-aware timelines, hash integrity,", "chain-of-custody records, and cross-system", "correlation built for lawful review."),
        ("layers", "01.5", "05 / ARCHITECTURE", "Systems & Infrastructure",
         "Maintainable backend architecture, data", "modelling, APIs, cloud delivery, CI/CD, and", "observable production operations."),
        ("database", "01.6", "06 / PRACTICAL AI", "Governed AI Workflows",
         "Document extraction, anomaly triage, and", "knowledge retrieval engineered with human", "oversight, testing, and clear accountability."),
    ]
    cells = []
    for idx, (ico, ref, ey, title, d1, d2, d3) in enumerate(items):
        col, row = idx % 3, idx // 3
        x0, y0 = col * 400, row * 192
        fill = BG if ((row + col) % 2 == 0) else BG2
        cells.append(bento(x0, y0, 400, 192))
        cells.append(f'<rect x="{x0 + 26}" y="{y0 + 5.25}" width="44" height="1.5" rx="0.75" fill="{INK}" class="cap-bar cb-{idx}"/>')
        cells.append(icon_svg(ico, x0 + 26, y0 + 24, 17, INK70))
        cells.append(
            f'<circle cx="{x0 + 368}" cy="{y0 + 32}" r="2.5" fill="{INK}" class="cap-dot cd-{idx}"/>'
            f'<text x="{x0 + 356}" y="{y0 + 35.5}" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK25}" letter-spacing="0.9">{esc(ref)}</text>'
            f'<text x="{x0 + 52}" y="{y0 + 36}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.3">{esc(ey)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 74}" font-family="{esc(FONT_DISPLAY)}" font-size="17.5" font-weight="500" fill="{INK}" letter-spacing="-0.25">{esc(title)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 104}" font-family="{esc(FONT_DISPLAY)}" font-size="13" fill="{INK45}">{esc(d1)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 125}" font-family="{esc(FONT_DISPLAY)}" font-size="13" fill="{INK45}">{esc(d2)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 146}" font-family="{esc(FONT_DISPLAY)}" font-size="13" fill="{INK45}">{esc(d3)}</text>'
        )
    delays = "\n".join(f"      .cb-{i}, .cd-{i} {{ animation-delay: {i * 2.0:.1f}s; }}" for i in range(6))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Six Core Practice Pillars">
  <defs>
    <style>
      @keyframes cellPulse {{
        0%, 100% {{ opacity: 0.08; }}
        8%, 18% {{ opacity: 0.85; }}
        28% {{ opacity: 0.08; }}
      }}
      .cap-bar, .cap-dot {{ animation: cellPulse 12s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .cap-bar, .cap-dot {{ animation: none !important; opacity: 0.25; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {''.join(cells)}
  {crosshair(400, 192, 8, INK45, 0.7)}
  {crosshair(800, 192, 8, INK45, 0.7)}
</svg>
"""


def build_solutions_blueprint() -> str:
    w, h = 1200, 350
    cards = [
        ("02.1", "ACTIVE DELIVERY", "Enterprise Ops", "& Automation", "POS · Bakery · Retail", "Hospitality · Studio", "Inventory & Dashboards", True),
        ("02.2", "DIRECTION", "Mop Marine", "Operations Suite", "Oil & Gas · Maritime", "Mining · Commodities", "Procurement · HSE · HR", False),
        ("02.3", "INITIATIVE", "MedSynse", "Digital Health", "Medical Service Access", "Privacy-Conscious Data", "Web & Mobile Workflows", False),
        ("02.4", "INITIATIVE", "NAFDAS", "Safety Systems", "Fire Detection & Alarm", "Telemetry & Monitoring", "Clear Incident Response", False),
        ("02.5", "RESEARCH", "Forensics, Intel", "& Audit Design", "Identity & Risk Graphs", "Case & Financial Audit", "Lawful Human Oversight", False),
    ]
    card_w, gap, start_x, card_y, card_h = 220, 13, 24, 58, 172
    svg_cards, connectors = [], []
    for idx, (ref, status, t1, t2, s1, s2, s3, highlight) in enumerate(cards):
        x0 = start_x + idx * (card_w + gap)
        cx = x0 + card_w / 2.0
        fill = BG3 if highlight else BG2
        stroke = LINE_STRONG if highlight else LINE
        pill_fill = INK if highlight else BG
        pill_text = BG if highlight else INK70
        pill_w = max(72, int(len(status) * 6.5 + 16))
        svg_cards.append(
            f"<g>"
            f'<rect x="{x0}" y="{card_y}" width="{card_w}" height="{card_h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
            f'<text x="{x0 + 16}" y="{card_y + 24}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.0">{esc(ref)}</text>'
            f'<rect x="{x0 + card_w - pill_w - 14}" y="{card_y + 12}" width="{pill_w}" height="18" rx="9" fill="{pill_fill}" stroke="{LINE_STRONG}" stroke-width="0.8"/>'
            f'<text x="{x0 + card_w - pill_w / 2.0 - 14:.1f}" y="{card_y + 24}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8" fill="{pill_text}" letter-spacing="0.9">{esc(status)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 62}" font-family="{esc(FONT_DISPLAY)}" font-size="16" font-weight="500" fill="{INK}" letter-spacing="-0.2">{esc(t1)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 82}" font-family="{esc(FONT_DISPLAY)}" font-size="16" font-weight="400" fill="{INK70}" letter-spacing="-0.2">{esc(t2)}</text>'
            f'<line x1="{x0 + 16}" y1="{card_y + 98}" x2="{x0 + card_w - 16}" y2="{card_y + 98}" stroke="{LINE_SOFT}" stroke-width="1"/>'
            f'<text x="{x0 + 16}" y="{card_y + 118}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}">- {esc(s1)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 136}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}">- {esc(s2)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 154}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}">- {esc(s3)}</text>'
            f"</g>"
        )
        connectors.append(
            f'<line x1="{cx:.1f}" y1="{card_y + card_h}" x2="{cx:.1f}" y2="274" stroke="{LINE}" stroke-width="1"/>'
            f'<line x1="{cx:.1f}" y1="{card_y + card_h}" x2="{cx:.1f}" y2="274" stroke="{INK}" stroke-width="1.2" stroke-dasharray="6 38" class="bus-trace bt-{idx}"/>'
            f'<circle cx="{cx:.1f}" cy="274" r="2.5" fill="{INK}" class="bus-node bn-{idx}"/>'
        )
    delays = "\n".join(f"      .bt-{i}, .bn-{i} {{ animation-delay: {i * 0.7:.1f}s; }}" for i in range(5))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Selected Work and Solution Architecture connected to the Governance and Evidence Spine">
  <defs>
    <style>
      @keyframes traceDown {{
        0% {{ stroke-dashoffset: 44; opacity: 0.2; }}
        45% {{ opacity: 0.95; }}
        100% {{ stroke-dashoffset: 0; opacity: 0.2; }}
      }}
      @keyframes nodeBlink {{ 0%, 100% {{ opacity: 0.25; }} 50% {{ opacity: 1; }} }}
      @keyframes spinePulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      .bus-trace {{ animation: traceDown 3.5s linear infinite; }}
      .bus-node {{ animation: nodeBlink 3.5s ease-in-out infinite; }}
      .spine-dot {{ animation: spinePulse 2.6s ease-in-out infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .bus-trace, .bus-node, .spine-dot {{ animation: none !important; }}
        .bus-trace {{ opacity: 0; }}
        .bus-node {{ opacity: 0.5; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  <rect x="1" y="1" width="{w - 2}" height="38" fill="{BG2}"/>
  <line x1="0" y1="39" x2="{w}" y2="39" stroke="{LINE_SOFT}" stroke-width="1"/>
  <text x="24" y="24" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK70}" letter-spacing="1.4">02.1-02.5  /  SOLUTION ARCHITECTURE &amp; RESEARCH DIRECTIONS</text>
  <text x="{w - 24}" y="24" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.1">STATUS ACCURATELY LABELLED PER REPOSITORY</text>
  {crosshair(20, 50)}
  {crosshair(w - 20, 50)}
  {''.join(svg_cards)}
  {''.join(connectors)}
  <rect x="24" y="274" width="1152" height="52" rx="2" fill="{BG2}" stroke="{LINE_STRONG}" stroke-width="1"/>
  <circle cx="44" cy="300" r="3" fill="{INK}" class="spine-dot"/>
  <text x="58" y="304" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK}" letter-spacing="1.4">SHARED GOVERNANCE &amp; EVIDENCE SPINE</text>
  <text x="1156" y="304" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.05">INITIATOR · CHANGE DELTA · TIMESTAMP · AUTHORITY · EVIDENCE · FOLLOW-UP</text>
</svg>
"""


def build_principles_matrix() -> str:
    w, h = 1200, 288
    principles = [
        ("01", "Accountability by Design", "Every critical action carries an", "owner, timestamp, and context."),
        ("02", "Security by Design", "Threats, trust boundaries, and", "failure modes set from day one."),
        ("03", "Least Privilege", "Users and services receive only", "the scope required to operate."),
        ("04", "Evidence Integrity", "Tamper resistance is engineered", "and verified, never assumed."),
        ("05", "Automation with Control", "Validation, exception paths, and", "human override stay built in."),
        ("06", "Privacy & Data Ethics", "Collect only what is necessary", "with defined retention limits."),
        ("07", "Resilience & Recovery", "Observable, recoverable, and", "supportable past demo stage."),
        ("08", "Measurable Outcomes", "Judged by latency, error rates,", "reconciliation, and uptime."),
    ]
    cells = []
    for idx, (num, title, d1, d2) in enumerate(principles):
        col, row = idx % 4, idx // 4
        x0, y0 = col * 300, row * 144
        fill = BG if ((row + col) % 2 == 0) else BG2
        cells.append(bento(x0, y0, 300, 144))
        cells.append(
            f'<circle cx="{x0 + 44}" cy="{y0 + 38}" r="18" fill="{BG}" stroke="{LINE_STRONG}" stroke-width="1"/>'
            f'<circle cx="{x0 + 44}" cy="{y0 + 38}" r="18" fill="none" stroke="{INK}" stroke-width="1.5" class="ring-hi rh-{idx}"/>'
            f'<text x="{x0 + 44}" y="{y0 + 42}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK70}" letter-spacing="0.6">{num}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 82}" font-family="{esc(FONT_DISPLAY)}" font-size="15" font-weight="500" fill="{INK}" letter-spacing="-0.2">{esc(title)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 104}" font-family="{esc(FONT_DISPLAY)}" font-size="12" fill="{INK45}">{esc(d1)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 122}" font-family="{esc(FONT_DISPLAY)}" font-size="12" fill="{INK45}">{esc(d2)}</text>'
        )
    delays = "\n".join(f"      .rh-{i} {{ animation-delay: {i * 2.0:.1f}s; }}" for i in range(8))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Eight Engineering Principles">
  <defs>
    <style>
      @keyframes ringCycle {{ 0%, 100% {{ opacity: 0; }} 6%, 14% {{ opacity: 1; }} 22% {{ opacity: 0; }} }}
      .ring-hi {{ animation: ringCycle 16s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .ring-hi {{ animation: none !important; opacity: 0; }}
        .rh-0 {{ opacity: 0.9; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {''.join(cells)}
  {crosshair(300, 144, 8, INK45, 0.6)}
  {crosshair(600, 144, 8, INK45, 0.6)}
  {crosshair(900, 144, 8, INK45, 0.6)}
</svg>
"""


def build_delivery_flow() -> str:
    w, h = 1200, 184
    steps = [
        ("01", "Understand", "Environment", "Stakeholders & flows"),
        ("02", "Identify", "Control Gaps", "Risks & handoffs"),
        ("03", "Define", "Architecture", "Models & boundaries"),
        ("04", "Engineer", "Solution", "App, API & infra"),
        ("05", "Validate", "& Secure", "Permissions & stress"),
        ("06", "Deploy", "& Observe", "Backups & telemetry"),
        ("07", "Improve", "Continuously", "Evidence-led updates"),
    ]
    margin, track_y = 36, 66
    usable = w - margin * 2
    step_w = usable / len(steps)
    items = []
    for idx, (num, l1, l2, sub) in enumerate(steps):
        x0 = margin + idx * step_w
        x1 = x0 + step_w - 16
        items.append(f'<line x1="{x0:.1f}" y1="{track_y}" x2="{x1:.1f}" y2="{track_y}" stroke="{LINE_STRONG}" stroke-width="1"/>')
        if idx < len(steps) - 1:
            ax = x1 - 4
            items.append(
                f'<path d="M {ax - 4:.1f},{track_y - 4} L {ax + 1:.1f},{track_y} L {ax - 4:.1f},{track_y + 4}" fill="none" stroke="{INK45}" stroke-width="1"/>'
            )
        items.append(
            f'<text x="{x0:.1f}" y="{track_y + 24}" font-family="{esc(FONT_MONO)}" font-size="11" fill="{INK45}" letter-spacing="0.8" class="step-idx si-{idx}">{num}</text>'
            f'<text x="{x0:.1f}" y="{track_y + 50}" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" font-weight="500" fill="{INK}">{esc(l1)}</text>'
            f'<text x="{x0:.1f}" y="{track_y + 68}" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" font-weight="400" fill="{INK70}">{esc(l2)}</text>'
            f'<text x="{x0:.1f}" y="{track_y + 92}" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}">{esc(sub)}</text>'
        )
    delays = "\n".join(f"      .si-{i} {{ animation-delay: {i * 1.5:.2f}s; }}" for i in range(len(steps)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Seven-Stage Project Delivery Approach">
  <defs>
    <style>
      @keyframes flowBeam {{
        0% {{ transform: translateX(0px); opacity: 0; }}
        6% {{ opacity: 0.95; }}
        92% {{ opacity: 0.95; }}
        100% {{ transform: translateX({usable - 32:.1f}px); opacity: 0; }}
      }}
      @keyframes stepLit {{ 0%, 100% {{ fill: {INK45}; }} 8%, 16% {{ fill: {INK}; }} 26% {{ fill: {INK45}; }} }}
      .track-beam {{ animation: flowBeam 10.5s linear infinite; }}
      .step-idx {{ animation: stepLit 10.5s ease-in-out infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .track-beam, .step-idx {{ animation: none !important; }}
        .track-beam {{ opacity: 0; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG2}" stroke="{LINE}" stroke-width="1"/>
  <text x="36" y="32" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK45}" letter-spacing="1.6">HOW I APPROACH A PROJECT</text>
  <text x="{w - 36}" y="32" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK25}" letter-spacing="1.2">04.1 - 04.7  ·  SEVEN GOVERNED STAGES</text>
  {''.join(items)}
  <rect x="{margin}" y="{track_y - 1}" width="32" height="2" fill="{INK}" class="track-beam"/>
</svg>
"""


def build_tech_ledger() -> str:
    w, h = 1200, 232
    columns = [
        ("01 / LANGUAGES", ["PHP", "JavaScript", "TypeScript", "Python", "SQL", "HTML", "CSS"]),
        ("02 / FRAMEWORKS", ["Laravel", "CodeIgniter", "React", "Vite", "Node.js", "Flutter", "Tailwind CSS", "WordPress"]),
        ("03 / DATA & BACKEND", ["MySQL", "PostgreSQL", "Supabase", "Neon", "Prisma", "REST APIs"]),
        ("04 / INFRASTRUCTURE", ["Linux", "Cloudflare", "Cloud Hosting", "Git & GitHub", "CI/CD", "Monitoring"]),
    ]
    col_svg, col_w = [], 300
    for c_idx, (heading, items) in enumerate(columns):
        x0 = c_idx * col_w
        col_svg.append(bento(x0, 0, 300, 188))
        col_svg.append(
            f'<rect x="{x0 + 24}" y="5.25" width="40" height="1.5" rx="0.75" fill="{INK}" class="col-bar tk-{c_idx}"/>'
            f'<circle cx="{x0 + 274}" cy="31" r="2.2" fill="{INK}" class="col-dot tk-{c_idx}"/>'
            f'<text x="{x0 + 24}" y="35" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.3">{esc(heading)}</text>'
            f'<line x1="{x0 + 24}" y1="47" x2="{x0 + col_w - 24}" y2="47" stroke="{LINE_SOFT}" stroke-width="1"/>'
        )
        cursor_x, cursor_y, max_x = x0 + 24, 64, x0 + col_w - 20
        for item in items:
            chip_w = max(50, int(len(item) * 6.9 + 20))
            if cursor_x + chip_w > max_x:
                cursor_x = x0 + 24
                cursor_y += 34
            col_svg.append(
                f'<rect x="{cursor_x}" y="{cursor_y}" width="{chip_w}" height="25" rx="12.5" fill="{BG2}" stroke="{LINE}" stroke-width="1"/>'
                f'<text x="{cursor_x + chip_w / 2:.1f}" y="{cursor_y + 16}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK70}">{esc(item)}</text>'
            )
            cursor_x += chip_w + 7
    delays = "\n".join(f"      .tk-{i} {{ animation-delay: {i * 2.5:.1f}s; }}" for i in range(4))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Working Technology Toolkit">
  <defs>
    <style>
      @keyframes colCycle {{ 0%, 100% {{ opacity: 0.1; }} 10%, 24% {{ opacity: 0.9; }} 36% {{ opacity: 0.1; }} }}
      .col-bar, .col-dot {{ animation: colCycle 10s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .col-bar, .col-dot {{ animation: none !important; opacity: 0.25; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {''.join(col_svg)}
  {bento(0, 188, w, 44, BG3)}
  <text x="24" y="213.5" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.2">WORKING TOOLKIT / SELECTED BY PROJECT REQUIREMENTS, TEAM CAPABILITY, AND MAINTAINABILITY</text>
  <text x="{w - 24}" y="213.5" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK25}" letter-spacing="1.0">05.1 - 05.4</text>
</svg>
"""


def build_roadmap_2027() -> str:
    w, h = 1200, 322
    questions = [
        ("Q1", "Who is responsible?"),
        ("Q2", "What is happening?"),
        ("Q3", "Can it be verified?"),
        ("Q4", "Is access controlled?"),
        ("Q5", "What when it fails?"),
    ]
    q_svg = []
    for idx, (code, q) in enumerate(questions):
        x0 = idx * 240
        if idx > 0:
            q_svg.append(f'<line x1="{x0}" y1="20" x2="{x0}" y2="62" stroke="{LINE}" stroke-width="1"/>')
        q_svg.append(
            f'<rect x="{x0 + 22}" y="5.25" width="40" height="1.5" rx="0.75" fill="{INK}" class="q-hi qh-{idx}"/>'
            f'<text x="{x0 + 22}" y="32" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.2">{code} · CONTROL GATE</text>'
            f'<text x="{x0 + 22}" y="58" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" font-weight="500" fill="{INK}">{esc(q)}</text>'
        )
    tracks = [
        ("01", "Accountability Infrastructure", "Traceable approvals & action ownership"),
        ("02", "Enterprise Automation", "Integrated ops reducing manual drag"),
        ("03", "Security-First Platforms", "Realistic threat & recovery defaults"),
        ("04", "Forensic Readiness", "Evidence preservation & event timelines"),
        ("05", "Practical Governed AI", "Productivity with human accountability"),
        ("06", "Institutional Technology", "Dependable systems for public trust"),
        ("07", "Technical Documentation", "Clear ADRs, threat models & guides"),
        ("08", "Nigeria-Focused Engineering", "Local capacity & digital sovereignty"),
    ]
    t_svg = []
    for idx, (num, title, sub) in enumerate(tracks):
        col, row = idx % 4, idx // 4
        x0, y0 = col * 300, 82 + row * 120
        fill = BG if ((row + col) % 2 == 0) else BG2
        t_svg.append(bento(x0, y0, 300, 120))
        t_svg.append(
            f'<circle cx="{x0 + 276}" cy="{y0 + 28}" r="2.2" fill="{INK}" class="tr-dot td-{idx}"/>'
            f'<text x="{x0 + 24}" y="{y0 + 32}" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.1">2027 / {num}</text>'
            f'<text x="{x0 + 24}" y="{y0 + 64}" font-family="{esc(FONT_DISPLAY)}" font-size="15.5" font-weight="500" fill="{INK}" letter-spacing="-0.2">{esc(title)}</text>'
            f'<text x="{x0 + 24}" y="{y0 + 88}" font-family="{esc(FONT_DISPLAY)}" font-size="12" fill="{INK45}">{esc(sub)}</text>'
        )
    q_delays = "\n".join(f"      .qh-{i} {{ animation-delay: {i * 2.0:.1f}s; }}" for i in range(5))
    t_delays = "\n".join(f"      .td-{i} {{ animation-delay: {i * 1.5:.1f}s; }}" for i in range(8))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Five Engineering Control Questions and Eight 2027 Direction Tracks">
  <defs>
    <style>
      @keyframes qScan {{ 0%, 100% {{ opacity: 0.08; }} 8%, 18% {{ opacity: 0.95; }} 28% {{ opacity: 0.08; }} }}
      @keyframes trackDot {{ 0%, 100% {{ opacity: 0.15; }} 10%, 20% {{ opacity: 0.95; }} 30% {{ opacity: 0.15; }} }}
      .q-hi {{ animation: qScan 10s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .tr-dot {{ animation: trackDot 12s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
{q_delays}
{t_delays}
      @media (prefers-reduced-motion: reduce) {{
        .q-hi, .tr-dot {{ animation: none !important; opacity: 0.25; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {bento(0, 0, w, 82, BG3)}
  {''.join(q_svg)}
  {''.join(t_svg)}
  {crosshair(300, 202, 8, INK45, 0.6)}
  {crosshair(600, 202, 8, INK45, 0.6)}
  {crosshair(900, 202, 8, INK45, 0.6)}
</svg>
"""


def build_footer_colophon() -> str:
    w, h = 1200, 256
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Jackson Kalle Colophon — Engineering trust, accountability, and operational control">
  <defs>
    <style>
      @keyframes spinFooterSeal {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinFooterRev {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes colophonDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes sigDraw {{ 0% {{ stroke-dashoffset: 168; }} 100% {{ stroke-dashoffset: 0; }} }}
      .seal-spin {{ animation: spinFooterSeal 34s linear infinite; }}
      .seal-reticle {{ animation: spinFooterRev 48s linear infinite; }}
      .col-live {{ animation: colophonDot 2.6s ease-in-out infinite; }}
      .sig-draw {{ stroke-dasharray: 168; animation: sigDraw 1.4s cubic-bezier(0.16,1,0.3,1) 1.2s both; }}
      @media (prefers-reduced-motion: reduce) {{
        .seal-spin, .seal-reticle, .col-live, .sig-draw {{ animation: none !important; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {crosshair(22, 22)}
  {crosshair(w - 22, 22)}
  {crosshair(22, h - 22)}
  {crosshair(w - 22, h - 22)}
  <text x="44" y="48" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.8">COLOPHON  ·  JACKSON KALLE  ·  KALLE LLC  ·  FEDERAL REPUBLIC OF NIGERIA</text>
  <text x="44" y="102" font-family="{esc(FONT_DISPLAY)}" font-size="38" font-weight="500" fill="{INK}" letter-spacing="-1.2">Engineering trust, <tspan fill="{INK45}">accountability &amp; control.</tspan></text>
  <text x="44" y="138" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" fill="{INK70}">I build systems that make operations visible, responsibility traceable, and technology dependable.</text>
  <line x1="44" y1="168" x2="940" y2="168" stroke="{LINE_SOFT}" stroke-width="1"/>
  <circle cx="48" cy="190" r="2.8" fill="{INK}" class="col-live"/>
  <text x="60" y="194" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.15">WORK@KALLE.LLC  ·  KALLE.LLC  ·  GITHUB.COM/JACKKALLE  ·  ZERO THIRD-PARTY ASSETS</text>
  <line x1="44" y1="212" x2="940" y2="212" stroke="{LINE_SOFT}" stroke-width="1"/>
  {monogram(44, 221, 22)}
  <text x="78" y="236" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK70}" letter-spacing="1.3">SIGNED  /  JACKSON KALLE  ·  SYSTEMS ARCHITECT</text>
  <text x="940" y="236" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.3">SIG 4B41-4C4C-45 · 2027</text>
  <line x1="772" y1="243" x2="940" y2="243" stroke="{INK}" stroke-width="1" class="sig-draw"/>
{seal_group(
    cx=1086,
    cy=128,
    outer_r=58,
    inner_r=45,
    text_r=50.5,
    ring_text="KALLE LLC · GOVERNANCE · ARCHITECTURE · ",
    center_top="2027",
    center_bottom="KALLE LLC",
    path_id="footerSealPath",
    font_size=7.4,
    letter_spacing=2.2,
)}
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, str] = {
        "hero-masthead.svg": build_hero_masthead(),
        "chip-website.svg": build_link_chip("globe", "kalle.llc", "web", 0.6),
        "chip-github.svg": build_link_chip("github", "github.com/jackkalle", "gh", 2.2),
        "chip-email.svg": build_link_chip("mail", "work@kalle.llc", "mail", 3.8),
        "audit-stream.svg": build_audit_stream(),
        "topline-01-practice.svg": build_topline("shield", "PART I / CAPABILITIES & PRACTICE", "01.1 - 01.6", "p1", 9.0),
        "capabilities-grid.svg": build_capabilities_grid(),
        "topline-02-solutions.svg": build_topline("layers", "PART II / SELECTED WORK & SOLUTIONS", "02.1 - 02.5", "p2", 9.5),
        "portfolio-bento.svg": build_portfolio_bento(),
        "solutions-blueprint.svg": build_solutions_blueprint(),
        "sys-enterprise-ops.svg": build_sys_wireframe(
            "eops",
            "02.1  /  ENTERPRISE OPERATIONS & AUTOMATION BLUEPRINT",
            "ACTIVE DELIVERY  ·  POS · ERP · LEDGER",
            ["POS & RETAIL", "BAKERY & STOCK", "HOSPITALITY", "ASSETS & STAFF"],
            [
                ("01 · CORE", "Control Engine", "Policy · Roles · State", True),
                ("02 · FINANCE", "Reconciliation", "Sales · Cost · Stock", False),
                ("03 · GUARD", "Variance Traps", "Shrinkage · Overrides", False),
                ("04 · RECORD", "Ops Dashboard", "Alerts · Audit Log", True),
            ],
        ),
        "sys-mop-marine.svg": build_sys_wireframe(
            "mop",
            "02.2  /  MOP MARINE OPERATIONS SUITE BLUEPRINT",
            "PLATFORM DIRECTION  ·  MARITIME · ENERGY · HSE",
            ["OIL & GAS", "MARITIME FLEET", "MINING & ASSETS", "COMMODITIES"],
            [
                ("01 · INGEST", "Operations Bus", "Field · Depot · Vessel", False),
                ("02 · WORKFLOW", "Supply & HSE", "Procurement · HR · PM", True),
                ("03 · CONTROL", "Approval Gates", "Authority · Limits", False),
                ("04 · LEDGER", "Traceable Ops", "Compliance · Reports", True),
            ],
        ),
        "sys-medsynse.svg": build_sys_wireframe(
            "med",
            "02.3  /  MEDSYNSE DIGITAL HEALTH BLUEPRINT",
            "INITIATIVE  ·  ACCESS · PRIVACY · WORKFLOWS",
            ["PATIENT MOBILE", "PATIENT WEB", "CLINICIAN APP"],
            [
                ("01 · GATE", "Privacy & Consent", "Least-Priv · Scoped", True),
                ("02 · CARE", "Clinical Engine", "Booking · Triage", False),
                ("03 · API", "Service Layer", "Audit · Validation", False),
                ("04 · VAULT", "Health Records", "Encrypted · Retained", True),
            ],
        ),
        "sys-nafdas.svg": build_sys_wireframe(
            "nafdas",
            "02.4  /  NAFDAS FIRE DETECTION & SAFETY BLUEPRINT",
            "INITIATIVE  ·  TELEMETRY · SAFETY · RESPONSE",
            ["SMOKE SENSORS", "THERMAL NODES", "ALARM PANELS"],
            [
                ("01 · EDGE", "Telemetry Bus", "Live Signal · Heartbeat", False),
                ("02 · DETECT", "Alert Engine", "Threshold · Correlate", True),
                ("03 · DISPATCH", "Escalation", "Site · Ops · Safety", False),
                ("04 · LOG", "Incident Record", "Timeline · Verification", True),
            ],
            radar_mode=True,
        ),
        "sys-forensics-research.svg": build_sys_wireframe(
            "for",
            "02.5  /  FORENSICS, INTELLIGENCE & AUDIT RESEARCH BLUEPRINT",
            "RESEARCH  ·  LAWFUL BASIS · HUMAN OVERSIGHT",
            ["IDENTITY SIGNALS", "INCIDENT LOGS", "FINANCIAL FLOWS"],
            [
                ("01 · GRAPH", "Correlation Core", "Linkage · Anomaly", False),
                ("02 · CHECK", "Human Review", "Mandatory Oversight", True),
                ("03 · POLICY", "Legal Boundary", "Privacy · Retention", False),
                ("04 · PROOF", "Evidence Store", "Hash · Chain of Custody", True),
            ],
        ),
        "live-telemetry.svg": build_live_telemetry(),
        "topline-03-principles.svg": build_topline("lock", "PART III / ENGINEERING PRINCIPLES", "03.1 - 03.8", "p3", 10.0),
        "principles-matrix.svg": build_principles_matrix(),
        "topline-04-approach.svg": build_topline("branch", "PART IV / DELIVERY METHODOLOGY", "04.1 - 04.7", "p4", 9.2),
        "delivery-flow.svg": build_delivery_flow(),
        "topline-05-stack.svg": build_topline("stack", "PART V / WORKING TECHNOLOGY TOOLKIT", "05.1 - 05.4", "p5", 9.8),
        "tech-ledger.svg": build_tech_ledger(),
        "topline-06-roadmap.svg": build_topline("globe", "PART VI / 2027 DIRECTION & SECTORS", "06.1 - 06.8", "p6", 10.2),
        "roadmap-2027.svg": build_roadmap_2027(),
        "topline-07-connect.svg": build_topline("mail", "PART VII / COLLABORATION & RECORD", "07.1 - 07.3", "p7", 9.4),
        "footer-colophon.svg": build_footer_colophon(),
    }

    # Build 4 clickable animated repository showcase cards from live telemetry
    repo_slugs = {
        "knatsar-antivirus": "repo-knatsar-antivirus.svg",
        "barter-knatsar": "repo-barter-knatsar.svg",
        "tarian": "repo-tarian.svg",
        "unicorn": "repo-unicorn.svg",
    }
    for idx, repo in enumerate(TELEMETRY.get("featured_repos", [])):
        key = str(repo.get("name", "")).lower()
        fname = repo_slugs.get(key, f"repo-{key}.svg")
        outputs[fname] = build_repo_card(idx, repo)

    for idx, (filename, raw_svg) in enumerate(outputs.items()):
        is_chip = filename.startswith("chip-")
        is_topline = filename.startswith("topline-")
        svg_content = finalize(
            raw_svg,
            frame=True,
            skeleton_mode=not (is_chip or is_topline),
            glass_delay=(idx % 5) * 1.4 + 1.2,
        )
        ET.fromstring(svg_content)
        cleaned = svg_content.replace("http://www.w3.org/2000/svg", "")
        assert "http://" not in cleaned and "https://" not in cleaned, f"External URL detected in {filename}"
        assert "@keyframes" in svg_content, f"Expected CSS animation in {filename}"
        assert "prefers-reduced-motion" in svg_content, f"Missing reduced-motion guard in {filename}"
        assert "§" not in svg_content, f"Section symbol forbidden in {filename}"
        target = ASSETS_DIR / filename
        target.write_text(svg_content, encoding="utf-8", newline="\n")
        print(f"GENERATED: {target.relative_to(ROOT)} ({len(svg_content)} bytes)")


if __name__ == "__main__":
    main()
