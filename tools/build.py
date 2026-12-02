"""Generates the Crownsmere Estate website (static HTML).

All page content lives in this file, including the bilingual student page.
Edit it, then run:  python3 tools/build.py
(Images, styles and scripts live in assets/.)
"""
import base64
import hashlib
import json
import os
import re
from html import escape as html_escape

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://crownsmere.com"
BRAND = "Crownsmere Estate"
# Every enquiry form prepares an email to EMAIL; the visitor sends it from their own mail app.
EMAIL = "hello@crownsmere.com"
PHONE = "+44 7404 567902"           # the business number (December 2026): Contact page, footer and structured data
PHONE_TEL = PHONE.replace(" ", "")
PHONE_HTML = PHONE.replace(" ", "&nbsp;")   # shown with non-breaking spaces, so it never wraps
PARENT = ("Traveluxe London", "https://traveluxelondon.com")   # Crownsmere Estate is part of Traveluxe London
UPDATED = "1 December 2026"          # the privacy notice's "Last updated" date
UPDATED_ISO = "2026-12-01"
SITE_UPDATED_ISO = "2026-12-01"     # when the pages last changed: the sitemap and the pages' structured data
# The link-preview picture (drawn by tools/share-image.cjs). Raise the version whenever the picture changes:
# WhatsApp, LinkedIn and Facebook keep their copy of an image address, so a new address makes them fetch it again.
SHARE_IMAGE_VERSION = "2026-12-02"
SHARE_IMAGE_ALT = "Crownsmere Estate, part of Traveluxe London: private property consultancy in prime London"

# ---------------------------------------------------------------- search engines
# Ownership checks for Google Search Console and Bing Webmaster Tools: paste the content value of the
# meta tag each one gives you (for example "abc123..."). Left as None, nothing is added.
VERIFY = {"google-site-verification": None, "msvalidate.01": None}
# IndexNow tells Bing and other engines when pages change. The key is public by design: it is also
# published as {key}.txt at the root of the site, and the site-check workflow submits the sitemap's
# pages after each deploy to main.
INDEXNOW_KEY = "b75e961dc2682efd3fe5ff7efb9468f3"

# ---------------------------------------------------------------- business details (nothing shows until filled in)
# UK rules ask estate and letting agents to show some of these on their own website (company details,
# redress scheme, client money protection, published letting fees). Fill in only facts confirmed in
# writing (Companies House, the redress scheme, HMRC); anything left as None or empty is not shown.
BUSINESS = {
    "trading_name": BRAND,
    "principal": None,                  # a named principal ("Name, Job title"), once there is one
    "contact": EMAIL,
    "legal_name": None,                 # e.g. "Crownsmere Estate Ltd", or the sole trader's name
    "company_number": None,             # Companies House number, for a limited company
    "registered_in": None,              # e.g. "England and Wales"
    "registered_office": None,          # registered office address
    "vat_number": None,
    "redress_scheme": None,             # e.g. "The Property Ombudsman"
    "redress_number": None,             # membership number
    "client_money_protection": None,    # CMP scheme, if client money is held (lettings)
    "aml_supervisor": None,             # e.g. "HM Revenue & Customs"
    "professional_bodies": [],          # e.g. ["Propertymark"]
}
# Letting agents in England must publish their fees (including VAT) on their own website.
# Each entry: (service, fee as clients should read it). Shown on the services page when filled in.
FEES = []
# Real client comments only, with their permission: (quote, attribution such as "Buyer, Kensington").
TESTIMONIALS = []
# Verified figures only, e.g. ("12 years", "in prime London property"). Shown as a track record when filled in.
TRACK_RECORD = []

# ---------------------------------------------------------------- icons (24px line icons)
P = {
    "house": '<path d="M3 11 12 3l9 8M5.5 9.5V21h13V9.5M10 21v-6h4v6"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12 20 3M16.5 6.5 19 9M14.5 8.5 16.5 10.5"/>',
    "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.5"/><path d="M15.6 14.3A5.5 5.5 0 0 1 21 20"/>',
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="1"/><path d="M8 11V7a4 4 0 0 1 8 0v4M12 15v2"/>',
    "scales": '<path d="M12 3v18M7 21h10M4 7h16M4 7l-2.5 6h5zM20 7l-2.5 6h5z"/>',
    "speech": '<path d="M4 5h16v11H9l-5 4z"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "heart": '<path d="M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11z"/>',
    "document": '<path d="M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h5"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.4-4.4"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3 6l9 7 9-7"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "arrow": '<path d="M4 12h15M13 6l6 6-6 6"/>',
    "chevron": '<path d="M9 5l7 7-7 7"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>',
    "cap": '<path d="M2 9.5 12 5l10 4.5-10 4.5z"/><path d="M6 11.3V16c0 1.4 2.7 3 6 3s6-1.6 6-3v-4.7M22 9.5V15"/>',
    "tag": '<path d="M3 12.5V4h8.5L21 13.5 13.5 21z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
}

def ic(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{P[name]}</svg>'

ARROW = ic("arrow", "ic ic-arrow")

def sources(name, webp=None):
    """AVIF (smallest) and WebP sources for a photograph, best first."""
    avif = os.path.exists(os.path.join(OUT, "assets", "img", name + ".avif"))
    return ((f'<source type="image/avif" srcset="assets/img/{name}.avif">' if avif else "")
            + f'<source type="image/webp" srcset="assets/img/{webp or name}.webp">')

def pic(name, alt, w, h, cls="", lazy=True, ext="jpg", priority=False, webp=None):
    """A <picture> with AVIF and WebP sources and a JPEG/PNG fallback (webp: a smaller WebP file to offer)."""
    attrs = f' class="{cls}"' if cls else ""
    load = (' fetchpriority="high"' if priority else "") if not lazy else ' loading="lazy" decoding="async"'
    return (f'<picture>{sources(name, webp)}'
            f'<img{attrs} src="assets/img/{name}.{ext}" alt="{alt}" width="{w}" height="{h}"{load}></picture>')

# The logo is never shown wider than 31 CSS pixels, so browsers get monogram-xs.webp: monogram.png scaled
# to 100 x 157 (sharp on 3x screens), 11 KB instead of 22 KB. monogram-sm.png stays as it is: the email
# signature and the Contact page's watermark use it.
LOGO = lambda lazy=False: pic("monogram-sm", "", 165, 259, lazy=lazy, ext="png", webp="monogram-xs")

def btn(href, text, kind="primary", arrow=True, extra=""):
    return f'<a class="btn btn-{kind}" href="{href}"{extra}>{text}{ARROW if arrow else ""}</a>'

# ---------------------------------------------------------------- chrome
def link(page):
    """The address to link to: the home page is linked as "./" (crownsmere.com/), its canonical address,
    never as index.html."""
    return "./" if page == "index.html" else page

NAV = [("index.html", "Home"), ("properties.html", "Properties"), ("services.html", "Services"), ("about.html", "About"), ("students.html", "Students"), ("contact.html", "Contact")]
# The tab bar along the bottom of phones and tablets: (page, icon, label, Arabic label).
TABS = [("index.html", "house", "Home", "الرئيسية"), ("properties.html", "key", "Properties", "العقارات"),
        ("services.html", "grid", "Services", "الخدمات"), ("students.html", "cap", "Students", "الطلاب"),
        ("contact.html", "mail", "Contact", "تواصل")]

ORG = {
    "@context": "https://schema.org", "@type": "RealEstateAgent", "@id": f"{SITE}/#business",
    "name": BRAND,
    "description": "A private, by-request property search and consultancy service in prime London: clients share a brief and Crownsmere finds the right property, on and off the market.",
    "url": f"{SITE}/", "email": EMAIL, "telephone": PHONE_TEL,
    "alternateName": "Crownsmere",
    "image": f"{SITE}/assets/img/townhouse.jpg",
    "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/img/monogram.png", "width": 330, "height": 518},
    "areaServed": [{"@type": "City", "name": "London"}] + [{"@type": "Place", "name": n} for n in
                   ["Mayfair", "Belgravia", "Knightsbridge", "Chelsea", "Kensington", "Holland Park",
                    "Notting Hill", "Marylebone", "St John’s Wood", "Hampstead"]],
    "address": {"@type": "PostalAddress", "addressLocality": "London", "addressCountry": "GB"},
    "parentOrganization": {"@type": "Organization", "name": PARENT[0], "url": PARENT[1]},
    "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "email": EMAIL, "telephone": PHONE_TEL,
                     "availableLanguage": ["English", "Arabic"]},
    "knowsLanguage": ["en-GB", "ar"],
    "slogan": "A more personal London.",
    "knowsAbout": ["Prime London property", "Property search", "Off-market property", "Private property sales", "Lettings", "Property investment", "International student lettings"],
}
# The site itself. On the home page this sets the name Google shows for the site; alternateName gives
# it a shorter option.
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#website", "name": BRAND,
           "alternateName": ["Crownsmere"], "url": f"{SITE}/", "inLanguage": "en-GB", "publisher": {"@id": f"{SITE}/#business"}}

CRUMBS = {"services.html": "Services", "about.html": "About Crownsmere", "students.html": "Students", "students-ar.html": "الطلاب",
          "contact.html": "Contact", "privacy.html": "Privacy notice"}

# Pages in more than one language: each lists every version (hreflang), itself included.
ALTERNATES = {p: [("en-GB", "students.html"), ("ar", "students-ar.html"), ("x-default", "students.html")]
              for p in ("students.html", "students-ar.html")}

# Chromium browsers fetch a page in the background when a visitor is about to open it (on hover or
# press), so moving between pages feels instant. Same-site pages only. The CSP allows exactly this
# block by its hash, so no other inline script can run.
SPECULATION = '{"prefetch":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}'
SPECULATION_HASH = "sha256-" + base64.b64encode(hashlib.sha256(SPECULATION.encode()).digest()).decode()

def lastmod(path):
    """When a page last changed, for the sitemap and the page's structured data."""
    return UPDATED_ISO if path == "privacy.html" else SITE_UPDATED_ISO

