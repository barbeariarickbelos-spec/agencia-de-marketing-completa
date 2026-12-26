// 10/12/2026: posições ajustadas para a zona segura do Instagram (ver zona-segura/LEIA.md). O Reel 1 v11 usou top:30 na palavra atrás.
// Reel 1 v8: legenda estilo A (branca, palavra falada em vermelho) + destaques visíveis:
// número em bloco vermelho NA FRENTE (peito) e palavra gigante ATRÁS do Henrique (em cima da cabeça). Barras vermelhas nas ênfases.
const {chromium}=require('playwright');const fs=require('fs');
const D='/tmp/claude-0/s/335895220426/scratchpad';const L=JSON.parse(fs.readFileSync(D+'/v8/legenda8.json'));
const css=fs.readFileSync(D+'/arte/fonts/fonts-embedded.css','utf8')+fs.readFileSync(D+'/v6/fonts/anton-embedded.css','utf8');
const [I0,I1,MODE,PREV]=[+process.argv[2],+process.argv[3],process.argv[4],process.argv[5]];
fs.mkdirSync(D+'/v8/'+MODE,{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<html><head><style>${css}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:transparent;width:1080px;height:1920px;overflow:hidden;font-family:Archivo}
#cap{position:absolute;left:180px;right:180px;top:1190px;height:260px;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;gap:0 48px}
#cap span{display:inline-block;font-weight:800;font-size:98px;line-height:1.08;letter-spacing:-2px;color:#F7F1EC;-webkit-text-stroke:15px #0D0D0D;paint-order:stroke fill;text-shadow:0 8px 22px rgba(0,0,0,.55);transform-origin:50% 70%}
#cap span.on{color:#ED2936}
#em{position:absolute;left:180px;right:180px;top:1000px;height:460px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;transform-origin:50% 55%}
#em .big{background:#ED2936;color:#F7F1EC;font-weight:800;font-size:300px;line-height:.86;letter-spacing:-10px;padding:10px 50px 30px}
#em .k{background:#0D0D0D;color:#F7F1EC;font-weight:800;font-size:62px;letter-spacing:2px;padding:12px 26px 15px;line-height:1}
.bar{position:absolute;top:560px;width:16px;height:800px;background:#ED2936}#bl{left:44px}#br{right:44px}
#bk{position:absolute;left:0;right:0;top:270px;display:flex;flex-direction:column;align-items:center}
#bk div{font-family:Anton;color:#F7F1EC;line-height:.9;text-transform:uppercase;white-space:nowrap;text-shadow:0 8px 30px rgba(0,0,0,.45);transform-origin:50% 60%}
#cd{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;font-family:Anton}
#cd .t{color:#F7F1EC;font-size:64px;letter-spacing:8px;opacity:.85}#cd .g{color:#F7F1EC;font-size:170px;line-height:1}
</style></head><body><div id="bk"></div><div class="bar" id="bl"></div><div class="bar" id="br"></div><div id="cd"></div><div id="em"></div><div id="cap"></div></body></html>`);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate(([L,MODE])=>{
 const cl=x=>Math.max(0,Math.min(1,x));const ease=x=>1-Math.pow(1-cl(x),3);const expo=x=>x>=1?1:1-Math.pow(2,-10*cl(x));
 const back=x=>{x=cl(x);const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
 const $=id=>document.getElementById(id);let lc=null,lw=null;
 window.setT=t=>{
  const w=L.win.find(w=>t>=w.a&&t<w.b), cd=L.card.find(c=>t>=c.a&&t<c.b);
  ['bk','cd','em','cap'].forEach(i=>$(i).style.opacity=0);[$('bl'),$('br')].forEach(e=>e.style.opacity=0);
  if(MODE==='back'){if(!w)return;const bk=$('bk');if(w!==lw){lw=w;bk.innerHTML=w.back.map(([x,fs])=>`<div style="font-size:${fs}px">${x}</div>`).join('');
     [...bk.children].forEach(e=>{let fs=parseFloat(e.style.fontSize);while(e.scrollWidth>1040&&fs>80){fs-=8;e.style.fontSize=fs+'px'}})}
    bk.style.opacity=cl((w.b-t)/0.1);[...bk.children].forEach((e,i)=>{const k=(t-w.a-w.back[i][2])/0.3;e.style.opacity=cl(k*4);e.style.transform=`translateY(${(1-expo(k))*90}px) scale(${0.85+0.15*back(k)})`});return;}
  if(w){const bar=Math.min(expo((t-w.a)/0.25),cl((w.b-t)/0.12));[$('bl'),$('br')].forEach(e=>{e.style.opacity=bar>0?1:0;e.style.transform=`scaleY(${bar})`});
    if(w.front){const em=$('em');if(w!==lw){lw=w;em.innerHTML=`<div class="big">${w.front[0]}</div>`+(w.front[1]?`<div class="k">${w.front[1]}</div>`:'')}
      const k=(t-w.a-w.tf)/0.16,out=cl((w.b-t)/0.08);em.style.opacity=t>=w.a+w.tf?Math.min(1,k*3)*out:0;
      em.style.transform=`scale(${(1.7-0.7*back(k))*(0.6+0.4*out)}) rotate(${(1-ease(k))*-4}deg)`;
      const kk=em.querySelector('.k');if(kk){const k2=(t-w.a-w.tf-0.5)/0.16;kk.style.opacity=cl(k2*3)}}
    return;}
  lw=null;
  if(cd){const c=$('cd');c.innerHTML=`<div class="t">${cd.top}</div><div class="g">${cd.big}</div>`;const k=(t-cd.a)/0.25;c.style.opacity=Math.min(cl(k*2),cl((cd.b-t)/0.1));c.style.transform=`scale(${1.06-0.06*expo(k)})`;return;}
  const c=L.chunks.find(c=>t>=c.a&&t<c.b),cap=$('cap');
  if(c!==lc){lc=c;cap.innerHTML=c?c.w.map(([x])=>`<span>${x}</span>`).join(''):''}
  if(c){const k=(t-c.a)/0.12;cap.style.transform=`translateY(${(1-ease(k))*30}px) scale(${0.75+0.25*back(k)})`;cap.style.opacity=Math.min(1,k*2.5);
    let act=-1;c.w.forEach(([x,a],i)=>{if(t>=a-0.03)act=i});[...cap.children].forEach((s,i)=>{const on=i===act;s.className=on?'on':'';const kk=(t-c.w[i][1])/0.1;s.style.transform=on?`scale(${1+0.04*back(kk)})`:'scale(1)'})}
 }},[L,MODE]);
const frames=PREV?PREV.split(',').map(Number):[...Array(I1-I0).keys()].map(i=>i+I0);
for(const f of frames){await p.evaluate(t=>window.setT(t),f/30);await p.screenshot({path:`${D}/v8/${MODE}/${MODE[0]}${String(f).padStart(4,'0')}.png`,omitBackground:true})}
console.log(MODE,frames.length);await b.close();})();
