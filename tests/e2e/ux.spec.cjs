const { test, expect } = require('@playwright/test');

const pages = [
  ['/', 'home'],
  ['/properties.html', 'properties'],
  ['/services.html', 'services'],
  ['/buy.html', 'buy'],
  ['/sell.html', 'sell'],
  ['/rent.html', 'rent'],
  ['/invest.html', 'invest'],
  ['/advisory.html', 'advisory'],
  ['/about.html', 'about'],
  ['/students.html', 'students'],
  ['/students-ar.html', 'students-ar'],
  ['/contact.html', 'contact'],
  ['/privacy.html', 'privacy']
];
const viewports = [
  {name:'small-320',width:320,height:680},
  {name:'phone-375',width:375,height:812},
  {name:'iphone-390',width:390,height:844},
  {name:'large-phone-430',width:430,height:932},
  {name:'tablet-768',width:768,height:1024},
  {name:'desktop-1280',width:1280,height:800},
  {name:'desktop-1440',width:1440,height:900}
];

/* A tap straight after a scroll is now and then lost on GitHub's runners.
 * Centre the link, let the page settle, then tap. */
async function tapBelowTheFold(link) {
  await link.evaluate(el => el.scrollIntoView({block: 'center'}));
  await link.page().evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  await link.click();
}

/* Reasonable full-page length limits for the editorial redesign on a 390×844 phone.
 * Rich image-led chapters must remain scannable, with no uncontrolled long scrolling. */
const phoneLength = {home:8100, properties:4200, services:5100, buy:4200, sell:3300, rent:4800, invest:3500, advisory:3400,
                     about:7300, students:4400, 'students-ar':4500, contact:4700, privacy:5800};

for (const [url,name] of pages) {
  for (const vp of viewports) {
    test(name + ' • ' + vp.name + ': readable layout, no sideways scrolling', async ({page, browserName}) => {
      await page.setViewportSize(vp);
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
      await page.goto(url);
      await expect(page.locator('h1:visible')).toHaveCount(1);
      await expect(page.locator('.hd-mark')).toBeVisible();
      const metrics = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        height: document.documentElement.scrollHeight,
        header: document.querySelector('.hd').getBoundingClientRect().height
      }));
      if (metrics.scrollWidth > vp.width + 1) {
        const offenders = await page.evaluate(() => Array.from(document.querySelectorAll('body *')).map(el => {
          const r = el.getBoundingClientRect();
          return {tag: el.tagName, cls: String(el.className || '').slice(0, 60), right: Math.round(r.right), width: Math.round(r.width)};
        }).filter(x => x.right > window.innerWidth + 1 && x.width > 0).slice(0, 20));
        console.log('CROWNSMERE_OVERFLOW ' + JSON.stringify({name, vp, metrics, offenders}));
      }
      expect(metrics.scrollWidth, JSON.stringify({name, vp, metrics})).toBeLessThanOrEqual(vp.width + 1);
      expect(metrics.header).toBeLessThanOrEqual(80);
      expect(errors, JSON.stringify({name, vp, errors})).toEqual([]);
      if (vp.width < 1000) {
        // Phones and tablets: the tab bar is the navigation, always on screen.
        await expect(page.locator('.tabbar a')).toHaveCount(5);
        await expect(page.locator('.tabbar')).toBeInViewport();
        await expect(page.locator('.hd-nav')).toBeHidden();
      } else {
        await expect(page.locator('.hd-nav a[href="students.html"]')).toBeVisible();
        await expect(page.locator('.tabbar')).toBeHidden();
      }
      if (vp.name === 'iphone-390') {
        expect(metrics.height, name + ' is ' + metrics.height + 'px tall on a phone').toBeLessThanOrEqual(phoneLength[name]);
      }
      if (['iphone-390', 'desktop-1440'].includes(vp.name)) {
        await page.emulateMedia({reducedMotion: 'reduce'});
        await page.reload();
        await page.screenshot({path: 'test-screenshots/' + browserName + '-' + name + '-' + vp.name + '.png', fullPage: true, animations: 'disabled'});
      }
    });
  }
}

