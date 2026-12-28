// Motor 2D v1 (estilo "Nessa cidade"): frame(t) desenha SVG 576x1024 a partir de window.SPEC
const OL="#2b2230",SW=4,W=576,H=1024;
const SK={a:"#f2c28f",b:"#c98a5b",c:"#8a5a3a",d:"#f7d6b0",e:"#e8b48a"};
const rnd=n=>{let x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
const ease=u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)};
const pop=u=>{u=Math.max(0,Math.min(1,u));return 1+Math.sin(u*Math.PI)*0.0+(u<1?(-Math.pow(1-u,3)*Math.cos(u*9))*1:0)};
// ---------- elenco (presets). Zeca = mascote do canal
const ELENCO={
 zeca:{pele:"a",cabelo:"#8a4a1e",camisa:"#f2c21b",calca:"#3b5b9a",chapeu:"bone"},
 prefeito:{pele:"d",hair:"none",camisa:"#4a4f66",calca:"#2d3040",acess:"bigode",chapeu:"cartola"},
 vovo:{pele:"d",cabelo:"#e8e8ee",camisa:"#b85aa0",calca:"#6a3a7a",chapeu:"coque",acess:"oculos"},
 mulher:{pele:"b",cabelo:"#2a1a12",camisa:"#d83a4c",calca:"#6a2a3a",chapeu:"rabo"},
 homem:{listra:1,pele:"c",cabelo:"#1a1210",camisa:"#2e9aa8",calca:"#3a3a48",acess:"bigode"},
 chef:{pele:"b",cabelo:"#2a1a12",camisa:"#fff",calca:"#444",chapeu:"chef",acess:"bigode"},
 menino:{listra:1,pele:"d",cabelo:"#2a1a12",camisa:"#4a8fe0",calca:"#3a3a48"},
 guarda:{pele:"a",cabelo:"#3a2418",camisa:"#2a4a9a",calca:"#1e2a5a",chapeu:"policia"},
};
function pessoa(o,t){
  const P=Object.assign({},ELENCO[o.p]||{},o), s=P.s||1,seed=P.seed||1;
  const bl=((t*0.8+seed*1.7)%3.4)<0.12?0.12:1, bob=Math.sin(t*2.2+seed)*2.2;
  const mouth=P.fala?(Math.abs(Math.sin(t*13+seed))>0.42?"open":"closed"):(P.emo||"smile");
  const pele=SK[P.pele||"a"],cam=P.camisa||"#e8602c",hc=P.cabelo||"#3a2418";
  const sil=P.sil,swd=SW/Math.max(1,s/1.5);let g=`<g transform="translate(${P.x},${P.y+bob}) scale(${s*(P.flip?-1:1)},${s})" stroke="${OL}" stroke-width="${swd}" stroke-linejoin="round" stroke-linecap="round">`;
  if(sil)g=`<g filter="url(#sil)">`+g;
  if(!P.busto){g+=`<ellipse cx="0" cy="138" rx="46" ry="9" fill="rgba(0,0,0,.2)" stroke="none"/><rect x="-26" y="70" width="20" height="62" rx="8" fill="${P.calca||"#3b5b9a"}"/><rect x="6" y="70" width="20" height="62" rx="8" fill="${P.calca||"#3b5b9a"}"/><ellipse cx="-17" cy="134" rx="17" ry="8" fill="#3a2a2a"/><ellipse cx="17" cy="134" rx="17" ry="8" fill="#3a2a2a"/>`;}
  const g1=P.gesto, wav=Math.sin(t*9)*16;
  let aL=14,aR=-14;
  if(g1=="acenar")aR=-150+wav; if(g1=="cima"){aL=150+Math.sin(t*7)*8;aR=-150-Math.sin(t*7)*8;} if(g1=="apontar"){aR=-95;} if(g1=="ombros"){aL=-25;aR=25;} if(g1=="abraco"){aL=-60;aR=60;}
  g+=`<rect x="-14" y="34" width="28" height="24" fill="${pele}"/>`;
  g+=`<rect x="-34" y="42" width="68" height="${P.busto?90:68}" rx="22" fill="${cam}"/>`;
  if(P.p=="prefeito")g+=`<path d="M0 44L-12 70L0 130L12 70Z" fill="#c8202a"/>`;else g+=`<path d="M-14 43L0 60L14 43" fill="#fff" stroke-width="3"/>`;
  if(P.p=="zeca")g+=`<circle cx="0" cy="90" r="13" fill="#f08a1c" stroke-width="3"/><text y="98" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-weight="900" font-size="20" fill="#fff" stroke="none">Z</text>`;
  if(P.colete)g+=`<path d="M-34 44L-14 44L-14 110L-34 110ZM34 44L14 44L14 110L34 110Z" fill="#ff7a1a"/><rect x="-34" y="84" width="68" height="9" fill="#e8f0a0" stroke="none"/>`;
  if(P.listra)g+=`<g stroke="none" fill="rgba(255,255,255,.35)"><rect x="-34" y="72" width="68" height="8"/><rect x="-34" y="92" width="68" height="8"/></g>`;
  g+=`<g transform="translate(-34,58) rotate(${aL})"><rect x="-12" y="0" width="16" height="48" rx="8" fill="${cam}"/><circle cx="-4" cy="52" r="9" fill="${pele}"/></g>`;
  g+=`<g transform="translate(34,58) rotate(${aR})"><rect x="-4" y="0" width="16" height="48" rx="8" fill="${cam}"/><circle cx="4" cy="52" r="9" fill="${pele}"/></g>`;
  g+=`<ellipse cx="0" cy="0" rx="56" ry="54" fill="${pele}"/><ellipse cx="-56" cy="6" rx="8" ry="12" fill="${pele}"/><ellipse cx="56" cy="6" rx="8" ry="12" fill="${pele}"/>`;
  if(P.cacho)g+=[-44,-24,-2,20,42].map((x,i)=>`<circle cx="${x}" cy="${-46+Math.abs(i-2)*6}" r="18" fill="${hc}"/>`).join("");if(P.hair!=="none"&&!P.cacho&&!["chef","touca"].includes(P.chapeu))g+=`<path d="M-56 -8 C-60 -56 -20 -66 8 -62 C46 -60 62 -34 56 -6 C44 -30 20 -38 -10 -34 C-34 -32 -48 -22 -56 -8Z" fill="${hc}"/>`;
  const eye=ex=>`<g transform="translate(${ex},-4) scale(1,${bl})"><ellipse rx="17" ry="21" fill="#fff"/><ellipse cx="${(P.olha||0)*5+2}" cy="2" rx="11" ry="14" fill="#2f78d4" stroke="none"/><ellipse cx="${(P.olha||0)*5+2}" cy="4" rx="6.5" ry="8.5" fill="#10243f" stroke="none"/><circle cx="${(P.olha||0)*5-3}" cy="-5" r="5" fill="#fff" stroke="none"/></g>`;
  g+=eye(-21)+eye(21);g+=`<path d="M-4 14 Q0 20 5 14" fill="none" stroke-width="3"/><path d="M-40 -12 Q-21 -30 -2 -12M2 -12 Q21 -30 40 -12" fill="none" stroke-width="3" opacity=".55"/>`;if(["mulher","vovo"].includes(P.p))g+=`<path d="M-40 -20l-8 -7M-36 -26l-5 -9M40 -20l8 -7M36 -26l5 -9" stroke-width="4" fill="none"/>`;if(P.sardas||P.p=="menino")g+=`<g fill="#b8683a" stroke="none"><circle cx="-30" cy="16" r="2.5"/><circle cx="-24" cy="20" r="2.5"/><circle cx="30" cy="16" r="2.5"/><circle cx="24" cy="20" r="2.5"/></g>`;
  const tri=["triste","medo"].includes(P.emo), bz=P.emo=="bravo";
  g+=`<path d="M-38 ${tri?-38:bz?-40:-44} L-12 ${tri?-46:bz?-34:-42}" stroke-width="5" fill="none"/><path d="M12 ${tri?-46:bz?-34:-42} L38 ${tri?-38:bz?-40:-44}" stroke-width="5" fill="none"/>`;
  g+=`<ellipse cx="-34" cy="22" rx="9" ry="5" fill="#f08a8a" stroke="none" opacity=".6"/><ellipse cx="34" cy="22" rx="9" ry="5" fill="#f08a8a" stroke="none" opacity=".6"/>`;
  if(mouth=="open")g+=`<ellipse cx="0" cy="32" rx="10" ry="11" fill="#6a1520"/><ellipse cx="0" cy="38" rx="6" ry="4" fill="#e0556a" stroke="none"/>`;
  else if(mouth=="triste"||mouth=="medo")g+=`<path d="M-12 38 Q0 28 12 38" fill="none" stroke-width="4"/>`;
  else if(mouth=="festa"||mouth=="choque")g+=`<ellipse cx="0" cy="34" rx="${mouth=="choque"?12:14}" ry="${mouth=="choque"?15:9}" fill="#6a1520"/>`;
  else if(mouth=="bravo")g+=`<path d="M-14 36 L14 36" stroke-width="4"/>`;
  else g+=`<path d="M-14 30 Q0 42 14 30" fill="none" stroke-width="4"/>`;
  if(P.acess=="bigode")g+=`<path d="M-22 22 Q-10 14 0 22 Q10 14 22 22 Q10 30 0 24 Q-10 30 -22 22Z" fill="#2a1a12"/>`;
  if(P.acess=="oculos")g+=`<circle cx="-21" cy="-4" r="24" fill="rgba(160,210,240,.25)"/><circle cx="21" cy="-4" r="24" fill="rgba(160,210,240,.25)"/><path d="M-3 -4H3" fill="none"/>`;
  const c=P.chapeu;
  if(c=="bone")g+=`<path d="M-58 -10 C-58 -62 58 -62 58 -10 Z" fill="#f08a1c"/><path d="M-6 -12 C30 -12 78 -8 74 4 C50 8 10 4 -6 -4Z" fill="#c96a10"/><circle cx="0" cy="-60" r="6" fill="#f08a1c"/>`;
  if(c=="chef")g+=`<path d="M-44 -30 C-70 -70 -30 -96 0 -80 C30 -96 70 -70 44 -30Z" fill="#fff"/><rect x="-44" y="-34" width="88" height="14" rx="5" fill="#fff"/>`;
  if(c=="cartola")g+=`<rect x="-62" y="-52" width="124" height="12" rx="5" fill="#1e1e28"/><rect x="-38" y="-108" width="76" height="62" rx="6" fill="#1e1e28"/><rect x="-38" y="-62" width="76" height="12" fill="#c8202a"/>`;
  if(c=="coque")g+=`<circle cx="0" cy="-66" r="22" fill="${hc}"/>`;
  if(c=="capacete")g+=`<path d="M-58 -12C-58 -66 58 -66 58 -12Z" fill="#f2c21b"/><rect x="-66" y="-18" width="132" height="11" rx="4" fill="#d9a800"/><rect x="-9" y="-64" width="18" height="14" fill="#d9a800"/>`;
  if(c=="boina")g+=`<ellipse cx="6" cy="-44" rx="60" ry="22" fill="#2a3a6a"/><circle cx="8" cy="-64" r="5" fill="#2a3a6a"/>`;
  if(c=="chapeusol")g+=`<ellipse cx="0" cy="-36" rx="92" ry="15" fill="#e8c460"/><path d="M-42 -38C-42 -88 42 -88 42 -38Z" fill="#e8c460"/><rect x="-42" y="-48" width="84" height="9" fill="#c0392b" stroke="none"/>`;
  if(c=="rabo")g+=`<path d="M52 -30 C90 -30 90 20 60 30 C80 4 70 -16 48 -14Z" fill="${hc}"/>`;
  if(c=="policia")g+=`<path d="M-58 -14 C-58 -60 58 -60 58 -14Z" fill="#1e2a5a"/><rect x="-64" y="-18" width="128" height="10" rx="4" fill="#12182e"/><circle cx="0" cy="-36" r="8" fill="#ffd34a"/>`;
  g+=`</g>`; if(sil)g+=`</g>`; return g;
}
// ---------- cenarios
const nuvemPuf=(x,y,s,f="#fff")=>`<g transform="translate(${x},${y}) scale(${s})" stroke="${OL}" stroke-width="${SW/ s}" stroke-linejoin="round"><path d="M-70 20C-100 20 -100 -22 -64 -22C-60 -60 -6 -66 6 -34C30 -52 76 -34 66 -6C100 -4 100 20 70 20Z" fill="${f}"/></g>`;
function casas(y,seed,n=5){let g="";const cores=["#e8a838","#d8584a","#58a8d8","#8ac048","#c878c8","#f0f0e8"],tel=["#a8382a","#6a3a7a","#2a5a8a"];
  for(let i=0;i<n;i++){const x=i*150-30+rnd(seed+(i%5))*20,w=124,h=100+rnd(seed+i*3)*40,c=cores[Math.floor(rnd(seed+i*7)*cores.length)],t=tel[Math.floor(rnd(seed+i*5)*tel.length)];
   g+=`<g stroke="${OL}" stroke-width="${SW}" stroke-linejoin="round"><rect x="${x}" y="${y-h}" width="${w}" height="${h}" fill="${c}"/><path d="M${x-10} ${y-h}L${x+w/2} ${y-h-56}L${x+w+10} ${y-h}Z" fill="${t}"/><rect x="${x+14}" y="${y-h+22}" width="30" height="30" fill="#cfe9ff"/><rect x="${x+w-44}" y="${y-h+22}" width="30" height="30" fill="#cfe9ff"/><rect x="${x+w/2-14}" y="${y-48}" width="28" height="48" fill="#8a4a2a"/></g>`;}
  return g;}
