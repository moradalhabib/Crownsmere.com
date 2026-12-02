# Crownsmere.com

Website of **Crownsmere Estate**, part of Traveluxe London (traveluxelondon.com), a private, by-request property service in prime London: clients share a brief and Crownsmere finds the right property, on and off the market. A curated public property collection is being added on a development branch; no listing appears publicly until publication and compliance approvals are both recorded. Plain HTML, CSS and JavaScript, hosted on GitHub Pages at crownsmere.com.

## Structure
- `tools/build.py`: **the source of every page**, including both student pages. Edit the content there and run `python3 tools/build.py` (excluded from the website). The `rebuild-ux` workflow also regenerates the pages on every push to `main`.
- **Business details to fill in** (top of `tools/build.py`): `BUSINESS` (company and regulatory details), `FEES` (published letting fees), `TESTIMONIALS` (real client comments) and `TRACK_RECORD` (verified figures). Each shows on the site only once filled in. See `docs/research-2026-10.md` for why they matter.
- `index.html`: a short front door: photo hero, six tiles (Properties, Buy, Rent, Sell, Students, About us) and a closing call to action
- `properties.html` and `property-<slug>.html`: curated catalogue and individual sale/rent details, with every enquiry prepared as an email to hello@crownsmere.com; see `docs/property-platform.md`
- `data/properties.json`, `tools/property_pages.py`, `assets/property.css` and `assets/property.js`: private-by-default listing generator, styles and form behaviour. This public repository must NEVER contain private owner, lead or commission data.
- `services.html`: a tile for each service, how it works, where Crownsmere searches and a student lettings callout. Old links to its sections (`services.html#let` and so on) land on the matching tile.
- `buy.html`, `sell.html`, `rent.html`, `invest.html`, `advisory.html`: one short page per service (from `SERVICES` in `tools/build.py`), each with a breadcrumb back to Services and a link to the next service
- `about.html`: the firm ("About"): why Crownsmere, its personal service, network, introductions for buyers and tenants, client care, who it works with, and a track record and client comments once supplied. Since December 2026 the site names no individual consultant; every enquiry goes to hello@crownsmere.com
- `students.html` (English) and `students-ar.html` (Arabic), with `assets/student.css` and `assets/student.js`: international-student rental and guarantor-assistance enquiry, written up as an organised email to hello@crownsmere.com. This is an initial enquiry, not a paid guarantor application. Each language has its own address, linked with `hreflang`; old `students.html?lang=ar` links redirect to the Arabic page.
- `contact.html`: the three-step brief form, with what happens next, the direct email address and all the questions and answers
- `privacy.html`: UK GDPR privacy notice (linked from the footer and the forms)
- `404.html`: "This page has gone off-market" (GitHub Pages serves it for any missing address)
- `sitemap.xml`, `robots.txt`, `site.webmanifest`: search engine and home-screen metadata (generated)
- `assets/style.css`: the whole design system; `assets/main.js`: header, keyboard focus, gentle reveal and the brief form
- `assets/fonts/`: Inter (reading and controls), Cormorant Garamond (headings) and Cinzel (the wordmark), self-hosted so no visitor data goes to Google; licences in `assets/fonts/OFL.txt`
- `assets/img/`: monogram, photography and the skyline drawing (AVIF and WebP, with JPEG fallbacks). After replacing a photograph, regenerate its AVIF: `python3 -c "from PIL import Image; Image.open('assets/img/NAME.jpg').convert('RGB').save('assets/img/NAME.avif', 'AVIF', quality=60, speed=4)"`
- `docs/research-2026-10.md`: research notes (law, market, accessibility, speed) behind the October 2026 improvements, with sources; not published
- `mail-filter/`: AI filter for the hello@ inbox, run on cPanel (see `mail-filter/README.md`; excluded from the website by `_config.yml`)
- `brand/`: business card (print, gold foil, proof and preflight), digital card, vector monogram, contact file and email signature (see below; excluded from the website by `_config.yml`)

