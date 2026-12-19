// Screenshots of a page scrolled one viewport at a time + JS errors.
// usage: node shots.js 'park/index.html' tag [startY]   (site served on localhost:8765)
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const vw = +(process.env.VW || 1440), vh = +(process.env.VH || 900);
  const p = await b.newPage({ viewport: { width: vw, height: vh } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const out = (process.env.OUT || 'shots') + '/';
  require('fs').mkdirSync(out, { recursive: true });
  const u = process.argv[2] || '', tag = process.argv[3] || 'x', from = +(process.argv[4] || 0);
  await p.goto('http://localhost:8765/' + u, { waitUntil: 'networkidle' });
  await p.waitForTimeout(1200);
  const h = await p.evaluate(() => document.documentElement.scrollHeight);
  let i = 0;
  for (let y = from; y < h && i < 16; y += vh, i++) {
    await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(700);
    await p.screenshot({ path: `${out}${tag}_${String(i).padStart(2, '0')}.png` });
  }
  console.log(u, 'height', h, 'shots', i, 'errors', JSON.stringify(errs));
  await b.close();
})();
