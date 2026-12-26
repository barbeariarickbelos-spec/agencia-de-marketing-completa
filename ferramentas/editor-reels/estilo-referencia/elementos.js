// Renderiza cada elemento de texto em PNG transparente (recortado). Uso: node elementos.js
const { chromium } = require('playwright'); const fs = require('fs');
const FD = '/home/user/agencia/ferramentas/editor-reels/fontes';
const FONTS = fs.readFileSync(FD + '/fonts-embedded.css', 'utf8') + fs.readFileSync(FD + '/anton-embedded.css', 'utf8');
const R = '#ED2936', O = '#F7F1EC', K = '#0D0D0D';
const sh = 'text-shadow:0 6px 22px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.5)';
const lead = t => `<div style="font-family:Archivo;font-weight:800;font-size:62px;letter-spacing:-.5px;color:${O};${sh}">${t}</div>`;
const big = (t, c = O, fs = 150, rot = -4) => `<div style="font-family:Archivo;font-weight:900;font-size:${fs}px;line-height:.95;letter-spacing:-3px;color:${c};transform:rotate(${rot}deg);${sh};-webkit-text-stroke:${c === R ? '0' : '0'}px">${t}</div>`;
const giant = (t, fs) => `<div style="font-family:Anton;font-size:${fs}px;line-height:1;color:${R};transform:scaleY(1.75);transform-origin:50% 100%;letter-spacing:2px;padding-top:360px">${t}</div>`;
const arco = (t, w = 1000, r = 470, ang = 34) => {
  const a = ang * Math.PI / 180, cx = w / 2, cy = -r + 120, x1 = cx - r * Math.sin(a), y1 = cy + r * Math.cos(a), x2 = cx + r * Math.sin(a);
  return `<svg width="${w}" height="190" viewBox="0 0 ${w} 190" style="overflow:visible"><defs><path id="p" d="M ${x1} ${y1} A ${r} ${r} 0 0 0 ${x2} ${y1}"/>
  <filter id="s" x="-20%" y="-50%" width="140%" height="200%"><feDropShadow dx="0" dy="5" stdDeviation="8" flood-color="#000" flood-opacity=".6"/></filter></defs>
  <text filter="url(#s)" style="font-family:Archivo;font-weight:800;font-size:58px;letter-spacing:1px" fill="${O}"><textPath href="#p" startOffset="50%" text-anchor="middle">${t}</textPath></text></svg>`;
};
const E = {
  g_barbeiro: giant('BARBEIRO', 232),
  box_bom: `<div style="transform:rotate(-5deg);padding:20px"><div style="background:${R};color:${O};font-family:Archivo;font-weight:900;font-size:118px;line-height:1;padding:18px 40px 22px;border-radius:14px;letter-spacing:-2px;box-shadow:0 12px 30px rgba(0,0,0,.45)">BOM</div></div>`,
  l_nao_fica: lead('não fica onde'),
  b_paga_mais: big('paga mais'),
  a_ele_fica: arco('ele fica onde'),
  b_cresce: big('CRESCE.', R, 158, -3),
  c_motivo: `<div style="transform:rotate(6deg);padding:24px"><div style="width:290px;height:200px;background:${R};border-radius:26px;border:5px solid ${O};display:flex;align-items:center;justify-content:center;gap:16px;box-shadow:0 16px 36px rgba(0,0,0,.5)"><span style="font-family:Archivo;font-weight:800;font-size:46px;color:${O}">MOTIVO</span><span style="font-family:Anton;font-size:130px;color:${O};line-height:1">1</span></div></div>`,
  l_enxerga: lead('ele não enxerga'),
  b_futuro: big('FUTURO.', O, 158, -4),
  l_tempo: lead('há muito tempo fazendo'),
  b_mesma: big('a mesma coisa', O, 128, -4),
  a_sem_saber: arco('sem saber aonde'),
  l_pode: lead('ele pode'),
  b_chegar: big('CHEGAR.', R, 160, -3),
  fim_nome: `<div style="font-family:Anton;font-size:250px;line-height:.92;color:${O};text-align:center;letter-spacing:2px">HENRIQUE<br><span style="color:${R}">PERES</span></div>`,
  fim_arroba: `<div style="font-family:Archivo;font-weight:700;font-size:54px;color:${O};letter-spacing:.5px">@henrique.peres_</div>`,
};
for (const d of ['SEG', 'TER', 'QUA', 'QUI']) E['lab_' + d] = `<div style="font-family:Archivo;font-weight:900;font-size:40px;color:${O};background:${K};padding:8px 16px;border-radius:10px;letter-spacing:2px">${d}</div>`;
(async () => {
  fs.mkdirSync('el', { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1400, height: 1400 } });
  for (const [k, h] of Object.entries(E)) {
    await p.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${FONTS}html,body{margin:0;background:transparent}#w{position:absolute;left:0;top:0;padding:40px;display:inline-block;white-space:nowrap}</style></head><body><div id="w">${h}</div></body></html>`);
    await p.evaluate(() => document.fonts.ready);
    const el = await p.$('#w'); await el.screenshot({ path: `el/${k}.png`, omitBackground: true });
  }
  await b.close(); console.log(Object.keys(E).length);
})();