def structured_data(title, desc, path, canonical, lang, page_type, page_extra, extra_ld):
    """One connected description per page: the business (with its services), the website, this page,
    its breadcrumb trail, and anything page-specific (a service, the questions on the page)."""
    catalog = {"@type": "OfferCatalog", "name": "Services", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{SITE}/{sv['page']}#service", "name": sv["title"],
                                           "url": f"{SITE}/{sv['page']}"}} for sv in SERVICES]}
    ld = [dict(ORG, hasOfferCatalog=catalog), WEBSITE]
    if path == "404.html":
        return ld
    webpage = {"@context": "https://schema.org", "@type": page_type, "@id": f"{canonical}#webpage", "url": canonical,
               "name": title, "description": desc, "inLanguage": "ar" if lang == "ar" else "en-GB",
               "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#business"}, "dateModified": lastmod(path)}
    if path == "index.html":
        webpage["primaryImageOfPage"] = {"@type": "ImageObject", "url": f"{SITE}/assets/img/townhouse.jpg", "width": 1055, "height": 687}
    if path in CRUMBS:
        trail = [("Home", f"{SITE}/")]
        if path in SECTION_OF:
            trail.append((CRUMBS[SECTION_OF[path]], f"{SITE}/{SECTION_OF[path]}"))
        trail.append((CRUMBS[path], canonical))
        webpage["breadcrumb"] = {"@id": f"{canonical}#breadcrumb"}
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "@id": f"{canonical}#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": name, "item": url} for n, (name, url) in enumerate(trail, 1)]})
    ld.insert(2, dict(webpage, **(page_extra or {})))
    return ld + (extra_ld or [])

def head(title, desc, path, extra_ld=None, og_desc=None, og_locale="en_GB", lang="en", page_type="WebPage", page_extra=None):
    canonical = f"{SITE}/{'' if path == 'index.html' else path}"
    ld = structured_data(title, desc, path, canonical, lang, page_type, page_extra, extra_ld)
    # Escape HTML-delimiters so property text cannot terminate the JSON-LD script.
    json_ld = json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    og_desc = og_desc or desc
    # Property titles/descriptions are untrusted: escape both elements and meta attributes.
    title, desc, og_desc = (html_escape(str(value), quote=True) for value in (title, desc, og_desc))
    slug = "home" if path == "index.html" else path.replace(".html", "")
    preload = ('<link rel="preload" href="assets/img/townhouse.avif" as="image" type="image/avif" fetchpriority="high">\n'
               if path == "index.html" else "")
    extra_css = ('<link rel="stylesheet" href="assets/student.css">\n' if path.startswith("students") else
                 '<link rel="stylesheet" href="assets/property.css">\n' if path == "properties.html" or path.startswith("property-") else "")
    alternates = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{u}">\n' for l, u in ALTERNATES.get(path, []))
    other_locale = "".join(f'<meta property="og:locale:alternate" content="{"ar_AR" if l == "ar" else "en_GB"}">\n'
                           for l, u in ALTERNATES.get(path, []) if u != path and l != "x-default")
    verify = "".join(f'<meta name="{name}" content="{value}">\n' for name, value in VERIFY.items() if value)
    return f'''<!DOCTYPE html>
<html lang="{"ar" if lang == "ar" else "en-GB"}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' '{SPECULATION_HASH}'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self' mailto:; manifest-src 'self'; base-uri 'self'; object-src 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="format-detection" content="telephone=no">
{verify}<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#faf7f1">
<meta name="color-scheme" content="light only">
<link rel="canonical" href="{canonical}">
{alternates}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="{og_locale}">
{other_locale}<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:image" content="{SITE}/assets/img/og-image.jpg?v={SHARE_IMAGE_VERSION}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{SHARE_IMAGE_ALT}">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="{SITE}/assets/img/og-image.jpg?v={SHARE_IMAGE_VERSION}">
<meta name="twitter:image:alt" content="{SHARE_IMAGE_ALT}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon-96.png" sizes="96x96" type="image/png">
<link rel="icon" href="assets/img/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/cormorant-garamond-italic.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="assets/style.css">
{extra_css}<link rel="stylesheet" href="assets/editorial.css">
<script type="speculationrules">{SPECULATION}</script>
<script type="application/ld+json">{json_ld}</script>
</head>
<body class="page-{slug}">
<a class="skip" href="#main">Skip to content</a>'''

def current_mark(href, current):
    """aria-current for a navigation link: "page" on the page itself, "true" on its section
    (Services while on a service page). The Arabic student page belongs to Students."""
    current = "students.html" if current == "students-ar.html" else current
    if href == current:
        return ' aria-current="page"'
    return ' aria-current="true"' if SECTION_OF.get(current) == href else ""

def header(current, lang="en"):
    links = "".join(f'<a href="{link(h)}"{current_mark(h, current)}>{t}</a>' for h, t in NAV[1:])
    # On the Arabic student page the header stays in English, so it says so.
    en = ' lang="en-GB"' if lang == "ar" else ""
    return f'''
<header class="hd"{en}>
  <div class="wrap hd-in">
    <a class="hd-mark" href="{link("index.html")}" aria-label="{BRAND}, home">
      {LOGO()}
      <span class="wm"><b>CROWNSMERE</b><small>Estate</small></span>
    </a>
    <nav class="hd-nav" aria-label="Main">{links}</nav>
    {btn("contact.html", "Speak to us", "primary", arrow=False, extra=' data-cta')}
  </div>
</header>'''

def tabbar(current, lang="en"):
    """The main navigation on phones and tablets: five tabs, always on screen. Plain links, so it
    works without JavaScript. On the Arabic student page the labels are Arabic and read right to left."""
    ar = lang == "ar"
    links = "".join(
        f'<a href="{"students-ar.html" if ar and h == "students.html" else link(h)}"{current_mark(h, current)}>{ic(i)}<span>{t_ar if ar else t}</span></a>'
        for h, i, t, t_ar in TABS)
    # Named apart from the header's "Main" navigation: only one of the two shows at any width,
    # but landmark names must still be unique on the page.
    attrs = ' aria-label="القائمة الرئيسية" lang="ar" dir="rtl"' if ar else ' aria-label="Main pages"'
    return f'\n<nav class="tabbar"{attrs}>{links}</nav>'

def registration():
    """The company and regulatory line in the footer, built only from details filled in above."""
    b = BUSINESS
    parts = []
    if b["trading_name"]:
        parts.append(f'Trading name: {b["trading_name"]}')
    if b["principal"]:
        parts.append(f'Principal: {b["principal"]}')
    if b["contact"]:
        parts.append(f'Contact: <a href="mailto:{b["contact"]}">{b["contact"]}</a>')
    if b["legal_name"]:
        parts.append(b["legal_name"])
    if b["company_number"]:
        parts.append(f'Registered in {b["registered_in"] or "England and Wales"}, company no. {b["company_number"]}')
    if b["registered_office"]:
        parts.append(f'Registered office: {b["registered_office"]}')
    if b["vat_number"]:
        parts.append(f'VAT no. {b["vat_number"]}')
    if b["redress_scheme"]:
        parts.append(f'Member of {b["redress_scheme"]}' + (f' (no. {b["redress_number"]})' if b["redress_number"] else ""))
    if b["client_money_protection"]:
        parts.append(f'Client money protection: {b["client_money_protection"]}')
    if b["aml_supervisor"]:
        parts.append(f'Anti-money laundering supervision: {b["aml_supervisor"]}')
    parts += b["professional_bodies"]
    return f'<p class="ft-reg">{" &middot; ".join(parts)}</p>' if parts else ""

def footer(current, lang="en"):
    """Every page links to every other from here: the five services, the rest of the site and the
    Arabic student page, so each page is one step from anywhere (for visitors and search engines)."""
    services = "".join(f'<li><a href="{sv["page"]}">{sv["name"]}</a></li>' for sv in SERVICES)
    more = ('<li><a href="properties.html">Properties</a></li><li><a href="about.html">About</a></li><li><a href="students.html">Students</a></li>'
            '<li><a href="students-ar.html" lang="ar" dir="rtl" hreflang="ar">مساعدة الطلاب بالعربية</a></li>'
            '<li><a href="contact.html">Contact</a></li><li><a href="privacy.html">Privacy</a></li>')
    en = ' lang="en-GB"' if lang == "ar" else ""
    return f'''
<footer class="ft"{en}>
  <div class="ft-skyline" aria-hidden="true">{pic("skyline", "", 1055, 181)}</div>
  <div class="wrap ft-in">
    <div class="ft-brand">
      <a class="ft-mark" href="{link("index.html")}" aria-label="{BRAND}, home">{LOGO(lazy=True)}<span class="wm"><b>CROWNSMERE</b><small>Estate</small></span></a>
      <p>A more personal London. Considered addresses, discreet introductions.</p>
      <div class="ft-contact"><a class="ft-mail" href="mailto:{EMAIL}">{EMAIL}</a><a class="ft-mail" href="tel:{PHONE_TEL}">{PHONE_HTML}</a></div>
    </div>
    <nav class="ft-nav" aria-label="Footer">
      <div><p class="ft-h"><a href="services.html">Services</a></p><ul>{services}</ul></div>
      <div><p class="ft-h">Crownsmere</p><ul>{more}</ul></div>
    </nav>
    <p class="crownsmere-footer-masthead" aria-hidden="true">CROWNSMERE</p>
    <p class="ft-legal">&copy; <span data-year>2026</span> {BRAND}, part of <a href="{PARENT[1]}">{PARENT[0]}</a> &middot; London, United Kingdom</p>
    {registration()}
  </div>
</footer>{tabbar(current, lang)}
<script src="assets/main.js" defer></script>'''

def page(fname, title, desc, body, extra_ld=None, og_desc=None, scripts="", lang="en", og_locale="en_GB",
         page_type="WebPage", page_extra=None):
    html = (head(title, desc, fname, extra_ld, og_desc, og_locale, lang, page_type, page_extra) + header(fname, lang)
            + '\n<main id="main">\n' + body + '\n</main>' + footer(fname, lang) + scripts + '\n</body>\n</html>\n')
    open(os.path.join(OUT, fname), "w").write(html)
    return html