test('every page loads only from crownsmere.com: no third-party requests', async ({page}) => {
  const outside = [];
  page.on('request', r => {
    const u = new URL(r.url());
    if (!['127.0.0.1:8765'].includes(u.host) && u.protocol !== 'data:') outside.push(r.url());
  });
  for (const [url] of pages) {
    await page.goto(url);
    await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
    await page.waitForTimeout(150);
  }
  expect(outside).toEqual([]);
});

for (const url of ['/', '/services.html', '/rent.html', '/students.html', '/contact.html']) {
  test('keyboard focus is never hidden behind the header or tab bar (WCAG 2.2) ' + url, async ({page}) => {
    await page.setViewportSize({width:390,height:844});
    await page.emulateMedia({reducedMotion: 'reduce'});
    await page.goto(url);
    const hidden = [];
    for (let i = 0; i < 40; i++) {
      await page.keyboard.press('Tab');
      await page.waitForTimeout(250); // any correction runs once scrolling has stopped
      const state = await page.evaluate(() => {
        const el = document.activeElement;
        if (!el || el === document.body || el.closest('.hd, .tabbar, .skip')) return null;
        const r = el.getBoundingClientRect();
        const x = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), y = r.top + r.height / 2;
        const top = y >= 0 && y < innerHeight ? document.elementFromPoint(x, y) : null;
        return (!top || top.closest('.hd, .tabbar')) ? (el.textContent || el.name || el.tagName).trim().slice(0, 40) : null;
      });
      if (state) hidden.push(state);
    }
    expect(hidden).toEqual([]);
  });
}

test('photos are served as AVIF where supported, with WebP and JPEG fallbacks', async ({page, browserName}) => {
  await page.goto('/');
  const hero = page.locator('.hero-media img');
  await expect.poll(() => hero.evaluate(e => e.naturalWidth)).toBeGreaterThan(0);
  await expect(page.locator('.hero-media source[type="image/avif"]')).toHaveCount(1);
  await expect(page.locator('.hero-media source[type="image/webp"]')).toHaveCount(1);
  if (browserName === 'chromium') expect(await hero.evaluate(e => e.currentSrc)).toMatch(/townhouse\.avif$/);
});

test('instant navigation: the prefetch rules are allowed by the content security policy', async ({page}) => {
  const violations = [];
  page.on('console', m => { if (/Content Security Policy/i.test(m.text())) violations.push(m.text()); });
  await page.goto('/');
  const csp = await page.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute('content');
  const rules = await page.locator('script[type="speculationrules"]').textContent();
  const digest = require('crypto').createHash('sha256').update(rules).digest('base64');
  expect(csp).toContain("'sha256-" + digest + "'");
  expect(JSON.parse(rules).prefetch[0].eagerness).toBe('moderate');
  expect(violations).toEqual([]);
});

test('with motion on, every section that fades in ends up visible', async ({page}) => {
  await page.emulateMedia({reducedMotion: 'no-preference'});
  for (const url of ['/', '/services.html', '/rent.html', '/about.html', '/contact.html']) {
    await page.goto(url);
    await expect(page.locator('html')).toHaveClass(/reveal-on/);
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 300) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
    });
    await expect.poll(() => page.locator('[data-reveal]:not(.in)').count(), {message: url}).toBe(0);
    await page.waitForTimeout(900); // the fade takes 0.8s
    const faint = await page.locator('[data-reveal]').evaluateAll(els => els.filter(el => parseFloat(getComputedStyle(el).opacity) < 0.99).length);
    expect(faint, url).toBe(0);
  }
});