function arvore(x,y,s){return `<g transform="translate(${x},${y}) scale(${s})" stroke="${OL}" stroke-width="${SW}"><rect x="-8" y="-40" width="16" height="50" fill="#7a4a2a"/><circle cx="0" cy="-70" r="40" fill="#4ea83a"/><circle cx="-22" cy="-52" r="26" fill="#58b840"/></g>`}
function bgRua(t,o){const hora=o.hora||"dia";const cor={dia:["#7ec8f0","#cfeaff"],noite:["#1a1f4a","#3a3f7a"],cinza:["#8a96a8","#c0c8d4"],fim:["#f0a860","#f8d890"]}[hora];
  let g=`<defs><linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${cor[0]}"/><stop offset="1" stop-color="${cor[1]}"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#ceu)"/>`;
  if(hora=="noite"){for(let i=0;i<30;i++)g+=`<circle cx="${rnd(i)*W}" cy="${rnd(i+50)*380}" r="${1+rnd(i+9)*2}" fill="#ffe9a0"/>`;g+=`<circle cx="450" cy="130" r="48" fill="#ffe27a" stroke="${OL}" stroke-width="4"/>`;}
  else if(hora!="cinza"){g+=`<g transform="translate(440,140)" opacity=".9">`+[...Array(12)].map((_,i)=>`<path d="M0 0L${Math.cos(i*Math.PI/6+t*.2)*400} ${Math.sin(i*Math.PI/6+t*.2)*400}" stroke="rgba(255,255,200,.18)" stroke-width="30"/>`).join("")+`<circle r="46" fill="#ffd93a" stroke="${OL}" stroke-width="4"/></g>`;}
  const dx=(t*8)%700; if(hora!="noite"){g+=nuvemPuf(100+dx%700-100,170,1.1,hora=="cinza"?"#aab2bf":"#fff")+nuvemPuf((380+dx*.6)%700-80,300,.8,hora=="cinza"?"#aab2bf":"#fff");}
  g+=`<path d="M-20 560Q150 430 300 540T620 500V700H-20Z" fill="${hora=="noite"?"#2a4a3a":"#7ec850"}" stroke="${OL}" stroke-width="4"/>`;
  g+=`<g transform="translate(${-(t*7)%150},0)">`+casas(640,o.seed||3,8)+`</g>`;
  g+=arvore(60,700,1.2)+arvore(520,700,1.1);
  g+=`<rect y="640" width="${W}" height="384" fill="${hora=="noite"?"#2f6a3a":"#62b43c"}" stroke="${OL}" stroke-width="4"/><rect y="800" width="${W}" height="150" fill="#5a5f6e" stroke="${OL}" stroke-width="4"/>`+[...Array(6)].map((_,i)=>`<rect x="${i*110-20+((t*0)%110)}" y="868" width="60" height="10" fill="#f6e04a"/>`).join("")+`<rect y="950" width="${W}" height="74" fill="#62b43c"/>`;
  if(hora=="noite")g+=`<rect width="${W}" height="${H}" fill="rgba(10,10,50,.28)"/>`; return g;}
