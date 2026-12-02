// Draws the link-preview image (assets/img/og-image.jpg, 1200 x 630) that WhatsApp, LinkedIn, Facebook,
// iMessage and X show when someone shares a crownsmere.com page. It uses the site's own fonts, colours,
// monogram and townhouse photograph, so it stays in step with the website; change the wording below and
// run it again:   PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers node tools/share-image.cjs
// (or set CHROMIUM_PATH to a Chromium to use instead of Playwright's own download).
// After changing the picture, raise SHARE_IMAGE_VERSION in tools/build.py so link previews fetch it again.
const fs = require('fs');
const path = require('path');
const { chromium } = require('@playwright/test');

const ROOT = path.join(__dirname, '..');
const OUT = path.join(ROOT, 'assets', 'img', 'og-image.jpg');
const data = (file, type) => `data:${type};base64,${fs.readFileSync(path.join(ROOT, file)).toString('base64')}`;
const font = (family, file, style) =>
  `@font-face{font-family:"${family}";font-style:${style};font-weight:300 500;src:url(${data(file, 'font/woff2')}) format("woff2")}`;

// The words on the image: the brand, the home page's opening line, what the firm is, and its group.
const TEXT = {
  line1: 'London property,',
  line2: 'with distinction.',
  service: 'Private property consultancy · Prime London',
  group: 'Part of Traveluxe London'
};

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
${font('Cinzel', 'assets/fonts/cinzel.woff2', 'normal')}
${font('Cormorant Garamond', 'assets/fonts/cormorant-garamond.woff2', 'normal')}
${font('Cormorant Garamond', 'assets/fonts/cormorant-garamond-italic.woff2', 'italic')}
*{box-sizing:border-box;margin:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{display:grid;grid-template-columns:640px 560px;background:#faf7f1;color:#0e1b2e}
.panel{position:relative;padding:62px 80px 0;white-space:nowrap;background:radial-gradient(120% 90% at 30% 35%,#fffdf9 0%,#faf7f1 55%,#f2ebdf 100%)}
.panel::before{content:"";position:absolute;inset:14px;border:1px solid rgba(176,141,87,.55);pointer-events:none}
.mono{display:block;width:96px;height:auto;filter:drop-shadow(0 6px 10px rgba(128,97,47,.18))}
.word{margin-top:34px;font:500 46px/1 "Cinzel",serif;letter-spacing:.045em}
.estate{margin-top:12px;font:500 18px/1 "Cinzel",serif;letter-spacing:.14em;color:#80612f}
.rule{width:220px;height:1px;margin:26px 0 30px;background:#b08d57}
.tag{font:400 50px/1.04 "Cormorant Garamond",serif;letter-spacing:-.005em}
.tag em{display:block;font-style:italic;color:#80612f}
.service{margin-top:28px;font:500 14px/1 "Cinzel",serif;letter-spacing:.1em;text-transform:uppercase;color:#4a5263}
.group{margin-top:12px;font:italic 400 21px/1 "Cormorant Garamond",serif;color:#80612f}
.photo{position:relative;border-left:1px solid rgba(176,141,87,.7);background:url(${data('assets/img/townhouse.jpg', 'image/jpeg')}) 82% 50%/cover no-repeat}
</style></head><body>
<div class="panel">
  <img class="mono" src="${data('assets/img/monogram.png', 'image/png')}" alt="">
  <p class="word">CROWNSMERE</p>
  <p class="estate">ESTATE</p>
  <div class="rule"></div>
  <p class="tag">${TEXT.line1}<em>${TEXT.line2}</em></p>
  <p class="service">${TEXT.service}</p>
  <p class="group">${TEXT.group}</p>
</div>
<div class="photo"></div>
</body></html>`;

(async () => {
  const browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  // Every line must sit inside the gold frame, with the same 80px margin on the right as on the left.
  const overflow = await page.evaluate(() => [...document.querySelectorAll('.panel > *')].filter((el) => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const box = range.getBoundingClientRect();
    return box.right > 560 || box.bottom > 600;
  }).map((el) => el.className));
  if (overflow.length) throw new Error('Text runs outside the frame: ' + overflow.join(', '));
  if (await page.evaluate(() => [...document.fonts].some((f) => f.status !== 'loaded'))) throw new Error('A font did not load');
  await page.screenshot({ path: OUT, type: 'jpeg', quality: 86 });
  await browser.close();
  console.log('Drew ' + path.relative(ROOT, OUT));
})().catch((err) => { console.error(err); process.exit(1); });
