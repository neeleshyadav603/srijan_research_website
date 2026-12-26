# -*- coding: utf-8 -*-
"""Generates the static HTML pages for srijanresearch.com from content.py."""
import json
import os
from html import escape as e

from content import *
import blog
from seo import PAGE_SEO, SERVICE_ABOUT, SERVICE_KW, CATEGORY_AUDIENCE, HOME_SEO_BLOCK, SEO_LOCKED, POPULAR_SEARCHES  # noqa: F401,F403

OUT = os.environ.get("SRIJAN_OUT", "/home/claude/srijan-site")
INDEXNOW_KEY = "2a790ec56e9924780cbe2794e4d22b07"
TODAY = "2026-12-26"
POSTS = blog.load_posts()


def asset_v(rel):
    """Short content hash so browsers fetch the new file after every change (cache busting)."""
    import hashlib
    try:
        return hashlib.md5(open(os.path.join(OUT, rel), "rb").read()).hexdigest()[:8]
    except OSError:
        return "1"


# ---------------------------------------------------------------- helpers
def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            f'<path d="{ICONS[name]}"/></svg>')


def logo(cls="brand-mark", title=False):
    t = '<title>Srijan Research Support logo</title>' if title else ''
    aria = 'role="img" aria-label="Srijan Research Support logo"' if title else 'aria-hidden="true"'
    return (f'<svg class="{cls}" viewBox="0 0 100 100" {aria}>{t}'
            '<path d="M50 86 C40 77 24 75 8 77 V44 C24 41 40 44 50 53 C60 44 76 41 92 44 V77 C76 75 60 77 50 86 Z" fill="#1F2A5C"/>'
            '<path d="M50 53 V22" stroke="#F29F05" stroke-width="5" stroke-linecap="round" fill="none"/>'
            '<path d="M50 36 C38 35 31 26 33 15 C45 16 50 25 50 36 Z" fill="#F29F05"/>'
            '<path d="M50 29 C58 22 68 22 74 12 C63 7 52 14 50 29 Z" fill="#F29F05"/></svg>')


def svc_by_slug(slug):
    return next(s for s in SERVICES if s["slug"] == slug)


def sec_head(num, label, title, lead="", center=False):
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    return (f'<div class="sec-head{" center" if center else ""} reveal">'
            f'<div class="sec-label"><span class="sec-num">{num}</span><span class="sec-rule"></span><span>{label}</span></div>'
            f'<h2>{title}</h2>{lead_html}</div>')


NAV = [("index.html", "Home"), ("services.html", "Services"), ("publication.html", "Publication"),
       ("about.html", "About"), ("reviews.html", "Reviews"), ("blog.html", "Blog"), ("faq.html", "FAQ"), ("contact.html", "Contact")]


def jsonld():
    data = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": BRAND,
        "@id": SITE + "/#organization",
        "alternateName": "Srijan",
        "url": SITE + "/",
        "slogan": "From first idea to final publication",
        "foundingDate": "2026",
        "openingHours": "Mo-Su 00:00-23:59",
        "logo": SITE + "/assets/img/apple-touch-icon.png",
        "image": SITE + "/assets/img/og-image.png",
        "description": "PhD and academic research support: thesis and dissertation writing assistance, research paper and review paper writing support, journal publication support, statistical analysis, editing and proofreading.",
        "email": EMAIL_1,
        "telephone": PHONE_RAW,
        "areaServed": [{"@type": "Country", "name": "India"}, "Worldwide"],
        "sameAs": [INSTAGRAM_URL, LINKEDIN_URL],
        "contactPoint": [{"@type": "ContactPoint", "telephone": PHONE_RAW, "email": EMAIL_1,
                          "contactType": "customer support", "availableLanguage": ["English", "Hindi"]}],
        "knowsAbout": [s["title"] for s in SERVICES],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Research support services", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["title"], "url": f"{SITE}/{s['slug']}.html"}} for s in SERVICES]},
    }
    return json.dumps(data, ensure_ascii=False)


def head(title, desc, path, extra="", keywords=None):
    url = SITE + "/" + ("" if path == "index.html" else path)
    full = title if title.startswith(BRAND) else f"{title} | {BRAND}"
    lock = SEO_LOCKED.get(path, {})
    full = lock.get("title", full)
    desc = lock.get("desc", desc)
    if path == "index.html":
        extra += '\n<script type="application/ld+json">' + json.dumps(
            {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
             "name": BRAND, "alternateName": "Srijan", "inLanguage": "en-IN"}, ensure_ascii=False) + '</script>'
    kw_tag = f'<meta name="keywords" content="{e(", ".join(keywords))}">\n' if keywords else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
{kw_tag}<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" type="text/markdown" title="AI summary" href="{SITE}/llms.txt">
<meta name="theme-color" content="#1F2A5C">
<meta name="author" content="{BRAND}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Srijan Research Support — expert research support from idea to publication">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(full)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}/assets/img/og-image.png">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,600;0,8..60,700;1,8..60,600&family=Tiro+Devanagari+Hindi&display=swap">
<link rel="stylesheet" href="assets/css/style.css?v={asset_v("assets/css/style.css")}">
<script>document.documentElement.classList.add("js");</script>
<script type="application/ld+json">{jsonld()}</script>{extra}
</head>
"""


def header(active):
    cur = ' aria-current="page"'
    links = "".join(
        f'<a href="{href}"{cur if href == active else ""}>{label}</a>' for href, label in NAV)
    open_i, close_i = icon("menu"), icon("close")
    return f"""<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="index.html" aria-label="Srijan Research Support — home">
      {logo()}
      <span class="brand-text"><span class="brand-name">Srijan</span><span class="brand-sub">RESEARCH SUPPORT</span></span>
    </a>
    <nav class="main-nav" id="main-nav" aria-label="Main">{links}</nav>
    <div class="header-cta">
      <a class="btn btn-wa btn-sm" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")}<span class="btn-wa-label">WhatsApp Us</span><span class="visually-hidden"> (opens WhatsApp)</span></a>
      <button class="nav-toggle" type="button" aria-controls="main-nav" aria-expanded="false" aria-label="Menu" data-open='{open_i}' data-close='{close_i}'>{open_i}</button>
    </div>
  </div>
  <div class="scroll-progress" aria-hidden="true"><span></span></div>
</header>
"""


def footer():
    svc_links = "".join(f'<li><a href="{s["slug"]}.html">{e(s["title"])}</a></li>' for s in SERVICES[:7])
    quick = "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in NAV)
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="index.html" aria-label="Srijan Research Support — home">{logo()}
          <span class="brand-text"><span class="brand-name">Srijan</span><span class="brand-sub">RESEARCH SUPPORT</span></span></a>
        <p><span class="deva">सृजन</span> means creation. Expert, confidential research support for PhD scholars, Masters students and faculty — from first idea to final publication.</p>
        <a class="btn btn-accent btn-sm" href="contact.html#inquiry">Free Consultation {icon("arrow")}</a>
      </div>
      <div>
        <h3>Quick links</h3>
        <ul class="footer-links">{quick}</ul>
      </div>
      <div>
        <h3>Popular services</h3>
        <ul class="footer-links">{svc_links}<li><a href="services.html">All {len(SERVICES)} services →</a></li></ul>
      </div>
      <div>
        <h3>Contact</h3>
        <ul class="footer-contact">
          <li>{icon("chat")}<a href="{WA_GREETING}" target="_blank" rel="noopener">WhatsApp {PHONE_DISPLAY}</a></li>
          <li>{icon("phone")}<a href="tel:{PHONE_RAW}">{PHONE_DISPLAY}</a></li>
          <li>{icon("mail")}<a href="mailto:{EMAIL_1}">{EMAIL_1}</a></li>
          <li>{icon("mail")}<a href="mailto:{EMAIL_2}">{EMAIL_2}</a></li>
          <li>{icon("insta")}<a href="{INSTAGRAM_URL}" target="_blank" rel="noopener">@{INSTAGRAM}</a></li>
          <li>{icon("linkedin")}<a href="{LINKEDIN_URL}" target="_blank" rel="noopener">LinkedIn</a></li>
        </ul>
      </div>
    </div>
    <p class="footer-disclaimer"><strong>Disclaimer:</strong> {DISCLAIMER} <a href="disclaimer.html">Read the full disclaimer</a>.</p>
    <div class="footer-bottom">
      <span>© 2026 {BRAND}. All rights reserved.</span>
      <nav aria-label="Legal">
        <a href="privacy-policy.html">Privacy Policy</a><a href="terms.html">Terms of Service</a>
        <a href="refund-policy.html">Refund Policy</a><a href="disclaimer.html">Disclaimer</a>
      </nav>
    </div>
  </div>
</footer>
<div class="fab-stack">
  <button class="fab fab-top" type="button" aria-label="Back to top">{icon("up")}</button>
  <a class="fab fab-call" href="tel:{PHONE_RAW}" aria-label="Call {PHONE_DISPLAY}">{icon("phone")}<span class="fab-tip">Call us</span></a>
  <a class="fab fab-wa" href="{WA_GREETING}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{icon("chat")}<span class="fab-tip">WhatsApp us</span></a>
</div>
<div class="mobile-bar">
  <a class="btn btn-ghost" href="tel:{PHONE_RAW}">{icon("phone")} Call</a>
  <a class="btn btn-wa" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} WhatsApp</a>
</div>
<script src="assets/js/main.js?v={asset_v("assets/js/main.js")}" defer></script>
</body>
</html>
"""


