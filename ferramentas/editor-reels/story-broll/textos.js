// Camadas de texto do Story "A máquina de renovar a autoestima" (1080x1920, PNG transparente).
// Zona segura: x 90 a 900, y 260 a 1450. Uma camada por vez. Entrada com pop (6 quadros).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const F = '/home/user/agencia/ferramentas/editor-reels/fontes/';
const CSS = fs.readFileSync(F + 'anton-embedded.css', 'utf8') + fs.readFileSync(F + 'fonts-embedded.css', 'utf8');
const OUT = path.join(__dirname, 'ov');
const C = { black: '#0D0D0D', red: '#ED2936', off: '#F7F1EC' };
const S = [
  { id: 's1', kind: 'giant', cy: 1250, max: 150, lines: [['A MÁQUINA DE', 'off'], ['RENOVAR A', 'off'], ['AUTOESTIMA', 'red']] },
  { id: 's2', kind: 'box', top: 1470, lines: ['A TODO VAPOR.'] },
  { id: 's3', kind: 'giant', cy: 1250, max: 160, lines: [['ESTAMOS', 'off'], ['ESPERANDO', 'off'], ['VOCÊ.', 'red']] },
];
const ANIM = [[0.80, 0], [0.93, 0.6], [1.05, 1], [1.02, 1], [1.0, 1], [1.0, 1]];
const html = (s) => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
#blk{position:absolute;left:180px;width:720px;display:flex;flex-direction:column;align-items:center;transform-origin:50% 50%}
.g{font-family:'Anton',sans-serif;line-height:.98;white-space:nowrap;text-shadow:0 6px 28px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.5)}
.box{background:${C.red};color:${C.off};font-family:'Anton',sans-serif;font-size:78px;line-height:1.06;padding:16px 30px 14px;text-align:center;white-space:nowrap}
.sub{margin-top:14px;background:${C.black};color:${C.off};font-family:'Archivo',sans-serif;font-weight:800;font-size:40px;letter-spacing:2px;padding:10px 22px}
</style></head><body><div id="blk">${s.kind === 'giant'
    ? s.lines.map(([t, c]) => `<div class="g" style="color:${c === 'red' ? C.red : C.off}">${t}</div>`).join('')
    : `<div class="box">${s.lines.join('<br>')}</div>${s.sub ? `<div class="sub">${s.sub}</div>` : ''}`}</div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const info = {};
  for (const s of S) {
    await p.setContent(html(s), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    const r = await p.evaluate((s) => {
      const blk = document.getElementById('blk');
      if (s.kind === 'giant') {
        // cada linha do maior tamanho que cabe em 790 px (teto 230 px)
        for (const el of blk.querySelectorAll('.g')) {
          let fs = s.max || 230; el.style.fontSize = fs + 'px';
          while (el.scrollWidth > 720 && fs > 60) { fs -= 2; el.style.fontSize = fs + 'px'; }
        }
        const h = blk.getBoundingClientRect().height;
        blk.style.top = (s.cy - h / 2) + 'px';
      } else {
        const box = blk.querySelector('.box'); let fs = 78;
        while (box.getBoundingClientRect().width > 720 && fs > 40) { fs -= 2; box.style.fontSize = fs + 'px'; }
        if (s.lines.length === 1 && s.lines[0].length < 16) { fs = 104; box.style.fontSize = fs + 'px'; while (box.getBoundingClientRect().width > 720 && fs > 40) { fs -= 2; box.style.fontSize = fs + 'px'; } }
        blk.style.top = s.top + 'px';
      }
      const rr = blk.getBoundingClientRect();
      const kids = [...blk.children].map((k) => { const q = k.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.top), Math.round(q.right), Math.round(q.bottom)]; });
      return { y0: Math.round(rr.top), y1: Math.round(rr.bottom), kids };
    }, s);
    info[s.id] = r;
    for (let k = 0; k < ANIM.length; k++) {
      const [sc, op] = ANIM[k];
      await p.evaluate(([sc, op]) => { const blk = document.getElementById('blk'); blk.style.transform = `scale(${sc})`; blk.style.opacity = op; }, [sc, op]);
      await p.screenshot({ path: path.join(OUT, `${s.id}_${k}.png`), omitBackground: true });
    }
  }
  fs.writeFileSync(path.join(OUT, 'info.json'), JSON.stringify(info, null, 1));
  console.log(JSON.stringify(info));
  await b.close();
})();
