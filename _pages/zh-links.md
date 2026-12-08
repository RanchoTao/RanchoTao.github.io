---
layout: archive
title: "友链"
permalink: /zh/links/
author_profile: true
lang: zh
translation_key: links
nav_key: links
---

<h1 data-scroll-title>友链</h1>

朋友们的网站。

{% include friend-links.html lang="zh" %}

## 交换友链

欢迎交换友链。请发邮件到 <a href="mailto:RanchoTao@gmail.com">RanchoTao@gmail.com</a>，附上网站名称、网址和一句话介绍。本站信息如下：

<div class="friend-self">
  <p><strong>名称</strong>：陶圣叶</p>
  <p><strong>网址</strong>：<a href="https://ranchotao.com">https://ranchotao.com</a></p>
  <p><strong>介绍</strong>：训练动力学、可解释性与认知增强</p>
  <p><strong>头像</strong>：<a href="https://ranchotao.com/images/avatar1_2607.jpg">https://ranchotao.com/images/avatar1_2607.jpg</a></p>
  <button class="btn friend-self__copy" type="button" data-copy-done="已复制">复制本站信息</button>
</div>

<script>
document.querySelectorAll(".friend-self__copy").forEach(function (b) {
  b.addEventListener("click", function () {
    var lines = Array.from(b.parentNode.querySelectorAll("p")).map(function (p) { return p.innerText; });
    navigator.clipboard.writeText(lines.join("\n")).then(function () { var t = b.textContent; b.textContent = b.dataset.copyDone; setTimeout(function () { b.textContent = t; }, 1500); });
  });
});
</script>
