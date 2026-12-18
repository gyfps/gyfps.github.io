// Crawls a site and records layout problems at several desktop widths, with full-page screenshots.
// Usage: node watch/shots.mjs https://gib.work [maxPages]
import { chromium } from 'playwright';
import { mkdir, writeFile } from 'node:fs/promises';

const start = new URL(process.argv[2]);
const MAX = Number(process.argv[3] || 25);
const WIDTHS = [1920, 1440, 1280, 1024];
await mkdir('shots', { recursive: true });

const browser = await chromium.launch();
const queue = [start.href];
const seen = new Set();
const report = [];

async function audit(page) {
  return page.evaluate(() => {
    const out = [];
    const vw = document.documentElement.clientWidth;
    if (document.documentElement.scrollWidth > vw + 1) out.push({ kind: 'page-overflow-x', detail: `scrollWidth ${document.documentElement.scrollWidth} > ${vw}` });
    const label = (el) => {
      const t = (el.innerText || el.getAttribute('aria-label') || el.alt || '').trim().replace(/\s+/g, ' ').slice(0, 60);
      return `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''}${t ? ' "' + t + '"' : ''}`;
    };
    const vis = (el) => { const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05 && r.width > 2 && r.height > 2; };
    const all = [...document.querySelectorAll('body *')].filter(vis);
    for (const el of all) {
      const r = el.getBoundingClientRect();
      if (r.right > vw + 2 && getComputedStyle(el).position !== 'fixed') out.push({ kind: 'element-past-right-edge', detail: `${label(el)} right=${Math.round(r.right)}`, y: Math.round(r.top + scrollY) });
      const s = getComputedStyle(el);
      const leaf = el.children.length === 0 && (el.innerText || '').trim().length > 0;
      if (leaf && (el.scrollWidth > el.clientWidth + 2) && (s.overflow === 'hidden' || s.overflowX === 'hidden') && s.textOverflow !== 'ellipsis')
        out.push({ kind: 'text-clipped', detail: `${label(el)} ${el.scrollWidth}>${el.clientWidth}`, y: Math.round(r.top + scrollY) });
      if (el.tagName === 'IMG' && el.complete && el.naturalWidth === 0) out.push({ kind: 'broken-image', detail: el.currentSrc || el.src, y: Math.round(r.top + scrollY) });
    }
    // overlapping interactive elements
    const inter = all.filter((e) => e.matches('a,button,input,select,textarea,[role=button]'));
    for (let i = 0; i < inter.length; i++) for (let j = i + 1; j < inter.length; j++) {
      const a = inter[i], b = inter[j];
      if (a.contains(b) || b.contains(a)) continue;
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      const ox = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), oy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
      if (ox > 4 && oy > 4) out.push({ kind: 'overlap', detail: `${label(a)} ⟂ ${label(b)}`, y: Math.round(ra.top + scrollY) });
    }
    return out.slice(0, 80);
  });
}

while (queue.length && seen.size < MAX) {
  const url = queue.shift();
  if (seen.has(url)) continue;
  seen.add(url);
  for (const w of WIDTHS) {
    const page = await browser.newPage({ viewport: { width: w, height: 900 } });
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message.slice(0, 200)));
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
    try {
      await page.goto(url, { waitUntil: 'networkidle', timeout: 45_000 });
      await page.waitForTimeout(2500);
      const issues = await audit(page);
      const name = `${seen.size.toString().padStart(2, '0')}-${w}.jpg`;
      await page.screenshot({ path: `shots/${name}`, fullPage: true, type: 'jpeg', quality: 70 });
      report.push({ url, width: w, shot: name, title: await page.title(), issues, errors: errors.slice(0, 10) });
      if (w === WIDTHS[0]) {
        const links = await page.$$eval('a[href]', (as) => as.map((a) => a.href));
        for (const l of links) { try { const u = new URL(l); u.hash = ''; if (u.host === start.host && !seen.has(u.href) && !queue.includes(u.href)) queue.push(u.href); } catch {} }
      }
    } catch (e) {
      report.push({ url, width: w, error: e.message.slice(0, 200) });
    }
    await page.close();
  }
  console.log('done', url);
}
await writeFile('shots/report.json', JSON.stringify(report, null, 1));
await browser.close();