function bgSala(t,o){const noite=o.hora=="noite";let g=`<rect width="${W}" height="${H}" fill="${noite?"#d9a96a":"#efd29a"}"/>`;
  for(let i=0;i<14;i++)g+=`<rect x="${i*44}" y="0" width="22" height="720" fill="rgba(160,100,40,.10)"/>`;
  g+=`<g stroke="${OL}" stroke-width="${SW}" stroke-linejoin="round"><rect y="720" width="${W}" height="304" fill="#b9793f"/><rect x="330" y="140" width="190" height="230" fill="${noite?"#1e2a5a":"#9edcff"}"/>`+(noite?`<path d="M440 180a34 34 0 1 0 30 56a28 28 0 1 1 -30 -56Z" fill="#ffd34a"/>`:`<circle cx="400" cy="210" r="20" fill="#fff"/>`)+`<path d="M425 140V370M330 255H520" stroke-width="6" fill="none"/><rect x="326" y="124" width="198" height="32" fill="#d83a2c"/><circle cx="120" cy="190" r="34" fill="#fff"/><path d="M120 190V168M120 190L138 196" fill="none" stroke-width="5"/><rect x="40" y="290" width="130" height="150" fill="#9ed0e8"/><circle cx="105" cy="350" r="26" fill="#f7d6b0"/><path d="M75 410Q105 360 135 410Z" fill="#2e9aa8"/></g>`; return g;}