## Business card, digital card and email signature
Made by `tools/brand.py` from the site's own logo, fonts and colours. Since December 2026 they are Crownsmere Estate's own (`CARD` in that file): "Part of Traveluxe London", the business number +44 7404 567902, hello@crownsmere.com and the website, with no individual named. Everything else is only what the site already states. All in `brand/`:
- `crownsmere-business-card-print.pdf`: **the file for the printer.** Two pages (front, back), UK size 85 × 55 mm with 3 mm bleed (91 × 61 mm exactly), TrimBox and BleedBox set, everything at least 4 mm inside the trim, no text under 6 pt. Print colour (CMYK) converted with ISO Coated v2 300% (FOGRA39), which caps the ink at 300%, with the profile embedded as the output intent. Text as outlines; images at 300 ppi or more; QR code as vector.
- `crownsmere-business-card-front.pdf` and `-back.pdf`: the same artwork, one side each. `crownsmere-business-card-print-crop-marks.pdf`: both pages with crop marks on a 105 × 75 mm page, for print shops that cut by hand. `crownsmere-business-card-printer-notes.txt`: what to tell the print shop.
- `crownsmere-business-card-foil-base.pdf` and `-foil-layer.pdf`: the same card for gold foil. The base is the colour print with the foil areas left empty; the layer is the foil areas alone in solid black (one ink).
- `crownsmere-business-card-preflight.txt`: every check, measured in the finished files (alignments at 1200 dpi). `tools/brand.py` stops with an error if any check fails. `crownsmere-business-card-proof.png`: both sides as the press will print them, with the trim, bleed and safe lines, beside the gold-foil version.
- `crownsmere-card-front.png`, `crownsmere-card-back.png` and `crownsmere-digital-card.png`: images to send by email, WhatsApp or LinkedIn. `monogram-vector.svg`: the monogram's outline as vector shapes (99.3% match to the website logo).
- `crownsmere-estate.vcf`: contact file (vCard 3.0) that phones save in one tap, shown as a company.
- `email-signature.html`: open it in a browser, press **Copy signature** and paste into Gmail, Outlook or Apple Mail (instructions on the page); `email-signature.txt` for the iPhone. The signature's logo loads from `https://crownsmere.com/assets/img/monogram-sm.png`, so that file must stay on the site; the live site check fails if it goes missing.