# ---------------------------------------------------------------- shared content
TENANT_HELP = [
    "A search to your brief, on and off the market, including homes not yet advertised to rent",
    "Viewings coordinated with the appointed letting agent",
    "Discussion of rental terms and a personal introduction to the relevant agent",
    "Clear guidance on deposits, rent in advance and what to expect before you commit",
]
TENANT_INTRO = "When you ask Crownsmere to find you a home to rent, we listen to your brief, source suitable opportunities and coordinate an introduction to the appropriate owner or letting agent. The appointed professional handles the tenancy process."

# One page per service. "anchor" is the service's old section on services.html (services.html#let still
# lands on Rent). "tile" is the short line on the home and services tiles; "groups" are the page's lists.
SERVICES = [
    dict(page="buy.html", anchor="buy", name="Buy", icon="house",
         h1="Buy a home, <em>personally found.</em>", tile="A personal search, on and off the market.",
         lede="Tell us what you are looking for, and we will find it: on the market, off the market, or not yet on anyone&rsquo;s radar.",
         groups=[("What we do for you", "When you are buying, we take time to understand your requirements, source relevant properties and introduce you to the appointed agent, who handles viewings, offers and sale progression.",
                  ["A private briefing on your requirements", "A personal search, on and off the market",
                   "A curated shortlist, checked before you see it", "Introductions to appointed agents for viewings and sale progression"])],
         steps=True, cta="Tell us what <em>you are looking for.</em>",
         faq=["offmarket", "areas", "overseas", "fees"],
         kind="Property search for buyers", title="Buy a Home in Prime London",
         desc="A personal search for London homes, on and off the market, with introductions to the agents responsible for viewing and the sale process."),
    dict(page="sell.html", anchor="sell", name="Sell", icon="tag",
         h1="Sell, <em>quietly and privately.</em>", tile="A quiet, private sale.",
         lede="A quiet, private sale. Your property is introduced only to qualified buyers, without the noise of a public listing.",
         groups=[("What we do for you", "",
                  ["A confidential conversation about your plans", "Introductions to specialist valuation and pricing support",
                   "Discreet buyer introductions to the appointed selling agent, with viewings by appointment", "No public listing unless you wish it"])],
         steps=False, cta="Thinking of <em>a private sale?</em>",
         faq=["public", "private", "fees"],
         kind="Private property sales", title="Sell Your London Property Privately",
         desc="Private sales in prime London: buyer introductions and introductions to the appointed selling agent, with public advertising only where authorised."),
    dict(page="rent.html", anchor="let", name="Rent", icon="key",
         h1="Rent or let, <em>discreetly.</em>", tile="The right rental, or the right tenant.",
         lede="Whether you are looking for a home to rent or the right tenant for your property, the search is personal and discreet.",
         groups=[("If you are renting", TENANT_INTRO, TENANT_HELP),
                 ("If you are letting your property", "",
                  ["The right tenant for your property, found discreetly", "Viewings arranged through the appointed letting agent",
                   "Clear communications and introductions throughout"])],
         steps=True, cta="Tell us what <em>you need.</em>",
         faq=["landlords", "areas", "fees"],
         kind="Lettings", title="Rent or Let in Prime London",
         desc="Find a London rental or the right tenant through a personal Crownsmere search, with introductions to the appointed letting agent."),
    dict(page="invest.html", anchor="invest", name="Invest", icon="trend",
         h1="Invest, <em>to your brief.</em>", tile="Opportunities sourced to your brief.",
         lede="Investment opportunities sourced to your criteria, including those that never reach the open market.",
         groups=[("What we do for you", "",
                  ["Opportunities sourced to your brief, including off-market", "Neighbourhood-level analysis of yield and growth",
                   "Review of existing holdings", "A long-term strategy around your goals"])],
         steps=False, cta="Share your <em>investment brief.</em>",
         faq=["invest_offmarket", "overseas", "fees"],
         kind="Property investment", title="Property Investment in Prime London",
         desc="Prime London investment opportunities sourced to your brief, including off-market, with neighbourhood-level analysis of yield and growth."),
    dict(page="advisory.html", anchor="advisory", name="Advisory", icon="speech",
         h1="Advice, <em>in confidence.</em>", tile="Honest, experienced advice.",
         lede="Honest, experienced advice whenever you need a trusted perspective.",
         groups=[("What we do for you", "",
                  ["Candid second opinions", "Guidance on timing, pricing and positioning",
                   "Advice on offers and options", "Support for complex or sensitive situations, in complete confidence"])],
         steps=False, cta="A second opinion, <em>in confidence.</em>",
         faq=["second_opinion", "private", "fees"],
         kind="Property advice", title="Property Advice in Prime London",
         desc="Honest property advice in prime London: candid second opinions, guidance on timing, pricing and positioning, and support in sensitive situations."),
]
# Each service page belongs to the Services section of the navigation and its breadcrumb trail.
SECTION_OF = {s["page"]: "services.html" for s in SERVICES}
CRUMBS.update({s["page"]: s["name"] for s in SERVICES})

STEPS = [
    ("Share your brief", "A private conversation about what you are looking for, why, and when. No detail is too small."),
    ("See a curated shortlist", "We search personally, on and off the market, and check every property before you see it."),
    ("Meet your appointed agent", "With your agreement, we coordinate an introduction; the appointed agent manages viewings, offers and transaction progression."),
]

AREAS = ["Mayfair", "Belgravia", "Knightsbridge", "Chelsea", "Kensington", "Holland Park",
         "Notting Hill", "Marylebone", "St John&rsquo;s Wood", "Hampstead"]

FAQ = {
    "how": ("How does it work?",
            "You share your brief, by email or through the form on this site. We then have a private conversation about what you are looking for and why. From there, we search personally and bring you a shortlist of properties that genuinely fit."),
    "listings": ("Can I browse properties on the website?",
                 "Yes. Visit our <a href=\"properties.html\">Properties collection</a> for homes currently available to view. Other opportunities are offered privately, so please share your brief with us."),
    "agent": ("Are you a buying agent?",
              "Crownsmere sources property opportunities and arranges introductions. For partner listings, the appointed estate agent handles viewings, negotiation and completion. Crownsmere may receive a disclosed commission for an introduction."),
    "areas": ("Which areas do you cover?",
              "Prime and Super Prime London, including Mayfair, Belgravia, Knightsbridge, Chelsea, Kensington and Notting Hill. If your brief takes us further afield, just ask."),
    "overseas": ("I live overseas. Can you still help?",
                 "Please get in touch. A search can begin by telephone or video call, with regular updates until you are able to visit in person."),
    "private": ("Is my enquiry confidential?",
                "Your enquiry is treated confidentially. We explain any proposed agent introduction and ask for your agreement before sharing your details. See the <a href=\"privacy.html\">privacy notice</a> for details."),
    "fees": ("How are fees agreed?",
             "Every brief is different, so terms are discussed openly at the outset and agreed in writing before any work begins."),
    # Asked on the service pages; each answer restates what the service pages already say.
    "offmarket": ("Do you only search homes on the open market?",
                  "No. The search covers homes on the market, off the market and not yet on anyone&rsquo;s radar. Many of the homes we find are never publicly advertised."),
    "public": ("Will my property be advertised publicly?",
               "Not unless you wish it. Your property is introduced only to qualified buyers, with viewings by appointment, so the sale stays quiet and private."),
    "landlords": ("Do you help landlords as well as tenants?",
                  "Yes. We can introduce suitable tenants to the appointed letting agent, who handles viewings, negotiations and tenancy progression."),
    "invest_offmarket": ("Can you find off-market investments?",
                         "Yes. Opportunities are sourced to your brief, including those that never reach the open market, with neighbourhood-level analysis of yield and growth."),
    "second_opinion": ("Can I ask for a second opinion only?",
                       "Yes. Advice can be as simple as a candid second opinion on a property, an offer, or the timing, pricing and positioning of a sale, in complete confidence."),
}
if FEES:
    FAQ["fees"] = (FAQ["fees"][0], FAQ["fees"][1] + ' Our <a href="services.html#fees">published fees</a> are on the services page.')
CONTACT_FAQ = ["how", "listings", "agent", "areas", "overseas", "private", "fees"]

def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).replace("&ldquo;", "“").replace("&rdquo;", "”").replace("&rsquo;", "’")

def faq_ld(keys):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": strip_tags(FAQ[k][0]),
                            "acceptedAnswer": {"@type": "Answer", "text": strip_tags(FAQ[k][1])}} for k in keys]}

# ---------------------------------------------------------------- building blocks
def sec_head(eyebrow, heading, lede="", hid=""):
    hid = f' id="{hid}"' if hid else ""
    lede = f'<p class="lede">{lede}</p>' if lede else ""
    return f'<div class="sec-head" data-reveal><p class="eyebrow">{eyebrow}</p><h2{hid}>{heading}</h2>{lede}</div>'

def page_hero(eyebrow, heading, lede="", crumb=""):
    """The opening of an inner page. A service page shows a breadcrumb back to Services in place of the eyebrow."""
    lede = f'<p class="lede">{lede}</p>' if lede else ""
    top = (f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="services.html">Services</a></li>'
           f'<li aria-current="page">{crumb}</li></ol></nav>') if crumb else f'<p class="eyebrow">{eyebrow}</p>'
    return f'''<section class="page-hero">
  <div class="wrap">
    {top}
    <h1>{heading}</h1>
    {lede}
  </div>
</section>'''

def steps():
    items = "".join(f'<li><span class="step-n" aria-hidden="true">{i + 1}</span><div><h3>{t}</h3><p>{d}</p></div></li>'
                    for i, (t, d) in enumerate(STEPS))
    return f'<ol class="steps" data-reveal>{items}</ol>'

def how_it_works(lede=""):
    return f'''
<section class="sec sec-alt" id="process" aria-labelledby="process-title">
  <div class="wrap">
    {sec_head("How it works", "From your brief <em>to the keys.</em>", lede, "process-title")}
    {steps()}
  </div>
</section>'''

