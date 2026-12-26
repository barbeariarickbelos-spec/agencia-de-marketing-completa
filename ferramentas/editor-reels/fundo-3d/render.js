// Renderiza um cenário quadro a quadro (servidor local na porta 8765). node render.js cenaA 300 dirsaida
const { chromium } = require('playwright'); const fs = require('fs');
const [cena, N, out] = [process.argv[2], +process.argv[3], process.argv[4]]; fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 720, height: 1280 } });
  p.on('console', (m) => console.log('[pág]', m.text())); p.on('pageerror', (e) => console.log('[erro]', e.message));
  await p.goto(`http://127.0.0.1:8765/${cena}.html`); await p.waitForFunction(() => window.pronto === true, null, { timeout: 60000 });
  const t0 = Date.now();
  for (let n = 0; n < N; n++) {
    await p.evaluate((t) => window.quadro(t), n / 30);
    await p.screenshot({ path: `${out}/${String(n).padStart(4, '0')}.png` });
    if (n % 60 === 0) console.log(cena, n, ((Date.now() - t0) / (n + 1) / 1000).toFixed(2) + 's/quadro');
  }
  await b.close();
})();
