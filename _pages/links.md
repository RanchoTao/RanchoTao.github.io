---
layout: archive
title: "Links"
permalink: /links/
author_profile: true
lang: en
translation_key: links
nav_key: links
---

<h1 data-scroll-title>Links</h1>

Websites of friends.

{% include friend-links.html lang="en" %}

## Exchange links

Happy to exchange links. Email <a href="mailto:RanchoTao@gmail.com">RanchoTao@gmail.com</a> with your site's name, URL, and a one-line description. Details for this site:

<div class="friend-self">
  <p><strong>Name</strong>: Shengye Tao</p>
  <p><strong>URL</strong>: <a href="https://ranchotao.com">https://ranchotao.com</a></p>
  <p><strong>About</strong>: Training dynamics, interpretability, and cognitive augmentation</p>
  <p><strong>Avatar</strong>: <a href="https://ranchotao.com/images/avatar1_2607.jpg">https://ranchotao.com/images/avatar1_2607.jpg</a></p>
  <button class="btn friend-self__copy" type="button" data-copy-done="Copied">Copy site info</button>
</div>

<script>
document.querySelectorAll(".friend-self__copy").forEach(function (b) {
  b.addEventListener("click", function () {
    var lines = Array.from(b.parentNode.querySelectorAll("p")).map(function (p) { return p.innerText; });
    navigator.clipboard.writeText(lines.join("\n")).then(function () { var t = b.textContent; b.textContent = b.dataset.copyDone; setTimeout(function () { b.textContent = t; }, 1500); });
  });
});
</script>