def breadcrumb_ld(crumbs):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
    for i, (name, href) in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": name, "item": f"{SITE}/{href}"})
    return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}, ensure_ascii=False)


def seo_page(path, body, active=None, crumbs=None, extra=""):
    m = PAGE_SEO[path]
    page(path, m["title"], m["desc"], body, active=active, keywords=m["keywords"], extra=extra, crumbs=crumbs)


def page(path, title, desc, body, active=None, keywords=None, extra="", crumbs=None):
    if crumbs:
        extra += f'\n<script type="application/ld+json">{breadcrumb_ld(crumbs)}</script>'
    html = head(title, desc, path, extra, keywords) + header(active or path) + f'<main id="main">\n{body}\n</main>\n' + footer()
    with open(os.path.join(OUT, path), "w", encoding="utf-8") as f:
        f.write(html)


def page_hero(crumb, title, lead, actions=True):
    act = ""
    if actions:
        act = (f'<div class="hero-actions"><a class="btn btn-wa" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} WhatsApp Us</a>'
               f'<a class="btn btn-ghost" href="contact.html#inquiry">Free Consultation {icon("arrow")}</a></div>')
    return f"""<section class="page-hero">
  <div class="container">
    <p class="crumbs"><a href="index.html">Home</a> / <span aria-current="page">{crumb}</span></p>
    <h1>{title}</h1>
    <p class="lead">{lead}</p>{act}
  </div>
</section>"""


# ---------------------------------------------------------------- components
def svc_card(s, compact=False):
    cat_name = dict(CATEGORIES)[s["cat"]]
    text = " ".join([s["title"], s["hook"], " ".join(s["bullets"]), cat_name]).lower()
    bullets = "" if compact else '<ul class="ticks">' + "".join(f"<li>{e(b)}</li>" for b in s["bullets"]) + "</ul>"
    deliver = "" if compact else f'<p class="svc-deliver"><strong>You receive:</strong> {e(s["deliver"])}</p>'
    details = f'<a class="link-arrow" href="{s["slug"]}.html">Details<span class="visually-hidden"> about {e(s["title"])}</span> {icon("arrow")}</a>'
    sid = "" if compact else f' id="{s["slug"]}"'
    return f"""<article class="svc-card reveal"{sid} data-cat="{s['cat']}" data-text="{e(text)}">
  <div class="svc-top"><span class="svc-icon">{icon(s['icon'])}</span><span class="svc-cat">{cat_name}</span></div>
  <h3><a class="svc-title-link" href="{s['slug']}.html">{e(s['title'])}</a></h3>
  <p class="svc-hook">{e(s['hook'])}</p>
  {bullets}{deliver}
  <div class="svc-actions">
    <a class="btn btn-primary btn-sm" href="{s['wa']}" target="_blank" rel="noopener">Book Now<span class="visually-hidden"> {e(s['title'])} on WhatsApp</span></a>
    {details}
  </div>
</article>"""


def help_card():
    return f"""<article class="svc-card help-card reveal">
  <div class="svc-top"><span class="svc-icon">{icon('spark')}</span><span class="svc-cat">Not sure?</span></div>
  <h3>Not sure what you need?</h3>
  <p class="svc-hook">Tell us your stage and deadline. We'll suggest the right service — the first consultation is free.</p>
  <div class="svc-actions">
    <a class="btn btn-accent btn-sm" href="{WA_GREETING}" target="_blank" rel="noopener">Ask on WhatsApp</a>
    <a class="link-arrow" href="contact.html#inquiry">Inquiry form {icon("arrow")}</a>
  </div>
</article>"""


def finder_bar(total):
    chips = ['<button class="chip is-active" type="button" data-filter="all" aria-pressed="true">All</button>']
    for key, name in CATEGORIES:
        n = sum(1 for s in SERVICES if s["cat"] == key)
        chips.append(f'<button class="chip" type="button" data-filter="{key}" aria-pressed="false">{name} <span class="count">{n}</span></button>')
    return f"""<div class="finder-bar reveal">
    <div class="chips" role="group" aria-label="Filter services by category">{"".join(chips)}</div>
    <label class="search">{icon("search")}<span class="visually-hidden">Search services</span><input type="search" placeholder="Search services, e.g. SPSS, thesis, Scopus" data-search autocomplete="off"></label>
  </div>
  <p class="finder-count" aria-live="polite" data-count>Showing all {total} services</p>"""


def finder_empty():
    return f'<p class="finder-empty" data-empty hidden>No matching service — but we probably still can help. <a href="{WA_GREETING}" target="_blank" rel="noopener">Ask us on WhatsApp</a>.</p>'


def journey_block():
    tabs, panels = [], []
    for i, st in enumerate(JOURNEY):
        sel = "true" if i == 0 else "false"
        tabs.append(f'<li><button class="j-btn" type="button" role="tab" id="jt-{st["key"]}" aria-controls="jp-{st["key"]}" aria-selected="{sel}">'
                    f'<span class="j-dot">{i + 1}</span><span class="j-name">{st["name"]}</span></button></li>')
        links = "".join(f'<a href="{sl}.html">{e(svc_by_slug(sl)["title"])}</a>' for sl in st["links"])
        panels.append(f"""<div class="journey-panel" role="tabpanel" id="jp-{st['key']}" aria-labelledby="jt-{st['key']}">
  <div class="jp-col"><span class="jp-label warn">{icon("alert")} Where scholars get stuck</span><h3>{i + 1:02d}. {st['name']}</h3><p>{e(st['stuck'])}</p></div>
  <div class="jp-col"><span class="jp-label ok">{icon("check")} How Srijan helps</span><p>{e(st['help'])}</p><div class="jp-links">{links}</div></div>
</div>""")
    return f"""<div class="journey reveal" data-tabs>
  <ol class="journey-track" role="tablist" aria-label="Research journey stages"><span class="j-fill" aria-hidden="true"></span>{"".join(tabs)}</ol>
  {"".join(panels)}
</div>"""


def process_block():
    items = "".join(f'<li class="reveal"><span class="p-icon">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></li>' for ic, t, d in PROCESS)
    return f'<ol class="process">{items}</ol>'


def subjects_block():
    tabs, panels = [], []
    for i, (name, tags) in enumerate(SUBJECTS):
        key = f"sub-{i}"
        tabs.append(f'<button class="subject-btn" type="button" role="tab" id="st-{key}" aria-controls="sp-{key}" aria-selected="{"true" if i == 0 else "false"}">{name}{icon("arrow")}</button>')
        tag_html = "".join(f'<span class="tag">{t}</span>' for t in tags)
        panels.append(f"""<div class="subject-panel" role="tabpanel" id="sp-{key}" aria-labelledby="st-{key}">
  <span class="kicker">Subject area</span><h3>{name}</h3>
  <p>Research support across topics such as:</p>
  <div class="tag-cloud">{tag_html}</div>
  <a class="btn btn-primary btn-sm" href="{wa('Hello Srijan Research Support! I need research support in ' + name + '.')}" target="_blank" rel="noopener">Discuss my research {icon("arrow")}</a>
</div>""")
    tools = "".join(f'<span class="tool">{t}</span>' for t in TOOLS)
    return f"""<div class="subjects reveal" data-tabs>
  <div class="subject-list" role="tablist" aria-label="Subject areas">{"".join(tabs)}</div>
  <div>{"".join(panels)}</div>
</div>
<div class="tools-strip reveal"><span class="kicker">Tools we work with</span><div class="marquee"><div class="marquee-track">{tools}<span class="marquee-dup" aria-hidden="true">{tools}</span></div></div></div>
<p class="footnote reveal">Don't see your subject? <a href="{WA_GREETING}" target="_blank" rel="noopener">Ask us</a> — we regularly support interdisciplinary research.</p>"""


def searches_block(core_only=False, title="Popular searches"):
    items = [(q, sl) for q, sl, core in POPULAR_SEARCHES if core or not core_only]
    links = "".join(f'<a href="{sl}.html">{e(q)}</a>' for q, sl in items)
    return f'<div class="searches reveal"><h3>{e(title)}</h3><div class="search-chips">{links}</div></div>'


def latest_guides_block():
    if not POSTS:
        return ""
    cards = "".join(blog.post_card(p, icon) for p in POSTS[:3])
    return f"""<section class="section section-white" id="guides">
  <div class="container">
    {sec_head("", "From the blog", "Latest research guides", "Free, practical guides for PhD scholars on writing, data and publication.")}
    <div class="post-grid">{cards}</div>
    <p class="reveal" style="margin-top:22px"><a class="link-arrow" href="blog.html">All guides {icon("arrow")}</a></p>
  </div>
</section>"""


def home_seo_block():
    b = HOME_SEO_BLOCK
    paras = "".join(f"<p>{e(t)}</p>" for t in b["paras"])
    links = "".join(f'<li><a href="{sl}.html">{icon("arrow")} {e(svc_by_slug(sl)["title"])}</a></li>' for sl in b["links"])
    return f"""<section class="section section-white seo-block" aria-labelledby="seo-title">
  <div class="container seo-grid">
    <div class="reveal"><h2 id="seo-title">{e(b["title"])}</h2>{paras}{searches_block(core_only=True, title="Scholars often search for")}</div>
    <div class="seo-links reveal"><h3>Popular services</h3><ul>{links}</ul></div>
  </div>
</section>"""


