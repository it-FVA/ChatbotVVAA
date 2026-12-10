// Mide el CLS bajando por la página de a pantallas hasta el pie, con pausas, y registra cada salto
// con su valor, el momento, la posición de scroll en ese momento y los elementos que se mueven.
// Uso: node cls-scroll.mjs <url> <ancho> <alto> <perfil: home|none> <corridas> [mouse]
//   "mouse": además mueve el cursor sobre vínculos, imágenes y botones en cada pantalla (hovers).
// Chrome en frío (contexto limpio, sin caché), red 4 Mbps/60 ms con el perfil "home".
import puppeteer from 'puppeteer-core';

const [,, url, w, h, profile = 'home', runs = '1', mode = ''] = process.argv;
const PROFILES = {
  none: null,
  home: { download: 4 * 1024 * 1024 / 8, upload: 1 * 1024 * 1024 / 8, latency: 60 },
};
const INIT = `
(() => {
  window.__s = { shifts: [], t0: performance.now(), phase: 'carga' };
  const d = n => n ? (n.nodeName + (n.id ? '#' + n.id : '') + (typeof n.className === 'string' && n.className ? '.' + n.className.trim().split(/\\s+/).slice(0,3).join('.') : '')) : null;
  const rr = r => [r.x, r.y, r.width, r.height].map(Math.round);
  try {
    new PerformanceObserver(l => { for (const e of l.getEntries()) {
      window.__s.shifts.push({ t: Math.round(e.startTime), v: +e.value.toFixed(4), inp: e.hadRecentInput, phase: window.__s.phase, scrollY: Math.round(window.scrollY),
        docH: document.documentElement.scrollHeight,
        src: e.sources.map(s => ({ n: d(s.node), p: rr(s.previousRect), c: rr(s.currentRect), tag: s.node && s.node.nodeName, img: s.node && s.node.nodeName === 'IMG' ? (s.node.getAttribute('src') || '').split('/').pop().slice(0, 40) : undefined })) });
    } }).observe({ type: 'layout-shift', buffered: true });
  } catch (e) { window.__s.err = String(e); }
})();
`;

const sleep = ms => new Promise(r => setTimeout(r, ms));
const browser = await puppeteer.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless: 'new',
  args: ['--no-first-run', '--disable-extensions', `--window-size=${w},${h}`],
});
const results = [];
for (let i = 0; i < Number(runs); i++) {
  const ctx = await browser.createBrowserContext();
  const page = await ctx.newPage();
  await page.setViewport({ width: Number(w), height: Number(h), deviceScaleFactor: 1 });
  const client = await page.createCDPSession();
  await client.send('Network.enable');
  await client.send('Network.setCacheDisabled', { cacheDisabled: true });
  const p = PROFILES[profile];
  if (p) await client.send('Network.emulateNetworkConditions', { offline: false, downloadThroughput: p.download, uploadThroughput: p.upload, latency: p.latency });
  await page.evaluateOnNewDocument(INIT);
  await page.goto(url, { waitUntil: 'load', timeout: 120000 }).catch(e => console.error('goto', e.message));
  await sleep(5000); // asienta la carga: lo que salte acá es "carga"
  await page.evaluate(() => { window.__s.phase = 'scroll'; });
  const steps = [];
  let lastH = 0, stable = 0;
  for (let k = 0; k < 80; k++) {
    const info = await page.evaluate(() => ({ y: Math.round(window.scrollY), ih: window.innerHeight, H: document.documentElement.scrollHeight }));
    const atBottom = info.y + info.ih >= info.H - 2;
    steps.push({ k, y: info.y, H: info.H });
    if (atBottom) { if (info.H === lastH) stable++; else stable = 0; if (stable >= 2) break; }
    lastH = info.H;
    if (mode === 'mouse') {
      const pts = await page.evaluate(() => {
        const sel = 'a, img, button, .elementor-button, .elementor-widget-image, input, [role=button]';
        const out = [];
        for (const el of document.querySelectorAll(sel)) {
          const r = el.getBoundingClientRect();
          if (r.width > 8 && r.height > 8 && r.top >= 0 && r.bottom <= window.innerHeight && r.left >= 0 && r.right <= window.innerWidth) out.push([Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)]);
          if (out.length >= 12) break;
        }
        return out;
      });
      for (const [x, y] of pts) { await page.mouse.move(x, y, { steps: 6 }); await sleep(120); }
    }
    if (!atBottom) await page.mouse.wheel({ deltaY: Math.round(info.ih * 0.85) });
    await sleep(1000 + (k % 2) * 800); // pausas de 1 a 1,8 s
  }
  await sleep(3000); // pausa al pie
  const data = await page.evaluate(() => ({ ...window.__s, H: document.documentElement.scrollHeight }));
  const real = data.shifts.filter(s => !s.inp);
  const total = real.reduce((a, s) => a + s.v, 0);
  let best = 0, cur = 0, start = 0, last = 0;
  for (const s of real) {
    if (cur > 0 && (s.t - last > 1000 || s.t - start > 5000)) cur = 0;
    if (cur === 0) start = s.t;
    cur += s.v; last = s.t; best = Math.max(best, cur);
  }
  const sumPhase = ph => +real.filter(s => s.phase === ph).reduce((a, s) => a + s.v, 0).toFixed(4);
  results.push({ run: i + 1, cls: +best.toFixed(4), total: +total.toFixed(4), carga: sumPhase('carga'), scroll: sumPhase('scroll'), n: real.length, H: data.H, pasos: steps.length, shifts: real });
  await ctx.close();
}
await browser.close();
console.log(JSON.stringify({ url, w, h, profile, mode, results }, null, 1));
