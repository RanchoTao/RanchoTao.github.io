# 给在这个仓库里工作的 AI 代理

这是 ranchotao.com 的源码（Jekyll + AcademicPages，深灰模板）。Claude、Codex 等代理改这个仓库时，先读这里。

## 硬规则：写东西一定要配图

`_posts/` 里的每一篇笔记（中文版、英文版都算）都必须有自己的封面图。没有封面的文章过不了检查，部署会直接失败，不会上线。

1. 封面写在 front matter 的 `header.teaser`，文件放在 `images/posts/`。16:9，用 1600×900，WebP，600 KB 以内。
2. 一篇文章一张图，不同文章不能共用；同一篇的中英文版本可以共用。禁止用占位图 `default-cover.svg`。
3. 必须是彩色的。严禁黑白、灰度照片，封面和正文都一样。
4. 同时写 `header.teaser_alt`（一句话说清图里画了什么）和 `header.teaser_caption`（一两句话说明这张图和文章的关系，会显示在文章顶部的图下面）。
5. 图要和内容有关：画文章里的公式、结构、流程，或者用真实截图、本人拍的彩色照片。不要用无关的图库图片，不要用没有版权的图。
6. 文章讲到结构、流程或数据时，正文里再加图，同样放在 `images/posts/`，写好替代文字。长文没有正文配图时，检查会给出提示。

提交前运行：

```bash
pip install pillow pyyaml
python tools/check_post_images.py
```

## 怎么做封面

`tools/covers/make_covers.py` 用统一风格画封面：深色底、一种主色、左下角一行公式或短标签。照着已有的函数写一个新的，注册到 `COVERS`，然后运行：

```bash
python tools/covers/make_covers.py 文章的slug
```

需要 Pillow 和 Chrome 或 Edge。详细说明见 `docs/blog-post-guide.md`。
