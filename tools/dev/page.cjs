// The browser page, opened and played for a moment. First: (cd build/page && python3 -m http.server 4180)
// node tools/dev/page.cjs, and again with PHONE=1. Good is "second half in: true" and "no errors". Pictures go to shots/.
const { chromium } = require('playwright');
(async () => {
  const phone = process.env.PHONE, n = phone ? 'phone' : 'desk', W = phone ? 844 : 1280, H = phone ? 390 : 720;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await (await b.newContext(phone ? { viewport: { width: W, height: H }, hasTouch: true, isMobile: true } : { viewport: { width: W, height: H } })).newPage();
  const log = []; let i = 0;
  p.on('console', m => { const t = m.text(); if (/second half/.test(t)) console.log(n, t); if (/error/i.test(m.type())) log.push(t.slice(0, 200)); });
  p.on('pageerror', e => log.push('PAGE ' + e.message));
  const s = H / 360, ox = (W - 640 * s) / 2, shot = () => p.screenshot({ path: `shots/page-${n}-${i++}.png` });
  const tap = async (x, y, w) => { phone ? await p.touchscreen.tap(ox + x * s, y * s) : await p.mouse.click(ox + x * s, y * s); await p.waitForTimeout(w); };
  await p.goto('http://localhost:4180/'); await p.waitForFunction(() => !document.getElementById('load'), null, { timeout: 60000 }); await p.waitForTimeout(3500); await shot();
  await tap(110, 328, 1500); await shot();   // the first button: New run, when nothing has been saved
  await tap(540, 217, 6000); await shot();   // Begin
  if (!phone) for (let k = 0; k < 6; k++) { await p.keyboard.press('j'); await p.waitForTimeout(260); }
  await shot(); console.log(n, log.length ? log.slice(0, 5) : 'no errors'); await b.close();
})().catch(e => { console.log('FAIL', e.message.slice(0, 300)); process.exit(1); });
