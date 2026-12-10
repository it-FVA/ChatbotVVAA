import puppeteer from 'puppeteer-core';
import os from 'os';
import path from 'path';
import fs from 'fs';

const [,, url, w, h, profile, runs = '1', extra = '', variant = 'A'] = process.argv;
const PROFILES = {
  none: null,
  slow3g: { download: 500 * 1024 / 8, upload: 50 * 1024 / 8, latency: 400 },
  // aprox. "Fast 3G/4G lento" y una conexión doméstica regular
  home: { download: 4 * 1024 * 1024 / 8, upload: 1 * 1024 * 1024 / 8, latency: 60 },     // 4 Mbps, 60 ms
  slow4g: { download: 1.6 * 1024 * 1024 / 8, upload: 0.75 * 1024 * 1024 / 8, latency: 150 }, // 1.6 Mbps, 150 ms (Lighthouse "slow 4G")
};
const INIT = `
(() => {
  window.__cls = { shifts: [], paints: [], t0: performance.now() };
  const d = n => n ? (n.nodeName + (n.id ? '#' + n.id : '') + (typeof n.className === 'string' && n.className ? '.' + n.className.trim().split(/\\s+/).slice(0,3).join('.') : '')) : null;
  const rr = r => [r.x, r.y, r.width, r.height].map(Math.round);
  try {
    new PerformanceObserver(l => { for (const e of l.getEntries()) {
      window.__cls.shifts.push({ t: Math.round(e.startTime), v: +e.value.toFixed(4), inp: e.hadRecentInput,
        src: e.sources.map(s => ({ n: d(s.node), p: rr(s.previousRect), c: rr(s.currentRect) })) });
    } }).observe({ type: 'layout-shift', buffered: true });
    new PerformanceObserver(l => { for (const e of l.getEntries()) window.__cls.paints.push(e.name + ':' + Math.round(e.startTime)); }).observe({ type: 'paint', buffered: true });
  } catch (e) { window.__cls.err = String(e); }
  window.addEventListener('load', () => { window.__cls.load = Math.round(performance.now()); });
  document.addEventListener('DOMContentLoaded', () => { window.__cls.dcl = Math.round(performance.now()); });
})();
`;


const FONT_PRELOAD = '<link rel="preload" as="font" type="font/woff2" crossorigin href="https://fonts.wp.com/s/opensans/v44/memvYaGs126MiZpBA-UvWbX2vVnXBbObj2OVTS-muw.woff2">';
const FALLBACK = '<style>@font-face{font-family:"Open Sans Fallback";src:local("Arial");size-adjust:104.1%;ascent-override:102.7%;descent-override:28.1%;line-gap-override:0%}body,.page-content,.page-content *{font-family:"Open Sans","Open Sans Fallback",Arial,sans-serif}</style>';
function transform(html){
  if(variant==='B') return html.replace('<head>','<head>'+FONT_PRELOAD);
  if(variant==='C') return html.replace('</head>',FALLBACK+'</head>');
  if(variant==='D') return html.replace('<head>','<head>'+FONT_PRELOAD).replace('</head>',FALLBACK+'</head>');
  if(variant==='E') return html.replace(/display=swap/g,'display=optional');
  if(variant==='F') return html.replace(/display=swap/g,'display=optional');
  if(variant==='G') return html.replace(/display=swap/g,'display=optional').replace('<head>','<head>'+FONT_PRELOAD);
  if(variant==='H'||variant==='I'){ // CSS bloqueante (sin diferido de Boost); H además fuentes optional
    let h=html.replace(/<link data-media="all" onload="[^"]*" (rel='stylesheet'[^>]*?) media="not all" \/>/g,"<link $1 media='all' />");
    if(variant==='H') h=h.replace(/display=swap/g,'display=optional');
    return h; }
  return html;
}
const browser = await puppeteer.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless: 'new',
  args: ['--no-first-run', '--disable-extensions', `--window-size=${w},${h}`],
});
const results = [];
for (let i = 0; i < Number(runs); i++) {
  const ctx = await browser.createBrowserContext(); // contexto limpio: sin caché, sin cookies
  const page = await ctx.newPage();
  await page.setViewport({ width: Number(w), height: Number(h), deviceScaleFactor: 1 });
  const client = await page.createCDPSession();
  await client.send('Network.enable');
  await client.send('Network.setCacheDisabled', { cacheDisabled: true });
  const p = PROFILES[profile];
  if (p) await client.send('Network.emulateNetworkConditions', { offline: false, downloadThroughput: p.download, uploadThroughput: p.upload, latency: p.latency });
  await page.evaluateOnNewDocument(INIT);
  if (variant !== 'A') {
    await page.setRequestInterception(true);
    await page.setRequestInterception(true);
    page.on('request', async req => {
      if (req.url() === url && req.resourceType() === 'document') {
        const r = await fetch(url); const html = transform(await r.text());
        req.respond({ status: 200, contentType: 'text/html; charset=UTF-8', body: html });
      } else if ((variant==='F'||variant==='G'||variant==='H') && /raleway\.css/.test(req.url())) {
        const r = await fetch(req.url()); const css = (await r.text()).replace(/font-display:\s*swap/g,'font-display:optional');
        req.respond({ status: 200, contentType: 'text/css', body: css });
      } else req.continue();
    });
  }
  const t = Date.now();
  await page.goto(url, { waitUntil: 'load', timeout: 120000 }).catch(e => console.error('goto', e.message));
  await new Promise(r => setTimeout(r, 15000));
  if (!extra.includes('noscroll')) {
    const H = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < H; y += 250) { await page.mouse.wheel({ deltaY: 250 }); await new Promise(r => setTimeout(r, 200)); }
    await new Promise(r => setTimeout(r, 3000));
  }
  const data = await page.evaluate(() => {
    const c = window.__cls;
    const css = performance.getEntriesByType('resource').filter(e => /\.css/.test(e.name) || e.initiatorType === 'link').map(e => ({ u: e.name.replace(/^https?:\/\/[^/]+/, '').slice(0, 70), end: Math.round(e.responseEnd) }));
    const fonts = performance.getEntriesByType('resource').filter(e => /woff2?/.test(e.name)).map(e => ({ u: e.name.split('/').pop().slice(0, 40), end: Math.round(e.responseEnd) }));
    const tp = performance.getEntriesByType('resource').filter(e => !/viviragradecidos\.org|\.wp\.com/.test(e.name)).map(e => new URL(e.name).host);
    return { ...c, css, fonts, tpHosts: [...new Set(tp)], H: document.documentElement.scrollHeight, popup: !!document.querySelector('[id*=perfit],[class*=perfit],[class*=cookie],[id*=cookie],[class*=consent]') };
  });
  const sum = data.shifts.filter(s => !s.inp).reduce((a, s) => a + s.v, 0);
  // ventana de sesión (máx.) según la definición de CLS
  let best = 0, cur = 0, start = 0, last = 0;
  for (const s of data.shifts.filter(s => !s.inp)) {
    if (cur > 0 && (s.t - last > 1000 || s.t - start > 5000)) { cur = 0; }
    if (cur === 0) start = s.t;
    cur += s.v; last = s.t; best = Math.max(best, cur);
  }
  results.push({ run: i + 1, total: +sum.toFixed(4), cls: +best.toFixed(4), n: data.shifts.length, ...data });
  await ctx.close();
}
await browser.close();
console.log(JSON.stringify({ url, w, h, profile, results }, null, 1));
