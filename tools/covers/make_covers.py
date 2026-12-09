#!/usr/bin/env python3
"""Cover images for the notes on ranchotao.com.

Every post must have its own cover (see AGENTS.md and docs/blog-post-guide.md).
This script draws covers as SVG with one shared style kit and renders them to
1600 x 900 WebP files in images/posts/ with a headless Chrome or Edge.

    python tools/covers/make_covers.py              # render every cover
    python tools/covers/make_covers.py pruning      # render one cover
    python tools/covers/make_covers.py --svg        # also keep the .svg sources

New post: write a motif function that returns SVG for the middle layer (look at
the ones below), register it in COVERS with an accent color, run the script,
then set `header.teaser` in the post's front matter. Draw something the post is
actually about: a formula, a structure, a process. No greyscale images.

Needs Python 3.9+, Pillow, and Chrome/Edge (set CHROME=/path/to/browser if it
is not found). Fonts fall back gracefully; the reference renders use Latin
Modern Roman and DejaVu Sans Mono.
"""

from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "images" / "posts"
W, H = 1600, 900

SERIF = "'Latin Modern Roman','CMU Serif','STIX Two Text','Cambria Math','Times New Roman',serif"
MONO = "'DejaVu Sans Mono','JetBrains Mono',Consolas,Menlo,monospace"
INK = "#e9edf4"  # near-white used for text and neutral strokes


# --------------------------------------------------------------------------
# Style kit
# --------------------------------------------------------------------------

def frame(motif: str, *, accent: str, glow_at=(0.62, 0.45), caption: str = "", seed: int = 7) -> str:
    """Shared background (dark base, accent glow, grain, vignette) and caption."""
    gx, gy = glow_at
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <radialGradient id="kit-glow" cx="{gx}" cy="{gy}" r="0.62">
    <stop offset="0" stop-color="{accent}" stop-opacity="0.22"/>
    <stop offset="0.55" stop-color="{accent}" stop-opacity="0.06"/>
    <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="kit-vignette" cx="0.5" cy="0.5" r="0.8">
    <stop offset="0.58" stop-color="#000" stop-opacity="0"/>
    <stop offset="1" stop-color="#000" stop-opacity="0.55"/>
  </radialGradient>
  <filter id="kit-grain" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{seed}" stitchTiles="stitch"/>
    <feColorMatrix type="saturate" values="0"/>
    <feComponentTransfer><feFuncA type="table" tableValues="0 0.075"/></feComponentTransfer>
  </filter>
  <filter id="bloom-s" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="bloom" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="bloom-l" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><feGaussianBlur stdDeviation="16"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="#0f1116"/>