def who_block():
    cards = []
    for w in WHO:
        tags = "".join(f"<li>{e(t)}</li>" for t in w["tags"])
        cards.append(f"""<article class="who-card reveal">
  <div class="who-img"><img src="assets/img/{w['img']}" alt="{e(w['title'])} for PhD scholars" width="240" height="150" loading="lazy"></div>
  <h3>{e(w['title'])}</h3>
  <p>{e(w['desc'])}</p>
  <ul class="who-tags">{tags}</ul>
  <a class="who-link" href="#services" data-goto-filter="{w['filter']}">See services {icon("arrow")}</a>
</article>""")
    return f"""<section class="section section-cream" id="focus">
  <div class="container">
    {sec_head("02", "For PhD scholars", "Built around the four steps that matter most in your PhD", "Our core work is with PhD scholars and researchers: choosing the right topic, getting the synopsis approved, writing strong papers and publishing in indexed journals.")}
    <div class="who-grid">{"".join(cards)}</div>
  </div>
</section>"""


def reviews_band():
    slides, dots = [], []
    for i, r in enumerate(REVIEWS):
        role = f'<span class="r-role">{e(r["role"])}</span>' if r["role"] else ""
        slides.append(f"""<figure class="rb-slide{' is-active' if i == 0 else ''}" data-slide{'' if i == 0 else ' aria-hidden="true"'}>
  <div class="r-top">{stars(r["rating"])}<span class="r-score">{r["rating"]:g}/5</span></div>
  <blockquote><p>{e(r["text"])}</p></blockquote>
  <figcaption><span class="r-avatar" aria-hidden="true">{r["name"][0]}</span><span><strong>{e(r["name"])}</strong>{role}</span></figcaption>
</figure>""")
        dots.append(f'<button class="rb-dot{" is-active" if i == 0 else ""}" type="button" data-dot="{i}" aria-label="Show review {i + 1}"></button>')
    return f"""<section class="reviews-band" aria-label="Client reviews">
  <div class="container rb-grid">
    <div class="rb-head reveal">
      <span class="kicker">Client reviews</span>
      <h2>What our clients say</h2>
      <p>Feedback from scholars and faculty we have worked with, shared with their permission.</p>
      <a class="rb-all" href="reviews.html">Read all reviews {icon("arrow")}</a>
    </div>
    <div class="rb-carousel reveal" data-carousel>
      <div class="rb-track">{"".join(slides)}</div>
      <div class="rb-controls">
        <button class="rb-nav" type="button" data-prev aria-label="Previous review">{icon("arrow")}</button>
        <div class="rb-dots">{"".join(dots)}</div>
        <button class="rb-nav" type="button" data-next aria-label="Next review">{icon("arrow")}</button>
      </div>
    </div>
  </div>
</section>"""


def why_block():
    items = "".join(f'<div class="why-item reveal"><span class="w-icon">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></div>' for ic, t, d in WHY)
    return f'<div class="why-grid">{items}</div>'


def indexing_block(keys=None):
    data = [x for x in INDEXING if not keys or x["key"] in keys]
    tabs, panels = [], []
    for i, x in enumerate(data):
        tabs.append(f'<button class="chip" type="button" role="tab" id="it-{x["key"]}" aria-controls="ip-{x["key"]}" aria-selected="{"true" if i == 0 else "false"}">{x["tab"]}</button>')
        qbar = ""
        if x["key"] in ("q1", "q2", "q3", "q4"):
            qbar = '<div class="quartile-bar" aria-hidden="true">' + "".join(
                f'<span class="{"on" if q.lower() == x["key"] else ""}">Q{n}</span>' for n, q in enumerate(["Q1", "Q2", "Q3", "Q4"], 1)) + '</div>'
        panels.append(f"""<div class="tab-panel" role="tabpanel" id="ip-{x['key']}" aria-labelledby="it-{x['key']}">
  <div><h3>{x['title']}</h3><p>{e(x['body'])}</p>{qbar}</div>
  <div class="tab-note"><strong>Keep in mind</strong>{e(x['note'])}</div>
</div>""")
    return f"""<div class="reveal" data-tabs>
  <div class="tabs-list" role="tablist" aria-label="Journal indexing terms">{"".join(tabs)}</div>
  {"".join(panels)}
</div>"""


def estimator_block():
    types = "".join(f'<option value="{k}" data-min="{a}" data-max="{b}">{n}</option>' for k, n, a, b in ESTIMATOR["types"])
    sizes = "".join(f'<option value="{k}" data-mult="{m}"{" selected" if k == "medium" else ""}>{n}</option>' for k, n, m in ESTIMATOR["sizes"])
    levels = "".join(f'<option value="{k}" data-mult="{m}"{" selected" if k == "phd" else ""}>{n}</option>' for k, n, m in ESTIMATOR["levels"])
    return f"""<div class="estimator reveal">
  <form class="est-form" data-estimator aria-label="Turnaround estimator">
    <div class="field"><label for="est-type">Type of work</label><select class="select" id="est-type" name="est-type">{types}</select></div>
    <div class="form-grid">
      <div class="field"><label for="est-size">Size of work</label><select class="select" id="est-size" name="est-size">{sizes}</select></div>
      <div class="field"><label for="est-level">Your level</label><select class="select" id="est-level" name="est-level">{levels}</select></div>
    </div>
    <fieldset class="field" style="border:0;padding:0;margin:0"><legend class="field-label">Urgency</legend>
      <div class="seg"><label><input type="radio" name="est-urgency" value="standard" checked><span>Standard</span></label><label><input type="radio" name="est-urgency" value="priority"><span>Priority</span></label></div>
    </fieldset>
  </form>
  <div class="est-result" aria-live="polite">
    <span class="kicker">Typical turnaround</span>
    <div class="est-value" data-est-value>10–20</div>
    <div class="est-unit" data-est-label>working days</div>
    <p class="est-note">Indicative only. Your exact timeline is confirmed after a free consultation and depends on scope and inputs from your side.</p>
    <a class="btn btn-accent" href="{WA_GREETING}" target="_blank" rel="noopener" data-est-cta>Get exact quote on WhatsApp {icon("arrow")}</a>
  </div>
</div>"""


def faq_items(items, with_tag=False):
    cat_names = dict(FAQ_CATEGORIES)
    out = []
    for cat, q, a in items:
        tag = f'<span class="faq-cat-tag">{cat_names[cat]}</span><br>' if with_tag else ""
        out.append(f"""<details class="faq-item" data-cat="{cat}">
  <summary><span class="faq-q">{e(q)}</span><span class="pm" aria-hidden="true"></span></summary>
  <div class="faq-body">{tag}<p class="faq-a">{e(a)}</p></div>
</details>""")
    return "".join(out)


def cta_band():
    return f"""<section class="section section-white">
  <div class="container">
    <div class="cta-band reveal">
      <div>
        <h2>Ready to move your research forward?</h2>
        <p>Tell us where you're stuck. A free consultation, a clear plan, and expert support — <span class="deva">सृजन</span> starts here.</p>
      </div>
      <div class="cta-actions">
        <a class="btn btn-accent" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} WhatsApp Us</a>
        <a class="btn btn-ghost" href="contact.html#inquiry">Send an Inquiry {icon("arrow")}</a>
      </div>
    </div>
  </div>
</section>"""


def contact_cards():
    def copy(text, label="Copy"):
        return f'<button class="copy-btn" type="button" data-copy="{text}">{icon("copy")}<span class="copy-label">{label}</span><span class="visually-hidden"> {text}</span></button>'
    return f"""<div class="contact-cards">
  <div class="c-card wa reveal"><span class="c-icon">{icon("chat")}</span><span class="c-label">WhatsApp</span><span class="c-value">{PHONE_DISPLAY}</span>
    <div class="c-actions"><a class="mini-link" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} Chat now</a>{copy(PHONE_RAW)}</div></div>
  <div class="c-card reveal"><span class="c-icon">{icon("phone")}</span><span class="c-label">Call</span><span class="c-value">{PHONE_DISPLAY}</span>
    <div class="c-actions"><a class="mini-link" href="tel:{PHONE_RAW}">{icon("phone")} Call now</a>{copy(PHONE_RAW)}</div></div>
  <div class="c-card reveal"><span class="c-icon">{icon("mail")}</span><span class="c-label">Email</span><span class="c-value">{EMAIL_1}</span><span class="c-value" style="font-weight:500;font-size:.9rem">{EMAIL_2}</span>
    <div class="c-actions"><a class="mini-link" href="mailto:{EMAIL_1}">{icon("mail")} Email us</a>{copy(EMAIL_1)}{copy(EMAIL_2, "Copy Gmail")}</div></div>
  <div class="c-card reveal"><span class="c-icon">{icon("insta")}</span><span class="c-label">Follow us</span><span class="c-value">@{INSTAGRAM}</span><span class="c-value" style="font-weight:500;font-size:.9rem">Srijan Research Support on LinkedIn</span>
    <div class="c-actions"><a class="mini-link" href="{INSTAGRAM_URL}" target="_blank" rel="noopener">{icon("insta")} Instagram</a><a class="mini-link" href="{LINKEDIN_URL}" target="_blank" rel="noopener">{icon("linkedin")} LinkedIn</a></div></div>
</div>"""


