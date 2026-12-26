// Reel 1 v6 (teste do estilo B "caixa vermelha", proposta do Muse) dentro do fluxo novo.
// Legenda em bloco (2 a 6 palavras) off-white sobre caixa vermelha, Anton caixa alta, centro a 75% da altura;
// texto gigante só no gancho e em 2 viradas; cartão de número com fundo desfocado (o desfoque é feito no ffmpeg);
// barras vermelhas finas nas laterais nas ênfases. Uma camada de texto por vez, nada no rosto.
const {chromium}=require('playwright');const fs=require('fs');
const D='/tmp/claude-0/s/335895220426/scratchpad';const O=D+'/v6/ovf';fs.mkdirSync(O,{recursive:true});
const L=JSON.parse(fs.readFileSync(D+'/v6/legenda6.json'));
const css=fs.readFileSync(D+'/arte/fonts/fonts-embedded.css','utf8')+fs.readFileSync(D+'/v6/fonts/anton-embedded.css','utf8');
const DUR=62.366,FPS=30;const [I0,I1,PREV]=[+process.argv[2]||0,+process.argv[3]||Math.round(DUR*FPS),process.argv[4]];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<html><head><style>${css}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:transparent;width:1080px;height:1920px;overflow:hidden;font-family:Anton}
#cap{position:absolute;left:0;right:0;top:1440px;display:flex;justify-content:center;transform:translateY(-50%)}
#box{background:#ED2936;color:#F7F1EC;font-size:104px;line-height:1.02;text-transform:uppercase;letter-spacing:1px;padding:10px 26px 14px;max-width:920px;text-align:center;transform-origin:50% 50%;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.bar{position:absolute;top:560px;width:16px;height:800px;background:#ED2936;transform-origin:50% 50%}
#bl{left:44px}#br{right:44px}
#gi{position:absolute;left:0;right:0;top:960px;height:560px;display:flex;flex-direction:column;align-items:center;justify-content:center}
#gi div{line-height:.92;text-transform:uppercase;text-shadow:0 10px 34px rgba(0,0,0,.6);transform-origin:50% 60%;-webkit-text-stroke:3px rgba(13,13,13,.35)}
#gi .w{color:#F7F1EC}#gi .r{color:#ED2936}
#cd{position:absolute;left:0;right:0;top:0;height:1920px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}
#cd .t{color:#F7F1EC;font-size:64px;letter-spacing:8px;opacity:.85}
#cd .g{color:#F7F1EC;font-size:170px;line-height:1;letter-spacing:1px}
</style></head><body><div class="bar" id="bl"></div><div class="bar" id="br"></div><div id="cd"></div><div id="gi"></div><div id="cap"><div id="box"></div></div></body></html>`);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate((L)=>{
 const cl=x=>Math.max(0,Math.min(1,x));const ease=x=>1-Math.pow(1-cl(x),3);const expo=x=>x>=1?1:1-Math.pow(2,-10*cl(x));
 const back=x=>{x=cl(x);const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
 const box=document.getElementById('box'),cap=document.getElementById('cap'),gi=document.getElementById('gi'),cd=document.getElementById('cd');
 const bl=document.getElementById('bl'),br=document.getElementById('br');let lb=null,ls=null;
 const fit=()=>{let fs=104;box.style.fontSize=fs+'px';box.style.whiteSpace='nowrap';
   while(box.scrollWidth>920&&fs>78){fs-=2;box.style.fontSize=fs+'px'}
   if(box.scrollWidth>920){box.style.whiteSpace='normal';box.style.fontSize='84px'}};
 const giant=s=>{gi.innerHTML='';const tot=s.l.length;s.l.forEach(([w,c],i)=>{const d=document.createElement('div');d.className=c;d.textContent=w;
   const big=(c==='r');d.style.fontSize=(big?(w.length<=2?380:300):(w.length>10?150:170))+'px';gi.appendChild(d)})};
 window.setT=t=>{
  const s=L.esp.find(s=>t>=s.a&&t<s.b);
  if(s!==ls){ls=s;gi.innerHTML='';cd.innerHTML='';
    if(s&&s.k==='giant')giant(s);
    if(s&&s.k==='hook')giant({l:[['FATURAMENTO','w'],['3X','r'],['DE 2 PARA 6 BARBEIROS','w']]});
    if(s&&s.k==='card'){cd.innerHTML=`<div class="t">${s.top}</div><div class="g">${s.big}</div>`}}
  // barras laterais: nas ênfases (gancho, viradas e cartões)
  let bar=0;if(s){bar=Math.min(ease((t-s.a)/0.25),cl((s.b-t)/0.12))}
  [bl,br].forEach((e,i)=>{e.style.transform=`scaleY(${bar})`;e.style.opacity=bar>0?1:0});
  if(s&&(s.k==='giant'||s.k==='hook')){const kids=[...gi.children];
    const T=s.k==='hook'?[0.04,0.69,1.35]:kids.map((_,i)=>i*0.22);
    kids.forEach((d,i)=>{const k=(t-s.a-T[i])/0.22;d.style.opacity=cl(k*4);d.style.transform=`translateY(${(1-expo(k))*60}px) scale(${0.85+0.15*back(k)})`});
    gi.style.opacity=cl((s.b-t)/0.1);
    if(s.k==='hook'){gi.querySelector('.w').style.fontSize='120px';gi.lastChild.style.fontSize='84px';}
  }
  if(s&&s.k==='card'){const k=(t-s.a)/0.25;cd.style.opacity=Math.min(cl(k*2),cl((s.b-t)/0.1));cd.style.transform=`scale(${1.06-0.06*expo(k)})`}
  const c=s?null:L.blocos.find(c=>t>=c.a&&t<c.b);
  if(c!==lb){lb=c;if(c){box.textContent=c.t;fit()}}
  if(c){const k=(t-c.a)/0.16;cap.style.opacity=Math.min(1,cl(k*3),cl((c.b-t)/0.05));box.style.transform=`scale(${0.86+0.14*back(k)})`}
  else cap.style.opacity=0;
 }},L);
const times=PREV?PREV.split(',').map(Number):[...Array(I1-I0).keys()].map(i=>(i+I0)/FPS);
for(let i=0;i<times.length;i++){await p.evaluate(t=>window.setT(t),times[i]);
 await p.screenshot({path:PREV?`${O}/prev_${times[i]}.png`:`${O}/o${String(i+I0).padStart(4,'0')}.png`,omitBackground:true});}
console.log('quadros',times.length);await b.close();})();