function bgBurst(t,o){const c=o.cor||["#f7d34a","#f29a2e"];let g=`<rect width="${W}" height="${H}" fill="${c[0]}"/>`;for(let i=0;i<16;i++){const a=i*Math.PI/8+t*.15;g+=`<path d="M288 512L${288+Math.cos(a)*900} ${512+Math.sin(a)*900}L${288+Math.cos(a+.2)*900} ${512+Math.sin(a+.2)*900}Z" fill="${c[1]}" opacity=".55"/>`;}return g;}
function bgEscuro(t,o){return `<rect width="${W}" height="${H}" fill="#14121e"/><path d="M180 0H396L520 1024H56Z" fill="rgba(255,240,180,.10)"/><ellipse cx="288" cy="920" rx="230" ry="40" fill="rgba(255,240,180,.10)"/>`;}
function bgQuadro(t,o){let g=`<rect width="${W}" height="${H}" fill="#6a4426"/>`;for(let i=0;i<10;i++)g+=`<rect y="${i*104}" width="${W}" height="6" fill="rgba(0,0,0,.2)"/>`;g+=`<rect x="30" y="140" width="516" height="560" rx="10" fill="#c99a5a" stroke="${OL}" stroke-width="6"/>`;return g;}
function bgPredio(t,o){const u=o.u||0,p=(o.p0||0)+((o.p1||0)-(o.p0||0))*ease(u),FH=330,A=o.andares||[{},{},{},{}],top=330,hh=A.length*FH;
  let g=`<rect width="${W}" height="${H}" fill="#1f2450"/>`;for(let i=0;i<30;i++)g+=`<circle cx="${rnd(i)*W}" cy="${rnd(i+40)*H}" r="${1+rnd(i+80)*2}" fill="#fff" opacity=".6"/>`;
  g+=`<g transform="translate(0,${-p})" stroke="${OL}" stroke-width="6" stroke-linejoin="round"><path d="M20 ${top}L288 ${top-150}L556 ${top}Z" fill="#8a3a3a"/><rect x="30" y="${top}" width="516" height="${hh}" fill="#c9774a"/>`;
  A.forEach((a,i)=>{const y=top+i*FH;g+=`<rect x="60" y="${y+16}" width="456" height="${FH-32}" rx="8" fill="${a.cor||["#f3dfa8","#cfe6f0","#e8c8e0","#d8ecc0"][i%4]}"/><rect x="60" y="${y+FH-46}" width="456" height="30" fill="#8a5a3a"/>`;
    if(a.deco=="cama")g+=`<rect x="330" y="${y+FH-110}" width="170" height="64" rx="10" fill="#e84a4a"/><rect x="330" y="${y+FH-130}" width="50" height="34" rx="10" fill="#fff"/>`;
    if(a.deco=="mesa")g+=`<rect x="360" y="${y+FH-120}" width="140" height="14" fill="#6a3a1a"/><rect x="376" y="${y+FH-106}" width="10" height="60" fill="#6a3a1a"/><rect x="474" y="${y+FH-106}" width="10" height="60" fill="#6a3a1a"/>`;
    if(a.deco=="tv")g+=`<rect x="370" y="${y+60}" width="120" height="80" rx="8" fill="#1a1a2a"/><rect x="378" y="${y+68}" width="104" height="64" fill="${["#4a8fe0","#e0584a"][Math.floor(t*2)%2]}" opacity=".8" stroke="none"/>`;
    if(a.janela!==0)g+=`<rect x="90" y="${y+50}" width="90" height="100" fill="#7ec8f0" stroke-width="5"/><path d="M135 ${y+50}V${y+150}M90 ${y+100}H180" stroke-width="3"/>`;
    (a.atores||[]).forEach(q=>{g+=pessoa(Object.assign({},q,{y:y+(q.y||130)}),t);});
    if(a.pop)g+=popTxt(Object.assign({x:288,y:y+100},a.pop),t,Math.max(0,(o.lt||0)));});
  g+=`<rect x="0" y="${top+hh}" width="${W}" height="400" fill="#3a5a3a"/></g>`;return g;}