# ---------------------------------------------------------------- pages
def build_home():
    trust = "".join(f"<li>{icon(ic)}<span>{t}</span></li>" for ic, t in TRUST)
    cards = "".join(svc_card(s, compact=True) for s in SERVICES)
    rail_items = [("focus", "For PhD scholars"), ("services", "Services"), ("journey", "Research journey"), ("process", "How it works"), ("subjects", "Subjects"),
                  ("why", "Why Srijan"), ("indexing", "Journal indexing"), ("estimate", "Turnaround"), ("faq", "FAQ"), ("contact", "Contact")]
    rail = "".join(f'<li><a href="#{k}"><span class="n">{i:02d}</span><span class="t">{t}</span></a></li>' for i, (k, t) in enumerate(rail_items, 2))
    top_faq = [FAQ[0], FAQ[5], FAQ[8], FAQ[11], FAQ[14], FAQ[20]]
    body = f"""
<nav class="toc-rail" aria-label="On this page"><ol>{rail}</ol></nav>

<section class="hero" aria-labelledby="hero-title">
  <div class="container hero-grid">
    <div>
      <p class="hero-kicker"><span class="dot" aria-hidden="true"></span>PhD &amp; Academic Research Support · <span class="deva">सृजन</span></p>
      <h1 id="hero-title">Expert research support, from first idea to <em>final publication</em>.</h1>
      <p class="lead">Topic selection, synopsis, research paper writing support and Q1–Q3 journal publication — for PhD scholars and researchers, with experts in multiple fields.</p>
      <div class="hero-actions">
        <a class="btn btn-wa" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} WhatsApp Us</a>
        <a class="btn btn-primary" href="contact.html#inquiry">Free Consultation {icon("arrow")}</a>
      </div>
      <div class="hero-facts">
        <span>{icon("layers")} <b class="countup" data-countup="{len(SERVICES)}">{len(SERVICES)}</b> specialised services</span>
        <span>{icon("users")} Multidisciplinary experts</span>
        <span>{icon("globe")} Scholars in India &amp; abroad</span>
      </div>
    </div>
    <div aria-hidden="true">
      <div class="ms-card">
        <div class="ms-head"><b>Your manuscript</b><span>Draft · in progress</span></div>
        <div class="ms-bar t1"></div><div class="ms-bar t2"></div><div class="ms-bar s"></div>
        <div class="ms-abstract"><span class="ms-label">Abstract</span><div class="ms-bar"></div><div class="ms-bar" style="width:86%"></div><div class="ms-bar" style="width:64%"></div></div>
        <ul class="ms-steps">
          <li><span class="tick">{icon("check")}</span>Topic &amp; research gap<small>Done</small></li>
          <li><span class="tick">{icon("check")}</span>Proposal approved<small>Done</small></li>
          <li><span class="tick">{icon("check")}</span>Data analysis<small>Done</small></li>
          <li class="active"><span class="tick">{icon("pen")}</span>Writing &amp; editing<small>In progress</small><span class="ms-progress"><span></span></span></li>
          <li class="todo"><span class="tick">{icon("award")}</span>Journal submission<small>Next</small></li>
        </ul>
        <div class="ms-foot"><span class="ms-badge">Scopus</span><span class="ms-badge">SCI / SCIE</span><span class="ms-badge">Web of Science</span><span class="ms-badge">Q1–Q3</span></div>
        <div class="ms-note"><sup>1</sup> Expert support at every stage of your research.</div>
      </div>
    </div>
  </div>
</section>

<section class="trust" aria-label="Our commitments"><div class="container"><ul class="trust-list">{trust}</ul></div></section>

{who_block()}

<section class="section section-white" id="services">
  <div class="container">
    {sec_head("03", "Services", "Every kind of research support, in one place", "Filter by category or search for exactly what you need — then book on WhatsApp in one tap.")}
    <div data-finder data-limit="12">
      {finder_bar(len(SERVICES))}
      <div class="svc-grid compact">{cards}{help_card()}</div>
      <div class="finder-more"><button class="btn btn-ghost" type="button" data-more hidden>Show all {len(SERVICES)} services {icon("arrow")}</button></div>
      {finder_empty()}
    </div>
  </div>
</section>

<section class="section section-cream" id="journey">
  <div class="container">
    {sec_head("04", "Research journey", "Wherever you're stuck, we pick it up from there", "Click a stage to see the usual roadblock — and exactly how we help you move past it.")}
    {journey_block()}
  </div>
</section>

<section class="section section-white" id="process">
  <div class="container">
    {sec_head("05", "How it works", "A simple, transparent process", "No confusion, no hidden steps. You always know what happens next.")}
    {process_block()}
  </div>
</section>

{reviews_band()}

<section class="section section-cream" id="subjects">
  <div class="container">
    {sec_head("06", "Subjects", "Support across disciplines", "Pick your field to see the kind of topics we support.")}
    {subjects_block()}
  </div>
</section>

<section class="section section-white" id="why">
  <div class="container">
    {sec_head("07", "Why Srijan", "Built on trust, expertise and your timelines")}
    {why_block()}
  </div>
</section>

<section class="section section-cream" id="indexing">
  <div class="container">
    {sec_head("08", "Journal indexing", "Q1, Scopus, Web of Science — explained simply", "Know exactly what your target journal's indexing means before you submit.")}
    {indexing_block(["q1", "q2", "q3", "q4", "scopus", "wos"])}
    <p class="reveal" style="margin-top:20px"><a class="link-arrow" href="publication.html#indexing">Full guide incl. SCIE &amp; UGC rules {icon("arrow")}</a></p>
  </div>
</section>

<section class="section section-white" id="estimate">
  <div class="container">
    {sec_head("09", "Turnaround estimator", "How long will it take?", "Choose your work type, size and level to see a typical timeline.")}
    {estimator_block()}
  </div>
</section>

<section class="section section-cream" id="faq">
  <div class="container">
    {sec_head("10", "FAQ", "Questions scholars ask us most")}
    <div class="faq-list reveal">{faq_items(top_faq)}</div>
    <p class="reveal" style="margin-top:22px"><a class="link-arrow" href="faq.html">See all {len(FAQ)} questions {icon("arrow")}</a></p>
  </div>
</section>

{home_seo_block()}

{latest_guides_block()}

{cta_band()}

<section class="section section-cream" id="contact">
  <div class="container">
    {sec_head("11", "Contact", "Talk to us — the first consultation is free", "WhatsApp is the fastest way to reach us. Prefer email? We reply there too.")}
    {contact_cards()}
  </div>
</section>
"""
    seo_page("index.html", body, active="index.html")


def build_services():
    groups = []
    for key, name in CATEGORIES:
        items = [s for s in SERVICES if s["cat"] == key]
        cards = "".join(svc_card(s) for s in items)
        groups.append(f"""<div class="svc-group" data-group id="cat-{key}">
  <div class="svc-group-head"><span>{CATEGORIES.index((key, name)) + 1:02d}</span><h2>{CATEGORY_TITLES[key]}</h2></div>
  <div class="svc-grid">{cards}</div>
</div>""")
    body = f"""{page_hero("Services", f"{len(SERVICES)} academic &amp; research services — one trusted partner",
                     "From topic selection to Q1 journal publication: writing support, analysis, editing, publication and training for PhD scholars and researchers, with experts in multiple fields. Every service starts with a free consultation.")}
<section class="section section-white">
  <div class="container" data-finder>
    {finder_bar(len(SERVICES))}
    {"".join(groups)}
    {finder_empty()}
  </div>
</section>
<section class="section section-cream">
  <div class="container">
    {sec_head("", "How it works", "Five simple steps")}
    {process_block()}
  </div>
</section>
<section class="section section-white"><div class="container">{searches_block(title="Popular searches")}</div></section>
{cta_band()}"""
    seo_page("services.html", body, crumbs=[("Services", "services.html")])


def build_publication():
    steps = "".join(f'<li class="reveal"><h3>{t}</h3><p>{d}</p></li>' for t, d in PUBLICATION_STEPS)
    checks = "".join(f'<label><input type="checkbox"> {c}</label>' for c in PREDATORY_CHECKS)
    pub_cards = "".join(svc_card(s, compact=True) for s in SERVICES if s["cat"] == "publication")
    criteria = [("target", "Scope fit", "Your topic, methods and article type match what the journal actually publishes."),
                ("award", "Indexing & quartile", "Verified Scopus / Web of Science status and the quartile in your exact category."),
                ("clock", "Review speed", "Typical time to first decision and to publication, compared with your deadline."),
                ("lock", "Fees & open access", "Article processing charges, open-access options and any hidden costs, stated up front."),
                ("shield", "Credibility checks", "Real editorial board, transparent peer review and no hijacked-website red flags."),
                ("align", "Author guidelines", "Word limits, structure, reference style and templates you can realistically meet.")]
    crit = "".join(f'<div class="why-item reveal"><span class="w-icon">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></div>' for ic, t, d in criteria)
    body = f"""{page_hero("Publication Support", "Q1 / Q2 / Q3 journal publication support, done right",
                     "Choose the right Scopus, SCI/SCIE or Web of Science journal, present your work at its best, and handle peer review with confidence. Acceptance is always the journal's decision — our job is to give your manuscript its strongest chance.")}
<section class="section section-white" id="process">
  <div class="container">
    {sec_head("01", "The process", "How journal publication works with Srijan")}
    <ol class="steps-list">{steps}</ol>
  </div>
</section>
<section class="section section-cream" id="selection">
  <div class="container">
    {sec_head("02", "Journal selection", "Six things we check before recommending a journal")}
    <div class="why-grid">{crit}</div>
  </div>
</section>
<section class="section section-white" id="indexing">
  <div class="container">
    {sec_head("03", "Indexing explained", "Quartiles, Scopus, SCIE, Web of Science and UGC", "Tap a term to see what it means and what to double-check.")}
    {indexing_block()}
    <p class="footnote reveal">Indexing status changes. Always verify a journal on the official Scopus Sources list and the Web of Science Master Journal List before submitting.</p>
  </div>
</section>
<section class="section section-cream" id="predatory">
  <div class="container">
    {sec_head("04", "Predatory journal check", "Is that journal safe? Run a quick check", "Tick every warning sign you notice about the journal or the email you received.")}
    <div class="checklist reveal" data-checklist>
      <div class="check-items">{checks}</div>
      <div class="risk-box">
        <span class="kicker">Risk level</span>
        <div class="risk-meter" aria-hidden="true"><span></span></div>
        <div class="risk-level" data-risk-level aria-live="polite">No red flags yet</div>
        <p class="risk-msg" data-risk-msg>Tick anything you have noticed about the journal or the email you received.</p>
        <a class="btn btn-primary btn-sm" href="{wa('Hello Srijan Research Support! Can you check whether this journal is genuine? Journal name/link: ')}" target="_blank" rel="noopener">Get a journal checked {icon("arrow")}</a>
      </div>
    </div>
  </div>
</section>
<section class="section section-white" id="services">
  <div class="container">
    {sec_head("05", "Publication services", "Support at every step after your draft")}
    <div class="svc-grid compact">{pub_cards}</div>
  </div>
</section>
{cta_band()}"""
    seo_page("publication.html", body, crumbs=[("Journal Publication", "publication.html")])


