# Srijan Research Support — website

Official website of **Srijan Research Support** (srijanresearch.com): PhD and academic research support covering thesis and dissertation writing assistance, research paper and review paper writing support, journal publication support, data analysis, editing and training.

- **Live (preview):** https://neeleshyadav603.github.io/srijanresearch-website/
- **Domain (after DNS setup):** https://srijanresearch.com
- **Contact:** info@srijanresearch.com · srijanrs01@gmail.com · WhatsApp/Call +91 70273 91838 · Instagram @srijanresearch

## Tech

Plain HTML, CSS and vanilla JavaScript. No framework, no build step, no backend.

```
index.html            Home
services.html         All 17 services (each has its own #anchor)
publication.html      Journal publication support, indexing explainer, predatory-journal checklist
about.html            Mission, values, how we work, subjects
faq.html              24 searchable FAQs
contact.html          Contact cards + 5-step inquiry wizard (sends via WhatsApp or email)
privacy-policy.html, terms.html, refund-policy.html, disclaimer.html
404.html
assets/css/style.css  the only stylesheet
assets/js/main.js     the only script (finder, wizard, tabs, estimator, FAQ search, etc.)
assets/img/           logo.svg, favicon.svg, favicon-32.png, apple-touch-icon.png, og-image.png
sitemap.xml, robots.txt, .nojekyll
```

All links are relative, so the site works both at the GitHub Pages preview address and on the custom domain.

## Editing content

- **Text:** edit the HTML file directly. Header and footer are repeated on every page, so change them in all `.html` files (use find-and-replace in your editor).
- **Phone / WhatsApp number:** search for `917027391838` and `70273 91838` across all files (also in `assets/js/main.js`).
- **Emails:** search for `info@srijanresearch.com` and `srijanrs01@gmail.com`.
- **Placeholders:** none left — all policy details are filled in. Reviews live in `REVIEWS` in content.py; services in `SERVICES`.
- **Turnaround estimator:** the typical ranges (in working days) are the `data-min` / `data-max` attributes on the `<option>` tags of `#est-type` in `index.html`. Size and level multipliers are the `data-mult` attributes.
- **Service "Book Now" buttons** open WhatsApp with a prefilled message naming that service.

## Deploying on GitHub Pages

1. Repository → **Settings → Pages**.
2. Source: **Deploy from a branch** → Branch: `main` → Folder: `/ (root)` → Save.
3. The site appears at `https://neeleshyadav603.github.io/srijanresearch-website/` within a minute or two.

## Connecting srijanresearch.com (do this after approving the preview)

1. Add a file named `CNAME` in the repo root containing exactly: `srijanresearch.com`
2. Repository → **Settings → Pages → Custom domain**: `srijanresearch.com` → Save.
3. In **Spaceship → Domain Manager → srijanresearch.com → Advanced DNS**, add:

   | Type  | Host | Value                         |
   |-------|------|-------------------------------|
   | A     | @    | 185.199.108.153               |
   | A     | @    | 185.199.109.153               |
   | A     | @    | 185.199.110.153               |
   | A     | @    | 185.199.111.153               |
   | CNAME | www  | neeleshyadav603.github.io     |

   Do **not** delete or change the existing Zoho records (TXT verification, 3 × MX, SPF TXT, DKIM `zmail._domainkey`).
4. When GitHub shows the certificate is ready, tick **Enforce HTTPS**.

## Disclaimer

Srijan Research Support provides research guidance, editing and writing assistance. Clients remain the authors of their work and are responsible for following their institution's and publisher's policies.

## SEO

- Every service has its own page (`<slug>.html`) with a unique title, description, keywords, Service and Breadcrumb schema.
- Page titles, descriptions and keywords live in `seo.py` in the build folder (`PAGE_SEO`, `SERVICE_ABOUT`, `SERVICE_KW`).
- `sitemap.xml` lists every page. Submit it in Google Search Console after verifying the domain.
