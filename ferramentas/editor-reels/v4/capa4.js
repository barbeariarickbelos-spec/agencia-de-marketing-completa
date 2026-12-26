// Capa do Reel 1 v4 = o gancho do vídeo (FATURAMENTO 3X · DE 2 PARA 6 BARBEIROS)
const {chromium}=require('playwright');const fs=require('fs');
const A='/tmp/claude-0/s/335895220426/scratchpad/arte';const css=fs.readFileSync(A+'/fonts/fonts-embedded.css','utf8');
const img=n=>'data:image/jpeg;base64,'+fs.readFileSync(A+'/fotos/'+n+'.jpg').toString('base64');
const foto=process.argv[3]||'IMG_2417', pos=process.argv[4]||'50% 8%';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.setContent(`<html><head><style>${css}
 *{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#0D0D0D;font-family:Archivo}
 .f{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${pos}}
 .g{position:absolute;inset:0;background:linear-gradient(0deg,rgba(13,13,13,.97) 0%,rgba(13,13,13,.85) 30%,rgba(13,13,13,.25) 52%,rgba(13,13,13,0) 62%)}
 .w{position:absolute;left:64px;top:860px;display:flex;flex-direction:column;align-items:flex-start;gap:10px}
 .kick{background:#ED2936;color:#F7F1EC;font-family:Geist;font-weight:600;font-size:30px;letter-spacing:4px;padding:14px 22px;margin-bottom:18px}
 .l{font-weight:800;line-height:.9;letter-spacing:-5px;padding:10px 22px 16px}
 .k{background:#0D0D0D;color:#F7F1EC}.r{background:#ED2936;color:#F7F1EC}
 .s{font-size:120px}.x{font-size:340px;letter-spacing:-14px;padding:6px 40px 26px}
 </style></head><body><img class="f" src="${img(foto)}"><div class="g"></div>
 <div class="w"><div class="kick">MINHA HISTÓRIA · DE 2 PARA 6 BARBEIROS</div>
 <div class="l k s">FATURAMENTO</div><div class="l r x">3X</div><div class="l k s">SEM ATALHO.</div></div></body></html>`);
 await p.evaluate(()=>document.fonts.ready);
 const r=await p.evaluate(()=>{const e=[...document.querySelectorAll('.l,.kick')].map(e=>e.getBoundingClientRect());return [Math.max(...e.map(x=>x.right)),Math.max(...e.map(x=>x.bottom)),Math.min(...e.map(x=>x.top))]});
 console.log('direita',Math.round(r[0]),'base',Math.round(r[1]),'topo',Math.round(r[2]));
 await p.screenshot({path:process.argv[2]});await b.close();})();
