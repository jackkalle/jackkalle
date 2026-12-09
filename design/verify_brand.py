"""Verify Kalle LLC / Jackson Kalle brand lock, SVG integrity, zero 3rd-party assets, and anti-slop rules."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))

FORBIDDEN_HOSTS = [
    "shields.io",
    "vercel.app",
    "herokuapp.com",
    "demolab.com",
    "komarev.com",
    "wikimedia.org",
    "capsule-render",
    "raw.githubusercontent.com",
]

SLOP_PATTERN = re.compile(
    r"[\u2013\u2014\u201c\u201d\u2018\u2019]"
    r"|(?<=[A-Za-z0-9,)]) - (?=[A-Za-z0-9(])"
    r"|\bnot (just|only) [^.]{1,60}?(\bbut\b|[,;] it'?s\b)|\bit'?s not [^.,]{1,40}, it'?s\b"
    r"|\b(delve\w*|pivotal|tapestry|landscape|testament|underscor\w*|foster\w*|garner\w*"
    r"|interplay|intricate|crucial|vibrant|showcas\w*|utiliz\w*|leverag\w*|seamless\w*"
    r"|paradigm|bedrock|substrate|north star|flywheel|nexus|locus"
    r"|blazing-fast|groundbreaking|game-changing|cutting-edge|revolutionary|world-class|next-generation|robust"
    r"|serves as|stands as|boasts|in order to|due to the fact that|facilitat\w*|commenc\w*"
    r"|significantly|easily|experts (believe|say|agree)|industry reports|studies show|many teams find"
    r"|from startups to|in this (article|guide|post)|let'?s dive|i hope this helps|as we have seen|in conclusion"
    r"|in today'?s fast-paced|moreover|furthermore|additionally)\b",
    re.I,
)


def main() -> int:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    # 1. All <img> tags in README.md must point to local ./assets/*.svg
    imgs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', readme)
    assert imgs, "No <img> tags found in README.md"
    for src in imgs:
        assert src.startswith("./assets/") and src.endswith(".svg"), f"Non-local image: {src}"
        assert (ROOT / src[2:]).exists(), f"Missing referenced asset: {src}"

    # 2. Zero forbidden 3rd-party hosts, section-sign glyphs, or private BRAND.md links in README.md
    assert "§" not in readme, "Section symbol (§) forbidden in README.md; use ASCII index (e.g. 01.1)"
    assert "BRAND.md" not in readme, "Private BRAND.md must not be linked from public README.md"
    for host in FORBIDDEN_HOSTS:
        assert host not in readme, f"Forbidden 3rd-party host in README.md: {host}"

    # 3. Validate every SVG in assets/ against XML, zero external URLs, zero scripts, and locked palette
    allowed_hex = {
        TOKENS["color"]["ground"]["bg"].lower(),
        TOKENS["color"]["ground"]["bg2"].lower(),
        TOKENS["color"]["ground"]["bg3"].lower(),
        TOKENS["color"]["ink"]["primary"].lower(),
        TOKENS["color"]["ink"]["secondaryHex"].lower(),
        TOKENS["color"]["ink"]["mutedHex"].lower(),
        TOKENS["color"]["ink"]["faintHex"].lower(),
        TOKENS["color"]["line"]["defaultHex"].lower(),
        TOKENS["color"]["line"]["softHex"].lower(),
        TOKENS["color"]["line"]["strongHex"].lower(),
        "#ffffff",  # SVG radial mask stop only
    }

    svg_files = sorted((ROOT / "assets").glob("*.svg"))
    assert len(svg_files) == len(imgs), f"Asset count mismatch: {len(svg_files)} SVGs vs {len(imgs)} referenced"
    for sf in svg_files:
        text = sf.read_text(encoding="utf-8")
        ET.fromstring(text)
        assert "<script" not in text.lower(), f"<script> forbidden in {sf.name}"
        assert "@keyframes" in text, f"Missing CSS animation in {sf.name}"
        assert "prefers-reduced-motion" in text, f"Missing reduced-motion guard in {sf.name}"
        assert "§" not in text, f"Section symbol (§) forbidden in {sf.name}; use ASCII index (e.g. 01.1)"
        cleaned = text.replace("http://www.w3.org/2000/svg", "")
        assert "http://" not in cleaned and "https://" not in cleaned, f"External URL in {sf.name}"
        # Only inspect colour-bearing attributes/properties (ignores text like "case#104" and href fragments)
        found_hex = {
            m.lower()
            for m in re.findall(r'(?:fill|stroke|stop-color|color)\s*[:=]\s*"?(#[0-9a-fA-F]{3,8})\b', text)
        }
        extra = found_hex - allowed_hex
        assert not extra, f"Off-brand hex colors in {sf.name}: {extra}"

    # 4. Anti-slop prose check on README.md
    hits = []
    fence = False
    for i, line in enumerate(readme.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if not fence and SLOP_PATTERN.search(line):
            hits.append((i, line.strip()[:140]))

    if hits:
        for line_no, snippet in hits:
            print(f"SLOP HIT README.md:{line_no}: {snippet}")
        return 1

    print(f"PASS: {len(svg_files)} self-hosted SVGs verified (strict XML, locked monochrome ramp, zero external URLs)")
    print(f"PASS: README.md references {len(imgs)}/{len(svg_files)} local assets, zero 3rd-party hosts, 0 anti-slop hits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