def tiles(items, level=3, label=""):
    """Links to the main parts of the site as tiles: (page, icon, title, short line, id)."""
    label = f' aria-label="{label}"' if label else ""
    cards = ""
    for h, i, t, d, anchor in items:
        anchor = f' id="{anchor}"' if anchor else ""
        cards += (f'<a class="tile" href="{h}"{anchor}>{ic(i, "ic tile-ic")}'
                  f'<h{level}>{t}</h{level}><p>{d}</p>{ic("chevron", "ic tile-go")}</a>')
    return f'<nav class="tiles"{label} data-reveal>{cards}</nav>'

def student_callout():
    return f'''
<section class="sec sec-tight">
  <div class="wrap">
    <div class="callout" data-reveal>
      <div>
        <p class="eyebrow">International student lettings</p>
        <h2>Studying in London? <em>No UK guarantor?</em></h2>
        <p>We can help you explore London rental homes and professional guarantor options.</p>
      </div>
      {btn("students.html", "Student assistance")}
    </div>
  </div>
</section>'''

def faq(keys):
    rows = "".join(
        f'<details class="faq-item"><summary><span>{FAQ[k][0]}</span>{ic("plus", "ic faq-ic")}</summary><div class="faq-a"><p>{FAQ[k][1]}</p></div></details>'
        for k in keys)
    return f'<div class="faq" data-reveal>{rows}</div>'

def testimonials():
    """Client comments, shown only once real ones have been added to TESTIMONIALS."""
    if not TESTIMONIALS:
        return ""
    items = "".join(f'<figure class="quote"><blockquote><p>{q}</p></blockquote><figcaption>{who}</figcaption></figure>' for q, who in TESTIMONIALS)
    return f'''
<section class="sec sec-alt" aria-labelledby="clients-title">
  <div class="wrap">
    {sec_head("In their words", "What clients <em>say.</em>", hid="clients-title")}
    <div class="quotes" data-reveal>{items}</div>
  </div>
</section>'''

def fees():
    """Published fees, shown only once they have been added to FEES."""
    if not FEES:
        return ""
    rows = "".join(f"<div><dt>{what}</dt><dd>{fee}</dd></div>" for what, fee in FEES)
    return f'''
<section class="sec sec-tight" id="fees" aria-labelledby="fees-title">
  <div class="wrap sec-split">
    {sec_head("Fees", "Clear fees, <em>agreed in writing.</em>", hid="fees-title")}
    <dl class="fee-list" data-reveal>{rows}</dl>
  </div>
</section>'''

def cta(heading="Tell us what <em>you are looking for.</em>"):
    return f'''
<section class="sec cta" aria-labelledby="cta-title">
  <div class="wrap" data-reveal>
    <p class="eyebrow">By request</p>
    <h2 id="cta-title">{heading}</h2>
    <p class="lede">Whether you are searching for a home, an investment, or a discreet buyer for your own property, every engagement begins with a private conversation.</p>
    <div class="btn-row">
      {btn("contact.html", "Share your brief")}
      {btn(f"mailto:{EMAIL}", f"Email {EMAIL}", "ghost", arrow=False)}
    </div>
  </div>
</section>'''

# ---------------------------------------------------------------- home: a short front door to the rest of the site
HOME_TILES = [("properties.html", "key", "Properties", "Explore our homes for sale and rent.", ""),
              ("buy.html", "house", "Buy", "Discover your next London home.", ""),
              ("rent.html", "key", "Rent", "Find a place that feels like home.", ""),
              ("sell.html", "tag", "Sell", "Discreet private sales.", ""),
              ("students.html", "cap", "Students", "Rental help, even without a UK guarantor.", ""),
              ("about.html", "person", "About us", "A private London property consultancy.", "")]

index_body = f'''
<section class="hero" aria-labelledby="hero-title">
  <picture class="hero-media">{sources("townhouse")}<img src="assets/img/townhouse.jpg" alt="An elegant London stucco townhouse-lined street" width="1055" height="687" fetchpriority="high"></picture>
  <div class="wrap hero-in">
    <div class="crownsmere-hero-signature">
      {LOGO()}
      <div><strong>CROWNSMERE</strong><span>ESTATE · LONDON</span></div>
    </div>
    <p class="eyebrow">Prime London · A private property consultancy</p>
    <h1 id="hero-title">London property, <em>with distinction.</em></h1>
    <p class="hero-sub">Considered property introductions rooted in London, character and personal service. Speak to Crownsmere first; the appointed agent guides the transaction.</p>
    <div class="hero-actions">
      {btn("properties.html", "Explore the collection", "light")}
      {btn("contact.html", "Speak to us", "ghost")}
    </div>
    <p class="crownsmere-hero-caption">Considered addresses <span aria-hidden="true">·</span> Personal introductions <span aria-hidden="true">·</span> Prime London</p>
  </div>
</section>

<section class="home-discover" aria-labelledby="discover-title">
  <div class="wrap">
    <div class="home-overline"><p class="eyebrow">The Crownsmere perspective</p></div>
    <div class="home-discover-intro" data-reveal>
      <h2 id="discover-title">An address of character. <em>A personal beginning.</em></h2>
      <p class="lede">A home is more than a listing. Explore London property with an eye for architecture, location and the life you want to build there.</p>
    </div>
    <div class="home-paths" data-reveal>
      <a class="home-path" href="properties.html" aria-label="Explore Crownsmere properties for sale">
        <picture>{sources("townhouse")}<img src="assets/img/townhouse.jpg" alt="A London terrace of elegant white townhouses" width="1055" height="687" loading="eager"></picture>
        <div class="home-path-content"><div><p class="eyebrow">01 / Buying in London</p><h3>For sale</h3><p>Find a place to call your own</p></div><span class="home-path-arrow" aria-hidden="true">&rarr;</span></div>
      </a>
      <a class="home-path" href="rent.html" aria-label="Explore Crownsmere rental services">
        <picture>{sources("interior")}<img src="assets/img/interior.jpg" alt="A light-filled London sitting room with neutral furnishings" width="826" height="463" loading="eager"></picture>
        <div class="home-path-content"><div><p class="eyebrow">02 / Renting in London</p><h3>To rent</h3><p>Let your next chapter begin</p></div><span class="home-path-arrow" aria-hidden="true">&rarr;</span></div>
      </a>
    </div>
    <p class="home-disclaimer">Photography is illustrative and does not represent a currently available property. <a href="properties.html">View the current collection.</a></p>
  </div>
</section>

<section class="home-editorial" aria-labelledby="home-personal-title">
  <div class="home-editorial-grid">
    <div class="home-editorial-picture">{pic("colonnade", "London's period townhouse architecture beside mature trees", 563, 398, lazy=False)}</div>
    <div class="home-editorial-content">
      <p class="eyebrow">The Crownsmere approach</p>
      <h2 id="home-personal-title">Discreet by nature. <em>Personal by design.</em></h2>
      <p class="lede">Crownsmere places personal attention before volume. We listen, source relevant opportunities and, with your agreement, introduce you to the estate agent responsible for the next steps.</p>
      <a class="more" href="about.html">About Crownsmere {ARROW}</a>
      <p class="home-editorial-mark">Crownsmere</p>
      <p class="home-editorial-copy">Private property consultancy · London</p>
    </div>
  </div>
</section>

<section class="sec home-ways" aria-labelledby="help-title">
  <div class="wrap">
    <div class="home-overline"><p class="eyebrow">Explore Crownsmere</p></div>
    <div class="sec-head" data-reveal>
      <h2 id="help-title">Property, <em>thoughtfully introduced.</em></h2>
      <p class="lede">Whether you are buying, renting or exploring private opportunities, there is one consistent point of contact and a considered next step.</p>
    </div>
    {tiles(HOME_TILES, label="Explore Crownsmere services")}
    <p class="home-areas" data-reveal>Our London focus: {", ".join(AREAS[:-1])} and {AREAS[-1]}. <a href="services.html#areas">Discover where we search</a>.</p>
  </div>
</section>
{testimonials()}
{cta("Every great address begins <em>with a conversation.</em>")}'''
page("index.html", f"{BRAND} | Buy, Sell & Rent London Property",
     "Personal property search, private sales, lettings and student rental help in prime London, from Crownsmere Estate, a private property consultancy.",
     index_body)

# ---------------------------------------------------------------- services: an overview, then one page per service
SERVICE_TILES = [(sv["page"], sv["icon"], sv["name"], sv["tile"], sv["anchor"]) for sv in SERVICES]

services_body = f'''
{page_hero("Services", "By request. <em>Personally found.</em>", "A clearer way to buy, sell, rent or invest in London. Choose the service you need, and we will guide you personally.")}

<section class="sec sec-tight">
  <div class="wrap">
    {tiles(SERVICE_TILES, level=2, label="Services")}
  </div>
</section>
{how_it_works("A private, unhurried process, shaped entirely around you.")}

<section class="sec" id="areas" aria-labelledby="areas-title">
  <div class="wrap sec-split">
    {sec_head("Where we search", "Prime London, <em>street by street.</em>", "Not sure which neighbourhood suits you? Helping you choose is part of the search.", "areas-title")}
    <ul class="tags" data-reveal>{"".join(f"<li>{a}</li>" for a in AREAS)}<li class="tags-more">and further afield</li></ul>
  </div>
</section>
{student_callout()}
{fees()}
{cta("Shall we <em>begin?</em>")}'''

page("services.html", f"Property Search, Private Sales & Lettings | {BRAND}",
     "Buying, private sales, lettings, investment and property advice in prime London, delivered personally and discreetly by Crownsmere Estate.",
     services_body, page_type="CollectionPage")

