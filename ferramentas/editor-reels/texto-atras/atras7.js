// Texto gigante ATRÁS do Henrique (camada de trás) nas 3 janelas de ênfase + camada da frente (barras e caixa) nessas janelas.
const {chromium}=require('playwright');const fs=require('fs');
const D='/tmp/claude-0/s/335895220426/scratchpad';
const css=fs.readFileSync(D+'/v6/fonts/anton-embedded.css','utf8');
const W=[{a:0,b:3.0,f0:0,f1:91,l:[['FATURAMENTO','w',170,0.04,40,0],['3','r',640,0.69,300,0,-310],['X','r',640,0.78,300,0,310]],front:['DE 2 PARA 6 BARBEIROS',1.35]},
 {a:31.3,b:32.64,f0:939,f1:980,l:[['6','r',640,0,330,0,-300],['BARBEIROS','w',250,0.15,40,0]],front:['6 BARBEIROS',0.3]},
 {a:35.82,b:37.52,f0:1075,f1:1126,l:[['FATURAMENTO','w',170,0,40,0],['3','r',640,0.2,300,0,-310],['X','r',640,0.29,300,0,310]],front:['3X MAIOR',0.5]}];
const PREV=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
fs.mkdirSync('back',{recursive:true});fs.mkdirSync('front',{recursive:true});
await p.setContent(`<html><head><style>${css}*{margin:0;padding:0}html,body{background:transparent;width:1080px;height:1920px;overflow:hidden;font-family:Anton}
#bk{position:absolute;left:0;right:0;top:40px;height:1100px;display:flex;flex-direction:column;align-items:center;justify-content:flex-start}
#bk div{position:absolute;left:0;right:0;text-align:center;line-height:.86;text-transform:uppercase;transform-origin:50% 60%;white-space:nowrap}
.w{color:#F7F1EC;text-shadow:0 6px 24px rgba(0,0,0,.35)}.r{color:#ED2936;text-shadow:0 10px 40px rgba(0,0,0,.35)}
.bar{position:absolute;top:560px;width:16px;height:800px;background:#ED2936}#bl{left:44px}#br{right:44px}
#cap{position:absolute;left:0;right:0;top:1440px;display:flex;justify-content:center;transform:translateY(-50%)}
#box{background:#ED2936;color:#F7F1EC;font-size:104px;line-height:1.02;padding:10px 26px 14px;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.35)}
</style></head><body><div id="bk"></div><div class="bar" id="bl"></div><div class="bar" id="br"></div><div id="cap"><div id="box"></div></div></body></html>`);
await p.evaluate(()=>document.fonts.ready);
await p.evaluate((W)=>{const cl=x=>Math.max(0,Math.min(1,x));const expo=x=>x>=1?1:1-Math.pow(2,-10*cl(x));
 const back=x=>{x=cl(x);const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
 window.setT=(t,mode)=>{const w=W.find(w=>t>=w.a&&t<w.b);const bk=document.getElementById('bk'),cap=document.getElementById('cap'),bars=[bl,br];
  bk.innerHTML='';cap.style.opacity=0;bars.forEach(e=>e.style.opacity=0);if(!w)return;
  const out=cl((w.b-t)/0.12);
  if(mode==='back'){w.l.forEach(([txt,c,fs,d,top,ls,dx])=>{const e=document.createElement('div');e.className=c;e.textContent=txt;e.style.fontSize=fs+'px';e.style.top=top+'px';e.style.letterSpacing=ls+'px';if(ls)e.style.textIndent=ls+'px';if(dx)e.style.left=dx+'px',e.style.right=(-dx)+'px';
    const k=(t-w.a-d)/0.3;e.style.opacity=cl(k*4)*out;e.style.transform=`translateY(${(1-expo(k))*90}px) scale(${0.8+0.2*back(k)})`;bk.appendChild(e)});
    // encolhe a fonte se passar da largura
    }
  else{const bar=Math.min(expo((t-w.a)/0.25),out);bars.forEach(e=>{e.style.opacity=bar>0?1:0;e.style.transform=`scaleY(${bar})`});
    if(w.front&&t>=w.a+w.front[1]){const k=(t-w.a-w.front[1])/0.16;document.getElementById('box').textContent=w.front[0];cap.style.opacity=Math.min(cl(k*3),out);
      document.getElementById('box').style.transform=`scale(${0.86+0.14*back(k)})`}}
 }},W);
const jobs=[];for(const w of W)for(let f=w.f0;f<w.f1;f++)jobs.push(f);
const list=PREV?PREV.split(',').map(Number):jobs;
for(const f of list){for(const m of ['back','front']){await p.evaluate(([t,m])=>window.setT(t,m),[f/30,m]);
 await p.screenshot({path:`${m}/${m[0]}${String(f).padStart(4,'0')}.png`,omitBackground:true})}}
console.log('ok',list.length);await b.close();})();