test('every link, section link and image on every page works', async ({page, request}) => {
  const all = [...pages.map(([u]) => u), '/404.html'];
  const status = new Map(), idsOn = new Map(), broken = [];
  const check = async path => {
    if (!status.has(path)) {
      const res = await request.get(path);
      status.set(path, res.status());
      if (res.headers()['content-type']?.includes('text/html')) idsOn.set(path, [...(await res.text()).matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
    }
    return status.get(path);
  };
  for (const url of all) {
    await page.goto(url);
    // Force offscreen lazy assets to request during exhaustive link/image QA.
    // This tests the real URLs and actual successful decodes without changing
    // production loading strategy or skipping any image.
    await page.evaluate(() => document.querySelectorAll('img[loading="lazy"]').forEach(img => { img.loading = 'eager'; }));
    // Scroll through the page to inspect resources and anchors.
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 500) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
    });
    await page.waitForFunction(() => [...document.images].every(i => i.complete), null, {timeout: 15000});
    const found = await page.evaluate(() => ({
      links: [...document.querySelectorAll('a[href]')].map(a => a.href),
      files: [...document.querySelectorAll('img[src], source[srcset], link[rel~="icon"], link[rel="apple-touch-icon"], link[rel="manifest"], link[rel="stylesheet"], script[src]')]
        .map(el => el.src || el.href || new URL(el.getAttribute('srcset'), location.href).href),
      unloaded: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'))
    }));
    broken.push(...found.unloaded.map(src => url + ': image did not load ' + src));
    for (const href of [...found.links, ...found.files]) {
      const u = new URL(href);
      if (u.origin !== new URL(page.url()).origin) continue; // email and webmail links
      const path = u.pathname === '/' ? '/index.html' : u.pathname;
      if (await check(path) !== 200) { broken.push(url + ' -> ' + u.pathname + ' (' + status.get(path) + ')'); continue; }
      const id = decodeURIComponent(u.hash.slice(1));
      if (id && !(idsOn.get(path) || []).includes(id)) broken.push(url + ' -> ' + u.pathname + u.hash + ' (no such section)');
    }
  }
  expect([...new Set(broken)]).toEqual([]);
});

test('home: premium editorial property discovery and mobile navigation work', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/');
  const hero = page.locator('.hero');
  await expect(hero.locator('h1')).toContainText('London property');
  await expect(hero.locator('a[href="contact.html"]')).toBeVisible();
  await expect.poll(() => hero.locator('.hero-media img').evaluate(e => e.naturalWidth)).toBeGreaterThan(0);
  const tiles = page.locator('.tile');
  expect(await tiles.evaluateAll(els => els.map(el => el.getAttribute('href'))))
    .toEqual(['properties.html', 'buy.html', 'rent.html', 'sell.html', 'students.html', 'about.html']);
  await expect(page.locator('.home-path')).toHaveCount(2);
  await expect(page.locator('.home-path[href="properties.html"]')).toContainText('For sale');
  await expect(page.locator('.home-path[href="rent.html"]')).toContainText('To rent');
  await expect(page.locator('.home-editorial')).toContainText('Discreet by nature');
  await expect(page.locator('.crownsmere-hero-signature')).toContainText('CROWNSMERE');
  await expect(page.locator('.crownsmere-hero-signature img')).toHaveCount(1);
  await expect(page.locator('.home-disclaimer')).toContainText('illustrative');
  await expect(page.locator('.tabbar')).toBeInViewport();
  for (const el of await page.locator('.home-path img').all()) {
    await expect.poll(() => el.evaluate(img => img.complete && img.naturalWidth > 0)).toBe(true);
  }
  await tapBelowTheFold(page.locator('.tile[href="students.html"]'));
  await expect(page).toHaveURL(/students\.html/);
});

test('Crownsmere identity remains prominent and consistent sitewide', async ({page}) => {
  for (const [url] of pages) {
    await page.goto(url);
    await expect(page.locator('.hd-mark .wm b')).toHaveText('CROWNSMERE');
    await expect(page.locator('.crownsmere-footer-masthead')).toHaveText('CROWNSMERE');
    await expect(page.locator('img[src="assets/img/monogram-sm.png"]').first()).toHaveCount(1);
  }
  await page.goto('/');
  await expect(page.locator('.crownsmere-hero-caption')).toContainText('Prime London');
});