const BG={predio:bgPredio,rua:bgRua,sala:bgSala,burst:bgBurst,escuro:bgEscuro,quadro:bgQuadro};
const FX2={};
// ---------- props / efeitos
function chuva(x,y,w,h,t,dens,cor="#5aa8f0"){let g=`<g stroke="${cor}" stroke-width="4" stroke-linecap="round">`;for(let i=0;i<dens;i++){const px=x+rnd(i+1)*w,py=y+((rnd(i+9)*h+t*(380+rnd(i)*160))%h);g+=`<path d="M${px} ${py}l-5 18"/>`;}return g+`</g>`;}
function nuvem(o,t,lt){const x=o.x,y=o.y,s=o.s||1,k=o.tipo=="tempestade";let g=nuvemPuf(x,y+Math.sin(t*2)*4,s,k?"#4a4f66":"#aab2bf");
  g+=chuva(x-60*s,y+24*s,120*s,(o.h||150)*s,t,k?26:10);
  if(k&&Math.sin(t*5)>0.85)g+=`<path d="M${x} ${y+26*s}l-16 40l18 0l-14 44l36-56l-20 0l14-28Z" fill="#fff25a" stroke="${OL}" stroke-width="3"/>`;return g;}
function guarda(o,t){const x=o.x,y=o.y,s=o.s||1;return `<g transform="translate(${x},${y}) scale(${s})" stroke="${OL}" stroke-width="${SW}" stroke-linejoin="round"><path d="M0 0V80" fill="none" stroke-width="6"/><path d="M-80 0C-70 -60 70 -60 80 0Q60 -12 40 0Q20 -12 0 0Q-20 -12 -40 0Q-60 -12 -80 0Z" fill="${o.cor||"#d83a4c"}"/></g>`;}
function pilula(o,t,lt){const k=ease(lt/.25);return `<g transform="translate(${o.x},${o.y}) scale(${k})"><rect x="-${o.txt.length*12+16}" y="-26" width="${o.txt.length*24+32}" height="52" rx="26" fill="#ffd02a" stroke="${OL}" stroke-width="4"/><text y="10" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="30" fill="${OL}">${o.txt}</text></g>`;}
function popTxt(o,t,lt){const fs0=o.fs||96,w0=String(o.txt||"").length*fs0*0.72,mw=Math.min(1,440/Math.max(w0,1)),o2={...o,fs:Math.round(fs0*mw)};o=o2;const hw=Math.min(w0*mw,440)/2+50;o.x=Math.min(576-hw,Math.max(hw,o.x));o.y=Math.max(o.y,(o.fs)*0.95+14);const k=ease(lt/.18)*(1+0.08*Math.sin(lt*30)*Math.max(0,1-lt*3));return `<g transform="translate(${o.x},${o.y}) rotate(${o.rot||-8}) scale(${k})"><text text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="${o.fs||96}" fill="${o.cor||"#ffd02a"}" stroke="${OL}" stroke-width="12" paint-order="stroke" stroke-linejoin="round">${o.txt}</text></g>`;}
function balao(o,t,lt,inner){const k=ease(lt/.3);return `<g transform="translate(${o.x},${o.y}) scale(${k})" stroke="${OL}" stroke-width="4"><circle cx="-80" cy="170" r="9" fill="#fff"/><circle cx="-60" cy="140" r="14" fill="#fff"/><circle r="110" fill="#fff"/><g stroke="none">${inner||""}</g></g>`;}
function lupa(o,t){return `<g transform="translate(${o.x},${o.y}) rotate(${-30+Math.sin(t*3)*6}) scale(${o.s||1})" stroke="${OL}" stroke-width="6"><circle r="60" fill="rgba(180,230,255,.35)"/><path d="M42 42L110 110" stroke-width="16"/></g>`;}
function placa(o,t,lt){return `<g transform="translate(${o.x},${o.y}) rotate(${o.rot||0}) scale(${ease(lt/.2)})" stroke="${OL}" stroke-width="4"><rect x="-7" y="30" width="14" height="150" fill="#7a4a2a"/><rect x="-120" y="-50" width="240" height="90" rx="10" fill="${o.cor||"#fff"}"/><text y="${o.fs?10:14}" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="${o.fs||34}" fill="${OL}" stroke="none">${o.txt}</text></g>`;}
function velocidade(t){let g=`<g stroke="rgba(255,255,255,.7)" stroke-width="5">`;for(let i=0;i<22;i++){const a=rnd(i)*Math.PI*2,r0=260+rnd(i+3)*60,r1=r0+140+rnd(i+6)*200;g+=`<path d="M${288+Math.cos(a)*r0} ${512+Math.sin(a)*r0*1.5}L${288+Math.cos(a)*r1} ${512+Math.sin(a)*r1*1.5}"/>`;}return g+`</g>`;}
function coracoes(o,t){let g="";for(let i=0;i<8;i++){const y=o.y-((t*60+i*40)%240),x=o.x+Math.sin(t*3+i)*30+i*14-50;g+=`<path d="M${x} ${y}c-8-12-24-2-14 10l14 12l14-12c10-12-6-22-14-10Z" fill="#ff5a8a" stroke="${OL}" stroke-width="2"/>`;}return g;}
function fxMaskBinoculo(){return `<defs><mask id="bin"><rect width="${W}" height="${H}" fill="#fff"/><circle cx="190" cy="512" r="150" fill="#000"/><circle cx="386" cy="512" r="150" fill="#000"/></mask></defs><rect width="${W}" height="${H}" fill="#000" mask="url(#bin)"/>`;}
// ---------- beat -> svg
function desenhaBeat(b,t,lt,dur){
  let g=(BG[b.bg||"rua"]||bgRua)(t,Object.assign({u:lt/dur,lt:lt},b.bgo||{}));
  if(b.bg=="quadro"){(b.fotos||[]).forEach((f,i)=>{const x=70+(i%3)*160,y=180+Math.floor(i/3)*210;g+=`<g transform="translate(${x},${y}) rotate(${(i%2?4:-4)})"><rect width="130" height="160" fill="#fff" stroke="${OL}" stroke-width="3"/><g transform="translate(65,70) scale(.8)">${pessoa(Object.assign({x:0,y:0,s:.8,busto:1},f),t)}</g></g>`;});}
  for(const a of (b.atores||[])){const aa=Object.assign({},a);if(a.entra){const u=ease((lt-(a.delay||0))/.35);aa.x=a.x+(1-u)*a.entra;} if(a.pula)aa.y=a.y-Math.abs(Math.sin(lt*8))*30; g+=pessoa(aa,t);}
  for(const f of (b.fx||[])){const l2=lt-(f.t||0);if(l2<0)continue;
    if(f.k=="nuvem")g+=nuvem(f,t,l2);else if(f.k=="guarda")g+=guarda(f,t);else if(f.k=="pilula")g+=pilula(f,t,l2);else if(f.k=="pop")g+=popTxt(f,t,l2);
    else if(f.k=="balao")g+=balao(f,t,l2,(f.atores||[]).map(a=>pessoa(a,t)).join("")+(f.txt?`<text y="12" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="${f.fs||44}" fill="${OL}">${f.txt}</text>`:""));
    else if(f.k=="lupa")g+=lupa(f,t);else if(f.k=="placa")g+=placa(f,t,l2);else if(f.k=="vel")g+=velocidade(t);else if(f.k=="chuva")g+=chuva(0,f.y||0,W,f.h||900,t,f.n||40);else if(f.k=="cora")g+=coracoes(f,t);else if(f.k=="svg")g+=f.s;else if(FX2[f.k])g+=FX2[f.k](f,t,l2,b);}
  return g;}