def glance_block():
    rows = [("Who we are", f"{BRAND} — an online, multidisciplinary research support company founded in 2026 in India."),
            ("Main focus", "PhD scholars: topic selection, synopsis, thesis writing assistance, research papers and Q1–Q3 journal publication support."),
            ("We also help", "Masters students, faculty and researchers — data analysis, editing, plagiarism & AI checks, patents and grants."),
            ("Where we work", "Online, with scholars across India and worldwide."),
            ("Availability", "24×7, with a free first consultation on WhatsApp."),
            ("Pricing", "No fixed price list — a written quote after we discuss your work. Milestone payments: 25% · 25% · 50%."),
            ("Revisions", "Minor revisions free at any time; major changes quoted separately."),
            ("Contact", f"{PHONE_DISPLAY} · {EMAIL_1} · {EMAIL_2}")]
    dl = "".join(f"<div class=\"glance-row\"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows)
    return f"""<section class="section section-cream" aria-labelledby="glance-title">
  <div class="container">
    <div class="sec-label"><span class="sec-num">06</span><span class="sec-rule"></span><span>At a glance</span></div>
    <h2 id="glance-title">Srijan Research Support at a glance</h2>
    <dl class="glance reveal">{dl}</dl>
  </div>
</section>"""


def build_about():
    values = [("award", "Quality", "Subject-matched experts, careful review and work that holds up in front of supervisors, examiners and reviewers."),
              ("lock", "Confidentiality", "Your files, data and identity stay private — always. NDA available on request."),
              ("clock", "Timely delivery", "Clear milestones agreed up front, regular updates and on-time delivery."),
              ("pen", "Author-first collaboration", "We build on your idea, your data and your format, so the work stays yours.")]
    vals = "".join(f'<div class="value-card reveal"><span class="w-icon">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></div>' for ic, t, d in values)
    body = f"""{page_hero("About", "Research support with an academic heart",
                     "Srijan Research Support helps scholars turn research ideas into finished, publishable work — with expert guidance, honest advice and complete confidentiality.")}
<section class="section section-white">
  <div class="container two-col">
    <div class="reveal">
      <div class="sec-label"><span class="sec-num">01</span><span class="sec-rule"></span><span>Our mission</span></div>
      <h2>Make high-quality research support accessible to every scholar</h2>
      <p class="lead">Doing a PhD or a Masters dissertation is hard. Supervisors are busy, guidelines are confusing and deadlines don't wait. Srijan was created to give scholars the expert support they need at exactly the stage they need it.</p>
      <p>We work across the full research journey — topic, proposal, literature, methodology, analysis, writing, editing and publication — for PhD scholars, Masters students and faculty in India and abroad.</p>
    </div>
    <div class="reveal">
      <blockquote class="pull-quote"><span class="deva">सृजन</span> (Srijan) means <em>creation</em>. Every good thesis and paper is an act of creation — we're here to help yours grow from a seed of an idea into published work.</blockquote>
      <p class="footnote">Our logo — an open book with a sprout — stands for exactly that: knowledge that grows.</p>
    </div>
  </div>
</section>
<section class="section section-cream">
  <div class="container">
    {sec_head("02", "Our values", "What you can always expect from us")}
    <div class="values-grid">{vals}</div>
  </div>
</section>
<section class="section section-white">
  <div class="container">
    {sec_head("03", "How we work", "Clear, simple and transparent")}
    {process_block()}
  </div>
</section>
<section class="section section-cream">
  <div class="container">
    {sec_head("04", "Subjects", "Disciplines we support")}
    {subjects_block()}
  </div>
</section>
<section class="section section-white">
  <div class="container two-col">
    <div class="reveal">
      <div class="sec-label"><span class="sec-num">05</span><span class="sec-rule"></span><span>Our commitments</span></div>
      <h2>Honest advice, every time</h2>
      <ul class="ticks">
        <li>We tell you upfront what is realistic for your timeline and budget.</li>
        <li>We never promise guaranteed acceptance — no honest service can.</li>
        <li>We never reuse, resell or publish your work.</li>
        <li>We check originality and citations before delivery.</li>
        <li>We respect your university's and journal's rules — and help you follow them.</li>
      </ul>
    </div>
    <div class="info-box reveal">
      <h3>Talk to us</h3>
      <div class="info-row">{icon("chat")}<div><strong>WhatsApp</strong><a href="{WA_GREETING}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></div></div>
      <div class="info-row">{icon("mail")}<div><strong>Email</strong><a href="mailto:{EMAIL_1}">{EMAIL_1}</a><br><a href="mailto:{EMAIL_2}">{EMAIL_2}</a></div></div>
      <div class="info-row">{icon("insta")}<div><strong>Instagram</strong><a href="{INSTAGRAM_URL}" target="_blank" rel="noopener">@{INSTAGRAM}</a></div></div>
      <div class="info-row">{icon("linkedin")}<div><strong>LinkedIn</strong><a href="{LINKEDIN_URL}" target="_blank" rel="noopener">Srijan Research Support</a></div></div>
    </div>
  </div>
</section>
{glance_block()}
{cta_band()}"""
    seo_page("about.html", body, crumbs=[("About", "about.html")])


def stars(rating):
    out = []
    for i in range(1, 6):
        cls = "full" if rating >= i else ("half" if rating >= i - 0.5 else "empty")
        out.append(f'<span class="star {cls}"><span class="s-bg">{icon("star")}</span><span class="s-fg">{icon("star")}</span></span>')
    return f'<span class="stars" role="img" aria-label="Rated {rating:g} out of 5">{"".join(out)}</span>'


def build_reviews():
    cards = []
    for r in REVIEWS:
        initial = r["name"][0]
        role = f'<span class="r-role">{e(r["role"])}</span>' if r["role"] else ""
        cards.append(f"""<figure class="review-card reveal">
  <div class="r-top">{stars(r["rating"])}<span class="r-score">{r["rating"]:g}/5</span></div>
  <blockquote>{icon("quote")}<p>{e(r["text"])}</p></blockquote>
  <figcaption><span class="r-avatar" aria-hidden="true">{initial}</span><span><strong>{e(r["name"])}</strong>{role}</span></figcaption>
</figure>""")
    feedback_wa = wa("Hello Srijan Research Support! I'd like to share feedback about my project.")
    body = f"""{page_hero("Reviews", "What our clients say",
                     "Feedback from scholars and faculty we have worked with, shared with their permission.", actions=False)}
<section class="section section-white">
  <div class="container">
    <div class="review-grid">{"".join(cards)}</div>
    <div class="review-note reveal">
      <span class="w-icon">{icon("chat")}</span>
      <div><h3>Worked with us?</h3><p>We'd love to hear how it went. Share your feedback on WhatsApp and, with your permission, we'll add it here.</p></div>
      <a class="btn btn-primary btn-sm" href="{feedback_wa}" target="_blank" rel="noopener">Share feedback {icon("arrow")}</a>
    </div>
  </div>
</section>
{cta_band()}"""
    seo_page("reviews.html", body, active="reviews.html", crumbs=[("Reviews", "reviews.html")])


def related_guides(slug):
    g = [p for p in POSTS if p["service"] == slug][:3]
    if not g:
        return ""
    items = "".join(f'<li><a href="{p["path"]}">{e(p["title"])}</a></li>' for p in g)
    return f'<div class="related-guides"><h3>Related guides</h3><ul class="ticks">{items}</ul></div>'


def build_service_pages():
    cat_titles = CATEGORY_TITLES
    for s_ in SERVICES:
        slug, cat = s_["slug"], s_["cat"]
        about = SERVICE_ABOUT[slug]
        bullets = "".join(f"<li>{e(b)}</li>" for b in s_["bullets"])
        same = [x for x in SERVICES if x["cat"] == cat and x["slug"] != slug]
        core = [x for x in SERVICES[:8] if x["slug"] != slug and x not in same]
        related = (same + core)[:3]
        rel_cards = "".join(svc_card(x, compact=True) for x in related)
        enquire = f"contact.html?service={slug}#inquiry"
        body = f"""<section class="page-hero">
  <div class="container">
    <p class="crumbs"><a href="index.html">Home</a> / <a href="services.html">Services</a> / <span aria-current="page">{e(s_['title'])}</span></p>
    <span class="kicker">{e(cat_titles[cat])}</span>
    <h1>{e(s_['title'])}</h1>
    <p class="lead">{e(s_['hook'])}</p>
    <div class="hero-actions"><a class="btn btn-wa" href="{s_['wa']}" target="_blank" rel="noopener">{icon("chat")} Book on WhatsApp</a><a class="btn btn-ghost" href="{enquire}">Free Consultation {icon("arrow")}</a></div>
  </div>
</section>
<section class="section section-white">
  <div class="container svc-detail">
    <div class="svc-main reveal">
      <h2>About this service</h2>
      <p>{e(about)}</p>
      <h2>What's included</h2>
      <ul class="ticks">{bullets}</ul>
      <h2>Who it's for</h2>
      <p>{e(CATEGORY_AUDIENCE[cat])}</p>
      <h2>How it works</h2>
      {process_block()}
      {related_guides(slug)}
      <div class="related-searches"><h3>People also search for</h3><div class="search-chips static">{"".join(f"<span>{e(k)}</span>" for k in SERVICE_KW.get(slug, []))}</div></div>
    </div>
    <aside class="svc-aside reveal">
      <div class="aside-card">
        <span class="svc-icon">{icon(s_['icon'])}</span>
        <h3>You receive</h3>
        <p>{e(s_['deliver'])}</p>
        <ul class="ticks">
          <li>Free first consultation</li><li>Written quote and timeline</li><li>100% confidential</li><li>Free minor revisions</li>
        </ul>
        <a class="btn btn-wa" href="{s_['wa']}" target="_blank" rel="noopener">{icon("chat")} Book on WhatsApp</a>
        <a class="btn btn-ghost" href="{enquire}">Send an inquiry</a>
      </div>
    </aside>
  </div>
</section>
<section class="section section-cream">
  <div class="container">
    {sec_head("", "Related services", "You may also need")}
    <div class="svc-grid compact">{rel_cards}</div>
    <p style="margin-top:22px"><a class="link-arrow" href="services.html">See all {len(SERVICES)} services {icon("arrow")}</a></p>
  </div>
</section>
{cta_band()}"""
        svc_ld = json.dumps({"@context": "https://schema.org", "@type": "Service", "name": s_["title"],
                             "description": about, "serviceType": s_["title"], "url": f"{SITE}/{slug}.html",
                             "provider": {"@type": "ProfessionalService", "name": BRAND, "url": SITE + "/", "telephone": PHONE_RAW},
                             "areaServed": [{"@type": "Country", "name": "India"}, "Worldwide"]}, ensure_ascii=False)
        title_kw = s_["title"].replace(" / ", "/")
        keywords = [title_kw, f"{title_kw} India", f"{title_kw} for PhD"] + SERVICE_KW.get(slug, [])
        desc = about if len(about) <= 160 else about[:157].rsplit(" ", 1)[0].rstrip(",;:—-") + "…"
        page(f"{slug}.html", f"{s_['title']} in India", desc, body, active="services.html",
             keywords=keywords, extra=f'\n<script type="application/ld+json">{svc_ld}</script>',
             crumbs=[("Services", "services.html"), (s_["title"], f"{slug}.html")])


def build_faq():
    chips = ['<button class="chip is-active" type="button" data-faq-filter="all" aria-pressed="true">All</button>'] + [
        f'<button class="chip" type="button" data-faq-filter="{k}" aria-pressed="false">{n}</button>' for k, n in FAQ_CATEGORIES]
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, q, a in FAQ]}, ensure_ascii=False)
    body = f"""{page_hero("FAQ", "Frequently asked questions",
                     "Everything about our services, process, timelines, payments, confidentiality, revisions and publication. Can't find your answer? Message us — we reply fast.", actions=False)}
<section class="section section-white">
  <div class="container" data-faq>
    <div class="faq-tools reveal">
      <div class="chips" role="group" aria-label="Filter questions by category">{"".join(chips)}</div>
      <label class="search">{icon("search")}<span class="visually-hidden">Search questions</span><input type="search" placeholder="Search questions, e.g. refund, Scopus" data-faq-search autocomplete="off"></label>
    </div>
    <div class="faq-list">{faq_items(FAQ, with_tag=True)}</div>
    <p class="faq-empty" data-faq-empty hidden>No matching question. <a href="{WA_GREETING}" target="_blank" rel="noopener">Ask us directly on WhatsApp</a>.</p>
  </div>
</section>
{cta_band()}
<script type="application/ld+json">{faq_ld}</script>"""
    seo_page("faq.html", body, crumbs=[("FAQ", "faq.html")])