test('about: the firm, how it works, with no named person and nothing invented', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/');
  await expect(page.locator('.tile[href="about.html"]')).toContainText('About us');
  await page.goto('/about.html');
  await expect(page).toHaveTitle(/^About Crownsmere Estate/);
  await expect(page.locator('h1')).toHaveText('Crownsmere Estate.');
  await expect(page.locator('.profile-copy .lede')).toContainText('private property consultancy');
  await expect(page.locator('#story-title')).toHaveText('Not a typical estate agency.');
  for (const quality of ['A personal service', 'Well connected', 'Personal introductions', 'Client care', 'Complete discretion']) {
    await expect(page.locator('.card h3', {hasText: new RegExp(quality, 'i')})).toHaveCount(1);
  }
  await expect(page.locator('#tenants')).toContainText('coordinate an introduction');
  expect(await page.locator('.whos .who').evaluateAll(els => els.map(el => el.getAttribute('href'))))
    .toEqual(['buy.html', 'rent.html', 'sell.html', 'rent.html', 'invest.html', 'students.html']);
  // Figures and client comments appear only once real ones are supplied.
  await expect(page.locator('.stats')).toHaveCount(0);
  const ld = await page.locator('script[type="application/ld+json"]').textContent();
  const graph = JSON.parse(ld);
  const about = graph.find(x => x['@type'] === 'AboutPage');
  expect(about.mainEntity['@id']).toBe('https://crownsmere.com/#business');
  expect(graph.some(x => x['@type'] === 'Person' || x.employee)).toBe(false);
});

test('services: a tile for each service, and each service has its own page', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/services.html');
  const services = [['buy', 'buy.html', 'Buy'], ['sell', 'sell.html', 'Sell'], ['let', 'rent.html', 'Rent'],
                    ['invest', 'invest.html', 'Invest'], ['advisory', 'advisory.html', 'Advisory']];
  for (const [id, href] of services) await expect(page.locator('.tile#' + id)).toHaveAttribute('href', href);
  await expect(page.locator('#process .steps li')).toHaveCount(3);
  await expect(page.locator('#areas .tags li')).toHaveCount(11);
  await expect(page.locator('.callout a[href="students.html"]')).toBeVisible();
  // Old links to a section of the services page still land on that service's tile.
  await page.goto('/services.html#let');
  await expect(page.locator('#let')).toBeInViewport();
  for (const [i, [, href, name]] of services.entries()) {
    await page.goto('/' + href);
    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('.crumbs a[href="services.html"]')).toBeVisible();
    await expect(page.locator('.crumbs [aria-current="page"]')).toHaveText(name);
    await expect(page.locator('.tabbar a[href="services.html"]')).toHaveAttribute('aria-current', 'true');
    await expect(page.locator('.pager a.more')).toHaveAttribute('href', services[(i + 1) % services.length][1]);
    await expect(page.locator('.cta a[href="contact.html"]')).toBeVisible();
    const ld = JSON.parse(await page.locator('script[type="application/ld+json"]').textContent());
    expect(ld.find(x => x['@type'] === 'Service').url).toBe('https://crownsmere.com/' + href);
    expect(ld.find(x => x['@type'] === 'BreadcrumbList').itemListElement.map(x => x.name)).toEqual(['Home', 'Services', name]);
  }
});

test('no page calls the advice impartial or independent', async ({page}) => {
  // Crownsmere is paid by commission, sometimes by the other side of a deal.
  for (const [url] of pages) {
    await page.goto(url);
    expect(await page.locator('main').innerText(), url).not.toMatch(/impartial|independent advice/i);
  }
});

test('phones and tablets: the header and the tab bar stay on screen while scrolling', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/services.html');
  for (const top of [0, 1400, 600]) {
    await page.evaluate(y => window.scrollTo({top: y, behavior: 'instant'}), top);
    await expect(page.locator('.hd-mark')).toBeInViewport();
    await expect(page.locator('.tabbar')).toBeInViewport();
  }
});

test('tab bar: five tabs on every page, the current one marked, and each tab opens its page', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  const current = {'/': './', '/properties.html': 'properties.html', '/services.html': 'services.html', '/buy.html': 'services.html', '/about.html': null,
                   '/students.html': 'students.html', '/contact.html': 'contact.html', '/privacy.html': null};
  for (const [url, tab] of Object.entries(current)) {
    await page.goto(url);
    const marked = page.locator('.tabbar a[aria-current]');
    if (tab) {
      await expect(marked, url).toHaveCount(1);
      await expect(marked, url).toHaveAttribute('href', tab);
    } else {
      await expect(marked, url).toHaveCount(0);
    }
  }
  // Arabic labels, read right to left, on the Arabic student page.
  await page.goto('/students-ar.html');
  const ar = page.locator('.tabbar');
  await expect(ar).toHaveAttribute('dir', 'rtl');
  await expect(ar).toContainText('الرئيسية');
  await expect(ar.locator('a[aria-current="page"]')).toHaveAttribute('href', 'students-ar.html');
  // Each tab opens its page.
  await page.goto('/');
  for (const href of ['properties.html', 'services.html', 'students.html', 'contact.html', './']) {
    await page.locator('.tabbar a[href="' + href + '"]').click();
    await expect(page).toHaveURL(href === './' ? /:8765\/$/ : new RegExp(href.replace('.', '\\.') + '$'));
  }
  // On computers the header navigation takes over.
  await page.setViewportSize({width:1280,height:800});
  await expect(page.locator('.tabbar')).toBeHidden();
  await expect(page.locator('.hd-nav')).toBeVisible();
});

