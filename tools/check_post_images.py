#!/usr/bin/env python3
"""Every post must have its own cover image. Run before committing:

    python tools/check_post_images.py

The deploy workflow runs it too, so a post without a proper cover never goes
live. Rules (see AGENTS.md):

  * `header.teaser` is set, points to a file in images/posts/, and is not the
    placeholder default-cover.svg;
  * raster image (WebP, JPEG or PNG) so it also works as the share preview;
  * 16:9, at least 960 x 540 (1600 x 900 recommended), at most 600 KB;
  * in colour: black-and-white / greyscale images are not allowed;
  * not shared with a different post (the zh and -en versions of one post may
    share a cover).

Missing alt text, or a long post without any in-body figure, only produces a warning.
Needs Pillow and PyYAML:  pip install pillow pyyaml
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Missing dependencies. Run:  pip install pillow pyyaml")

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "_posts"
PLACEHOLDER = "/images/posts/default-cover.svg"
RASTER = {".webp", ".jpg", ".jpeg", ".png"}
MAX_BYTES = 600 * 1024
MIN_W, MIN_H = 960, 540
LONG_ZH_CHARS, LONG_EN_WORDS = 1500, 600  # suggest an in-body figure above this length


def front_matter(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        return None, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def colour_fraction(img: Image.Image) -> float:
    """Share of pixels whose channels differ by at least 12 (0 for a greyscale image)."""
    px = img.convert("RGB").resize((320, 180)).tobytes()
    hits = sum(1 for i in range(0, len(px), 3) if max(px[i:i + 3]) - min(px[i:i + 3]) >= 12)
    return hits / (320 * 180)


def main() -> int:
    errors, warnings = [], []
    used = defaultdict(set)  # cover path -> post groups using it

    posts = sorted(p for p in POSTS.glob("*") if p.suffix in {".md", ".markdown", ".html"})
    for post in posts:
        rel = post.relative_to(ROOT).as_posix()
        fm, body = front_matter(post)
        if fm is None:
            errors.append(f"{rel}: 没有 front matter")
            continue
        if fm.get("published") is False:
            continue
        header = fm.get("header") or {}
        cover = header.get("teaser") or fm.get("image")
        group = re.sub(r"-en$", "", post.stem)

        if not cover:
            errors.append(f"{rel}: 缺少封面图（header.teaser）。每篇笔记必须配图。")
            continue
        cover = str(cover)
        if cover == PLACEHOLDER or cover.endswith("default-cover.svg"):
            errors.append(f"{rel}: 封面还是占位图 default-cover.svg，请换成这篇文章自己的图。")
            continue
        used[cover].add(group)

        if "://" in cover:
            warnings.append(f"{rel}: 封面是外链 {cover}，建议放进 images/posts/ 自己托管。")
            continue
        file = ROOT / cover.lstrip("/")
        if not file.is_file():
            errors.append(f"{rel}: 封面文件不存在：{cover}")
            continue
        if file.suffix.lower() not in RASTER:
            errors.append(f"{rel}: 封面要用 WebP/JPEG/PNG（分享预览不支持 {file.suffix}）：{cover}")
            continue
        size = file.stat().st_size
        if size > MAX_BYTES:
            errors.append(f"{rel}: 封面 {size // 1024} KB，超过 600 KB，请压缩：{cover}")
        with Image.open(file) as img:
            w, h = img.size
            if w < MIN_W or h < MIN_H:
                errors.append(f"{rel}: 封面只有 {w}×{h}，至少 {MIN_W}×{MIN_H}（推荐 1600×900）：{cover}")
            if abs(w / h - 16 / 9) > 0.02:
                errors.append(f"{rel}: 封面比例 {w}×{h} 不是 16:9：{cover}")
            frac = colour_fraction(img)
            if frac < 0.03:
                errors.append(f"{rel}: 封面看起来是黑白/灰度图（彩色像素 {frac:.1%}）。严禁黑白照片：{cover}")

        if not header.get("teaser_alt"):
            warnings.append(f"{rel}: 建议写 header.teaser_alt（一句话说清图里画了什么）。")
        prose = re.sub(r"\$\$.*?\$\$|`[^`]*`|\]\([^)]*\)", "", body, flags=re.S)
        if fm.get("lang") == "zh":
            length, limit, unit = len(re.sub(r"\s+", "", prose)), LONG_ZH_CHARS, "字"
        else:
            length, limit, unit = len(re.findall(r"[A-Za-z]+", prose)), LONG_EN_WORDS, "词"
        if length > limit and not re.search(r"!\[|<img|<figure|<svg", body):
            warnings.append(f"{rel}: 正文约 {length} {unit}，还没有正文配图。讲到结构、流程或数据时，加一张图。")

    for cover, groups in used.items():
        if len(groups) > 1:
            errors.append(f"多篇不同的文章共用同一张封面 {cover}：{', '.join(sorted(groups))}")

    for w in warnings:
        print(f"提示  {w}")
    for e in errors:
        print(f"错误  {e}")
    print(f"检查了 {len(posts)} 篇文章：{len(errors)} 个错误，{len(warnings)} 条提示。")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