def build_contact():
    svc_opts = "".join(
        f'<label class="opt"><input type="radio" name="service" value="{e(s["title"])}" data-slug="{s["slug"]}"><span>{e(s["title"])}</span></label>'
        for s in SERVICES) + '<label class="opt"><input type="radio" name="service" value="Not sure yet — need guidance" data-slug="not-sure"><span>Not sure yet — need guidance</span></label>'
    levels = ["PhD scholar", "Masters student", "UG student", "Faculty / researcher", "Other"]
    lvl_opts = "".join(f'<label class="opt"><input type="radio" name="level" value="{l}"><span>{l}</span></label>' for l in levels)
    suggest = "".join(f'<button type="button" data-suggest="{n}" data-target="#f-subject">{n}</button>' for n, _ in SUBJECTS)
    body = f"""{page_hero("Contact", "Let's talk about your research",
                     "Get a free consultation. Tell us your stage, subject and deadline — we'll reply with a clear plan, timeline and quote.", actions=False)}
<section class="section section-white">
  <div class="container">
    {contact_cards()}
  </div>
</section>
<section class="section section-cream" id="inquiry">
  <div class="container contact-layout">
    <form class="wizard reveal" data-wizard novalidate aria-labelledby="wiz-title">
      <div class="wiz-head">
        <h2 id="wiz-title">Inquiry form</h2>
        <p>5 quick steps · takes about a minute · sends straight to our WhatsApp or email.</p>
        <div class="wiz-progress">
          <div class="wiz-bar" aria-hidden="true"><span></span></div>
          <ol class="wiz-steps"><li>Service</li><li>Level</li><li>Subject</li><li>Deadline</li><li>Details</li></ol>
        </div>
      </div>
      <div class="wiz-body">
        <p class="nojs-note">JavaScript is turned off. Please message us on <a href="{WA_GREETING}">WhatsApp</a> or email <a href="mailto:{EMAIL_1}">{EMAIL_1}</a>.</p>
        <fieldset class="wiz-step is-active" data-need="radio" data-name="service">
          <legend>1. Which service do you need?</legend>
          <p class="hint">Pick the closest one — you can explain more later.</p>
          <div class="opt-grid opt-scroll">{svc_opts}</div>
          <p class="step-error" role="alert">Please choose a service to continue.</p>
        </fieldset>
        <fieldset class="wiz-step" data-need="radio" data-name="level">
          <legend>2. What is your level?</legend>
          <p class="hint">This helps us match the right expert.</p>
          <div class="opt-grid cols-3">{lvl_opts}</div>
          <p class="step-error" role="alert">Please choose your level.</p>
        </fieldset>
        <fieldset class="wiz-step" data-need="text">
          <legend>3. What is your subject or topic?</legend>
          <p class="hint">Your field and, if you have one, your working title.</p>
          <div class="field"><label class="field-label" for="f-subject">Subject / topic <span class="req">*</span></label>
            <input class="input" id="f-subject" name="subject" type="text" placeholder="e.g. Management — employee engagement in IT firms" autocomplete="off"></div>
          <div class="suggest" aria-label="Quick picks">{suggest}</div>
          <p class="step-error" role="alert">Please tell us your subject or topic.</p>
        </fieldset>
        <fieldset class="wiz-step" data-need="deadline">
          <legend>4. When is your deadline?</legend>
          <p class="hint">An approximate date is fine.</p>
          <div class="field"><label class="field-label" for="f-deadline">Deadline</label><input class="input" id="f-deadline" name="deadline" type="date"></div>
          <label class="check"><input type="checkbox" name="flexible"> No fixed deadline / flexible</label>
          <p class="step-error" role="alert">Please pick a date or tick "flexible".</p>
        </fieldset>
        <fieldset class="wiz-step" data-need="fields">
          <legend>5. Your contact details</legend>
          <p class="hint">We use these only to reply to your inquiry.</p>
          <div class="form-grid">
            <div class="field"><label class="field-label" for="f-name">Full name <span class="req">*</span></label><input class="input" id="f-name" name="name" type="text" autocomplete="name" required><p class="field-error">Please enter your name.</p></div>
            <div class="field"><label class="field-label" for="f-phone">Phone / WhatsApp <span class="req">*</span></label><input class="input" id="f-phone" name="phone" type="tel" autocomplete="tel" placeholder="+91" required><p class="field-error">Please enter a valid phone number.</p></div>
            <div class="field full"><label class="field-label" for="f-email">Email <span class="req">*</span></label><input class="input" id="f-email" name="email" type="email" autocomplete="email" required><p class="field-error">Please enter a valid email.</p></div>
            <div class="field full"><label class="field-label" for="f-msg">Anything else? (optional)</label><textarea class="textarea input" id="f-msg" name="message" placeholder="Current stage, word count, university/journal, specific requirements…"></textarea></div>
          </div>
          <p class="step-error" role="alert">Please fill the required fields.</p>
        </fieldset>
        <fieldset class="wiz-step">
          <legend>Review &amp; send</legend>
          <p class="hint">Check your details, then send them in one tap.</p>
          <dl class="review-list" data-wiz-review></dl>
          <div class="send-row">
            <a class="btn btn-wa" href="{WA_GREETING}" target="_blank" rel="noopener" data-wiz-wa>{icon("chat")} Send on WhatsApp</a>
            <a class="btn btn-ghost" href="mailto:{EMAIL_1}" data-wiz-mail>{icon("mail")} Send by Email</a>
          </div>
        </fieldset>
      </div>
      <div class="wiz-nav">
        <button class="btn btn-ghost btn-sm" type="button" data-wiz-back hidden>Back</button>
        <button class="btn btn-primary btn-sm" type="button" data-wiz-next><span class="lbl">Next</span> {icon("arrow")}</button>
      </div>
    </form>
    <aside class="contact-aside">
      <div class="info-box reveal">
        <h3>Good to know</h3>
        <div class="info-row">{icon("clock")}<div><strong>Working hours</strong><span>{HOURS}</span></div></div>
        <div class="info-row">{icon("chat")}<div><strong>Fastest reply</strong>WhatsApp {PHONE_DISPLAY}</div></div>
        <div class="info-row">{icon("lock")}<div><strong>Confidential</strong>Your details and files are used only for your inquiry and project.</div></div>
        <div class="info-row">{icon("globe")}<div><strong>Where we work</strong>Online, with scholars across India and abroad.</div></div>
      </div>
      <div class="info-box reveal">
        <h3>Prefer to talk first?</h3>
        <p style="margin-bottom:14px;color:var(--grey);font-size:.94rem">Call or WhatsApp us and we'll understand your requirement in a few minutes.</p>
        <div class="send-row"><a class="btn btn-primary btn-sm" href="tel:{PHONE_RAW}">{icon("phone")} Call now</a><a class="btn btn-wa btn-sm" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} WhatsApp</a></div>
      </div>
    </aside>
  </div>
</section>"""
    seo_page("contact.html", body, crumbs=[("Contact", "contact.html")])


