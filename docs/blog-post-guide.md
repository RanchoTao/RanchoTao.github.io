# Blog post guide

## Create a post

Add a Markdown file to `_posts/`. Its filename must use Jekyll's
`YYYY-MM-DD-short-slug.md` format, for example:

```text
_posts/2026-07-25-digital-life.md
```

Start it with front matter like this:

```yaml
---
title: "What Makes a Digital System Alive?"
date: 2026-07-25
categories:
  - Research Notes
excerpt: "Toward a minimal formal definition of digital life."
header:
  teaser: /images/posts/digital-life-cover.webp
  teaser_alt: "One sentence saying what the image shows."
  teaser_caption: "Cover: one or two sentences linking the image to the post."
---
```

`excerpt` is recommended for a carefully written card summary. If it is omitted,
Jekyll's generated excerpt is used. The theme defaults enable the article layout,
author profile, and calculated reading time automatically.

## Images are required

Every post must have its own cover image. The cover appears on the notes card,
at the top of the article (with `teaser_caption` under it) and as the share
preview on X, WeChat and other platforms. A post without a proper cover fails
`tools/check_post_images.py`, and the deploy workflow stops, so it never goes
live with a placeholder.

The rules the check enforces:

- `header.teaser` points to a file in `images/posts/`; never the placeholder
  `default-cover.svg`.
- WebP, JPEG or PNG; 16:9; at least 960 × 540 (use 1600 × 900); at most 600 KB.
- In colour. Black-and-white or greyscale images are not allowed, in covers or
  in the body.
- One cover per post. The Chinese and `-en` versions of the same post may share it.

It also warns when `teaser_alt` is missing, and when a long post (over about
1,500 Chinese characters or 600 English words) has no image in the body. When a
post explains a structure, a process or some data, add a figure for it; store
it in `images/posts/` and use a Markdown image with alt text.

Run the check before committing:

```bash
pip install pillow pyyaml
python tools/check_post_images.py
```

### Making a cover

Draw what the post is actually about: its formula, structure or process, a real
screenshot, or your own colour photo. No unrelated stock images and nothing you
don't have the rights to.

`tools/covers/make_covers.py` draws the existing covers with one shared style
(dark base, one accent colour, a small formula or label at the bottom left). To
add one, write a motif function next to the existing ones, register it in
`COVERS`, and run:

```bash
python tools/covers/make_covers.py your-slug
```

It writes `images/posts/your-slug-cover.webp`. It needs Pillow and Chrome or
Edge (set `CHROME=/path/to/browser` if it is not found).

## Preview locally

Install the repository's Ruby dependencies once, then run:

```bash
bundle install
bundle exec jekyll serve
```

Open `http://127.0.0.1:4000/blog/`. Drafts remain unpublished unless the server is
started with `bundle exec jekyll serve --drafts`.
