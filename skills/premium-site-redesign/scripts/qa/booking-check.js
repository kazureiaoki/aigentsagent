// Fill the booking form on a car page, submit, and list where the request goes.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  const reqs = []; p.on('request', r => { if (!r.url().includes('localhost')) reqs.push(r.method()+' '+r.url().slice(0,120)); });
  ctx.on('page', np => reqs.push('NEW PAGE ' + np.url()));
  await p.goto('http://localhost:8765/car/index.html?c=medium', { waitUntil: 'networkidle' });
  await p.waitForTimeout(1000);
  const f = p.locator('input[placeholder="Your name"]');
  await f.scrollIntoViewIfNeeded(); await p.waitForTimeout(800);
  await p.screenshot({ path: 'bk2.png' });
  console.log(await p.evaluate(() => { const fm=document.querySelector('input[placeholder="Your name"]').closest('form, section, div.booking') ; return fm ? fm.innerText.slice(0,1200) : ''; }));
  await f.fill('Test'); await p.locator('input[type=tel]').fill('600000000'); await p.locator('input[type=email]').fill('t@example.com');
  const btn = p.locator('form button[type=submit], form button').last();
  console.log('BTN', await btn.innerText().catch(()=>'?'));
  await btn.click().catch(e=>console.log('click err', e.message.slice(0,100)));
  await p.waitForTimeout(2500);
  await p.screenshot({ path: 'bk3.png' });
  console.log(reqs.join('\n'));
  await b.close();
})();