# ---------------------------------------------------------------- legal
def legal_page(path, crumb, title, intro, sections, desc):
    toc = "".join(f'<li><a href="#s{i}">{t}</a></li>' for i, (t, _) in enumerate(sections, 1))
    secs = "".join(f'<h2 id="s{i}">{i}. {t}</h2>{c}' for i, (t, c) in enumerate(sections, 1))
    body = f"""{page_hero(crumb, title, intro, actions=False)}
<section class="section section-white">
  <div class="container legal-layout">
    <article class="legal">
      <p class="legal-meta"><span>Effective date: 25 December 2026</span><span>Last updated: 25 December 2026</span></p>
      {secs}
      <p class="footnote">Questions about this page? Email <a href="mailto:{EMAIL_1}">{EMAIL_1}</a> or WhatsApp {PHONE_DISPLAY}.</p>
    </article>
    <aside class="legal-toc"><span class="kicker">On this page</span><ol style="margin-top:12px">{toc}</ol></aside>
  </div>
</section>"""
    page(path, title, desc, body, active="")


PH = lambda t: f'<span class="placeholder">[PLACEHOLDER: {t}]</span>'


def build_legal():
    legal_page("privacy-policy.html", "Privacy Policy", "Privacy Policy",
               "How Srijan Research Support collects, uses and protects your personal information.", [
                   ("Who we are", f"<p>{BRAND} (“Srijan”, “we”, “us”) provides research guidance, editing and writing assistance services. Contact: <a href=\"mailto:{EMAIL_1}\">{EMAIL_1}</a>, {PHONE_DISPLAY}. We work online with scholars across India and abroad.</p>"),
                   ("Information we collect", "<ul><li><strong>Contact details</strong> you share — name, phone/WhatsApp number, email.</li><li><strong>Project information</strong> — your topic, level, deadline, requirements, and any files or data you send us.</li><li><strong>Communication records</strong> — messages exchanged on WhatsApp, email or phone.</li><li><strong>Payment details</strong> needed to confirm payments (we do not store full card or bank account numbers).</li></ul>"),
                   ("How the inquiry form works", "<p>The inquiry form on this website does not send your details to our servers. When you press “Send on WhatsApp” or “Send by Email”, your device opens WhatsApp or your email app with the details filled in, and nothing is sent until you send it there yourself.</p>"),
                   ("How we use your information", "<ul><li>To respond to inquiries and provide a quote.</li><li>To deliver the services you request and communicate about your project.</li><li>To process payments and keep basic business and tax records.</li><li>To meet legal obligations.</li></ul><p>We do not sell your personal information and we do not use your work for marketing without your written permission.</p>"),
                   ("Sharing", "<p>Your information and files are shared only with the expert(s) assigned to your project, who are bound by confidentiality. We may disclose information if required by law or a lawful order from an authority.</p>"),
                   ("Storage, security and retention", f"<p>We take reasonable technical and organisational measures to protect your information. Project files are kept only as long as needed to deliver the work and to support later revisions. You can ask us to delete your files at any time, unless the law requires us to keep certain records.</p>"),
                   ("This website", "<p>This website does not use advertising or analytics cookies. It is hosted on GitHub Pages and loads fonts from Google Fonts; those providers may process technical data such as your IP address to deliver the site. Links to WhatsApp, Instagram and email services are governed by those providers' own policies.</p>"),
                   ("Your rights", f"<p>Under applicable Indian law, including the Digital Personal Data Protection Act, 2023, you can ask to access, correct or erase your personal data, withdraw consent, and raise a grievance. Email <a href=\"mailto:{EMAIL_1}\">{EMAIL_1}</a>. Grievance contact: Srijan Support Team, at the same email address. We respond to every grievance within 24 hours.</p>"),
                   ("Age", "<p>Our services are intended for adults. If you are under 18, please contact us with the involvement of a parent or guardian.</p>"),
                   ("Changes", "<p>We may update this policy from time to time. The updated version will be posted on this page with a new “last updated” date.</p>"),
               ], "Privacy policy of Srijan Research Support: what information we collect, how we use and protect it, and your rights.")

    legal_page("terms.html", "Terms of Service", "Terms of Service",
               "The terms that apply when you use this website or our services.", [
                   ("Acceptance", f"<p>By using this website or engaging {BRAND}, you agree to these terms. If you do not agree, please do not use our services.</p>"),
                   ("Our services", "<p>We provide research guidance, editing, analysis and writing assistance, training and related support, as described on this website and in the written scope agreed with you for each project.</p>"),
                   ("Authorship and your responsibilities", "<p>You remain the author of your work. You are responsible for reviewing, understanding and approving all material before you use it, for providing accurate information and lawful data, and for complying with the rules of your university, institution, funder and publisher, including rules on authorship, acknowledgement and the use of external assistance.</p>"),
                   ("Quotes and payment", f"<p>Each project starts with a written quote and scope. Payments are made in three parts: <strong>25%</strong> before work starts, <strong>25%</strong> after the implementation stage, and the remaining <strong>50%</strong> on complete delivery, through UPI or bank transfer (NEFT, RTGS or IMPS). Work beyond the agreed scope may be quoted separately.</p>"),
                   ("Timelines", "<p>Timelines are agreed per project and depend on receiving complete inputs, files and feedback from you on time. Delays in inputs may move delivery dates.</p>"),
                   ("Revisions", f"<p><strong>Minor revisions are free at any time</strong> — corrections, rewording, formatting and small edits within the agreed scope. <strong>Major revisions are charged separately</strong> — for example a change of research direction, method, data or a large new section. We will tell you in advance if a request counts as major and share a quote before starting.</p>"),
                   ("Confidentiality", "<p>We keep your information and files confidential and use them only for your project. A separate non-disclosure agreement can be signed on request.</p>"),
                   ("Intellectual property", "<p>Your original material remains yours. Deliverables created for your project are handed over to you upon full payment.</p>"),
                   ("No guarantees", "<p>We do not and cannot guarantee acceptance by any journal or conference, approval by a committee, a particular grade, or any specific outcome. Editorial and academic decisions are made solely by the relevant journal, institution or examiner.</p>"),
                   ("Limitation of liability", "<p>To the extent permitted by law, our total liability for any claim relating to a project is limited to the amount you paid for that project.</p>"),
                   ("Third-party services", "<p>Journals, conferences, plagiarism-checking tools, payment providers, WhatsApp and other third-party services are governed by their own terms. Fees paid to third parties (for example article processing charges) are your responsibility unless agreed otherwise in writing.</p>"),
                   ("Cancellation", "<p>Cancellations and refunds are handled according to our <a href=\"refund-policy.html\">Refund Policy</a>.</p>"),
                   ("Governing law", f"<p>These terms are governed by the laws of India.</p>"),
                   ("Changes", "<p>We may update these terms. The version on this page at the time you engage us applies to your project.</p>"),
               ], "Terms of service for Srijan Research Support: scope, authorship, payments, timelines, revisions, confidentiality and limitations.")

    legal_page("refund-policy.html", "Refund Policy", "Refund & Cancellation Policy",
               "How cancellations and refunds work for Srijan Research Support projects.", [
                   ("Before work starts", f"<p>If you cancel before work on your project has started, you receive a full refund of the amount paid.</p>"),
                   ("After work starts", f"<p>If you cancel after work has started, we deduct the cost of the work already completed and refund the rest of the amount paid.</p>"),
                   ("Non-refundable items", "<ul><li>Milestones already delivered.</li><li>Third-party fees paid on your behalf, such as journal or conference charges and tool or report fees.</li><li>Journal rejection or a committee/examiner decision, since outcomes are never guaranteed.</li><li>Change of mind after final delivery.</li></ul>"),
                   ("If we miss a deadline", f"<p>If we miss an agreed deadline for reasons within our control, you will receive a discount on that stage. The amount is decided case by case, depending on the delay.</p>"),
                   ("How to request a refund", f"<p>Email <a href=\"mailto:{EMAIL_1}\">{EMAIL_1}</a> with your name, project details and reason. Approved refunds are processed within 7 working days to the original payment method.</p>"),
               ], "Refund and cancellation policy of Srijan Research Support.")

    legal_page("disclaimer.html", "Disclaimer", "Disclaimer",
               "Please read this carefully before using our services.", [
                   ("Nature of services", f"<p>{DISCLAIMER}</p>"),
                   ("Authorship and academic integrity", "<p>Our support is meant to assist you in developing, analysing, improving and presenting your own research. You remain responsible for your research, findings and submissions, and for following your university's and publisher's policies on authorship, acknowledgements and external assistance.</p>"),
                   ("No guarantee of outcomes", "<p>We do not guarantee publication, acceptance, approval, grades or any other academic outcome. Such decisions rest entirely with journals, conferences, institutions and examiners.</p>"),
                   ("Independence and trademarks", "<p>Srijan Research Support is an independent service. We are not affiliated with, endorsed by or acting on behalf of the UGC, any university, or publishers and databases such as Elsevier/Scopus, Clarivate/Web of Science, IEEE or Springer Nature. Names such as Scopus, Web of Science, SCIE, SPSS, AMOS and SmartPLS are trademarks of their respective owners and are used only to describe services.</p>"),
                   ("Information on this website", "<p>Content on this website, including explanations of journal indexing and UGC rules, is general information that can change. Always verify current requirements with official sources and your institution.</p>"),
                   ("External links", "<p>Links to external websites are provided for convenience. We are not responsible for their content or practices.</p>"),
               ], "Disclaimer for Srijan Research Support: nature of services, authorship, no guaranteed outcomes and independence.")