function legenda(words,t,chaves,b){
  const ws=words.filter(x=>x.t0>=b.t0-0.05&&x.t0<b.t1);if(!ws.length)return"";
  let i=ws.findIndex(x=>t>=x.t0&&t<x.t1);if(i<0){i=t<ws[0].t0?0:ws.length-1;}
  let ini=0,n=0,len=0;const grp=[];for(let k=0;k<ws.length;k++){if(n>=3||len+ws[k].w.length>22){grp.push([ini,k]);ini=k;n=0;len=0;}n++;len+=ws[k].w.length+1;}grp.push([ini,ws.length]);
  const g=grp.find(([a,b2])=>i>=a&&i<b2)||grp[grp.length-1];const ch=ws.slice(g[0],g[1]);
  const nz=x=>x.toLowerCase().replace(/[^\p{L}\p{N}-]/gu,"");
  const tx=ch.map(x=>`<tspan fill="${(chaves||[]).some(c=>nz(x.w)==nz(c))?"#ffd02a":"#fff"}">${x.w.replace(/&/g,"&amp;")} </tspan>`).join("");
  return `<g font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="44" text-anchor="middle" paint-order="stroke" stroke="#1a1420" stroke-width="9" stroke-linejoin="round"><text x="288" y="860">${tx}</text></g>`;}
