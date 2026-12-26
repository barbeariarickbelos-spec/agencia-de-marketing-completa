// Camadas de texto (1080x1920, PNG transparente, 6 quadros de "pop") a partir do spec.json da pasta atual.
// Tipos: giant (linhas gigantes Anton), box (selo preto opcional + caixa vermelha + subtítulo preto), bolha (mensagem + caixa).
// Zona segura: x 180 a 900 (largura 720), y 260 a 1450. Uma camada por vez.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const F = '/home/user/agencia/ferramentas/editor-reels/fontes/';
const CSS = fs.readFileSync(F + 'anton-embedded.css', 'utf8') + fs.readFileSync(F + 'fonts-embedded.css', 'utf8');
const DIR = process.cwd(), OUT = path.join(DIR, 'ov'); fs.mkdirSync(OUT, { recursive: true });
const SPEC = JSON.parse(fs.readFileSync(path.join(DIR, 'spec.json'), 'utf8'));
const C = { black: '#0D0D0D', red: '#ED2936', off: '#F7F1EC' };
const ANIM = [[0.80, 0], [0.93, 0.6], [1.05, 1], [1.02, 1], [1.0, 1], [1.0, 1]];
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
function corpo(s) {
  if (s.kind === 'giant') return s.lines.map(([t, c]) => `<div class="g" style="color:${C[c] || c}">${esc(t)}</div>`).join('')
    + (s.sub ? `<div class="sub"${s.subfs ? ` style="font-size:${s.subfs}px;white-space:nowrap"` : ''}>${esc(s.sub)}</div>` : '');
  let h = '';
  if (s.kind === 'bolha') h += `<div class="bolha"><div class="quem">${esc(s.quem || 'VOCÊ')}</div><div class="msg">${esc(s.msg)}</div></div>`;
  if (s.pre) h += `<div class="pre">${esc(s.pre)}</div>`;
  h += `<div class="box">${s.lines.map(esc).join('<br>')}</div>`;
  if (s.sub) h += `<div class="sub">${esc(s.sub)}</div>`;
  return h;
}
const html = (s) => `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
#blk{position:absolute;left:180px;width:720px;display:flex;flex-direction:column;align-items:center;transform-origin:50% 50%}
.g{font-family:'Anton',sans-serif;line-height:.98;white-space:nowrap;text-shadow:0 6px 28px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.5)}
.pre{background:${C.black};color:${C.off};font-family:'Archivo',sans-serif;font-weight:800;font-size:38px;letter-spacing:3px;padding:8px 20px;margin-bottom:12px}
.box{background:${C.red};color:${C.off};font-family:'Anton',sans-serif;font-size:80px;line-height:1.06;padding:16px 30px 14px;text-align:center;white-space:nowrap}
.sub{margin-top:14px;background:${C.black};color:${C.off};font-family:'Archivo',sans-serif;font-weight:800;font-size:36px;letter-spacing:1px;padding:10px 22px;text-align:center;max-width:720px;line-height:1.25}
.bolha{align-self:stretch;background:${C.off};border-radius:34px 34px 34px 8px;padding:26px 34px 30px;margin-bottom:40px;box-shadow:0 18px 50px rgba(0,0,0,.45)}
.quem{font-family:'Archivo',sans-serif;font-weight:800;font-size:28px;letter-spacing:2px;color:${C.red};margin-bottom:10px}
.msg{font-family:'Geist',sans-serif;font-weight:500;font-size:44px;line-height:1.28;color:${C.black}}
</style></head><body><div id="blk">${corpo(s)}</div></body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); const info = {};
  for (const s of SPEC.textos) {
    await p.setContent(html(s), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    info[s.id] = await p.evaluate((s) => {
      const blk = document.getElementById('blk');
      if (s.kind === 'giant') {
        for (const el of blk.querySelectorAll('.g')) { let fs = s.max || 230; el.style.fontSize = fs + 'px'; while (el.scrollWidth > 720 && fs > 60) { fs -= 2; el.style.fontSize = fs + 'px'; } }
        const h = blk.getBoundingClientRect().height; blk.style.top = (s.cy - h / 2) + 'px';
      } else {
        const box = blk.querySelector('.box'); let fs = 80; while (box.getBoundingClientRect().width > 720 && fs > 40) { fs -= 2; box.style.fontSize = fs + 'px'; }
        const h = blk.getBoundingClientRect().height; blk.style.top = (s.bottom ? s.bottom - h : s.top) + 'px';
      }
      const r = blk.getBoundingClientRect(); return { y0: Math.round(r.top), y1: Math.round(r.bottom), x0: Math.round(r.left), x1: Math.round(r.right) };
    }, s);
    for (let k = 0; k < ANIM.length; k++) {
      const [sc, op] = ANIM[k];
      await p.evaluate(([sc, op]) => { const e = document.getElementById('blk'); e.style.transform = `scale(${sc})`; e.style.opacity = op; }, [sc, op]);
      await p.screenshot({ path: path.join(OUT, `${s.id}_${k}.png`), omitBackground: true });
    }
  }
  fs.writeFileSync(path.join(OUT, 'info.json'), JSON.stringify(info, null, 1)); console.log(JSON.stringify(info)); await b.close();
})();