<rect width="{W}" height="{H}" fill="url(#kit-glow)"/>
{motif}
<rect width="{W}" height="{H}" fill="#fff" filter="url(#kit-grain)"/>
<rect width="{W}" height="{H}" fill="url(#kit-vignette)"/>
{caption}
</svg>"""


def glow(svg: str, *, blur: str = "bloom", strength: float = 0.75) -> str:
    """Draw `svg` twice: a blurred copy underneath for bloom, the crisp copy on top."""
    return f'<g filter="url(#{blur})" opacity="{strength}">{svg}</g>{svg}'


def caption(content: str, *, size: int = 32, x: int = 72, y: int = 826, opacity: float = 0.72) -> str:
    return (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" '
            f'fill="{INK}" fill-opacity="{opacity}">{content}</text>')


def it(s: str) -> str:  # italic math variable
    return f'<tspan font-style="italic">{s}</tspan>'


def sub(s: str) -> str:
    return f'<tspan baseline-shift="-0.24em" font-size="64%">{s}</tspan>'


def sup(s: str) -> str:
    return f'<tspan baseline-shift="0.5em" font-size="64%">{s}</tspan>'


MATH = "'Latin Modern Math','STIX Two Math','Cambria Math',serif"


def op(s: str) -> str:  # operators missing from text fonts, e.g. the Kronecker product
    return f'<tspan font-family="{MATH}">{s}</tspan>'


def mix(c1, c2, t):
    return tuple(a + (b - a) * t for a, b in zip(c1, c2))


def ramp(stops, t):
    """Piecewise-linear color ramp; stops = [(pos, (r, g, b)), ...]."""
    t = min(max(t, 0.0), 1.0)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return mix(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
    return stops[-1][1]


def hexc(rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(int(round(v)) for v in rgb))


def polyline(points) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


# --------------------------------------------------------------------------
# Motifs
# --------------------------------------------------------------------------

MAGMA = [(0.0, (68, 34, 125)), (0.28, (146, 45, 140)), (0.52, (226, 79, 98)),
         (0.76, (249, 150, 66)), (1.0, (254, 228, 140))]


def importance_times_urgency() -> str:
    """Iso-priority lines of P = I x U are hyperbolas; the top-right is 'do now'."""
    x0, x1, y0, y1 = 250, 1440, 760, 118

    def pt(u, i):
        return x0 + u * (x1 - x0), y0 - i * (y0 - y1)

    levels = 30
    cmin, cmax = 0.012, 0.9
    lines = []
    for k in range(levels):
        t = k / (levels - 1)
        c = cmin * (cmax / cmin) ** t
        n, umin, umax = 120, c / 1.12, 1.06  # run a little past the plot edges, then fade out
        pts = [pt(u, c / u) for u in (umin * (umax / umin) ** (j / (n - 1)) for j in range(n))]
        col = hexc(ramp(MAGMA, t))
        lines.append(f'<path d="{polyline(pts)}" fill="none" stroke="{col}" '
                     f'stroke-width="{1.1 + 1.7 * t:.2f}" stroke-opacity="{0.28 + 0.62 * t:.2f}"/>')
    fades = (
        '<defs>'
        '<linearGradient id="iu-top" gradientUnits="userSpaceOnUse" x1="0" y1="44" x2="0" y2="132">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
        '<linearGradient id="iu-right" gradientUnits="userSpaceOnUse" x1="1512" y1="0" x2="1432" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
        f'<mask id="iu-m-top" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" fill="url(#iu-top)"/></mask>'
        f'<mask id="iu-m-right" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" fill="url(#iu-right)"/></mask>'
        '</defs>')
    contours = (fades + '<g mask="url(#iu-m-top)"><g mask="url(#iu-m-right)">'
                + glow("".join(lines), blur="bloom", strength=0.55) + "</g></g>")

    rng = random.Random(11)
    tasks = []
    while len(tasks) < 26:
        u, i = rng.uniform(0.07, 0.96), rng.uniform(0.07, 0.95)
        if all((u - a) ** 2 + (i - b) ** 2 > 0.0075 for a, b in tasks):
            tasks.append((u, i))
    tasks.sort(key=lambda p: p[0] * p[1], reverse=True)
    dots = []
    for rank, (u, i) in enumerate(tasks):
        x, y = pt(u, i)
        t = math.log(max(u * i, cmin) / cmin) / math.log(cmax / cmin)
        col = hexc(ramp(MAGMA, t))
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4.5 + 5 * t:.1f}" fill="{col}"/>')
        if rank < 3:
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{19 + 3 * t:.1f}" fill="none" '
                        f'stroke="{INK}" stroke-opacity="0.75" stroke-width="1.6"/>')
            dots.append(f'<text x="{x + 26:.1f}" y="{y - 22:.1f}" font-family="{MONO}" font-size="20" '
                        f'fill="{INK}" fill-opacity="0.8">{rank + 1}</text>')
    dots_svg = "".join(dots)

    axes = (f'<g stroke="{INK}" stroke-opacity="0.38" stroke-width="1.6" fill="none">'
            f'<path d="M{x0},{y0} H{x1 + 34}"/><path d="M{x0},{y0} V{y1 - 34}"/></g>'
            f'<g fill="{INK}" fill-opacity="0.45">'
            f'<path d="M{x1 + 46},{y0} l-14,-6 v12 z"/><path d="M{x0},{y1 - 46} l-6,14 h12 z"/></g>'
            f'<text x="{x1 + 30}" y="{y0 + 44}" font-family="{SERIF}" font-style="italic" font-size="36" '
            f'fill="{INK}" fill-opacity="0.72">U</text>'
            f'<text x="{x0 - 44}" y="{y1 - 22}" font-family="{SERIF}" font-style="italic" font-size="36" '
            f'fill="{INK}" fill-opacity="0.72">I</text>')

    return contours + axes + glow(dots_svg, blur="bloom-s", strength=0.8)


def hadamard_not_rigid() -> str:
    """Sylvester's H_32 = H_2 (x)5, grown from the 2x2 seed; green cells = a few edits (schematic)."""
    n, pitch, cell = 32, 22, 18.5
    size = n * pitch - (pitch - cell)
    gx, gy = W - 132 - size, (H - size) / 2
    plus, minus = "#7383ff", "#1b2038"
    rng = random.Random(3)
    edits = set()
    while len(edits) < 40:
        edits.add((rng.randrange(n), rng.randrange(n)))
    cells, hot = [], []
    for r in range(n):
        for c in range(n):
            x, y = gx + c * pitch, gy + r * pitch
            if (r, c) in edits:
                hot.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell}" height="{cell}" rx="2.5" fill="#43e39b"/>')
                continue
            positive = bin(r & c).count("1") % 2 == 0
            cells.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell}" height="{cell}" rx="2.5" '
                         f'fill="{plus if positive else minus}" fill-opacity="{0.86 if positive else 1}"/>')
    matrix = "".join(cells)

    # The 2x2 seed on the left; its fifth Kronecker power is the matrix on the right.
    s, sp = 58, 66
    sx, sy = 196, H / 2 - (sp + s) / 2
    seed = []
    for r in range(2):
        for c in range(2):
            positive = not (r == 1 and c == 1)
            seed.append(f'<rect x="{sx + c * sp}" y="{sy + r * sp}" width="{s}" height="{s}" rx="6" '
                        f'fill="{plus if positive else minus}" fill-opacity="{0.86 if positive else 1}" '
                        f'stroke="{plus}" stroke-opacity="0.55" stroke-width="1.5"/>')
            seed.append(f'<text x="{sx + c * sp + s / 2}" y="{sy + r * sp + s / 2 + 10}" text-anchor="middle" '
                        f'font-family="{SERIF}" font-size="30" fill="{INK}" fill-opacity="0.9">'
                        f'{"+" if positive else "−"}</text>')
    ax0, ax1, ay = sx + sp + s + 54, gx - 58, H / 2
    arrow = (f'<path d="M{ax0},{ay} H{ax1}" stroke="{INK}" stroke-opacity="0.4" stroke-width="1.6"/>'
             f'<path d="M{ax1 + 12},{ay} l-14,-6 v12 z" fill="{INK}" fill-opacity="0.5"/>'
             f'<text x="{(ax0 + ax1) / 2}" y="{ay - 22}" text-anchor="middle" font-family="{SERIF}" '
             f'font-size="36" fill="{INK}" fill-opacity="0.78">{op("⊗")}{sup("5")}</text>')

    return (glow(matrix, blur="bloom-l", strength=0.3) + glow("".join(hot), blur="bloom", strength=0.9)
            + "".join(seed) + arrow)


