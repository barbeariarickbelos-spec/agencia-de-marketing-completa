const { chromium } = require('playwright');
const fs = require('fs');
const F = '/home/user/agencia/ferramentas/editor-reels/fontes/';
const CSS = fs.readFileSync(F + 'anton-embedded.css', 'utf8') + fs.readFileSync(F + 'fonts-embedded.css', 'utf8');
const OUT = '/home/user/agencia/editados/';
const OFF = '#F7F1EC', RED = '#ED2936';
const grad = 'linear-gradient(180deg,rgba(13,13,13,0) 42%,rgba(13,13,13,.6) 60%,rgba(13,13,13,.88) 80%,rgba(13,13,13,.9) 100%)';
const OP = [
  { n: 'A', img: 'fundo_A.png', top: 980, sh: grad, lines: [['NA SUA BARBEARIA', OFF], ['TEM PADRÃO OU', OFF], ['CADA UM FAZ', RED], ['DO SEU JEITO?', RED]] },
  { n: 'B', img: 'fundo_B.png', top: 1110, sh: grad, lines: [['GESTÃO É', OFF], ['CULTURA', OFF], ['E PADRÃO.', RED]] },
  { n: 'C', img: 'fundo_C.png', top: 1290, sh: grad, lines: [['SUA BARBEARIA', OFF], ['TEM PADRÃO?', RED]] },
];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const o of OP) {
    const bg = o.img ? `url(data:image/png;base64,${fs.readFileSync(__dirname + '/' + o.img).toString('base64')}) center/cover` : '#0D0D0D';
    const band = o.band ? `<div style="position:absolute;left:0;right:0;top:800px;height:320px;background:#0D0D0D"></div>` : '';
    const top = o.band ? 812 : o.top;
    await p.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${CSS}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#0D0D0D}
.bg{position:absolute;inset:0;background:${bg}}.sh{position:absolute;inset:0;background:${o.sh}}
.t{position:absolute;left:180px;width:720px;top:${top}px;display:flex;flex-direction:column;align-items:center;font-family:'Anton',sans-serif;line-height:.98;text-shadow:0 6px 28px rgba(0,0,0,.5)}
.t div.l{white-space:nowrap}.sub{margin-top:40px;font-family:'Geist',sans-serif;font-weight:500;font-size:38px;color:#A39D97;text-align:center;line-height:1.3;text-shadow:none;white-space:normal;width:600px}
</style></head><body><div class="bg"></div><div class="sh"></div>${band}
<div class="t">${o.lines.map(([t, c]) => `<div class="l" style="color:${c}">${t}</div>`).join('')}${o.sub ? `<div class="sub">${o.sub}</div>` : ''}</div></body></html>`, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    const r = await p.evaluate((mx) => [...document.querySelectorAll('.t div.l')].map((el) => { let fs = mx; el.style.fontSize = fs + 'px';
      while (el.scrollWidth > 720) { fs -= 2; el.style.fontSize = fs + 'px'; } const q = el.getBoundingClientRect(); return [fs, Math.round(q.left), Math.round(q.top), Math.round(q.right), Math.round(q.bottom)]; }), o.band ? 150 : 170);
    console.log(o.n, JSON.stringify(r));
    await p.screenshot({ path: `${OUT}2026-12-19_reel_gestao-cultura-padrao_v3_capa-${o.n}.png` });
  }
  await b.close();
})();
