// Reel 1 v4 (com gancho de 3 s): UMA camada de texto por vez. Legenda palavra por palavra (palavra falada em vermelho e maior)
// ou destaque gigante nas palavras-chave. Tudo na faixa do peito (y 1000-1450), nada no rosto.
const {chromium}=require('playwright');const fs=require('fs');
const D='/tmp/claude-0/s/335895220426/scratchpad';const O=D+'/v4/ovf';fs.mkdirSync(O,{recursive:true});
const L=JSON.parse(fs.readFileSync(D+'/v4/legenda4.json'));const css=fs.readFileSync(D+'/arte/fonts/fonts-embedded.css','utf8');
const DUR=62.366,FPS=30;const PREV=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<html><head><style>${css}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:transparent;width:1080px;height:1920px;overflow:hidden;font-family:Archivo}
#cap{position:absolute;left:90px;right:90px;top:1190px;height:260px;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;gap:0 48px;transform-origin:50% 50%}
#cap span{display:inline-block;font-weight:800;font-size:98px;line-height:1.08;letter-spacing:-2px;color:#F7F1EC;-webkit-text-stroke:15px #0D0D0D;paint-order:stroke fill;
 text-shadow:0 8px 22px rgba(0,0,0,.55);transform-origin:50% 70%}
#cap span.on{color:#ED2936}
#em{position:absolute;left:0;right:0;top:1000px;height:460px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;transform-origin:50% 55%}
#em .k{background:#0D0D0D;color:#F7F1EC;font-weight:800;font-size:56px;letter-spacing:2px;padding:12px 24px 14px;line-height:1}
#em .big{background:#ED2936;color:#F7F1EC;font-weight:800;line-height:.86;letter-spacing:-6px;padding:14px 34px 24px;position:relative}
#em .num{font-size:300px;padding:10px 46px 30px;letter-spacing:-10px}
#em .word{font-size:150px}
#em .strike{position:absolute;left:18px;top:52%;height:22px;background:#0D0D0D;transform-origin:0 50%}
#hk{position:absolute;left:0;right:0;top:985px;height:500px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px}
#hk .k{background:#0D0D0D;color:#F7F1EC;font-weight:800;font-size:66px;letter-spacing:2px;padding:12px 26px 15px;line-height:1;transform-origin:50% 50%}
#hk .big{background:#ED2936;color:#F7F1EC;font-weight:800;font-size:300px;line-height:.86;letter-spacing:-10px;padding:10px 50px 30px;transform-origin:50% 55%}
</style></head><body><div id="hk"><div class="k" id="hk1">FATURAMENTO</div><div class="big" id="hk2">3X</div><div class="k" id="hk3">DE 2 PARA 6 BARBEIROS</div></div><div id="em"></div><div id="cap"></div></body></html>`);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate((L)=>{
 const cl=x=>Math.max(0,Math.min(1,x));const ease=x=>1-Math.pow(1-cl(x),3);
 const back=x=>{x=cl(x);const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
 let lc=null,le=null;
 window.setT=t=>{
  const cap=document.getElementById('cap'),em=document.getElementById('em');
  const H=L.hook,hk=document.getElementById('hk');
  if(t<H.b){hk.style.display='flex';const out=cl((H.b-t)/0.08);hk.style.opacity=out;
    const a1=(t-H.t1)/0.14,a2=(t-H.t2)/0.16,a3=(t-H.t3)/0.16;const e1=document.getElementById('hk1'),e2=document.getElementById('hk2'),e3=document.getElementById('hk3');
    e1.style.opacity=cl(a1*3);e1.style.transform=`translateY(${(1-ease(a1))*40}px) scale(${0.7+0.3*back(a1)})`;
    e2.style.visibility=t>=H.t2?'visible':'hidden';e2.style.transform=`scale(${1.7-0.7*back(a2)}) rotate(${(1-ease(a2))*-4}deg)`;e2.style.opacity=cl(a2*3);
    e3.style.opacity=cl(a3*3);e3.style.transform=`translateY(${(1-ease(a3))*40}px) scale(${0.7+0.3*back(a3)})`;
    em.style.opacity=0;cap.style.opacity=0;return;}
  hk.style.display='none';
  const e=L.em.find(e=>t>=e[0]&&t<e[1]);
  if(e!==le){le=e;em.innerHTML='';if(e){const [a,bb,type,lines,kick]=e;
    let h='';const below=kick==='BARBEIROS';if(kick&&!below)h+=`<div class="k">${kick}</div>`;
    lines.forEach(l=>{h+=`<div class="big ${type==='num'?'num':'word'}">${l}${type==='strike'?'<div class="strike"></div>':''}</div>`});
    if(kick&&below)h+=`<div class="k">${kick}</div>`;em.innerHTML=h;}}
  if(e){const k=(t-e[0])/0.16, out=cl((e[1]-t)/0.08);
    em.style.transform=`scale(${(1.7-0.7*back(k))*(0.6+0.4*out)}) rotate(${(1-ease(k))*-4}deg)`;em.style.opacity=Math.min(1,k*3)*out;
    const s=em.querySelector('.strike');if(s){const big=s.parentElement;s.style.width=(big.offsetWidth-36)+'px';s.style.transform=`scaleX(${ease((t-e[0]-0.25)/0.25)})`}
  }else em.style.opacity=0;
  const c=e?null:L.chunks.find(c=>t>=c.a&&t<c.b);
  if(c!==lc){lc=c;cap.innerHTML=c?c.w.map(([w])=>`<span>${w}</span>`).join(''):''}
  if(c){const k=(t-c.a)/0.12;cap.style.transform=`translateY(${(1-ease(k))*30}px) scale(${0.75+0.25*back(k)})`;cap.style.opacity=Math.min(1,k*2.5);
    const sp=[...cap.children];let act=-1;c.w.forEach(([w,a],i)=>{if(t>=a-0.03)act=i});
    sp.forEach((s,i)=>{const on=i===act;s.className=on?'on':'';const kk=(t-c.w[i][1])/0.1;s.style.transform=on?`scale(${1+0.04*back(kk)})`:'scale(1)'})}
  else cap.style.opacity=0;
 }},L);
const times=PREV?PREV.split(',').map(Number):[...Array(Math.round(DUR*FPS)).keys()].map(i=>i/FPS);
for(let i=0;i<times.length;i++){await p.evaluate(t=>window.setT(t),times[i]);
 await p.screenshot({path:PREV?`${O}/prev_${times[i]}.png`:`${O}/o${String(i).padStart(4,'0')}.png`,omitBackground:true});}
console.log('quadros',times.length);await b.close();})();