test('the tab bar steps aside while a form field is being filled in', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/contact.html');
  const bar = page.locator('.tabbar');
  await expect(bar).toBeInViewport();
  await page.locator('#f-when').focus();
  await expect(bar).not.toBeInViewport();
  await page.locator('#f-when').blur();
  await expect(bar).toBeInViewport();
});

test('accessibility basics: skip link, image text, labelled fields, touch targets', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  for (const [url] of pages) {
    await page.goto(url);
    await expect(page.locator('a.skip')).toHaveAttribute('href', '#main');
    await expect(page.locator('main#main')).toHaveCount(1);
    expect(await page.locator('img:not([alt])').count(), url + ' images need alt text').toBe(0);
    const unlabelled = await page.locator('main input:not([type="hidden"]):not([tabindex="-1"]), main select, main textarea').evaluateAll(els =>
      els.filter(el => !(el.labels && el.labels.length) && !el.closest('label')).map(el => el.name));
    expect(unlabelled, url).toEqual([]);
    const small = await page.locator('.btn:visible, .tabbar a:visible, .choice span:visible, .tile:visible').evaluateAll(els =>
      els.filter(el => el.getBoundingClientRect().height < 44).map(el => el.textContent.trim().slice(0, 30)));
    expect(small, url + ' touch targets').toEqual([]);
  }
});

test('without JavaScript the navigation and forms still work', async ({browser}) => {
  const ctx = await browser.newContext({javaScriptEnabled: false, viewport: {width:390,height:844}});
  const page = await ctx.newPage();
  await page.goto('http://127.0.0.1:8765/');
  await expect(page.locator('.tabbar a[href="services.html"]')).toBeVisible();
  await expect(page.locator('.tiles')).toBeVisible();
  await page.locator('.tabbar a[href="services.html"]').click();
  await expect(page).toHaveURL(/services\.html$/);
  await expect(page.locator('.tile[href="rent.html"]')).toBeVisible();
  await page.goto('http://127.0.0.1:8765/contact.html');
  const form = page.locator('form.letter-form');
  await expect(form).toHaveAttribute('action', 'mailto:hello@crownsmere.com');
  await expect(form.locator('.step')).toHaveCount(3);
  await expect(form.locator('button[type="submit"]')).toBeVisible();
  await ctx.close();
});