function frame(t){
  const S=window.SPEC,svg=document.getElementById("s");
  let bi=S.beats.findIndex(b=>t>=b.t0&&t<b.t1);if(bi<0)bi=S.beats.length-1;const b=S.beats[bi],lt=t-b.t0,dur=b.t1-b.t0,u=lt/dur;
  const c=b.cam||{};let z=(c.z0||1.04)+((c.z1||1.12)-(c.z0||1.04))*ease(u),fx=c.fx??288,fy=c.fy??512;if(dur>2.5&&u>0.5){z*=1.22;fx=(c.fx2??fx);fy=(c.fy2??(fy-60));}fx+=(c.dx||0)*(u-.5);
  const sh=b.shake?Math.sin(t*60)*5*Math.max(0,1-lt*2):0;
  const slide=Math.max(0,1-lt/0.12),sx=slide*70;
  let inner=desenhaBeat(b,t,lt,dur);
  let g=`<defs><filter id="papel" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .3  0 0 0 0 .2  0 0 0 0 .1  0 0 0 .2 0"/></filter><radialGradient id="vg" cx=".5" cy=".5" r=".75"><stop offset=".62" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1a0a30" stop-opacity=".42"/></radialGradient><filter id="sil" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 .08  0 0 0 0 .06  0 0 0 0 .12  0 0 0 1 0"/></filter><filter id="mb" x="-20%" y="0" width="140%" height="100%"><feGaussianBlur stdDeviation="${slide*14} 0"/></filter></defs>`;
  g+=`<g filter="url(#mb)"><g transform="translate(${sx+sh},${sh}) translate(${fx},${fy}) scale(${z}) translate(${-fx},${-fy})">${inner}</g></g>`;
  if(b.binoculo)g+=fxMaskBinoculo();
  g+=`<rect width="${W}" height="${H}" filter="url(#papel)"/><rect width="${W}" height="${H}" fill="url(#vg)"/>`;
  if(b.escurece)g+=`<rect width="${W}" height="${H}" fill="rgba(0,0,0,${b.escurece})"/>`;
  g+=legenda(S.palavras,t,b.chave,b);
  svg.innerHTML=g;}
window.frame=frame;
