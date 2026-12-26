# How to write and publish a Srijan blog post

This branch (`build-source`) holds the Python build for srijanresearch.com. The live site is the `main`
branch of the same repo (GitHub Pages). Posts live in `blog/<slug>.md`; `python3 build.py` turns them into
`blog.html` and `blog-<slug>.html`, and updates the sitemap, llms.txt, home "Latest guides" and service pages.

## Build
```
pip install markdown --break-system-packages   # once
git clone <repo> site && git -C site checkout main
git clone -b build-source <repo> src
cd src && SRIJAN_OUT=../site python3 build.py
```
Before adding a post, run the build once with no changes: `git -C site status --short` must be empty.
If it is not, someone edited `main` directly on GitHub. Do NOT overwrite those edits — stop and report.

## Front matter (all keys required)
```
---
title: <clear, specific title; 50–70 characters is ideal>
slug: <lowercase-hyphenated, unique, no dates>
date: <YYYY-MM-DD, today in IST>
category: <one of: Publication, Writing, Research Methods, Data Analysis, Thesis & PhD, Academic Integrity, Career>
description: <one sentence, 140–160 characters, for search results>
keywords: <6–10 comma-separated search phrases scholars actually type>
service: <a service slug from content.py, used for the "Need help with this?" box>
---
```

## Writing rules
- Audience: PhD scholars, Masters students and faculty, mostly in India. English, plain and friendly; short paragraphs.
- 900–1,500 words. Start with 2 short intro paragraphs (no heading), then `##` sections (5–9), `###` only inside sections.
- Be genuinely useful: concrete steps, examples, a short checklist near the end, then `## Final thoughts`.
- End with ONE soft line offering help (the page adds the CTA box itself). Do not repeat sales lines elsewhere.
- Link once in the body to the most relevant service page, e.g. `[thesis writing assistance](thesis-writing-assistance.html)`,
  and, if relevant, once to an earlier post, e.g. `[how to choose a Scopus journal](blog-how-to-choose-scopus-journal.html)`.
- Accuracy: check with a web search anything that can change (rules, policies, tools, lists, prices, deadlines).
  No invented statistics, studies, quotes, testimonials or client stories. If unsure, leave it out.
- Copyright: write everything in your own words. At most one short quote (under 15 words) per source, with the source named.
- Never promise guaranteed acceptance or publication, fixed timelines or prices. No city or address. No client names.
- Academic integrity: never suggest tricking plagiarism or AI detectors. Recommend rewriting in your own words,
  citing properly and following university and journal policies.
- No images are needed. Do not add HTML to the Markdown except a simple table when it truly helps.