def build_404():
    body = f"""<section class="notfound">
  <div class="container">
    <div class="big">4<span>0</span>4</div>
    <h1 style="font-size:1.8rem;margin-top:12px">This page is still a seed.</h1>
    <p class="lead">The page you're looking for doesn't exist or has moved.</p>
    <div class="hero-actions" style="justify-content:center">
      <a class="btn btn-primary" href="index.html">Go to home {icon("arrow")}</a>
      <a class="btn btn-ghost" href="services.html">Browse services</a>
      <a class="btn btn-wa" href="{WA_GREETING}" target="_blank" rel="noopener">{icon("chat")} WhatsApp Us</a>
    </div>
  </div>
</section>"""
    page("404.html", "Page not found", "The page you are looking for could not be found.", body, active="")
    p = os.path.join(OUT, "404.html"); s = open(p, encoding="utf-8").read()
    s = s.replace('<link rel="canonical" href="https://srijanresearch.com/404.html">', '')
    s = s.replace('<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', '<meta name="robots" content="noindex">')
    open(p, "w", encoding="utf-8").write(s)


def build_llms():
    core = SERVICES[:8]
    def line(sv): return f"- [{sv['title']}]({SITE}/{sv['slug']}.html): {SERVICE_ABOUT[sv['slug']]}"
    groups = {}
    for sv in SERVICES[8:]:
        groups.setdefault(CATEGORY_TITLES[sv["cat"]], []).append(sv)
    other = "\n".join(f"\n### {g}\n" + "\n".join(f"- [{sv['title']}]({SITE}/{sv['slug']}.html): {sv['hook']}" for sv in items)
                      for g, items in groups.items())
    facts = f"""## Key facts
- Name: {BRAND} (also called Srijan). "Srijan" (सृजन) means creation in Hindi.
- What it is: an online, multidisciplinary research support company founded in 2026 in India.
- Main focus: PhD scholars — topic selection and research gap, synopsis and research proposal, thesis writing assistance, research paper writing support and Q1–Q3 journal publication support (Scopus, SCI/SCIE, Web of Science).
- Also helps: Masters students, faculty and researchers; data analysis (SPSS, R, Python, AMOS, SmartPLS), editing and proofreading, plagiarism and AI checks, patents and grant proposals.
- Subjects: computer science and AI, engineering, data science, management and commerce, humanities, social sciences, life sciences, physical sciences, law and education.
- Where: works online with clients across India and worldwide.
- Availability: 24×7. Free first consultation on WhatsApp.
- Pricing: no fixed price list; a written quote after discussing the project. Payments in milestones (25% before work starts, 25% after implementation, 50% on delivery) by UPI or bank transfer.
- Revisions: minor revisions free at any time; major changes are quoted separately.
- Publication: journals decide acceptance through peer review; Srijan does not promise guaranteed acceptance.
- Contact: WhatsApp/phone {PHONE_DISPLAY}; email {EMAIL_1} or {EMAIL_2}; website {SITE}; Instagram @{INSTAGRAM}; LinkedIn {LINKEDIN_URL}"""
    pages = f"""## Key pages
- [Home]({SITE}/): overview of PhD research support
- [All services]({SITE}/services.html): {len(SERVICES)} services with filters
- [Journal publication]({SITE}/publication.html): Q1–Q4 indexing explained and publication process
- [About]({SITE}/about.html): mission, values and how Srijan works
- [Client reviews]({SITE}/reviews.html)
- [Research & PhD guides (blog)]({SITE}/blog.html): {len(POSTS)} free guides
- [FAQ]({SITE}/faq.html): {len(FAQ)} answered questions
- [Contact]({SITE}/contact.html): WhatsApp, email and inquiry form
- [Terms]({SITE}/terms.html), [Refund policy]({SITE}/refund-policy.html), [Privacy]({SITE}/privacy-policy.html), [Disclaimer]({SITE}/disclaimer.html)"""
    head_ = f"""# {BRAND}

> {BRAND} is an online, multidisciplinary research support company in India for PhD scholars, Masters students and faculty. It helps with PhD topic selection, synopsis and research proposals, thesis and research paper writing assistance, data analysis and Q1–Q3 journal publication support (Scopus, SCI/SCIE, Web of Science). Free consultation on WhatsApp {PHONE_DISPLAY}.

{facts}
"""
    guides = ("\n\n## Research guides\n" + "\n".join(f"- [{p['title']}]({SITE}/{p['path']}): {p['description']}" for p in POSTS)) if POSTS else ""
    short = head_ + "\n## Core services (PhD focus)\n" + "\n".join(line(sv) for sv in core) + "\n\n## Other services\n" + other + guides + "\n\n" + pages + "\n\n## Optional\n- [Full text for AI assistants](" + SITE + "/llms-full.txt)\n"
    with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(short)
    full_services = "\n\n".join(
        f"### {sv['title']}\nURL: {SITE}/{sv['slug']}.html\n{SERVICE_ABOUT[sv['slug']]}\nIncludes: " + "; ".join(sv["bullets"]) + f".\nYou receive: {sv['deliver']}" + (f"\nAlso searched as: " + "; ".join(SERVICE_KW.get(sv['slug'], [])) if SERVICE_KW.get(sv['slug']) else "")
        for sv in SERVICES)
    faq = "\n\n".join(f"### {q}\n{a}" for _, q, a in FAQ)
    full = head_ + "\n## Services\n\n" + full_services + "\n\n## Frequently asked questions\n\n" + faq + guides + "\n\n" + pages + "\n"
    with open(os.path.join(OUT, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write(full)


def build_misc():
    pages = ["", "services.html", "publication.html", "about.html", "reviews.html", "faq.html", "contact.html",
             "privacy-policy.html", "terms.html", "refund-policy.html", "disclaimer.html"]
    pages += [f"{s['slug']}.html" for s in SERVICES]
    urls = "".join(f"<url><loc>{SITE}/{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in pages)
    if POSTS:
        urls += f"<url><loc>{SITE}/blog.html</loc><lastmod>{max(TODAY, POSTS[0]['date'])}</lastmod></url>"
        urls += "".join(f"<url><loc>{SITE}/{p['path']}</loc><lastmod>{p['date']}</lastmod></url>" for p in POSTS)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
                "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended",
                "DuckAssistBot", "meta-externalagent"]
        rules = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)
        f.write(f"# Search engines and AI assistants are welcome to read this site.\n\n{rules}User-agent: *\nAllow: /\n\n"
                f"Sitemap: {SITE}/sitemap.xml\n# AI summary: {SITE}/llms.txt\n")
    build_llms()
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    # Google Search Console verification file (keep — removing it un-verifies the site)
    with open(os.path.join(OUT, "googleee01be61254769a5.html"), "w") as f:
        f.write("google-site-verification: googleee01be61254769a5.html")
    with open(os.path.join(OUT, "CNAME"), "w") as f:
        f.write("srijanresearch.com\n")
    # IndexNow key (Bing, Yandex, Seznam, Naver) — keep, used to ping search engines after updates
    with open(os.path.join(OUT, f"{INDEXNOW_KEY}.txt"), "w") as f:
        f.write(INDEXNOW_KEY)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build_home(); build_services(); build_service_pages(); build_publication(); build_about(); build_reviews(); build_faq(); build_contact()
    build_legal(); build_404(); build_misc()
    blog.build_blog(dict(page=page, icon=icon, cta_band=cta_band, svc_by_slug=svc_by_slug, SITE=SITE, BRAND=BRAND,
                         WA_GREETING=WA_GREETING))
    print("built:", sorted(f for f in os.listdir(OUT) if f.endswith(".html")))
