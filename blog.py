# -*- coding: utf-8 -*-
"""Blog for srijanresearch.com: reads blog/*.md (front matter + Markdown) and builds
blog.html plus one blog-<slug>.html page per post.

Front matter keys (one per line, between --- lines):
  title, slug, date (YYYY-MM-DD), category, description (<=160 chars ideal),
  keywords (comma separated), service (a service slug from content.py, used for the CTA)
"""
import datetime
import json
import math
import os
import re
from html import escape as e

import markdown

BLOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blog")


def load_posts():
    posts = []
    if not os.path.isdir(BLOG_DIR):
        return posts
    for name in sorted(os.listdir(BLOG_DIR)):
        if not name.endswith(".md"):
            continue
        raw = open(os.path.join(BLOG_DIR, name), encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m:
            raise ValueError(f"{name}: missing front matter")
        meta = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        for req in ("title", "slug", "date", "category", "description", "keywords", "service"):
            if not meta.get(req):
                raise ValueError(f"{name}: front matter needs '{req}'")
        datetime.date.fromisoformat(meta["date"])
        md = markdown.Markdown(extensions=["extra", "sane_lists", "toc"],
                               extension_configs={"toc": {"toc_depth": "2-2"}})
        html = md.convert(m.group(2).strip())
        # external links open in a new tab
        html = re.sub(r'<a href="(https?://(?!srijanresearch\.com)[^"]+)"',
                      r'<a href="\1" target="_blank" rel="noopener"', html)
        words = len(re.findall(r"\w+", m.group(2)))
        meta.update(html=html, toc=md.toc_tokens, minutes=max(3, math.ceil(words / 200)),
                    path=f"blog-{meta['slug']}.html",
                    kw=[k.strip() for k in meta["keywords"].split(",") if k.strip()])
        posts.append(meta)
    posts.sort(key=lambda p: (p["date"], p["title"]), reverse=True)
    if len({p["slug"] for p in posts}) != len(posts):
        raise ValueError("duplicate blog slugs")
    return posts


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def post_card(p, icon):
    return f"""<article class="post-card reveal">
  <span class="post-cat">{e(p['category'])}</span>
  <h3><a href="{p['path']}">{e(p['title'])}</a></h3>
  <p>{e(p['description'])}</p>
  <div class="post-foot"><span>{nice_date(p['date'])} · {p['minutes']} min read</span><a class="link-arrow" href="{p['path']}" aria-label="Read: {e(p['title'])}">Read {icon("arrow")}</a></div>
</article>"""


def build_blog(ctx):
    """ctx: dict of helpers from build.py (page, icon, cta_band, svc_by_slug, SITE, BRAND, WA_GREETING)."""
    page, icon, cta_band = ctx["page"], ctx["icon"], ctx["cta_band"]
    SITE, BRAND, WA = ctx["SITE"], ctx["BRAND"], ctx["WA_GREETING"]
    posts = load_posts()

    cards = "".join(post_card(p, icon) for p in posts) or '<p>New guides are on the way.</p>'
    cats = sorted({p["category"] for p in posts})
    body = f"""<section class="page-hero">
  <div class="container">
    <p class="crumbs"><a href="index.html">Home</a> / <span aria-current="page">Blog</span></p>
    <span class="kicker">Research guides</span>
    <h1>Research &amp; PhD guides</h1>
    <p class="lead">Practical, plain-English guides for PhD scholars and researchers on topic selection, writing, data analysis, journal selection and publication.</p>
  </div>
</section>
<section class="section section-white">
  <div class="container">
    <p class="blog-count">{len(posts)} guide{'s' if len(posts) != 1 else ''}{(' · ' + ', '.join(e(c) for c in cats)) if cats else ''}</p>
    <div class="post-grid">{cards}</div>
  </div>
</section>
{cta_band()}"""
    blog_ld = json.dumps({"@context": "https://schema.org", "@type": "Blog", "name": f"{BRAND} — Research & PhD guides",
                          "url": f"{SITE}/blog.html", "inLanguage": "en-IN",
                          "publisher": {"@type": "Organization", "name": BRAND, "url": SITE + "/"},
                          "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": f"{SITE}/{p['path']}",
                                        "datePublished": p["date"]} for p in posts]}, ensure_ascii=False)
    page("blog.html", "Research & PhD Guides — Blog",
         "Free guides for PhD scholars on research topics, thesis and paper writing, data analysis, journal selection and publication.",
         body, active="blog.html",
         keywords=["PhD guides", "research paper writing tips", "thesis writing guide", "journal publication guide",
                   "PhD blog India", "research methodology guide", "Scopus journal tips"],
         extra=f'\n<script type="application/ld+json">{blog_ld}</script>', crumbs=[("Blog", "blog.html")])

    for p in posts:
        svc = ctx["svc_by_slug"](p["service"])
        others = [q for q in posts if q["slug"] != p["slug"]][:3]
        more = ""
        if others:
            more = f"""<section class="section section-cream">
  <div class="container">
    <h2 class="more-title">More guides</h2>
    <div class="post-grid">{''.join(post_card(q, icon) for q in others)}</div>
  </div>
</section>"""
        toc = ""
        if len(p["toc"]) >= 3:
            toc = ('<nav class="post-toc" aria-label="On this page"><h2>On this page</h2><ol>'
                   + "".join(f'<li><a href="#{t["id"]}">{e(t["name"])}</a></li>' for t in p["toc"]) + "</ol></nav>")
        body = f"""<section class="page-hero post-hero">
  <div class="container">
    <p class="crumbs"><a href="index.html">Home</a> / <a href="blog.html">Blog</a> / <span aria-current="page">{e(p['title'])}</span></p>
    <span class="kicker">{e(p['category'])}</span>
    <h1>{e(p['title'])}</h1>
    <p class="lead">{e(p['description'])}</p>
    <p class="post-meta">By Srijan Research Team · {nice_date(p['date'])} · {p['minutes']} min read</p>
  </div>
</section>
<section class="section section-white">
  <div class="container post-wrap">
    <article class="prose">
      {toc}
      {p['html']}
      <aside class="post-cta">
        <h2>Need help with this?</h2>
        <p>Our team offers <a href="{svc['slug']}.html">{e(svc['title'])}</a>. {e(svc['hook'])}</p>
        <div class="hero-actions"><a class="btn btn-wa" href="{svc['wa']}" target="_blank" rel="noopener">{icon("chat")} Ask on WhatsApp</a><a class="btn btn-ghost" href="contact.html?service={svc['slug']}#inquiry">Free Consultation {icon("arrow")}</a></div>
      </aside>
    </article>
  </div>
</section>
{more}
{cta_band()}"""
        ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
                         "description": p["description"], "datePublished": p["date"], "dateModified": p["date"],
                         "inLanguage": "en-IN", "keywords": ", ".join(p["kw"]), "articleSection": p["category"],
                         "url": f"{SITE}/{p['path']}", "mainEntityOfPage": f"{SITE}/{p['path']}",
                         "image": f"{SITE}/assets/img/og-image.png",
                         "author": {"@type": "Organization", "name": "Srijan Research Team", "url": SITE + "/"},
                         "publisher": {"@type": "Organization", "name": BRAND, "url": SITE + "/",
                                       "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/img/apple-touch-icon.png"}}},
                        ensure_ascii=False)
        page(p["path"], p["title"], p["description"], body, active="blog.html", keywords=p["kw"],
             extra=f'\n<script type="application/ld+json">{ld}</script>',
             crumbs=[("Blog", "blog.html"), (p["title"], p["path"])])
    return posts
