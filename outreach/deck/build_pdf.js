// Rebuild outreach/Aerimune-pitch-deck.pdf from the slide files in this folder.
// Usage (from the repo root): node outreach/deck/build_pdf.js
// Needs Node and Playwright with Chromium (npm i playwright && npx playwright install chromium).
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const here = __dirname;
const deck = JSON.parse(fs.readFileSync(path.join(here, 'deck.json'), 'utf8'));
const css = fs.readFileSync(path.join(here, 'deck.css'), 'utf8');

// Speaker notes live in <aside>; they go in talk-track.md, not on the slides.
const slides = deck.order.map((id) => {
  const html = fs.readFileSync(path.join(here, 'slides', `${id}.html`), 'utf8')
    .replace(/<aside>[\s\S]*?<\/aside>/g, '');
  return `<div class="page">${html}</div>`;
}).join('');

const fonts = Object.values(deck.faces)
  .map((f) => `<link rel="stylesheet" href="${f.href}">`).join('');

const page = `<!DOCTYPE html><html><head><meta charset="utf-8">${fonts}<style>
@page{size:1920px 1080px;margin:0}
html,body{margin:0;padding:0}
.page{width:1920px;height:1080px;overflow:hidden;position:relative;break-after:page}
.page>section{width:1920px;height:1080px;position:relative}
${css}
.rise{animation:none!important;opacity:1!important;transform:none!important}
</style></head><body>${slides}</body></html>`;

(async () => {
  const browser = await chromium.launch();
  const tab = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await tab.setContent(page, { waitUntil: 'networkidle' });
  await tab.evaluate(() => document.fonts.ready);
  const out = path.join(here, '..', 'Aerimune-pitch-deck.pdf');
  await tab.pdf({ path: out, width: '1920px', height: '1080px', printBackground: true, preferCSSPageSize: true });
  await browser.close();
  console.log('wrote', out);
})();