test('search engines: titles, descriptions, canonical addresses, languages, structured data and links', async ({page, request}) => {
  const titles = new Set(), descriptions = new Set();
  for (const [url] of pages) {
    await page.goto(url);
    const canonical = 'https://crownsmere.com' + url;
    const title = await page.title();
    const description = await page.locator('meta[name="description"]').getAttribute('content');
    // Short enough not to be cut off in results (Arabic script is denser, so its page is allowed more).
    expect(title.length, url).toBeLessThanOrEqual(url === '/students-ar.html' ? 75 : 63);
    expect(description.length, url).toBeGreaterThanOrEqual(100);
    expect(description.length, url).toBeLessThanOrEqual(160);
    expect(titles.has(title) || descriptions.has(description), url + ' repeats another page').toBe(false);
    titles.add(title); descriptions.add(description);
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', canonical);
    await expect(page.locator('html')).toHaveAttribute('lang', url === '/students-ar.html' ? 'ar' : 'en-GB');
    await expect(page.locator('h1')).toHaveCount(1);
    // The home page is linked by its canonical address, never as index.html.
    expect(await page.locator('a[href="index.html"]').count(), url).toBe(0);
    // Every service, and the Arabic page, is one step away from every page.
    for (const href of ['properties.html', 'services.html', 'buy.html', 'sell.html', 'rent.html', 'invest.html', 'advisory.html', 'students-ar.html']) {
      await expect(page.locator('.ft-nav a[href="' + href + '"]'), url + ' footer ' + href).toHaveCount(1);
    }
    // One connected description: the page belongs to the website, which belongs to the business.
    const ld = JSON.parse(await page.locator('script[type="application/ld+json"]').textContent());
    const ids = new Set(ld.map(x => x['@id']).filter(Boolean));
    const webpage = ld.find(x => x['@id'] === canonical + '#webpage');
    expect(webpage, url).toBeTruthy();
    expect(webpage.isPartOf['@id']).toBe('https://crownsmere.com/#website');
    expect(ids.has('https://crownsmere.com/#website') && ids.has('https://crownsmere.com/#business'), url).toBe(true);
    if (webpage.breadcrumb) expect(ids.has(webpage.breadcrumb['@id']), url).toBe(true);
  }
  await page.goto('/');
  const site = JSON.parse(await page.locator('script[type="application/ld+json"]').textContent()).find(x => x['@type'] === 'WebSite');
  expect(site.name).toBe('Crownsmere Estate');
  expect(site.alternateName).toContain('Crownsmere');
  await expect(page.locator('link[rel="icon"][sizes="96x96"]')).toHaveAttribute('href', 'assets/img/favicon-96.png');
  const sitemap = await (await request.get('/sitemap.xml')).text();
  for (const [url] of pages) expect(sitemap).toContain('<loc>https://crownsmere.com' + url + '</loc>');
  expect(sitemap).not.toContain('<priority>');
  expect(await (await request.get('/robots.txt')).text()).toContain('Sitemap: https://crownsmere.com/sitemap.xml');
  expect((await request.get('/favicon.ico')).status()).toBe(200);
  // The IndexNow key file holds the key it is named after.
  expect(await (await request.get('/b75e961dc2682efd3fe5ff7efb9468f3.txt')).text()).toBe('b75e961dc2682efd3fe5ff7efb9468f3');
});

test('wording stays accurate: drafts are not called sent, consent and privacy text intact', async ({page}) => {
  await page.goto('/students.html');
  expect(await page.locator('main').innerText()).not.toContain('Your enquiry has been sent.');
  await page.goto('/students-ar.html');
  expect(await page.locator('main').innerHTML()).not.toContain('تم إرسال طلبك.');
  await page.goto('/contact.html');
  const contact = await page.locator('main').textContent();
  expect(contact).not.toContain('never shared');
  expect(contact).toContain('further agreement');
  await page.goto('/privacy.html');
  const privacy = await page.locator('main').innerText();
  expect(privacy).toContain('if enabled');
  expect(privacy).not.toContain('OpenStreetMap');
});


test('properties: no unapproved inventory is exposed, and Crownsmere stays the contact', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/properties.html');
  await expect(page.locator('h1')).toContainText('London homes');
  await expect(page.locator('.property-grid .property-card')).toHaveCount(0);
  await expect(page.locator('.property-empty')).toBeVisible();
  await expect(page.locator('.property-filters select')).toHaveCount(0);
  await expect(page.locator('.property-empty-image img')).toBeVisible();
  await expect(page.locator('.property-empty')).toContainText('public collection is being prepared');
  await expect(page.locator('.hd-nav a[href="properties.html"]')).toHaveAttribute('aria-current', 'page');
  await expect(page.locator('.tabbar a[href="properties.html"]')).toHaveAttribute('aria-current', 'page');
  await expect(page.locator('a[href="contact.html"]').first()).toHaveCount(1);
  await expect(page.locator('script[src="assets/property.js"]')).toHaveCount(1);
  expect(await page.locator('main').innerText()).not.toContain('Example listing');
});

