"""Generate self-hosted animated monochrome editorial SVG assets for Jackson Kalle / Kalle LLC (2027).

Reads design/tokens.json as the single source of truth so every plate matches
index.html's exact palette, typography, hairlines, corner crosshairs, rotating
seals, geometric line icons, and calm architectural CSS motion with zero
third-party runtime dependencies and full prefers-reduced-motion support.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "design" / "tokens.json"
ASSETS_DIR = ROOT / "assets"

TOKENS = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))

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

# Geometric 1.4px line icons ported directly from index.html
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
    return f"""  <g>
    {''.join(ticks)}
    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{outer_r:.1f}" fill="{BG2}" stroke="{LINE_STRONG}" stroke-width="1"/>
    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{inner_r:.1f}" fill="none" stroke="{LINE_SOFT}" stroke-width="1"/>
    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{reticle_r:.1f}" fill="none" stroke="{LINE}" stroke-width="0.8" stroke-dasharray="2 5" class="seal-reticle" style="transform-origin: {cx:.1f}px {cy:.1f}px;"/>
    <g class="seal-spin" style="transform-origin: {cx:.1f}px {cy:.1f}px;">
      <path id="{path_id}" d="M {cx:.1f},{cy:.1f} m -{text_r:.1f},0 a {text_r:.1f},{text_r:.1f} 0 1,1 {text_r * 2:.1f},0 a {text_r:.1f},{text_r:.1f} 0 1,1 -{text_r * 2:.1f},0" fill="none"/>
      <text font-family="{esc(FONT_MONO)}" font-size="{font_size}" fill="{INK45}" letter-spacing="{letter_spacing}">
        <textPath href="#{path_id}" startOffset="0%">{esc(ring_text)}</textPath>
      </text>
    </g>
    <text x="{cx:.1f}" y="{cy - 3:.1f}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="11.5" fill="{INK}" letter-spacing="0.8">{esc(center_top)}</text>
    <text x="{cx:.1f}" y="{cy + 13:.1f}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8.5" fill="{INK45}" letter-spacing="1.6">{esc(center_bottom)}</text>
  </g>"""


def build_hero_masthead() -> str:
    w, h = 1200, 462
    grid_lines = []
    for i in range(1, 8):
        x = i * (w / 8.0)
        grid_lines.append(f'<line x1="{x:.1f}" y1="50" x2="{x:.1f}" y2="350"/>')
    for j in range(1, 4):
        y = 50 + j * (300 / 4.0)
        grid_lines.append(f'<line x1="0" y1="{y:.1f}" x2="{w}" y2="{y:.1f}"/>')

    stats = [
        ("06", "PRACTICE PILLARS", "Accountability to Practical AI"),
        ("07", "DELIVERY GATES", "Discovery to Continuous Evidence"),
        ("08", "CORE PRINCIPLES", "Security & Auditability by Design"),
        ("NG", "BASE & PRACTICE", "Federal Republic of Nigeria · WAT"),
    ]
    stat_blocks = []
    for idx, (num, label, sub) in enumerate(stats):
        x0 = idx * 300
        if idx > 0:
            stat_blocks.append(f'<line x1="{x0}" y1="350" x2="{x0}" y2="{h}" stroke="{LINE_SOFT}" stroke-width="1"/>')
        stat_blocks.append(
            f'<rect x="{x0 + 44}" y="350" width="28" height="1.5" fill="{INK}" class="stat-tick st-{idx}"/>'
            f'<text x="{x0 + 44}" y="396" font-family="{esc(FONT_MONO)}" font-size="30" font-weight="400" fill="{INK}" letter-spacing="-0.6">{esc(num)}</text>'
            f'<text x="{x0 + 44}" y="419" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.4">{esc(label)}</text>'
            f'<text x="{x0 + 44}" y="438" font-family="{esc(FONT_DISPLAY)}" font-size="11.5" fill="{INK25}">{esc(sub)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Jackson Kalle — Systems Architect, Security &amp; Digital Forensics Engineer, Enterprise Automation Strategist">
  <defs>
    <style>
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes spinSeal {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinReverse {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes progressSweep {{
        0% {{ transform: translateX(-160px); opacity: 0; }}
        10% {{ opacity: 0.9; }}
        90% {{ opacity: 0.9; }}
        100% {{ transform: translateX(1200px); opacity: 0; }}
      }}
      @keyframes xhairBreathe {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 0.85; }} }}
      @keyframes statCycle {{
        0%, 100% {{ opacity: 0.12; }}
        12%, 24% {{ opacity: 0.95; }}
        36% {{ opacity: 0.12; }}
      }}
      .status-dot {{ animation: pulseDot 2.6s ease-in-out infinite; }}
      .seal-spin {{ animation: spinSeal 34s linear infinite; }}
      .seal-reticle {{ animation: spinReverse 52s linear infinite; }}
      .top-sweep {{ animation: progressSweep 11s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .xh-a {{ animation: xhairBreathe 6s ease-in-out infinite; }}
      .xh-b {{ animation: xhairBreathe 6s ease-in-out 3s infinite; }}
      .stat-tick {{ animation: statCycle 10s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
      .st-0 {{ animation-delay: 0s; }}
      .st-1 {{ animation-delay: 2.5s; }}
      .st-2 {{ animation-delay: 5s; }}
      .st-3 {{ animation-delay: 7.5s; }}
      @media (prefers-reduced-motion: reduce) {{
        .status-dot, .seal-spin, .seal-reticle, .top-sweep, .xh-a, .xh-b, .stat-tick {{ animation: none !important; }}
        .top-sweep {{ opacity: 0; }}
        .stat-tick {{ opacity: 0.35; }}
      }}
    </style>
    <radialGradient id="gridMaskGrad" cx="50%" cy="38%" r="62%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9"/>
      <stop offset="55%" stop-color="#ffffff" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="gridMask">
      <rect x="0" y="50" width="{w}" height="300" fill="url(#gridMaskGrad)"/>
    </mask>
    <clipPath id="heroClip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="2"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>

  <g clip-path="url(#heroClip)">
    <!-- Masked Architectural Grid -->
    <g stroke="{LINE_SOFT}" stroke-width="1" mask="url(#gridMask)">
      {''.join(grid_lines)}
    </g>

    <!-- Topbar / Governance Nav Stamp -->
    <rect x="1" y="1" width="{w - 2}" height="48" fill="{BG2}"/>
    <line x1="0" y1="49" x2="{w}" y2="49" stroke="{LINE_SOFT}" stroke-width="1"/>
    <rect x="0" y="48.5" width="140" height="1.5" fill="{INK}" class="top-sweep"/>

    <text x="44" y="30" font-family="{esc(FONT_DISPLAY)}" font-size="13.5" font-weight="600" fill="{INK}" letter-spacing="0.4">KALLE LLC<tspan dx="12" font-family="{esc(FONT_MONO)}" font-size="9.5" font-weight="400" fill="{INK45}" letter-spacing="1.5">SYSTEMS ARCHITECTURE</tspan></text>

    <circle cx="784" cy="25.5" r="3" fill="{INK}" class="status-dot"/>
    <text x="795" y="29.5" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.2">ACTIVE</text>
    <text x="1156" y="29.5" text-anchor="end" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.0">2027 EDITION  ·  AFRICA / LAGOS · WAT</text>

    <!-- Corner Crosshairs -->
    {crosshair(18, 68, cls="xh-a")}
    {crosshair(w - 18, 68, cls="xh-b")}
    {crosshair(18, 332, cls="xh-b")}
    {crosshair(w - 18, 332, cls="xh-a")}

    <!-- Main Editorial Stage -->
    <text x="44" y="102" font-family="{esc(FONT_MONO)}" font-size="10.5" fill="{INK45}" letter-spacing="1.9">SYSTEMS ARCHITECT  ·  SECURITY &amp; DIGITAL FORENSICS  ·  ENTERPRISE AUTOMATION</text>

    <text x="44" y="168" font-family="{esc(FONT_DISPLAY)}" font-size="56" font-weight="500" fill="{INK}" letter-spacing="-1.8">Jackson Kalle.</text>
    <text x="44" y="224" font-family="{esc(FONT_DISPLAY)}" font-size="56" font-weight="500" fill="{INK45}" letter-spacing="-1.8">Responsibility, engineered.</text>

    <text x="44" y="264" font-family="{esc(FONT_DISPLAY)}" font-size="15.5" font-weight="400" fill="{INK70}">Designing secure, accountable, and automation-driven digital systems that help organisations</text>
    <text x="44" y="287" font-family="{esc(FONT_DISPLAY)}" font-size="15.5" font-weight="400" fill="{INK70}">operate with clear visibility, verifiable processes, and dependable operational control.</text>

    <rect x="44" y="308" width="188" height="28" rx="2" fill="{INK}"/>
    <text x="138" y="326" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" font-weight="500" fill="{BG}" letter-spacing="1.3">KALLE.LLC · NIGERIA</text>

    <rect x="244" y="308" width="332" height="28" rx="2" fill="none" stroke="{LINE_STRONG}" stroke-width="1"/>
    <text x="410" y="326" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK70}" letter-spacing="1.15">ACCOUNTABILITY · SECURITY · FORENSICS · AI</text>

    <!-- Twin-Ring Rotating Seal -->
{seal_group(
    cx=1036,
    cy=200,
    outer_r=76,
    inner_r=60,
    text_r=66.5,
    ring_text="KALLE LLC · SYSTEMS ARCHITECTURE · 2027 RECORD · ",
    center_top="2027",
    center_bottom="KALLE LLC",
    path_id="heroSealPath",
    font_size=8.0,
    letter_spacing=2.5,
)}

    <!-- Bottom 4-Column Hairline Stats Strip -->
    <line x1="0" y1="350" x2="{w}" y2="350" stroke="{LINE_SOFT}" stroke-width="1"/>
    {''.join(stat_blocks)}
  </g>
</svg>
"""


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
        (
            "scale",
            "01.1",
            "01 / ACCOUNTABILITY",
            "Operational Accountability",
            "Move from informal handoffs to structured",
            "workflows, role hierarchies, approval trails,",
            "and evidence-backed management oversight.",
        ),
        (
            "branch",
            "01.2",
            "02 / AUTOMATION",
            "Enterprise Automation",
            "Connect finance, inventory, POS, assets, and",
            "staff workflows. Examine controls and failure",
            "points first, then automate with governance.",
        ),
        (
            "shield",
            "01.3",
            "03 / SECURITY",
            "Security-First Engineering",
            "Threat modelling, least-privilege IAM, API",
            "hardening, secrets management, and recovery",
            "planning built in as architectural defaults.",
        ),
        (
            "file",
            "01.4",
            "04 / FORENSICS",
            "Digital Forensics & Integrity",
            "Evidence-aware timelines, hash integrity,",
            "chain-of-custody records, and cross-system",
            "correlation built for lawful review.",
        ),
        (
            "layers",
            "01.5",
            "05 / ARCHITECTURE",
            "Systems & Infrastructure",
            "Maintainable backend architecture, data",
            "modelling, APIs, cloud delivery, CI/CD, and",
            "observable production operations.",
        ),
        (
            "database",
            "01.6",
            "06 / PRACTICAL AI",
            "Governed AI Workflows",
            "Document extraction, anomaly triage, and",
            "knowledge retrieval engineered with human",
            "oversight, testing, and clear accountability.",
        ),
    ]

    cells = []
    for idx, (ico, ref, ey, title, d1, d2, d3) in enumerate(items):
        col = idx % 3
        row = idx // 3
        x0 = col * 400
        y0 = row * 192
        fill = BG if ((row + col) % 2 == 0) else BG2
        cells.append(f'<rect x="{x0 + 1}" y="{y0 + 1}" width="398" height="190" fill="{fill}"/>')
        cells.append(f'<rect x="{x0 + 1}" y="{y0 + 1}" width="398" height="1.5" fill="{INK}" class="cap-bar cb-{idx}"/>')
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

    delays = "\n".join(
        f"      .cb-{i}, .cd-{i} {{ animation-delay: {i * 2.0:.1f}s; }}" for i in range(6)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Six Core Practice Pillars: Operational Accountability, Enterprise Automation, Security-First Engineering, Digital Forensics, Systems Architecture, and Governed AI">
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
  <line x1="400" y1="0" x2="400" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="800" y1="0" x2="800" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="0" y1="192" x2="{w}" y2="192" stroke="{LINE}" stroke-width="1"/>
  {crosshair(400, 192, 12, INK45, 0.7)}
  {crosshair(800, 192, 12, INK45, 0.7)}
</svg>
"""


def build_solutions_blueprint() -> str:
    w, h = 1200, 350
    cards = [
        (
            "02.1",
            "ACTIVE DELIVERY",
            "Enterprise Ops",
            "& Automation",
            "POS · Bakery · Retail",
            "Hospitality · Studio",
            "Inventory & Dashboards",
            True,
        ),
        (
            "02.2",
            "DIRECTION",
            "Mop Marine",
            "Operations Suite",
            "Oil & Gas · Maritime",
            "Mining · Commodities",
            "Procurement · HSE · HR",
            False,
        ),
        (
            "02.3",
            "INITIATIVE",
            "MedSynse",
            "Digital Health",
            "Medical Service Access",
            "Privacy-Conscious Data",
            "Web & Mobile Workflows",
            False,
        ),
        (
            "02.4",
            "INITIATIVE",
            "NAFDAS",
            "Safety Systems",
            "Fire Detection & Alarm",
            "Telemetry & Monitoring",
            "Clear Incident Response",
            False,
        ),
        (
            "02.5",
            "RESEARCH",
            "Forensics, Intel",
            "& Audit Design",
            "Identity & Risk Graphs",
            "Case & Financial Audit",
            "Lawful Human Oversight",
            False,
        ),
    ]

    card_w = 220
    gap = 13
    start_x = 24
    card_y = 58
    card_h = 172

    svg_cards = []
    connectors = []
    for idx, (ref, status, t1, t2, s1, s2, s3, highlight) in enumerate(cards):
        x0 = start_x + idx * (card_w + gap)
        cx = x0 + card_w / 2.0
        fill = BG3 if highlight else BG2
        stroke = LINE_STRONG if highlight else LINE
        pill_fill = INK if highlight else BG
        pill_text = BG if highlight else INK70
        pill_w = max(72, int(len(status) * 6.5 + 16))
        svg_cards.append(
            f'<g>'
            f'<rect x="{x0}" y="{card_y}" width="{card_w}" height="{card_h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
            f'<text x="{x0 + 16}" y="{card_y + 24}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.0">{esc(ref)}</text>'
            f'<rect x="{x0 + card_w - pill_w - 14}" y="{card_y + 12}" width="{pill_w}" height="18" rx="9" fill="{pill_fill}" stroke="{LINE_STRONG}" stroke-width="0.8"/>'
            f'<text x="{x0 + card_w - pill_w / 2.0 - 14:.1f}" y="{card_y + 24}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="8" fill="{pill_text}" letter-spacing="0.9">{esc(status)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 62}" font-family="{esc(FONT_DISPLAY)}" font-size="16" font-weight="500" fill="{INK}" letter-spacing="-0.2">{esc(t1)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 82}" font-family="{esc(FONT_DISPLAY)}" font-size="16" font-weight="400" fill="{INK70}" letter-spacing="-0.2">{esc(t2)}</text>'
            f'<line x1="{x0 + 16}" y1="{card_y + 98}" x2="{x0 + card_w - 16}" y2="{card_y + 98}" stroke="{LINE_SOFT}" stroke-width="1"/>'
            f'<text x="{x0 + 16}" y="{card_y + 118}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}">— {esc(s1)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 136}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}">— {esc(s2)}</text>'
            f'<text x="{x0 + 16}" y="{card_y + 154}" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}">— {esc(s3)}</text>'
            f"</g>"
        )
        connectors.append(
            f'<line x1="{cx:.1f}" y1="{card_y + card_h}" x2="{cx:.1f}" y2="274" stroke="{LINE}" stroke-width="1"/>'
            f'<line x1="{cx:.1f}" y1="{card_y + card_h}" x2="{cx:.1f}" y2="274" stroke="{INK}" stroke-width="1.2" stroke-dasharray="6 38" class="bus-trace bt-{idx}"/>'
            f'<circle cx="{cx:.1f}" cy="274" r="2.5" fill="{INK}" class="bus-node bn-{idx}"/>'
        )

    delays = "\n".join(
        f"      .bt-{i}, .bn-{i} {{ animation-delay: {i * 0.7:.1f}s; }}" for i in range(5)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Selected Work and Solution Architecture connected to the Accountability and Evidence Spine">
  <defs>
    <style>
      @keyframes traceDown {{
        0% {{ stroke-dashoffset: 44; opacity: 0.2; }}
        45% {{ opacity: 0.95; }}
        100% {{ stroke-dashoffset: 0; opacity: 0.2; }}
      }}
      @keyframes nodeBlink {{
        0%, 100% {{ opacity: 0.25; }}
        50% {{ opacity: 1; }}
      }}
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

  {crosshair(12, 50)}
  {crosshair(w - 12, 50)}

  {''.join(svg_cards)}
  {''.join(connectors)}

  <!-- Unified Accountability & Evidence Spine -->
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
        col = idx % 4
        row = idx // 4
        x0 = col * 300
        y0 = row * 144
        fill = BG if ((row + col) % 2 == 0) else BG2
        cells.append(f'<rect x="{x0 + 1}" y="{y0 + 1}" width="298" height="142" fill="{fill}"/>')
        cells.append(
            f'<circle cx="{x0 + 44}" cy="{y0 + 38}" r="18" fill="{BG}" stroke="{LINE_STRONG}" stroke-width="1"/>'
            f'<circle cx="{x0 + 44}" cy="{y0 + 38}" r="18" fill="none" stroke="{INK}" stroke-width="1.5" class="ring-hi rh-{idx}"/>'
            f'<text x="{x0 + 44}" y="{y0 + 42}" text-anchor="middle" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK70}" letter-spacing="0.6">{num}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 82}" font-family="{esc(FONT_DISPLAY)}" font-size="15" font-weight="500" fill="{INK}" letter-spacing="-0.2">{esc(title)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 104}" font-family="{esc(FONT_DISPLAY)}" font-size="12" fill="{INK45}">{esc(d1)}</text>'
            f'<text x="{x0 + 26}" y="{y0 + 122}" font-family="{esc(FONT_DISPLAY)}" font-size="12" fill="{INK45}">{esc(d2)}</text>'
        )

    delays = "\n".join(
        f"      .rh-{i} {{ animation-delay: {i * 2.0:.1f}s; }}" for i in range(8)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Eight Engineering Principles">
  <defs>
    <style>
      @keyframes ringCycle {{
        0%, 100% {{ opacity: 0; }}
        6%, 14% {{ opacity: 1; }}
        22% {{ opacity: 0; }}
      }}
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
  <line x1="300" y1="0" x2="300" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="600" y1="0" x2="600" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="900" y1="0" x2="900" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="0" y1="144" x2="{w}" y2="144" stroke="{LINE}" stroke-width="1"/>
  {crosshair(300, 144, 10, INK45, 0.6)}
  {crosshair(600, 144, 10, INK45, 0.6)}
  {crosshair(900, 144, 10, INK45, 0.6)}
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
    margin = 36
    usable = w - margin * 2
    step_w = usable / len(steps)
    track_y = 66

    items = []
    for idx, (num, l1, l2, sub) in enumerate(steps):
        x0 = margin + idx * step_w
        x1 = x0 + step_w - 16
        items.append(
            f'<line x1="{x0:.1f}" y1="{track_y}" x2="{x1:.1f}" y2="{track_y}" stroke="{LINE_STRONG}" stroke-width="1"/>'
        )
        if idx < len(steps) - 1:
            ax = x1 - 4
            items.append(
                f'<path d="M {ax - 4:.1f},{track_y - 4} L {ax + 1:.1f},{track_y} L {ax - 4:.1f},{track_y + 4}" '
                f'fill="none" stroke="{INK45}" stroke-width="1"/>'
            )
        items.append(
            f'<text x="{x0:.1f}" y="{track_y + 24}" font-family="{esc(FONT_MONO)}" font-size="11" fill="{INK45}" letter-spacing="0.8" class="step-idx si-{idx}">{num}</text>'
            f'<text x="{x0:.1f}" y="{track_y + 50}" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" font-weight="500" fill="{INK}">{esc(l1)}</text>'
            f'<text x="{x0:.1f}" y="{track_y + 68}" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" font-weight="400" fill="{INK70}">{esc(l2)}</text>'
            f'<text x="{x0:.1f}" y="{track_y + 92}" font-family="{esc(FONT_MONO)}" font-size="9" fill="{INK25}">{esc(sub)}</text>'
        )

    delays = "\n".join(
        f"      .si-{i} {{ animation-delay: {i * 1.5:.2f}s; }}" for i in range(len(steps))
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Seven-Stage Project Delivery Approach">
  <defs>
    <style>
      @keyframes flowBeam {{
        0% {{ transform: translateX(0px); opacity: 0; }}
        6% {{ opacity: 0.95; }}
        92% {{ opacity: 0.95; }}
        100% {{ transform: translateX({usable - 32:.1f}px); opacity: 0; }}
      }}
      @keyframes stepLit {{
        0%, 100% {{ fill: {INK45}; }}
        8%, 16% {{ fill: {INK}; }}
        26% {{ fill: {INK45}; }}
      }}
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

    col_svg = []
    col_w = 300
    for c_idx, (heading, items) in enumerate(columns):
        x0 = c_idx * col_w
        if c_idx > 0:
            col_svg.append(f'<line x1="{x0}" y1="0" x2="{x0}" y2="188" stroke="{LINE_SOFT}" stroke-width="1"/>')
        col_svg.append(
            f'<rect x="{x0 + 1}" y="1" width="298" height="1.5" fill="{INK}" class="col-bar tk-{c_idx}"/>'
            f'<circle cx="{x0 + 274}" cy="31" r="2.2" fill="{INK}" class="col-dot tk-{c_idx}"/>'
            f'<text x="{x0 + 24}" y="35" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.3">{esc(heading)}</text>'
            f'<line x1="{x0 + 24}" y1="47" x2="{x0 + col_w - 24}" y2="47" stroke="{LINE_SOFT}" stroke-width="1"/>'
        )
        cursor_x = x0 + 24
        cursor_y = 64
        max_x = x0 + col_w - 20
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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Working Technology Toolkit covering Languages, Frameworks, Data and Backend, and Infrastructure">
  <defs>
    <style>
      @keyframes colCycle {{
        0%, 100% {{ opacity: 0.1; }}
        10%, 24% {{ opacity: 0.9; }}
        36% {{ opacity: 0.1; }}
      }}
      .col-bar, .col-dot {{ animation: colCycle 10s cubic-bezier(0.16,0.84,0.32,1) infinite; }}
{delays}
      @media (prefers-reduced-motion: reduce) {{
        .col-bar, .col-dot {{ animation: none !important; opacity: 0.25; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {''.join(col_svg)}
  <rect x="1" y="188" width="{w - 2}" height="43" fill="{BG2}"/>
  <line x1="0" y1="188" x2="{w}" y2="188" stroke="{LINE}" stroke-width="1"/>
  <text x="24" y="213.5" font-family="{esc(FONT_MONO)}" font-size="9.5" fill="{INK45}" letter-spacing="1.2">WORKING TOOLKIT — SELECTED BY PROJECT REQUIREMENTS, TEAM CAPABILITY, AND LONG-TERM MAINTAINABILITY</text>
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
            q_svg.append(f'<line x1="{x0}" y1="0" x2="{x0}" y2="82" stroke="{LINE_SOFT}" stroke-width="1"/>')
        q_svg.append(
            f'<rect x="{x0 + 1}" y="1" width="238" height="1.5" fill="{INK}" class="q-hi qh-{idx}"/>'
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
        col = idx % 4
        row = idx // 4
        x0 = col * 300
        y0 = 82 + row * 120
        fill = BG if ((row + col) % 2 == 0) else BG2
        t_svg.append(f'<rect x="{x0 + 1}" y="{y0 + 1}" width="298" height="118" fill="{fill}"/>')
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
      @keyframes qScan {{
        0%, 100% {{ opacity: 0.08; }}
        8%, 18% {{ opacity: 0.95; }}
        28% {{ opacity: 0.08; }}
      }}
      @keyframes trackDot {{
        0%, 100% {{ opacity: 0.15; }}
        10%, 20% {{ opacity: 0.95; }}
        30% {{ opacity: 0.15; }}
      }}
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
  <rect x="1" y="1" width="{w - 2}" height="81" fill="{BG3}"/>
  {''.join(q_svg)}
  {''.join(t_svg)}
  <line x1="0" y1="82" x2="{w}" y2="82" stroke="{LINE_STRONG}" stroke-width="1"/>
  <line x1="300" y1="82" x2="300" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="600" y1="82" x2="600" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="900" y1="82" x2="900" y2="{h}" stroke="{LINE}" stroke-width="1"/>
  <line x1="0" y1="202" x2="{w}" y2="202" stroke="{LINE}" stroke-width="1"/>
  {crosshair(300, 202, 10, INK45, 0.6)}
  {crosshair(600, 202, 10, INK45, 0.6)}
  {crosshair(900, 202, 10, INK45, 0.6)}
</svg>
"""


def build_footer_colophon() -> str:
    w, h = 1200, 224
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Jackson Kalle Colophon — Engineering trust, accountability, and operational control">
  <defs>
    <style>
      @keyframes spinFooterSeal {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinFooterRev {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes colophonDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      .seal-spin {{ animation: spinFooterSeal 34s linear infinite; }}
      .seal-reticle {{ animation: spinFooterRev 48s linear infinite; }}
      .col-live {{ animation: colophonDot 2.6s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .seal-spin, .seal-reticle, .col-live {{ animation: none !important; }}
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{BG}" stroke="{LINE}" stroke-width="1"/>
  {crosshair(16, 16)}
  {crosshair(w - 16, 16)}
  {crosshair(16, h - 16)}
  {crosshair(w - 16, h - 16)}

  <text x="44" y="48" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.8">COLOPHON  ·  JACKSON KALLE  ·  KALLE LLC  ·  FEDERAL REPUBLIC OF NIGERIA</text>

  <text x="44" y="102" font-family="{esc(FONT_DISPLAY)}" font-size="38" font-weight="500" fill="{INK}" letter-spacing="-1.2">Engineering trust, <tspan fill="{INK45}">accountability &amp; control.</tspan></text>

  <text x="44" y="138" font-family="{esc(FONT_DISPLAY)}" font-size="14.5" fill="{INK70}">I build systems that make operations visible, responsibility traceable, and technology dependable.</text>

  <line x1="44" y1="168" x2="940" y2="168" stroke="{LINE_SOFT}" stroke-width="1"/>
  <circle cx="48" cy="190" r="2.8" fill="{INK}" class="col-live"/>
  <text x="60" y="194" font-family="{esc(FONT_MONO)}" font-size="10" fill="{INK45}" letter-spacing="1.15">WORK@KALLE.LLC  ·  KALLE.LLC  ·  GITHUB.COM/JACKKALLE  ·  ZERO THIRD-PARTY ASSETS</text>

{seal_group(
    cx=1086,
    cy=112,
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
        "topline-01-practice.svg": build_topline("shield", "PART I / CAPABILITIES & PRACTICE", "01.1 - 01.6", "p1", 9.0),
        "capabilities-grid.svg": build_capabilities_grid(),
        "topline-02-solutions.svg": build_topline("layers", "PART II / SELECTED WORK & SOLUTIONS", "02.1 - 02.5", "p2", 9.5),
        "solutions-blueprint.svg": build_solutions_blueprint(),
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

    for filename, svg_content in outputs.items():
        ET.fromstring(svg_content)
        cleaned = svg_content.replace("http://www.w3.org/2000/svg", "")
        assert "http://" not in cleaned and "https://" not in cleaned, f"External URL detected in {filename}"
        assert "@keyframes" in svg_content, f"Expected subtle CSS animation in {filename}"
        assert "prefers-reduced-motion" in svg_content, f"Missing reduced-motion guard in {filename}"
        target = ASSETS_DIR / filename
        target.write_text(svg_content, encoding="utf-8", newline="\n")
        print(f"GENERATED: {target.relative_to(ROOT)} ({len(svg_content)} bytes)")


if __name__ == "__main__":
    main()