LINES = {"study": "#5cb8ff", "career": "#f6b24f", "health": "#62d6a0"}


def pruning_the_list() -> str:
    """Close to two hundred leaves; three main lines kept, a few live items each, the rest cut."""
    max_depth = 7

    def build(seed):
        rng = random.Random(seed)
        segs, leaves = [], []

        def grow(p, ang, length, depth, line, kept, width):
            end = (p[0] + length * math.sin(ang), p[1] - length * math.cos(ang))
            segs.append((p, end, line, kept, width))
            if depth == max_depth:
                leaves.append((end, line, kept))
                return
            last_kept = kept and depth == max_depth - 1
            k = 3 if last_kept or (depth >= 3 and rng.random() < 0.035) else 2
            spread = math.radians(rng.uniform(15, 25)) * (1.45 if last_kept else 1.0)
            kids = [ang + spread * (j - (k - 1) / 2) * (1.15 if k == 2 else 1.0) + math.radians(rng.uniform(-5, 5))
                    for j in range(k)]
            if not kept:
                keep = set()
            elif last_kept:
                keep = set(range(k))
            else:  # follow the branch's own direction, cut the side shoots
                keep = {min(range(k), key=lambda j: abs(kids[j] - ang * 0.92))}
            for j, a in enumerate(kids):
                start = end
                if kept and j not in keep:  # leave a small gap where the shoot was cut
                    start = (end[0] + 9 * math.sin(a), end[1] - 9 * math.cos(a))
                grow(start, a, length * rng.uniform(0.76, 0.84), depth + 1, line, j in keep, width * 0.74)

        trunk_top = (800, 742)
        segs.append(((800, 900), trunk_top, None, True, 11))
        for line, a in zip(LINES, (-40, 0, 40)):
            grow(trunk_top, math.radians(a), 150 if a else 165, 1, line, True, 7.2)
        return segs, leaves

    seed = 29
    while True:  # deterministic: the first seed whose tree has 190-199 leaves ("close to two hundred")
        segs, leaves = build(seed)
        if 190 <= len(leaves) <= 199:
            break
        seed += 1

    def seg_svg(sg, color, opacity, width):
        (xa, ya), (xb, yb) = sg[0], sg[1]
        return (f'<path d="M{xa:.1f},{ya:.1f} L{xb:.1f},{yb:.1f}" stroke="{color}" stroke-opacity="{opacity}" '
                f'stroke-width="{width:.2f}" stroke-linecap="round"/>')

    cut = "".join(seg_svg(sg, "#6d7890", 0.34, max(sg[4] * 0.6, 0.9)) for sg in segs if not sg[3])
    cut_leaves = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#8b96ab" fill-opacity="0.5"/>'
                         for (x, y), _, kept in leaves if not kept)
    kept = "".join(seg_svg(sg, LINES.get(sg[2], "#efe6d6"), 0.95, sg[4]) for sg in segs if sg[3])
    kept_leaves = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{LINES[line]}"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#fff" fill-opacity="0.85"/>'
        for (x, y), line, k in leaves if k)
    print(f"  pruning: seed {seed}, {len(leaves)} leaves, {sum(1 for l in leaves if l[2])} kept")
    return cut + cut_leaves + glow(kept, blur="bloom", strength=0.7) + glow(kept_leaves, blur="bloom", strength=0.9)