test('no page or script names a former consultant, and every enquiry address is hello@', async ({request}) => {
  // The site names no individual. A former consultant's names are checked by their SHA-256 fingerprints
  // (Latin and Arabic spellings), so the names themselves are not kept in this repository.
  const crypto = require('crypto');
  const former = new Set(['4994703b76d12bbd6d5f7d5dde8a3dc39016a53869e2124fbd6a5b1bfd77671c',
    '20bbcc24b6882338607e7dd2afb725cfacb46b03ee06688c02f5fb03ccdb84ec',
    'c5e5fff3359cd1e11a270c923f6bec4b0bec623d4aa782b5bd68bc1ce375180e']);
  const named = text => [...new Set(text.toLowerCase().match(/[a-z]+|[\u0600-\u06FF]+/g) || [])]
    .filter(w => former.has(crypto.createHash('sha256').update(w).digest('hex')));
  const files = ['/', '/properties.html', '/services.html', '/buy.html', '/sell.html', '/rent.html', '/invest.html',
    '/advisory.html', '/about.html', '/students.html', '/students-ar.html', '/contact.html', '/privacy.html', '/404.html',
    '/assets/main.js', '/assets/student.js', '/assets/property.js'];
  for (const f of files) {
    const text = await (await request.get(f)).text();
    expect(named(text).length, f + ' names a former consultant').toBe(0);
    const addresses = [...new Set(text.match(/[\w.+-]+@crownsmere\.com/g) || [])];
    expect(addresses.filter(a => a !== 'hello@crownsmere.com'), f).toEqual([]);
  }
});

test('contact details: the business number and Traveluxe London on every page and in the structured data', async ({page}) => {
  for (const [url] of pages) {
    await page.goto(url);
    await expect(page.locator('.ft a[href="tel:+447404567902"]'), url).toHaveText('+44 7404 567902');
    await expect(page.locator('.ft-legal a[href="https://traveluxelondon.com"]'), url).toHaveText('Traveluxe London');
  }
  await page.goto('/contact.html');
  await expect(page.locator('.contact-list a[href="tel:+447404567902"]')).toBeVisible();
  const org = JSON.parse(await page.locator('script[type="application/ld+json"]').textContent()).find(x => x['@type'] === 'RealEstateAgent');
  expect(org.telephone).toBe('+447404567902');
  expect(org.parentOrganization).toEqual({'@type': 'Organization', name: 'Traveluxe London', url: 'https://traveluxelondon.com'});
});

test('link previews: every page shares the same 1200 x 630 picture, described, and the file matches', async ({page, request}) => {
  let image;
  for (const [url] of pages) {
    await page.goto(url);
    const og = await page.locator('meta[property="og:image"]').getAttribute('content');
    // A versioned address, so WhatsApp, LinkedIn and Facebook fetch the picture again when it changes.
    expect(og, url).toMatch(/^https:\/\/crownsmere\.com\/assets\/img\/og-image\.jpg\?v=\d{4}-\d{2}-\d{2}$/);
    expect(og, url + ' shares a different picture').toBe(image ?? og);
    image = og;
    await expect(page.locator('meta[name="twitter:image"]'), url).toHaveAttribute('content', og);
    await expect(page.locator('meta[property="og:image:width"]'), url).toHaveAttribute('content', '1200');
    await expect(page.locator('meta[property="og:image:height"]'), url).toHaveAttribute('content', '630');
    for (const alt of ['meta[property="og:image:alt"]', 'meta[name="twitter:image:alt"]']) {
      await expect(page.locator(alt), url).toHaveAttribute('content', /^Crownsmere Estate, part of Traveluxe London: /);
    }
  }
  const {pathname, search} = new URL(image);
  const response = await request.get(pathname + search);
  expect(response.status()).toBe(200);
  const jpeg = await response.body();
  // Kept small: WhatsApp has been seen to drop previews whose picture is over about 300 KB.
  expect(jpeg.length).toBeLessThan(300 * 1024);
  expect(jpeg.readUInt16BE(0), 'a JPEG file').toBe(0xffd8);
  // The frame header (SOF0-SOF15, other than DHT, JPG and DAC) holds the picture's height and width.
  let size;
  for (let i = 2; i + 9 < jpeg.length && !size; i += 2 + jpeg.readUInt16BE(i + 2)) {
    const marker = jpeg[i + 1];
    if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) size = [jpeg.readUInt16BE(i + 7), jpeg.readUInt16BE(i + 5)];
  }
  expect(size).toEqual([1200, 630]);
});
