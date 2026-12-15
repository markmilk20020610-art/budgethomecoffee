#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Brand assets: premium emblem logo (SVG with gradients, bevel, shadow, steam) + favicon + default OG image.
Run: python scripts/brand.py   -> writes site/static/logo.svg, favicon.svg, covers/og-default.svg
"""
import os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "site", "static")


def emblem_defs(p):
    """Gradient + filter defs with unique id prefix p."""
    return f'''<defs>
<radialGradient id="{p}bg" cx="32%" cy="22%" r="88%">
 <stop offset="0" stop-color="#7a4c2b"/><stop offset="0.42" stop-color="#42261a"/><stop offset="1" stop-color="#160b05"/>
</radialGradient>
<linearGradient id="{p}gold" x1="0" y1="0" x2="1" y2="1">
 <stop offset="0" stop-color="#fff0c9"/><stop offset="0.35" stop-color="#f0c078"/><stop offset="0.68" stop-color="#c98a3f"/><stop offset="1" stop-color="#8a5623"/>
</linearGradient>
<linearGradient id="{p}goldV" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#ffe9bd"/><stop offset="1" stop-color="#b97a33"/>
</linearGradient>
<linearGradient id="{p}cup" x1="0" y1="0" x2="1" y2="0">
 <stop offset="0" stop-color="#fffdf8"/><stop offset="0.55" stop-color="#f6ecdc"/><stop offset="1" stop-color="#d8c2a4"/>
</linearGradient>
<linearGradient id="{p}coffee" x1="0" y1="0" x2="1" y2="1">
 <stop offset="0" stop-color="#d99a52"/><stop offset="0.45" stop-color="#95591f"/><stop offset="1" stop-color="#45230d"/>
</linearGradient>
<linearGradient id="{p}steam" x1="0" y1="1" x2="0" y2="0">
 <stop offset="0" stop-color="#ffd49a" stop-opacity="0"/><stop offset="0.45" stop-color="#ffe2b8" stop-opacity="0.95"/><stop offset="1" stop-color="#fff6e6" stop-opacity="0"/>
</linearGradient>
<filter id="{p}blur" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="0.9"/></filter>
<filter id="{p}blur2" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter>
</defs>'''


def emblem_group(p, x=0, y=0, size=64):
    """The emblem drawn in a 64x64 coordinate space, placed at (x,y) with given pixel size."""
    s = size / 64.0
    return f'''<g transform="translate({x},{y}) scale({s:.5f})">
<circle cx="32" cy="32" r="31" fill="url(#{p}bg)"/>
<circle cx="32" cy="32" r="29.1" fill="none" stroke="url(#{p}gold)" stroke-width="1.9"/>
<circle cx="32" cy="32" r="26.4" fill="none" stroke="#ffe6b8" stroke-width="0.55" opacity="0.38"/>
<path d="M8.6 27.5 A24.5 24.5 0 0 1 29.5 8.2" fill="none" stroke="#fff1d6" stroke-width="1.5" opacity="0.38" stroke-linecap="round" filter="url(#{p}blur)"/>
<ellipse cx="32" cy="49" rx="18" ry="3.8" fill="#0d0602" opacity="0.6" filter="url(#{p}blur2)"/>
<ellipse cx="32" cy="47.2" rx="15.8" ry="3.1" fill="url(#{p}goldV)"/>
<ellipse cx="32" cy="46.4" rx="13.2" ry="2.1" fill="#fff3dd" opacity="0.5"/>
<path d="M19.4 31.4 h22.8 v7.4 c0 4.8 -3.9 7.5 -8.3 7.5 h-6.2 c-4.4 0 -8.3 -2.7 -8.3 -7.5 z" fill="url(#{p}cup)"/>
<path d="M19.4 31.4 h4.6 v14.9 h-1.4 c-2 0 -3.2 -1.5 -3.2 -3.8 z" fill="#ffffff" opacity="0.6"/>
<path d="M42.2 33.9 h3.5 a4.5 4.5 0 0 1 0 9 h-4.3" fill="none" stroke="url(#{p}goldV)" stroke-width="2.7" stroke-linecap="round"/>
<path d="M42.2 33.9 h3.5 a4.5 4.5 0 0 1 0 9 h-4.3" fill="none" stroke="#fff6e6" stroke-width="0.75" opacity="0.55" stroke-linecap="round"/>
<ellipse cx="30.8" cy="31.6" rx="11.4" ry="3" fill="url(#{p}coffee)"/>
<ellipse cx="27.6" cy="31.1" rx="6" ry="1.25" fill="#f0bd77" opacity="0.6" filter="url(#{p}blur)"/>
<path d="M23.5 31.5 c2.2 -1.3 5.2 -1.3 7.4 0" fill="none" stroke="#ffe6c2" stroke-width="0.75" opacity="0.7" stroke-linecap="round"/>
<path d="M25.6 26.4 c-1.7 -2.2 1.7 -3.3 0 -5.5 c-1.2 -1.6 0.5 -2.6 0.4 -3.8" fill="none" stroke="url(#{p}steam)" stroke-width="2" stroke-linecap="round" filter="url(#{p}blur)"/>
<path d="M31.8 25.2 c-1.7 -2.3 1.7 -3.4 0 -5.7 c-1.2 -1.6 0.5 -2.7 0.4 -3.9" fill="none" stroke="url(#{p}steam)" stroke-width="2.2" stroke-linecap="round" filter="url(#{p}blur)"/>
<path d="M38 26.4 c-1.7 -2.2 1.7 -3.3 0 -5.5 c-1.2 -1.6 0.5 -2.6 0.4 -3.8" fill="none" stroke="url(#{p}steam)" stroke-width="2" stroke-linecap="round" filter="url(#{p}blur)"/>
</g>'''


def logo_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="128" height="128" role="img" aria-label="Budget Home Coffee logo">
{emblem_defs("l")}
{emblem_group("l", 0, 0, 64)}
</svg>
'''


def og_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a170d"/><stop offset="0.55" stop-color="#4b2a15"/><stop offset="1" stop-color="#8a5224"/></linearGradient>
<radialGradient id="glow" cx="78%" cy="30%" r="55%"><stop offset="0" stop-color="#f3c27c" stop-opacity="0.35"/><stop offset="1" stop-color="#f3c27c" stop-opacity="0"/></radialGradient>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="tshadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000" flood-opacity="0.45"/></filter>
</defs>
<rect width="1200" height="630" fill="url(#bg)"/>
<rect width="1200" height="630" fill="url(#glow)"/>
<circle cx="1010" cy="170" r="230" fill="#f3c27c" opacity="0.06"/>
<circle cx="1100" cy="520" r="170" fill="#f3c27c" opacity="0.07"/>
<rect width="1200" height="630" filter="url(#grain)" opacity="0.08" style="mix-blend-mode:overlay"/>
{emblem_group("o", 855, 150, 300)}
<text x="80" y="300" font-family="Georgia, 'Times New Roman', serif" font-size="78" font-weight="700" fill="#fbeedb" filter="url(#tshadow)">Budget Home Coffee</text>
<text x="84" y="366" font-family="Arial, Helvetica, sans-serif" font-size="28" fill="#f3dcc0" opacity="0.9">Cafe-quality coffee at home, without the $1,000 price tag.</text>
<rect x="84" y="420" width="96" height="8" rx="4" fill="url(#lgold)" opacity="0.9"/>
<text x="84" y="560" font-family="Arial, Helvetica, sans-serif" font-size="20" font-weight="700" letter-spacing="4" fill="#f3dcc0" opacity="0.6">BREWING GUIDES · BUDGET GEAR · TROUBLESHOOTING</text>
<defs><linearGradient id="lgold" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffe7b0"/><stop offset="1" stop-color="#b97a33"/></linearGradient></defs>
</svg>
'''


def main():
    os.makedirs(os.path.join(STATIC, "covers"), exist_ok=True)
    with open(os.path.join(STATIC, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo_svg())
    with open(os.path.join(STATIC, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(logo_svg().replace('width="128" height="128"', 'width="64" height="64"'))
    with open(os.path.join(STATIC, "covers", "og-default.svg"), "w", encoding="utf-8") as f:
        f.write(og_svg())
    print("brand assets written: logo.svg, favicon.svg, covers/og-default.svg")


if __name__ == "__main__":
    main()