def service_page(i, sv):
    """A service's own page: what Crownsmere does, how it works where it applies, then the next service and contact."""
    nxt = SERVICES[(i + 1) % len(SERVICES)]
    groups = ""
    for heading, intro, points in sv["groups"]:
        intro = f"<p>{intro}</p>" if intro else ""
        items = "".join(f"<li>{ic('check')}<span>{pt}</span></li>" for pt in points)
        groups += f'<div class="svc-group" data-reveal><h2>{heading}</h2>{intro}<ul class="checks checks-lg">{items}</ul></div>'
    body = f'''
{page_hero("", sv["h1"], sv["lede"], crumb=sv["name"])}

<section class="sec sec-tight">
  <div class="wrap svc-groups">{groups}</div>
</section>
{how_it_works() if sv["steps"] else ""}
{student_callout() if sv["page"] == "rent.html" else ""}

<section class="sec sec-tight" id="questions" aria-labelledby="faq-title">
  <div class="wrap sec-split">
    {sec_head("Questions", "Good questions, <em>plainly answered.</em>", hid="faq-title")}
    {faq(sv["faq"])}
  </div>
</section>
<nav class="wrap pager" aria-label="More services">
  {btn("services.html", "All services", "ghost", arrow=False)}
  <a class="more" href="{nxt["page"]}">Next: {nxt["name"]}{ARROW}</a>
</nav>
{cta(sv["cta"])}'''
    ld = {"@context": "https://schema.org", "@type": "Service", "@id": f"{SITE}/{sv['page']}#service", "name": sv["title"], "serviceType": sv["kind"],
          "description": sv["desc"], "url": f"{SITE}/{sv['page']}", "provider": {"@id": f"{SITE}/#business"},
          "areaServed": {"@type": "City", "name": "London"}}
    page(sv["page"], f"{sv['title']} | {BRAND}", sv["desc"], body, extra_ld=[ld, faq_ld(sv["faq"])])

for i, sv in enumerate(SERVICES):
    service_page(i, sv)

# ---------------------------------------------------------------- about: Crownsmere Estate, the firm
QUALITIES = [
    ("person", "A personal service", "One consistent point of contact, from the first conversation to an agreed introduction. No call centre, no hand-offs."),
    ("people", "Well connected", "A discreet network of owners, agents and advisers opens doors to homes that never appear online."),
    ("scales", "Personal introductions, clearly handled", "We qualify every enquiry and arrange the introduction to the appointed property professional, with your agreement."),
    ("heart", "Client care", "Clear communication from the first enquiry through to an agreed agent introduction."),
    ("pin", "Prime London insight", "Street-by-street knowledge of Prime and Super Prime London, built over long-standing relationships."),
    ("shield", "Complete discretion", "Your plans and your details stay private, shared only with your agreement."),
]
AUDIENCES = [
    ("buy.html", "Buyers", "A home or a pied-&agrave;-terre"),
    ("rent.html", "Tenants", "Your rental search, personally guided"),
    ("sell.html", "Owners selling", "A quiet, private sale"),
    ("rent.html", "Landlords", "The right tenant, found discreetly"),
    ("invest.html", "Investors", "Opportunities sourced to your brief"),
    ("students.html", "International students", "Rentals and guarantor options"),
]