To change a detail, edit `CARD` in `tools/brand.py` and run `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 tools/brand.py` (set `CHROMIUM_PATH` to use a Chromium other than Playwright's own). It needs Ghostscript, potrace, qpdf, poppler-utils and the ISO Coated v2 profile (Debian and Ubuntu: `apt install ghostscript potrace qpdf poppler-utils icc-profiles`), and `pip install segno fonttools brotli numpy pypdf zxing-cpp opencv-python-headless`.

## Design (October 2026 redesign)
Visitors found the old site far too long on phones: the home page was 16 screens on an iPhone. The redesign keeps the brand (warm cream, navy ink, gold accents, the monogram and serif headings) and makes every page short, calm and easy to act on:

| Page (390 × 844 phone) | Before | After |
| --- | --- | --- |
| Home | 13,523px (16 screens) | 4,946px (under 6) |
| Services | 7,337px | 4,573px |
| About | 6,273px | 4,838px |
| Students | 3,750px | 2,616px |
| Contact | 3,190px | 2,316px |

**Navigation update (October 2026).** A client asked for "a navigating site as opposed to a page". Phones and tablets now have a tab bar along the bottom (Home, Properties, Services, Students, Contact), always on screen, replacing the hidden menu and the quick-contact bar. The home page became a short front door (2,314px on the same phone) with a tile for each main path, and each service has its own page. How it works and the neighbourhoods moved to Services, Why Crownsmere to About, and the questions to Contact.

- **One clear action everywhere:** "Share your brief" in the hero, the header on computers, the closing section of every page, and the Contact tab on phones.
- **Navigation you can see:** on phones and tablets a tab bar along the bottom, with the current page marked (Services stays marked on each service page); it steps aside while a form field is being filled in. Computers keep the navigation in the header.
- **Mobile first:** tiles in two columns on phones and three on computers; forms beside their explanation on desktop and straight after the introduction on phones.
- **Type:** Cormorant Garamond for headings, Inter for reading and buttons (much easier to read at small sizes than letter-spaced capitals), Cinzel only for the CROWNSMERE wordmark.
- **Colour tokens** are at the top of `assets/style.css`, with the contrast ratio of each text colour on the page and section backgrounds. Text over the hero photograph is at least 4.5:1 at every screen width.
- **Removed:** the 3D crest, smooth-scroll library, custom cursor, pinned horizontal scroll, flip cards, interactive map and neighbourhood matcher. They added weight and scrolling without helping visitors decide. The map also sent visitors' IP addresses to OpenStreetMap; the site now makes no third-party requests at all.
- **Motion:** a short fade-in as sections appear, and pages cross-fade into each other in browsers that support it (Chrome, Edge, Safari 18.2+). Both are switched off for visitors who prefer reduced motion. Content is fully visible without JavaScript.
- **Speed:** AVIF photographs, and Chrome and Edge fetch a same-site page in the background as soon as a visitor hovers or starts to tap a link (Speculation Rules).
- **Enquiries on computers:** if no mail app opens, the "your email is ready" panel also offers Gmail and Outlook on the web, as well as copying the enquiry.
- **Keyboard focus** is never hidden behind the sticky header or the tab bar (WCAG 2.2, 2.4.11).

## Search engines (SEO)
What is in place, all generated by `tools/build.py`:
- **Every page:** its own title (60 characters or fewer, so it is not cut off in results) and description (100 to 160), a canonical address, `hreflang` between the English and Arabic student pages, and the right page language (`<html lang="ar">` on the Arabic page). The home page is linked as `./`, its canonical address, never as `index.html`.
- **Structured data (JSON-LD), connected on every page:** the business (`RealEstateAgent`, with its five services, languages and service areas), the website (`WebSite`, with "Crownsmere" as a shorter alternate name for Google's site name), the page itself (`WebPage`, `CollectionPage`, `ProfilePage` or `ContactPage`) and its breadcrumb trail. Service pages add a `Service` and their questions (`FAQPage`); Contact carries every question. Nothing is invented: no reviews, ratings, prices or address.
- **Internal links:** the footer links every service and the Arabic student page from every page; the home page names the neighbourhoods Crownsmere covers.
- **Files:** `sitemap.xml` (accurate `lastmod`, set by `SITE_UPDATED_ISO`; the privacy notice keeps its own date), `robots.txt`, a 96px and 192px favicon (Google wants a multiple of 48px) and `/favicon.ico`.
- **Link previews:** WhatsApp, LinkedIn, Facebook, iMessage and X show `assets/img/og-image.jpg` (1200 x 630), drawn by `tools/share-image.cjs` from the site's own fonts, monogram and townhouse photograph. To change its wording, edit `TEXT` in that file, run `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers node tools/share-image.cjs`, then raise `SHARE_IMAGE_VERSION` in `tools/build.py` so those apps fetch the new picture instead of their saved copy.
- **IndexNow:** after each deploy to main, the `site-check` workflow tells Bing and other IndexNow engines (Bing also feeds ChatGPT search and Copilot) which pages exist, using the public key in `INDEXNOW_KEY` and its file `<key>.txt`. Google reads the sitemap instead.
- **Speed:** `main.js` is deferred, so it never holds up the first paint. Lighthouse scores 100 for SEO, accessibility and best practices on every page.

What only the owner can do, in order of impact:
1. **Google Search Console** and **Bing Webmaster Tools:** verify the site (paste each one's meta tag value into `VERIFY` in `tools/build.py`, or use a DNS record), then submit `https://crownsmere.com/sitemap.xml`.
2. **Google Business Profile** as a service-area business (address hidden, service area London). For local and AI search it is the most-cited source about a business. Keep the name, email and website exactly as on the site.
3. The same consistent listing on **Bing Places** and **Apple Business Connect**, then in professional directories once memberships are confirmed (for example The Property Ombudsman's member search or Propertymark).
4. **Real client reviews** on the Business Profile, and permitted quotes in `TESTIMONIALS`.
5. **Verified figures** (`TRACK_RECORD`) on the About page, which strengthen the experience and expertise search engines look for.


## November 2026 — Editorial Edition redesign

Crownsmere's complete website visual language has been upgraded through Mobbin-informed research and custom implementation (not copied designs). This includes the architectural homepage cover, photographic buy/rent discovery, firm-led About page, modular services, contact forms, bilingual student assistance, an improved property index, property details, and a dark editorial footer.

- **Source of truth:** `tools/build.py` and `tools/property_pages.py` generate public HTML. `assets/editorial.css` is the final style layer for all pages. Never edit generated HTML alone.
- **Design reference and QA guide:** `docs/mobbin-editorial-redesign-20261104.md`.
- **Brand preserved:** existing Crownsmere logo, fonts, warm neutrals, navy and gold, and own illustrations/photography. No third-party image requests.
- **No invented listings:** absent cleared property data, there are no public cards or misleading search filters.
- **Privacy:** all property enquiry drafts are directed to hello@crownsmere.com; no onward transfer to a partner agent without separate agreement.
- **Release:** full GitHub Actions/browser tests are required before merging, followed by live-site health checks.

## Property catalogue and Mobbin-led design
The November 2026 development branch introduces a property catalogue and sitewide UI refinements.

Use the source-grounded Mobbin reference matrix in [docs/property-platform.md](docs/property-platform.md) for **all future Crownsmere screens and pages**: homepage, services, About page, student lettings, contact, property listings and property details. Preserve the original Crownsmere brand. Never copy Mobbin assets or an entire source design.

Only listings marked `published` with both `owner_authority` and `compliance_cleared` set to `true`, and with verified real property particulars and images, are generated. The catalogue begins empty. It is not yet authorised for production release.

Build and verify:
```bash
python3 -m py_compile tools/build.py tools/property_pages.py
python3 tools/test_properties.py
python3 tools/build.py
```

## Preview locally
`python3 -m http.server 8000`, then open http://localhost:8000

The site sets no cookies and loads nothing from third parties. Website enquiry forms open the visitor's email application; the visitor must press Send and no website form data is sent automatically.

## Tests
`npm install --no-save @playwright/test@1.56.1`, then `npx playwright test --config=playwright.config.cjs`. The suite (`tests/e2e/`) checks every page at seven screen sizes for sideways scrolling, console errors and the navigation (the tab bar on phones and tablets, the header on computers); **a maximum page length on a phone for each page**; the tab bar marking the current page and opening each page, in English and Arabic; the service pages, their breadcrumbs and the old section links; that no third-party requests are made; focus never hidden behind the fixed bars; labelled fields and 44px touch targets; the no-JavaScript fallbacks; AVIF photographs; the prefetch rules matching the security policy's hash; the Arabic page's own address, `hreflang` links and old-link redirect; and the full contact and student email drafts (mail app, Gmail and Outlook) in English and Arabic. Browser tests never send email. Screenshots are saved to `test-screenshots/`.

## Security
- Served over HTTPS only. In the repository's **Settings, Pages**, keep **Enforce HTTPS** ticked; GitHub then redirects all http:// traffic and adds an HSTS header.
- Every page carries a strict Content Security Policy: scripts, styles, fonts and images may only come from this site; no third-party form-posting endpoint. The only inline script is the Speculation Rules block (plain JSON), which the policy allows by its exact hash; `tools/build.py` computes the hash, so edit the rules there.
- `/.well-known/security.txt` tells researchers how to report a problem.
- `mail-filter/`, `tools/`, `tests/` and this README are excluded from the published site.
- `.github/workflows/site-check.yml` checks the live site after every deploy and weekly: certificate validity and expiry, HTTP to HTTPS redirects, security headers, every page, and that private folders are not published.

## Contact requests
The business number, +44 7404 567902, is on the Contact page, in every footer and in the structured data (`PHONE` in `tools/build.py`). Visitors may use the guided forms to open prefilled emails, or email hello@crownsmere.com directly. Every form addresses hello@crownsmere.com only.

`contact.html` guides visitors through three steps (request, brief, details). Without JavaScript it shows as one form. It collects the request (buy a home, rent a home, sell privately, let a property, invest, seek advice), the brief, preferred areas, budget or value, timeframe, name, email, telephone, preferred contact method, best time and consent.

- The form prepares an addressed email to **hello@crownsmere.com**. Nothing leaves the browser unless the visitor presses Send in their email app.
- If no mail app opens, the visitor can open the prepared email again or copy it.
- The forms use a hidden honeypot, required-field validation and telephone number checks.
- Confirm both mailboxes exist and can receive emails, and complete a manual send-and-receive test.

## Images
The photographs were cut from the flyers, so they are fairly low resolution (about 1000px wide). Replacing them with the original high-resolution files, keeping the same names in `assets/img/`, will sharpen the site on large screens, especially the full-width home hero (`townhouse`). Each photograph appears once. Images are illustrative and must not be presented as currently listed or available property; the home page says so under the route cards.
