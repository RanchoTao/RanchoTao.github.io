---
permalink: /
title: "Shengye Tao"
author_profile: true
lang: en
translation_key: home
nav_key: home
redirect_from: 
  - /about/
  - /about.html
---

<section class="home-hero">
  <h1 data-scroll-title>Shengye Tao</h1>
  <p class="home-subtitle">Undergraduate in Mathematics &amp; AI, BIMSA</p>
  <p>
    I study how training shapes what happens inside neural networks: from the theory of gradient-flow
    dynamics to the interpretability of language models across pretraining.
    In the longer run, I want to turn this kind of understanding into tools that augment human cognition.
  </p>
  <p class="home-actions">
    <a class="btn btn--primary" href="https://github.com/RanchoTao">GitHub</a>
    <a class="btn" href="{{ '/notes/' | relative_url }}">Notes</a>
    <a class="btn" href="{{ '/cv/' | relative_url }}">CV</a>
    <a class="btn" href="{{ '/status/' | relative_url }}">Player Stats</a>
  </p>
</section>

## Current Roles

<div class="work-grid">
  <article class="work-card">
    <p class="work-status">Sep 2026 – Present</p>
    <h3>Research Assistant Intern</h3>
    <p>Beijing Institute of Mathematical Sciences and Applications (BIMSA)</p>
  </article>
  <article class="work-card">
    <p class="work-status">Sep 2026 – Present</p>
    <h3>Youth Assistant</h3>
    <p>Renmin University of China–Westlake University Joint Institute for Future Humanity</p>
  </article>
  <article class="work-card">
    <p class="work-status">Oct 2025 – Present</p>
    <h3>Undergraduate in Mathematics &amp; AI</h3>
    <p>Beijing Institute of Mathematical Sciences and Applications (BIMSA)</p>
  </article>
</div>

## Research

<div class="work-grid">
  <article class="work-card research-card">
    <h3>Interpretability · Pretraining</h3>
    <p class="work-title">Persistent Depth Ordering amid Shifting Block-Bypass Responses in Language Model Pretraining</p>
    <p>Shengye Tao, Yinzhu Cheng, Haihua Xie · 2026 · Preprint</p>
    <p>A larger effect when a block is bypassed does not mean the model relies on that block more: response sizes shift across pretraining, while the depth ordering stays persistent.</p>
    <p class="artifact-links"><a href="https://arxiv.org/abs/2610.01165">arXiv</a> · <a href="https://arxiv.org/pdf/2610.01165">PDF</a></p>
  </article>
  <article class="work-card research-card">
    <h3>Training Dynamics · Theory</h3>
    <p class="work-title">When Parameter Gradient Flows Close in Representation Space</p>
    <p>Shengye Tao · 2026 · Preprint</p>
    <p>When does gradient flow on parameters induce a self-contained dynamics on what the network represents? Only balanced initialization closes, and the closed dynamics is a unique square-root flow.</p>
    <p class="artifact-links"><a href="https://arxiv.org/abs/2610.27474">arXiv</a> · <a href="https://arxiv.org/pdf/2610.27474">PDF</a></p>
  </article>
  <article class="work-card research-card">
    <h3>Cognitive Augmentation</h3>
    <p class="work-title">Visual Deadline</p>
    <p>A live planning product that combines importance, deadlines, and remaining work into an explainable priority, and learns each user's value ordering from the choices they actually make.</p>
    <p class="artifact-links"><a href="https://visualdeadline.com">Website</a> · <a href="https://github.com/RanchoTao/Visual-Deadline">GitHub</a></p>
  </article>
</div>

{% assign english_posts = site.posts | where: "lang", "en" %}
<section class="notes-section" aria-labelledby="recent-notes-title">
  <div class="notes-section__header">
    <h2 id="recent-notes-title">Recent Notes</h2>
    <a class="notes-section__all" href="{{ '/notes/' | relative_url }}">View all notes →</a>
  </div>
  {% if english_posts.size > 0 %}
    <div class="post-card-grid">
      {% for post in english_posts limit:3 %}
        {% include post-card.html post=post %}
      {% endfor %}
    </div>
  {% else %}
    <p>New English research notes are on the way.</p>
  {% endif %}
</section>

