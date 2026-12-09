# Kalle LLC / Jackson Kalle — Brand & Design System Lock

**Version:** `2.0.0` · **Canonical Source:** `index.html` · **Status:** `IN FORCE`

This document locks the visual identity, typography, component grammar, SVG specification, and editorial voice for all Jackson Kalle and Kalle LLC repositories, profiles, documentation, and web surfaces.

---

## 01. Design Thesis

**Aesthetic Direction:** Monochrome Editorial Governance.  
**World:** Archival paper ink on obsidian drafting stone, 1px architectural hairlines, Swiss typographic proportion, zero ornamental chrome.  
**Differentiation Anchor:** Every surface reads like an enforceable technical record rather than a marketing template. Emphasis comes from scale contrast, tonal opacity steps, and spatial alignment instead of neon colors or drop shadows.

---

## 02. Locked Color Ramp

Derived strictly from one warm-obsidian and archival-bone monochrome ramp. No secondary hues, no purple/blue gradients, no pure `#000000`, no harsh `#FFFFFF`.

| Token | CSS Value | Solid SVG Fallback | Role |
| :--- | :--- | :--- | :--- |
| `--bg` | `#0A0A09` | `#0A0A09` | Primary obsidian canvas |
| `--bg-2` | `#111110` | `#111110` | Elevated section surface / hover lift |
| `--bg-3` | `#191916` | `#191916` | Deep surface highlight / active plate |
| `--ink` | `#F4F1E9` | `#F4F1E9` | Primary archival bone ink, headlines, active strokes |
| `--ink-70` | `rgba(244,241,233,.70)` | `#AEACA6` | Body prose, list copy, primary metadata values |
| `--ink-45` | `rgba(244,241,233,.45)` | `#73726D` | Eyebrows, muted headline emphasis (`<em>`), labels |
| `--ink-25` | `rgba(244,241,233,.25)` | `#444340` | Index numerals (`01`), em-dash markers, stamps |
| `--line` | `rgba(244,241,233,.13)` | `#282826` | Standard card, table, and callout borders |
| `--line-soft` | `rgba(244,241,233,.07)` | `#1B1B19` | Hairline grid dividers, subtle internal rules |
| `--line-strong` | `rgba(244,241,233,.28)` | `#4B4A47` | Active frames, accent hairlines, CTA borders |

---

## 03. Locked Typography

Maximum two families. Zero external webfont fetches required for GitHub or offline rendering.

- **Display & Prose (`--font-display`):** `'Helvetica Neue', Helvetica, Arial, -apple-system, BlinkMacSystemFont, sans-serif`
  - Display weight: `500` (never `700`-`900` heavy bold)
  - Body weight: `400`, line-height `1.6`, max measure `46ch`-`62ch`
  - Hero tracking: `-0.035em`, line-height `0.96`
  - Section title tracking: `-0.025em`, line-height `1.02`
  - Headline emphasis: normal style in `--ink-45` (never italic, never gradient text)
- **Technical Metadata (`--font-mono`):** `'SF Mono', 'Roboto Mono', 'IBM Plex Mono', ui-monospace, Menlo, Consolas, monospace`
  - Eyebrows: `11px`, uppercase, `letter-spacing: 0.16em`, `--ink-45`
  - Section references: zero-padded ASCII indices `01.1`, `01.1 - 01.6`, `Part I / VII` (no `§` glyph)
  - Metrics and figures: `tabular-nums`

---

## 04. Signature Visual Patterns

All visual assets (HTML/CSS and self-hosted SVGs) use only these structural primitives:

1. **Architectural Background Grid:** `1px` `--line-soft` horizontal and vertical rules faded through an elliptical radial mask.
2. **Corner Crosshairs (`.xhair`):** `13x13px` registration marks (`1px` stroke in `--ink-45` at `55%` opacity) anchored to frame corners.
3. **Topline Section Rule (`.topline`):** Left `[1.4px icon] LABEL` · center `1px` hairline rule · right `01.1 - 01.6` index range.
4. **Rotating Circular Seal (`.seal`):** Twin concentric hairline rings (`r=58`, `r=46`), circular rotating mono `<textPath>` (`34s linear infinite`), version and year centered.
5. **1px Hairline Cell Grids (`.grid`):** Crisp `1px` `--line-soft` gaps, `rx="2"` outer corners, zero drop shadows, surface elevation only via `--bg` to `--bg-2`.
6. **Horizontal Numbered Process Flow (`.flow`):** Top `1px` `--line-strong` track, rotated 45-degree chevron arrows, zero-padded mono step indices.
7. **Dual-Register Redline Callout (`.redline`):** Bordered specification frame pairing a formal rule index (`01.1`) with its direct plain-English operational consequence.
8. **Severity Ring Gauges (`.gauge`):** `52px` thin circular ring with mono code (`P1`-`P4`); P1 carries `--ink` border, P2-P4 carry `--line-strong`.
9. **Geometric Line Icons:** `24x24` viewBox, `fill="none"`, `stroke-width="1.4"`, monochrome ink only.
10. **Live Status Stamp:** `6px` circular dot (`pulse 2.6s ease-in-out infinite`) paired with `IN FORCE` / version / `WAT` metadata.

---

## 05. GitHub & Zero Third-Party Rule

All GitHub profile and repository visual assets must render natively from the repository without external runtime services:

- **Forbidden external hosts:** `shields.io`, `vercel.app` stat proxies, `herokuapp.com` streak cards, `demolab.com` typing SVGs, `capsule-render`, `komarev.com`, external CDNs, or third-party Actions generating off-brand assets.
- **Required asset strategy:** Self-hosted SVGs under `./assets/`, pure system/fallback typography, baked hex/rgba values from `design/tokens.json`, zero `<script>` tags, and `@media (prefers-reduced-motion: reduce)` inside every animated SVG.

---

## 06. Editorial Voice & Anti-Slop Gate

- Lead with concrete mechanisms, systems, and verified facts only. Remove any unverified experience durations, revenue percentages, or undisclosed client claims.
- Label major initiatives accurately (`Concept`, `Research`, `Prototype`, `In Development`, `Direction`, or `Active Delivery`).
- Zero emojis in headings, labels, or tables.
- Zero hype adjectives (`cutting-edge`, `world-class`, `robust`, `seamless`, `revolutionary`, `blazing-fast`).
- Zero AI filler phrases (`delve`, `landscape`, `tapestry`, `not just X, but Y`, `leverage`, `utilize`).
- Short declarative punchlines paired with factual technical explanations.