def from_idea_to_evidence() -> str:
    """Ideas pass four checks. Failures are logged under the gate that stopped them;
    the few survivors become evidence."""
    rng = random.Random(8)
    gates, mid = [610, 815, 1020, 1225], 440
    pass_rate = [0.5, 0.5, 0.55, 0.62]
    cyan, coral, gold = "#5fd4f4", "#ff7a6b", "#f5c451"
    fail_cols, sq, gap = 10, 8, 4
    ledger_x, ledger_y, lsq, lgap, lcols = 1318, 372, 26, 10, 3

    def bez(a, b):
        dx = (b[0] - a[0]) / 2
        return f" C{a[0] + dx:.1f},{a[1]:.1f} {b[0] - dx:.1f},{b[1]:.1f} {b[0]:.1f},{b[1]:.1f}"

    dots, lost, hits, records, survivors = [], [], [], [], []
    fails = [0, 0, 0, 0]
    for _ in range(150):
        px, py = rng.gauss(300, 80), min(max(rng.gauss(mid, 130), 170), 720)
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rng.uniform(1.6, 3.4):.1f}" fill="{cyan}" '
                    f'fill-opacity="{rng.uniform(0.35, 0.95):.2f}"/>')
        d, here, fate = f"M{px:.1f},{py:.1f}", (px, py), None
        for k, g in enumerate(gates):
            yk = mid + (py - mid) * 0.6 ** (k + 1)
            d += bez(here, (g - 10, yk))
            here = (g - 10, yk)
            if rng.random() > pass_rate[k]:
                fate = k
                break
            here = (g + 10, yk)
            d += f" L{here[0]:.1f},{here[1]:.1f}"
        if fate is None:
            survivors.append((d, here))
            continue
        lost.append(f'<path d="{d}" fill="none" stroke="{cyan}" stroke-opacity="0.17" stroke-width="1"/>')
        hits.append(f'<circle cx="{here[0]:.1f}" cy="{here[1]:.1f}" r="2.4" fill="{coral}" fill-opacity="0.85"/>')
        i = fails[fate]
        fails[fate] += 1
        x = gates[fate] - (fail_cols * (sq + gap) - gap) / 2 + (i % fail_cols) * (sq + gap)
        records.append(f'<rect x="{x:.1f}" y="{712 + (i // fail_cols) * (sq + gap)}" width="{sq}" height="{sq}" '
                       f'rx="1.5" fill="{coral}" fill-opacity="0.8"/>')

    wins, ledger = [], []
    for i, (d, here) in enumerate(survivors):
        slot = (ledger_x + (i % lcols) * (lsq + lgap), ledger_y + (i // lcols) * (lsq + lgap) + lsq / 2)
        wins.append(f'<path d="{d}{bez(here, slot)}" fill="none" stroke="url(#evidence-flow)" '
                    f'stroke-opacity="0.9" stroke-width="1.6"/>')
        ledger.append(f'<rect x="{slot[0]:.1f}" y="{slot[1] - lsq / 2:.1f}" width="{lsq}" height="{lsq}" rx="3.5" '
                      f'fill="{gold}"/>')
    print(f"  evidence: {len(survivors)} survivors, failures per gate {fails}")

    gate_svg = "".join(
        f'<path d="M{g},178 V676" stroke="{INK}" stroke-opacity="0.34" stroke-width="1.6"/>'
        f'<text x="{g}" y="150" text-anchor="middle" font-family="{MONO}" font-size="19" fill="{INK}" '
        f'fill-opacity="0.5">0{i + 1}</text>' for i, g in enumerate(gates))
    grad = ('<defs><linearGradient id="evidence-flow" gradientUnits="userSpaceOnUse" x1="300" y1="0" x2="1300" y2="0">'
            f'<stop offset="0" stop-color="{cyan}"/><stop offset="1" stop-color="{gold}"/></linearGradient></defs>')
    return (grad + "".join(lost) + gate_svg + "".join(dots) + glow("".join(hits), blur="bloom-s", strength=0.6)
            + "".join(records) + glow("".join(wins), blur="bloom-s", strength=0.8)
            + glow("".join(ledger), blur="bloom", strength=0.8))


NOTE_COLORS = {"evidence": "#f5c451", "priority": "#f97b4f", "pruning": "#62d6a0",
               "lean": "#7d8cff", "log": "#ffb547"}


def november_log() -> str:
    """Notes from 10.17 to 11.23: a long quiet stretch, then four notes in six days.
    The waves under the line stand for the work that happened but was not written down."""
    x0, x1, base = 150, 1450, 470
    days, today = 44, 37  # 10.17 -> 11.30; 11.23 is day 37

    def X(d):
        return x0 + d * (x1 - x0) / days

    deep = (f'<defs><linearGradient id="nov-deep" gradientUnits="userSpaceOnUse" x1="0" y1="{base}" x2="0" y2="{H}">'
            '<stop offset="0" stop-color="#2a2878" stop-opacity="0.55"/>'
            '<stop offset="0.6" stop-color="#1b1a4d" stop-opacity="0.25"/>'
            '<stop offset="1" stop-color="#111" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="nov-fade" gradientUnits="userSpaceOnUse" x1="{x0 - 10}" y1="0" x2="{x1 + 60}" y2="0">'
            '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset="{100 / (x1 + 70 - x0):.3f}" stop-color="#fff"/>'
            f'<stop offset="{(X(today) - x0 + 10) / (x1 + 70 - x0):.3f}" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="nov-m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="url(#nov-fade)"/></mask></defs>'
            f'<rect x="{x0}" y="{base}" width="{x1 - x0}" height="{H - base}" fill="url(#nov-deep)" mask="url(#nov-m)"/>')

    rng = random.Random(4)
    palette = ["#4b54d6", "#6a52cf", "#3d7fd0", "#7c5ad8", "#4a64e0", "#5f49b8", "#3a8fc9"]
    waves = []
    for w, col in enumerate(palette):
        comps = [(rng.uniform(0.005, 0.018), rng.uniform(0, 6.3), rng.uniform(8, 22)) for _ in range(3)]
        yc = base + 92 + w * 24
        pts = []
        for j in range(260):
            x = x0 + (x1 - x0) * j / 259
            env = math.sin(math.pi * j / 259) ** 0.6
            pts.append((x, yc + env * sum(a * math.sin(f * x + ph) for f, ph, a in comps)))
        waves.append(f'<path d="{polyline(pts)}" fill="none" stroke="{col}" stroke-opacity="{0.5 + 0.06 * w:.2f}" '
                     f'stroke-width="1.8"/>')
    waves_svg = f'<g mask="url(#nov-m)">{glow("".join(waves), blur="bloom", strength=0.7)}</g>'

    ticks = []
    for d in range(days + 1):
        major = d in (0, 15, today, days)
        ticks.append(f'<path d="M{X(d):.1f},{base} V{base + (16 if major else 7)}" stroke="{INK}" '
                     f'stroke-opacity="{0.55 if d <= today else 0.22}" stroke-width="1.4"/>')
    labels = "".join(
        f'<text x="{X(d):.1f}" y="{base + 44}" text-anchor="middle" font-family="{MONO}" font-size="19" '
        f'fill="{INK}" fill-opacity="{0.66 if d <= today else 0.3}">{t}</text>'
        for d, t in ((0, "10.17"), (15, "11.01"), (today, "11.23"), (days, "11.30")))
    line = (f'<path d="M{x0},{base} H{X(today):.1f}" stroke="{INK}" stroke-opacity="0.62" stroke-width="2"/>'
            f'<path d="M{X(today):.1f},{base} H{x1}" stroke="{INK}" stroke-opacity="0.22" stroke-width="2" '
            'stroke-dasharray="2 7"/>')

    # (day, height above the line, which note); the two notes of 11.23 share one stem
    notes = [(0, 190, "evidence"), (32, 250, "priority"), (36, 205, "pruning"), (today, 250, "lean"), (today, 330, "log")]
    stems, heads = [], []
    for d, hgt, key in notes:
        x, y = X(d), base - hgt
        if key != "lean":
            stems.append(f'<path d="M{x:.1f},{base} V{y:.1f}" stroke="{NOTE_COLORS[key]}" stroke-opacity="0.8" '
                         'stroke-width="2"/>')
        r = 15 if key == "log" else 10
        heads.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{NOTE_COLORS[key]}"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.38:.1f}" fill="#fff" fill-opacity="0.85"/>')
    lx, ly = X(today), base - 330
    ripples = "".join(f'<circle cx="{lx:.1f}" cy="{ly}" r="{26 + 20 * k}" fill="none" stroke="{NOTE_COLORS["log"]}" '
                      f'stroke-opacity="{0.55 * 0.7 ** k:.2f}" stroke-width="1.6"/>' for k in range(4))

    return (deep + waves_svg + "".join(ticks) + line + labels + glow("".join(stems), blur="bloom-s", strength=0.7)
            + ripples + glow("".join(heads), blur="bloom", strength=0.9))


# --------------------------------------------------------------------------
# Registry: output file -> (motif, accent color, glow center, caption)
# --------------------------------------------------------------------------

COVERS = {
    "importance-times-urgency": (importance_times_urgency, "#f97b4f", (0.8, 0.2),
                                 caption(f'{it("P")} = {it("I")} × {it("U")}({it("ρ")}{sub("14")}) / {it("h")}{sup("0.3")}')),
    "from-p-vs-np-to-a-pull-request": (hadamard_not_rigid, "#5b6cff", (0.7, 0.5),
                                       caption(f'{it("H")}{sub("32")} = {it("H")}{sub("2")}{sup(op("⊗") + "5")}')),
    "pruning-the-list": (pruning_the_list, "#62d6a0", (0.5, 0.42), caption("≈ 200 → 3")),
    "from-idea-to-evidence": (from_idea_to_evidence, "#f5c451", (0.84, 0.47), caption("idea → evidence")),
    "november-log": (november_log, "#ffb547", (0.82, 0.3), caption("2026 · 10.17 → 11.23")),
}


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def find_browser() -> str:
    env = os.environ.get("CHROME")
    if env:
        return env
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    for path in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(path):
            return path
    sys.exit("No Chrome or Edge found. Set CHROME=/path/to/browser and run again.")


def render(svg: str, out: Path, browser: str, keep_svg: bool) -> None:
    from PIL import Image

    with tempfile.TemporaryDirectory() as tmp:
        src, png = Path(tmp) / "cover.svg", Path(tmp) / "cover.png"
        src.write_text(svg, encoding="utf-8")
        cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
               f"--window-size={W},{H}", "--default-background-color=00000000", f"--screenshot={png}", src.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        Image.open(png).convert("RGB").save(out, "WEBP", quality=88, method=6)
        if keep_svg:
            shutil.copy(src, out.with_suffix(".svg"))


def main(argv) -> None:
    keep_svg = "--svg" in argv
    names = [a for a in argv if not a.startswith("--")] or list(COVERS)
    browser = find_browser()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in names:
        motif, accent, glow_at, cap = COVERS[name]
        out = OUT_DIR / f"{name}-cover.webp"
        render(frame(motif(), accent=accent, glow_at=glow_at, caption=cap), out, browser, keep_svg)
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1:])