qualities = "".join(f'<div class="card" data-reveal>{ic(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in QUALITIES)
tenant_help = "".join(f"<li>{ic('check')}<span>{t}</span></li>" for t in TENANT_HELP)
audiences = "".join(f'<a class="who" href="{h}"><b>{t}</b><span>{d}</span>{ic("chevron", "ic who-go")}</a>' for h, t, d in AUDIENCES)
door = pic("door", "A black-lacquered London front door with brass fittings beside white columns", 433, 610, lazy=False)

def track_record():
    """Verified figures, shown only once they have been added to TRACK_RECORD."""
    if not TRACK_RECORD:
        return ""
    items = "".join(f"<div><dt>{label}</dt><dd>{figure}</dd></div>" for figure, label in TRACK_RECORD)
    return f'''
<section class="sec sec-tight" aria-labelledby="record-title">
  <div class="wrap">
    {sec_head("Track record", "Results, <em>quietly achieved.</em>", hid="record-title")}
    <dl class="stats" data-reveal>{items}</dl>
  </div>
</section>'''

about_body = f'''
<section class="profile-hero">
  <div class="wrap profile">
    <div class="profile-copy">
      <p class="eyebrow">About us</p>
      <h1>Crownsmere <em>Estate.</em></h1>
      <p class="lede">A private property consultancy in prime London, part of <a href="{PARENT[1]}">{PARENT[0]}</a>. We source properties, speak personally with prospective buyers and tenants, and coordinate introductions to appointed sales and letting agents.</p>
      <ul class="tags tags-sm"><li>Personal service</li><li>Prime London</li><li>Buyers, tenants and owners</li><li>Enquiries in English and Arabic</li></ul>
      <div class="btn-row">
        {btn("contact.html", "Share your brief")}
        {btn(f"mailto:{EMAIL}", f"Email {EMAIL}", "ghost", arrow=False)}
      </div>
    </div>
    <figure class="profile-media">{door}</figure>
  </div>
</section>

<section class="sec sec-tight" aria-labelledby="story-title">
  <div class="wrap story-text" data-reveal>
    <p class="eyebrow">Why Crownsmere</p>
    <h2 id="story-title">Not a typical <em>estate agency.</em></h2>
    <p class="lead">You start with us, and we stay your point of contact. We listen carefully to your brief, source relevant opportunities and coordinate introductions to appointed estate and letting agents, with your agreement.</p>
    <p>Property is about people, not just buildings. We take on a small number of clients so that each one receives our full attention, honest advice and a search shaped entirely around them.</p>
    <p>You will never be passed between departments or shown a property simply because it needs selling. From the first conversation to an agreed introduction, we remain personally involved; the appointed agent manages the transaction.</p>
  </div>
</section>

<section class="sec sec-alt" aria-labelledby="working-title">
  <div class="wrap">
    {sec_head("Working with Crownsmere", "Personal, connected, <em>on your side.</em>", hid="working-title")}
    <div class="cards cards-3">{qualities}</div>
  </div>
</section>

<section class="sec" id="tenants" aria-labelledby="tenants-title">
  <div class="wrap split">
    <div class="split-copy" data-reveal>
      <p class="eyebrow">For tenants</p>
      <h2 id="tenants-title">Renting, with someone <em>on your side.</em></h2>
      <p>{TENANT_INTRO}</p>
      <div class="btn-row">{btn("contact.html", "Share your rental brief")}</div>
    </div>
    <div data-reveal>
      <ul class="checks checks-lg">{tenant_help}</ul>
      <p class="fine">Studying in London? <a href="students.html">Rental help, including professional guarantor options</a>.</p>
    </div>
  </div>
</section>

<section class="sec sec-alt" aria-labelledby="who-title">
  <div class="wrap">
    {sec_head("Who we work with", "One point of contact, <em>every side of the move.</em>", hid="who-title")}
    <div class="whos" data-reveal>{audiences}</div>
  </div>
</section>
{track_record()}
{testimonials()}
{cta("Work with <em>Crownsmere.</em>")}'''

page("about.html", f"About {BRAND} | Prime London Property Consultancy",
     f"{BRAND} is a private property consultancy in prime London, sourcing opportunities and coordinating introductions to sales and letting agents.",
     about_body, page_type="AboutPage", page_extra={"mainEntity": {"@id": f"{SITE}/#business"}})

# ---------------------------------------------------------------- contact
def webmail(label, gmail, outlook):
    """Compose links for webmail users, filled in by the form scripts. Shown on computers only,
    where mailto: often opens nothing; phones open their own mail app reliably."""
    attrs = 'target="_blank" rel="noopener noreferrer"'
    return (f'<div class="webmail"><span>{label}</span>'
            f'<a class="btn btn-ghost" data-webmail="gmail" href="https://mail.google.com/mail/?view=cm&amp;fs=1" {attrs}>{gmail}</a>'
            f'<a class="btn btn-ghost" data-webmail="outlook" href="https://outlook.live.com/mail/0/deeplink/compose" {attrs}>{outlook}</a></div>')

def choice(name, val, checked=False, required=False):
    return f'<label class="choice"><input type="radio" name="{name}" value="{val}"{" checked" if checked else ""}{" required" if required else ""}><span>{val}</span></label>'

def options(vals):
    return "".join(f"<option>{v}</option>" for v in vals)

def step_actions(n, last=False):
    back = '<button type="button" class="btn btn-ghost" data-back>Back</button>' if n > 1 else '<span></span>'
    nxt = (f'<button class="btn btn-primary" type="submit">Continue to email{ARROW}</button>' if last
           else f'<button type="button" class="btn btn-primary" data-next>Continue{ARROW}</button>')
    return f'<div class="step-actions">{back}{nxt}</div>'

NEXT = [
    ("Answer three short steps", "What you need, a few details about your brief, and how to reach you."),
    ("Review and send the email", "Your email app opens with your brief written out for Crownsmere. Nothing is sent until you press Send."),
    ("We reply personally", "A private conversation follows, by telephone, email or video call."),
]
next_steps = "".join(f'<li><span class="step-n" aria-hidden="true">{i + 1}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(NEXT))

contact_body = f'''
<section class="sec sec-first">
  <div class="wrap enquiry">
    <div class="enquiry-intro">
      <p class="eyebrow">Contact</p>
      <h1>Share <em>your brief.</em></h1>
      <p class="lede">Tell us what you need. Three short steps prepare a personal email for you to review and send.</p>
    </div>

    <div class="form-card" id="brief">
      <form class="letter-form" action="mailto:{EMAIL}" method="POST" enctype="text/plain" novalidate>
        <input type="hidden" name="source" value="crownsmere.com/contact">
        <div class="hp" aria-hidden="true"><label for="f-hp">Leave this empty</label><input id="f-hp" type="text" name="_honey" tabindex="-1" autocomplete="off"></div>

        <ol class="steps-nav" aria-hidden="true"><li class="on">Request</li><li>Brief</li><li>Details</li></ol>
        <p class="step-count" aria-live="polite"></p>

        <div class="step" data-step="1">
          <h2 class="step-title" tabindex="-1">How can we help?</h2>
          <fieldset class="field choices">
            <legend>I am looking to</legend>
            {choice("request", "Buy a home", required=True)}{choice("request", "Rent a home")}{choice("request", "Sell privately")}{choice("request", "Let my property")}{choice("request", "Invest")}{choice("request", "Seek advice")}
          </fieldset>
          <div class="field"><label for="f-when">Timeframe <span class="opt">(optional)</span></label><select id="f-when" name="timeframe">{options(["Not specified", "As soon as possible", "Within 3 months", "3 to 6 months", "6 to 12 months", "When the right property appears"])}</select></div>
          {step_actions(1)}
        </div>

        <div class="step" data-step="2">
          <h2 class="step-title" tabindex="-1">Tell us about it.</h2>
          <div class="field"><label for="f-brief">Your brief <span class="opt">(optional)</span></label><textarea id="f-brief" name="brief" rows="4" maxlength="3000" placeholder="The kind of property, size, must-haves, anything that matters to you"></textarea></div>
          <div class="field-row">
            <div class="field"><label for="f-area">Preferred areas <span class="opt">(optional)</span></label><input id="f-area" type="text" name="areas" placeholder="e.g. Belgravia, Chelsea"></div>
            <div class="field"><label for="f-budget">Budget or value <span class="opt">(optional)</span></label><select id="f-budget" name="budget_or_value">{options(["Prefer not to say", "Under &pound;1m", "&pound;1m to &pound;2.5m", "&pound;2.5m to &pound;5m", "&pound;5m to &pound;10m", "Over &pound;10m", "Monthly rent (lettings)"])}</select></div>
          </div>
          {step_actions(2)}
        </div>

        <div class="step" data-step="3">
          <h2 class="step-title" tabindex="-1">How may we reach you?</h2>
          <div class="field"><label for="f-name">Full name</label><input id="f-name" type="text" name="name" autocomplete="name" required></div>
          <div class="field-row">
            <div class="field"><label for="f-email">Email address</label><input id="f-email" type="email" name="email" autocomplete="email" inputmode="email" required></div>
            <div class="field"><label for="f-tel">Telephone</label><input id="f-tel" type="tel" name="phone" autocomplete="tel" inputmode="tel" placeholder="+44" required></div>
          </div>
          <div class="field-row">
            <fieldset class="field choices">
              <legend>Please contact me by</legend>
              {choice("preferred_contact", "Telephone")}{choice("preferred_contact", "Email")}{choice("preferred_contact", "Either", checked=True)}
            </fieldset>
            <div class="field"><label for="f-time">Best time to call</label><select id="f-time" name="best_time">{options(["Any time", "Morning", "Afternoon", "Evening"])}</select></div>
          </div>
          <label class="consent"><input type="checkbox" name="consent" value="Yes" required><span>I am happy for {BRAND} to contact me by telephone and email about this request. My details will be handled confidentially and will not be shared with an estate agent or guarantor provider without my further agreement. See the <a href="privacy.html">privacy notice</a>.</span></label>
          {step_actions(3, last=True)}
        </div>

        <p class="form-status" role="status" aria-live="polite"></p>
        <div class="contact-mail-backup" hidden>
          <h3>Your email is ready.</h3>
          <p>Your email app should open with a private letter to Crownsmere. Please review it and press <strong>Send</strong>. If nothing opens, use the buttons below to keep your enquiry.</p>
          <div class="btn-row">
            <a class="btn btn-primary" data-contact-email href="mailto:{EMAIL}">Open prepared email{ARROW}</a>
            <button class="btn btn-ghost" type="button" data-contact-copy>Copy my enquiry</button>
          </div>
          {webmail("Use webmail instead:", "Open in Gmail", "Open in Outlook")}
          <p data-contact-feedback aria-live="polite"></p>
          <label class="contact-copy-label" hidden>Prepared enquiry<textarea rows="8" readonly data-contact-text></textarea></label>
        </div>
      </form>
    </div>

    <aside class="enquiry-aside" aria-label="What happens next">
      <h2 class="aside-title">What happens next</h2>
      <ol class="steps steps-sm">{next_steps}</ol>
      <dl class="contact-list">
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt>Telephone</dt><dd><a href="tel:{PHONE_TEL}">{PHONE_HTML}</a></dd></div>
        <div><dt>Consultations</dt><dd>By appointment, London</dd></div>
      </dl>
    </aside>
  </div>
</section>

<section class="sec sec-alt" id="questions" aria-labelledby="faq-title">
  <div class="wrap sec-split">
    {sec_head("Questions", "Before you <em>get in touch.</em>", hid="faq-title")}
    {faq(CONTACT_FAQ)}
  </div>
</section>'''

page("contact.html", f"Contact {BRAND} | Share Your Property Brief",
     "Share your property brief with Crownsmere Estate. A private, by-request search for buying, renting, selling privately and investing in prime London.",
     contact_body, extra_ld=[faq_ld(CONTACT_FAQ)], page_type="ContactPage")

# ---------------------------------------------------------------- students (English and Arabic)
# Each language has its own page (students.html, students-ar.html), linked by hreflang so search
# engines show Arabic speakers the Arabic page. assets/student.js runs the form and prepares the email.
# Field names and option values stay in English, so every enquiry arrives in the same form.
STUDENT = {
    "en": dict(
        dir="ltr", eyebrow="International student services",
        h1="Your London home. <em>A simpler start.</em>",
        lede="Studying in London but don't have a UK guarantor? Tell us what you need. Crownsmere can help you explore rental options and professional guarantor services accepted by participating landlords.",
        note="Initial enquiries are free. Guarantor approval and landlord acceptance are never guaranteed.",
        form_h="Start your enquiry",
        form_p="A free initial enquiry. Your mail app will open with a prepared message to Crownsmere.",
        language="English",
        progress=["Your plans", "Your situation", "Your details"],
        s0="What are you looking for?", service_legend="What help do you need? *",
        service=[("Apartment and guarantor help", "Find an apartment and explore guarantor options"),
                 ("Guarantor guidance for found property", "Help with guarantor options for a property I found"),
                 ("Apartment search only", "Help finding a London rental only")],
        university="University or college", university_ph="Optional — e.g. UCL, Imperial, King's",
        budget="Monthly rental budget *",
        budget_opts=[("Not decided", "Not decided"), ("Under GBP 1500", "Under £1,500"), ("GBP 1500-2500", "£1,500–£2,500"),
                     ("GBP 2500-4000", "£2,500–£4,000"), ("Over GBP 4000", "Over £4,000")],
        when="When are you looking to move? *",
        when_opts=[("As soon as possible", "As soon as possible"), ("Within 1 month", "Within 1 month"),
                   ("Within 1-3 months", "Within 1–3 months"), ("Later/unsure", "Later / not sure")],
        next="Continue", back="Back", arrow="→",
        s1="Tell us about your situation", guarantor_legend="Your guarantor situation *",
        guarantor=[("No UK guarantor", "I do not have a UK guarantor"),
                   ("Potential overseas family guarantor", "I have a family member overseas who might help"),
                   ("Exploring professional guarantor", "I would like to understand professional guarantor services"),
                   ("Unsure", "I am not sure")],
        property="Have you already found a property?",
        property_opts=[("Need to find a property", "No — I need to find one"), ("Already found a property", "Yes — an agent / landlord has a property"),
                       ("Comparing options", "I am still comparing options")],
        areas="Preferred London areas", areas_ph="Optional — e.g. Kensington, Chelsea",
        notes="Anything else we should know?", notes_ph="Optional — property type, university location, timing… Please don't enter passport or bank details.",
        s2="How can we contact you?", name="Full name *", email="Email address *", phone="Phone / WhatsApp number",
        contact_legend="Preferred contact method", contact=[("Email", "Email"), ("Phone", "Phone call"), ("WhatsApp", "WhatsApp")],
        consent='I agree that Crownsmere Estate may contact me about this enquiry. I have read the <a href="privacy.html">privacy notice</a>. My information will not be shared with an estate agent or guarantor provider without further agreement.',
        submit="Continue to email",
        sent_h="Your email is ready.", sent_p="Review the prepared message and press Send in your email application. Crownsmere has not confirmed receipt.", home="Return home",
        status=dict(invalid="Please complete the required fields.", phone="Please check the phone number (7–15 digits).",
                    sending="Preparing your email…", error="Your email is ready. Open your email app and press Send."),
        fb_label="Alternative enquiry delivery", fb_h="Your email draft is ready",
        fb_p="Your completed application is ready in a professionally formatted email addressed to Crownsmere. Review it and press <strong>Send</strong> in your mail app. If no email app opens, use the buttons below; your answers remain on this page.",
        fb_open="Open prepared email", fb_copy="Copy completed enquiry", fb_text="Your completed enquiry",
        webmail=("Use webmail instead:", "Open in Gmail", "Open in Outlook"),
        advice_h="Good to know",
        advice=["<strong>New since 1 May 2026:</strong> under the Renters&rsquo; Rights Act 2025, most private landlords in England can ask for no more than one month&rsquo;s rent before a new tenancy starts, so paying several months upfront is rarely an option now. A UK or professional guarantor is often the alternative. University halls and some purpose-built student accommodation follow different rules.",
                "This is a free initial enquiry, not a guarantor application or guarantee of acceptance.",
                "Professional guarantor providers decide eligibility and fees. The landlord or agent must agree to accept the proposed guarantor; approval is not guaranteed.",
                "You can choose whether to use a professional guarantor provider. Crownsmere may receive a disclosed referral fee from partners.",
                "Please do not upload or enter passports, bank statements or other sensitive identification details here."],
        questions="Questions? Email",
    ),
    "ar": dict(
        dir="rtl", eyebrow="خدمات الطلاب الدوليين",
        h1="منزلك في لندن. <em>بداية أسهل.</em>",
        lede="تدرس في لندن وليس لديك ضامن مقيم في المملكة المتحدة؟ أخبرنا بما تحتاج إليه. تساعدك Crownsmere على استكشاف خيارات الإيجار وخدمات الضمان التي قد يقبلها الملاك.",
        note="الاستفسار الأولي مجاني. تخضع الموافقة على الضمان وقبول المالك لشروط الجهات المعنية.",
        form_h="ابدأ طلب المساعدة",
        form_p="استفسار أولي مجاني. سيفتح البريد الإلكتروني برسالة موجهة إلى Crownsmere لمراجعتها وإرسالها.",
        language="Arabic",
        progress=["احتياجاتك", "وضعك الحالي", "بيانات التواصل"],
        s0="ما نوع المساعدة التي تحتاجها؟", service_legend="ما المساعدة المطلوبة؟ *",
        service=[("Apartment and guarantor help", "البحث عن شقة واستكشاف خيارات الضمان"),
                 ("Guarantor guidance for found property", "المساعدة في خيارات الضمان لعقار وجدته"),
                 ("Apartment search only", "البحث عن عقار للإيجار فقط")],
        university="الجامعة أو الكلية", university_ph="اختياري — مثال: UCL",
        budget="الميزانية الشهرية للإيجار *",
        budget_opts=[("Not decided", "لم أحدد بعد"), ("Under GBP 1500", "أقل من £1,500"), ("GBP 1500-2500", "من £1,500 إلى £2,500"),
                     ("GBP 2500-4000", "من £2,500 إلى £4,000"), ("Over GBP 4000", "أكثر من £4,000")],
        when="متى ترغب بالانتقال؟ *",
        when_opts=[("As soon as possible", "في أقرب وقت"), ("Within 1 month", "خلال شهر"),
                   ("Within 1-3 months", "خلال شهر إلى 3 أشهر"), ("Later/unsure", "لاحقاً / غير متأكد")],
        next="متابعة", back="السابق", arrow="←",
        s1="أخبرنا عن وضعك", guarantor_legend="وضع الضامن *",
        guarantor=[("No UK guarantor", "ليس لدي ضامن مقيم في المملكة المتحدة"),
                   ("Potential overseas family guarantor", "قد يستطيع أحد أفراد عائلتي خارج بريطانيا المساعدة"),
                   ("Exploring professional guarantor", "أود معرفة خدمات الضمان المهني"),
                   ("Unsure", "لست متأكداً")],
        property="هل وجدت عقاراً بالفعل؟",
        property_opts=[("Need to find a property", "لا، أبحث عن عقار"), ("Already found a property", "نعم، لدي عقار لدى وكيل أو مالك"),
                       ("Comparing options", "ما زلت أقارن الخيارات")],
        areas="المناطق المفضلة في لندن", areas_ph="اختياري — مثال: كنسينغتون، تشيلسي",
        notes="هل هناك تفاصيل أخرى تريد إخبارنا بها؟", notes_ph="اختياري — نوع العقار والموقع والتوقيت. لا تُدخل تفاصيل جواز السفر أو الحساب البنكي.",
        s2="كيف نتواصل معك؟", name="الاسم الكامل *", email="البريد الإلكتروني *", phone="رقم الهاتف أو واتساب",
        contact_legend="طريقة التواصل المفضلة", contact=[("Email", "البريد الإلكتروني"), ("Phone", "مكالمة هاتفية"), ("WhatsApp", "واتساب")],
        consent='أوافق على تواصل Crownsmere Estate معي بشأن هذا الطلب. وقد قرأت <a href="privacy.html">سياسة الخصوصية</a>. لن تتم مشاركة بياناتي مع وكيل عقاري أو مقدم خدمة ضمان دون موافقتي الإضافية.',
        submit="المتابعة إلى البريد الإلكتروني",
        sent_h="رسالتك جاهزة.", sent_p="راجع الرسالة المُعدّة واضغط إرسال في تطبيق البريد الإلكتروني. لم يتم تأكيد استلام Crownsmere للطلب بعد.", home="العودة للرئيسية",
        status=dict(invalid="يرجى تعبئة الحقول المطلوبة.", phone="يرجى التأكد من رقم الهاتف (7 إلى 15 رقماً).",
                    sending="جارٍ تجهيز البريد الإلكتروني…", error="رسالتك جاهزة. افتح تطبيق البريد واضغط إرسال."),
        fb_label="طريقة بديلة لإرسال الاستفسار", fb_h="رسالة طلبك جاهزة",
        fb_p="تم تجهيز طلبك في رسالة بريد إلكتروني منظمة موجهة إلى Crownsmere. راجع الرسالة واضغط <strong>إرسال</strong> من تطبيق البريد. إذا لم يفتح التطبيق، استخدم الأزرار أدناه وستبقى إجاباتك محفوظة هنا.",
        fb_open="فتح البريد المُجهّز", fb_copy="نسخ الطلب المكتمل", fb_text="تفاصيل طلبك",
        webmail=("أو استخدم البريد عبر المتصفح:", "فتح في Gmail", "فتح في Outlook"),
        advice_h="معلومات مهمة",
        advice=["<strong>جديد منذ 1 مايو 2026:</strong> بموجب قانون حقوق المستأجرين لعام 2025، لا يجوز لمعظم الملاك في إنجلترا طلب أكثر من إيجار شهر واحد مقدماً قبل بدء عقد الإيجار الجديد، لذا لم يعد دفع إيجار عدة أشهر مقدماً خياراً متاحاً في الغالب، وأصبح الضامن المقيم في المملكة المتحدة أو الضامن المهني هو البديل المعتاد. تخضع السكنات الجامعية وبعض مساكن الطلاب المخصصة لقواعد مختلفة.",
                "هذا طلب مساعدة أولي مجاني، وليس طلب ضمان رسمي ولا وعداً بالموافقة.",
                "يحدد مقدم خدمة الضمان الأهلية والرسوم، ويجب أن يوافق المالك أو الوكيل على الضامن المقترح.",
                "اختيار خدمة الضمان المهني يعود إليك. وقد تتلقى Crownsmere عمولة إحالة معلنة من بعض الشركاء.",
                "يرجى عدم إدخال أرقام جواز السفر أو كشوف الحسابات البنكية أو بيانات الهوية الحساسة هنا."],
        questions="للاستفسارات، راسلنا",
    ),
}

def student_panel(lang):
    s = STUDENT[lang]
    opts = lambda pairs: "".join(f'<option value="{v}">{t}</option>' for v, t in pairs)
    def radios(name, pairs, first_checked=True, required=True, small=False):
        cls = "std-radio std-radio-small" if small else "std-radio"
        return "".join(
            f'<label class="{cls}"><input type="radio" name="{name}" value="{v}"{" checked" if (i == 0 and first_checked) else ""}{" required" if required else ""}><span>{t}</span></label>'
            for i, (v, t) in enumerate(pairs))
    current = ' aria-current="step"'
    progress = "".join(f'<li data-step-indicator="{i}"{current if i == 0 else ""}><span>{i + 1}</span>{t}</li>' for i, t in enumerate(s["progress"]))
    nxt = f'<button class="btn btn-primary" type="button" data-next>{s["next"]} <span aria-hidden="true">{s["arrow"]}</span></button>'
    back = f'<button class="btn btn-ghost" type="button" data-back>{s["back"]}</button>'
    st = s["status"]
    copy_dir = ' dir="auto"' if lang == "ar" else ""
    return f'''<div class="student-language" data-language-panel="{lang}" lang="{lang}" dir="{s["dir"]}">
  <div class="wrap stu">
    <div class="stu-intro">
      <p class="eyebrow">{s["eyebrow"]}</p>
      <h1>{s["h1"]}</h1>
      <p class="lede">{s["lede"]}</p>
      <p class="stu-note">{s["note"]}</p>
    </div>
    <div class="student-application form-card" id="{lang}-form">
      <div class="student-form-header"><h2>{s["form_h"]}</h2><p>{s["form_p"]}</p></div>
      <form class="student-form" action="mailto:{EMAIL}" method="POST" enctype="text/plain" data-form-lang="{lang}">
        <input type="hidden" name="source" value="crownsmere.com/students">
        <input type="hidden" name="language" value="{s["language"]}">
        <div class="std-hp" aria-hidden="true"><label for="{lang}-hp">Leave empty</label><input id="{lang}-hp" name="_honey" type="text" tabindex="-1" autocomplete="off"></div>
        <ol class="student-progress">{progress}</ol>
        <div class="student-stage" data-student-step="0">
          <h3 tabindex="-1">{s["s0"]}</h3>
          <fieldset class="std-field"><legend>{s["service_legend"]}</legend>{radios("service", s["service"])}</fieldset>
          <div class="std-row">
            <label class="std-field">{s["university"]}<input id="{lang}-university" type="text" name="university" maxlength="120" placeholder="{s["university_ph"]}"></label>
            <label class="std-field">{s["budget"]}<select id="{lang}-budget" name="monthly_budget" required>{opts(s["budget_opts"])}</select></label>
          </div>
          <label class="std-field">{s["when"]}<select id="{lang}-when" name="move_timeframe" required>{opts(s["when_opts"])}</select></label>
          <div class="std-actions"><span></span>{nxt}</div>
        </div>
        <div class="student-stage" data-student-step="1">
          <h3 tabindex="-1">{s["s1"]}</h3>
          <fieldset class="std-field"><legend>{s["guarantor_legend"]}</legend>{radios("guarantor_status", s["guarantor"])}</fieldset>
          <label class="std-field">{s["property"]}<select id="{lang}-property" name="property_found">{opts(s["property_opts"])}</select></label>
          <label class="std-field">{s["areas"]}<input id="{lang}-areas" type="text" name="preferred_areas" maxlength="160" placeholder="{s["areas_ph"]}"></label>
          <label class="std-field">{s["notes"]}<textarea id="{lang}-notes" name="additional_notes" rows="3" maxlength="750" placeholder="{s["notes_ph"]}"></textarea></label>
          <div class="std-actions">{back}{nxt}</div>
        </div>
        <div class="student-stage" data-student-step="2">
          <h3 tabindex="-1">{s["s2"]}</h3>
          <label class="std-field">{s["name"]}<input id="{lang}-name" type="text" name="name" autocomplete="name" maxlength="120" required></label>
          <div class="std-row">
            <label class="std-field">{s["email"]}<input id="{lang}-email" name="email" type="email" autocomplete="email" inputmode="email" maxlength="150" required></label>
            <label class="std-field">{s["phone"]}<input id="{lang}-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" maxlength="35" placeholder="+44"></label>
          </div>
          <fieldset class="std-field"><legend>{s["contact_legend"]}</legend><div class="std-pills">{radios("preferred_contact", s["contact"], required=False, small=True)}</div></fieldset>
          <label class="std-consent"><input type="checkbox" name="consent" value="Yes" required><span>{s["consent"]}</span></label>
          <div class="std-actions">{back}<button class="btn btn-primary" type="submit">{s["submit"]} <span aria-hidden="true">{s["arrow"]}</span></button></div>
        </div>
        <div class="std-sent" tabindex="-1" hidden><h3>{s["sent_h"]}</h3><p>{s["sent_p"]}</p><a href="{link("index.html")}">{s["home"]}</a></div>
        <p class="std-status" data-invalid="{st["invalid"]}" data-phone="{st["phone"]}" data-sending="{st["sending"]}" data-error="{st["error"]}" role="status" aria-live="polite"></p>
        <section class="std-fallback" tabindex="-1" hidden aria-label="{s["fb_label"]}">
          <h4>{s["fb_h"]}</h4>
          <p>{s["fb_p"]}</p>
          <div class="std-fallback-actions">
            <a class="btn btn-primary std-email-link" data-email-fallback href="mailto:{EMAIL}">{s["fb_open"]} <span aria-hidden="true">{s["arrow"]}</span></a>
            <button class="btn btn-ghost" type="button" data-copy-fallback>{s["fb_copy"]}</button>
          </div>
          {webmail(*s["webmail"])}
          <p class="std-copy-feedback" data-copy-feedback aria-live="polite"></p>
          <label class="std-copy-label" hidden>{s["fb_text"]}<textarea class="std-copy-text" data-copy-text rows="7" readonly{copy_dir}></textarea></label>
        </section>
      </form>
    </div>
    <aside class="student-advice">
      <h2>{s["advice_h"]}</h2>
      <ul class="checks">{"".join(f"<li>{ic('check')}<span>{a}</span></li>" for a in s["advice"])}</ul>
      <p class="student-advice-contact">{s["questions"]} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </aside>
  </div>
</div>'''

def students_body(lang):
    cur = lambda l: ' aria-current="page"' if l == lang else ""
    return f'''
<nav class="student-language-bar wrap" aria-label="Language / اللغة">
  <div class="lang-switch"><a href="students.html" hreflang="en" lang="en"{cur("en")}>English</a><a href="students-ar.html" hreflang="ar" lang="ar"{cur("ar")}>العربية</a></div>
</nav>
{student_panel(lang)}'''

STUDENT_SCRIPT = '\n<script src="assets/student.js" defer></script>'
page("students.html", f"Student Lettings & Guarantor Help, London | {BRAND}",
     "Find a London rental home and explore guarantor options with Crownsmere Estate. English and Arabic enquiries for international students.",
     students_body("en"),
     og_desc="Find London rentals and explore guarantor options. English and Arabic assistance for international students from Crownsmere Estate.",
     scripts=STUDENT_SCRIPT)
page("students-ar.html", f"مساعدة الطلاب الدوليين في الإيجار والضامن في لندن | {BRAND}",
     "ابحث عن سكن للإيجار في لندن واستكشف خيارات الضامن مع Crownsmere Estate. خدمة باللغة العربية للطلاب الدوليين.",
     students_body("ar"),
     scripts=STUDENT_SCRIPT, lang="ar", og_locale="ar_AR")

# ---------------------------------------------------------------- privacy
privacy_body = f'''
{page_hero("Privacy notice", "Your privacy, <em>respected.</em>", f"Discretion is at the heart of what we do. This notice explains, plainly, what happens to the information you share with {BRAND}.")}

<section class="sec sec-tight">
  <div class="wrap prose">
    <p class="updated">Last updated {UPDATED}</p>

    <h2>Who we are</h2>
    <p>{BRAND} is a private property consultancy based in London, United Kingdom, and part of {PARENT[0]}.{" Its principal is " + BUSINESS["principal"] + "." if BUSINESS["principal"] else ""} For the purposes of UK data protection law, {BRAND} is the controller of the personal information described here. You can contact us about privacy at any time at <a href="mailto:{EMAIL}">{EMAIL}</a> or on <a href="tel:{PHONE_TEL}">{PHONE_HTML}</a>.</p>

    <h2>What we collect</h2>
    <p>Only what you choose to share: your name, email address and telephone number, how and when you prefer to be contacted, and the details of your request (for example the kind of property you are looking for, preferred areas, budget and timeframe). Student enquiries may also include your university, your housing and guarantor situation and whether you have found a property. If you write to us or call, we also keep that correspondence. Please do not submit passport details, bank statements or identity documents through these public enquiry forms.</p>

    <h2>How we use it</h2>
    <ul>
      <li>To reply to your enquiry and discuss your brief.</li>
      <li>To carry out the search or other services you ask us to provide.</li>
      <li>To keep a record of our correspondence.</li>
      <li>To discuss potential professional guarantor services and rental options when you ask for student assistance.</li>
    </ul>
    <p>We rely on your request for us to act before any agreement is made, our legitimate interest in responding to enquiries, and, where you give it on our forms, your agreement to be contacted. We never use your details for unrelated marketing, and we never sell your personal data.</p>
    <p>If you ask us to introduce you to an estate agent or a professional guarantor provider, we will explain the proposed introduction and request your agreement before sharing information with them. Those firms may then act as independent controllers of the information you supply to them. Crownsmere may receive a disclosed referral commission from a participating partner. An enquiry does not automatically apply for a guarantor, guarantee a rental property, or authorise us to share your details with such partners.</p>

    <h2>Who helps us</h2>
    <p>A small number of trusted service providers process information on our behalf, only to provide their service:</p>
    <ul>
      <li><strong>Your chosen email provider</strong> sends the email you choose to send from your mail application. We do not automatically receive or store incomplete website form entries.</li>
      <li><strong>Our email hosting provider</strong> stores the emails you send us.</li>
      <li><strong>AI-assisted email filtering</strong> may be used for spam screening if enabled for our {EMAIL} mailbox. Where active, messages may be processed by Anthropic for that limited purpose.</li>
    </ul>
    <p>Some of these providers are based outside the UK, including in the United States. Where that is the case, information is transferred with appropriate safeguards in place. With your separate agreement, we may also share relevant details with others involved in your matter, such as solicitors, agents or professional guarantor providers, when that is needed to help you.</p>

    <h2>How long we keep it</h2>
    <p>We keep your information only for as long as it is needed for the purposes above, including any legal, accounting or regulatory requirements, and then delete it securely.</p>

    <h2>Your rights</h2>
    <p>You can ask to see the information we hold about you, to correct it, to delete it, to restrict or object to its use, or to receive a copy of it. Where we rely on your consent, you can withdraw it at any time. Just email <a href="mailto:{EMAIL}">{EMAIL}</a>. If you are unhappy with how your information has been handled, you can complain to the Information Commissioner&rsquo;s Office at <a href="https://ico.org.uk" rel="noopener">ico.org.uk</a>.</p>

    <h2>Cookies</h2>
    <p>This website does not use cookies, analytics or advertising trackers. Its fonts, images and scripts are all loaded from this website; nothing is requested from third parties. Your draft enquiries remain in your browser until you send them from your own mail application.</p>

    <h2>Security</h2>
    <p>This website is served only over an encrypted (HTTPS) connection and uses a strict content security policy. To report a security concern, please email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>

    <h2>Changes</h2>
    <p>If this notice changes, the updated version will be published on this page with a new date.</p>
  </div>
</section>'''

page("privacy.html", f"Privacy Notice | {BRAND}",
     "How Crownsmere Estate collects, uses and protects the personal information you share with us, and the rights you have over it.",
     privacy_body)

# ---------------------------------------------------------------- curated property collection (private-by-default)
from property_pages import build_properties
PROPERTY_DETAIL_PAGES = build_properties(globals())

# ---------------------------------------------------------------- 404
notfound_body = f'''
<section class="page-hero notfound">
  <div class="wrap">
    <p class="eyebrow">Page not found</p>
    <h1>This page has gone <em>off-market.</em></h1>
    <p class="lede">The page you were looking for is not here, but the right property may well be. Let us help you find it.</p>
    <div class="btn-row">
      {btn(link("index.html"), "Return home")}
      {btn("contact.html", "Share your brief", "ghost", arrow=False)}
    </div>
  </div>
</section>'''

html = page("404.html", f"Page Not Found — {BRAND}", "This page could not be found.", notfound_body)
# GitHub Pages serves 404.html at any missing path, so make every link root-relative.
html = re.sub(r'(href|src|srcset)="(?!https?:|mailto:|tel:|#|/)([^"]+)"', r'\1="/\2"', html)
html = html.replace('href="/./"', 'href="/"')
html = html.replace('<link rel="canonical" href="https://crownsmere.com/404.html">', '<meta name="robots" content="noindex">')
open(os.path.join(OUT, "404.html"), "w").write(html)

# ---------------------------------------------------------------- SEO files
# Search engines ignore <priority>, and trust <lastmod> only while it is accurate: the privacy notice
# keeps its own date, every other page the date the pages last changed.
pages = ["", "properties.html", "services.html"] + [sv["page"] for sv in SERVICES] + PROPERTY_DETAIL_PAGES + ["about.html", "students.html", "students-ar.html", "contact.html", "privacy.html"]
def sitemap_alternates(p):
    return "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}/{u}"/>' for l, u in ALTERNATES.get(p, []))
sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + "".join(f"  <url><loc>{SITE}/{p}</loc>{sitemap_alternates(p)}<lastmod>{lastmod(p)}</lastmod></url>\n" for p in pages)
           + "</urlset>\n")
open(os.path.join(OUT, "sitemap.xml"), "w").write(sitemap)
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
# IndexNow: the key file proves the site's owner sent the list of changed pages (see INDEXNOW_KEY).
open(os.path.join(OUT, f"{INDEXNOW_KEY}.txt"), "w").write(INDEXNOW_KEY)
manifest = {
    "name": BRAND, "short_name": "Crownsmere", "description": "Private property search in prime London.",
    "start_url": "/", "display": "browser", "background_color": "#faf7f1", "theme_color": "#faf7f1",
    "icons": [{"src": "/assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
              {"src": "/assets/img/favicon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}],
}
open(os.path.join(OUT, "site.webmanifest"), "w").write(json.dumps(manifest, indent=2) + "\n")

print("built")
