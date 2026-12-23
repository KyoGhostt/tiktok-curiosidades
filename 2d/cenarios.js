// Cenarios extras + multidao/fila. Carregado depois de motor.js (usa OL, SW, W, H, rnd, ease, pessoa, BG, FX2).
const ST=(w=SW)=>`stroke="${OL}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
const PELES=["a","b","c","d","e"],CABS=["#2a1a12","#1a1210","#8a4a1e","#e8e8ee","#c8a040","#d8602a","#3a2418"],CAMS=["#d83a4c","#2e9aa8","#4a8fe0","#8ac048","#b85aa0","#e8a838","#7a5ac8","#e8602c","#58a8a0"],CALCS=["#3a3a48","#3b5b9a","#6a2a3a","#2d3040","#5a4a30"],HATS=[null,null,"rabo","coque","boina","chapeusol"],ACES=[null,null,null,"bigode","oculos"];
function figurante(seed,x,y,s,over={}){const r=k=>rnd(seed*7.31+k),pk=(a,k)=>a[Math.floor(r(k)*a.length)];
  return Object.assign({p:"fig",pele:pk(PELES,1),cabelo:pk(CABS,2),camisa:pk(CAMS,3),calca:pk(CALCS,4),chapeu:pk(HATS,5),acess:pk(ACES,6),listra:r(7)>.75?1:0,seed,x,y,s},over);}
function ceu(t,hora="dia",sol=true){const cor={dia:["#7ec8f0","#cfeaff"],noite:["#1a1f4a","#3a3f7a"],cinza:["#8a96a8","#c0c8d4"],fim:["#f0a860","#f8d890"]}[hora]||["#7ec8f0","#cfeaff"];
  let g=`<defs><linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${cor[0]}"/><stop offset="1" stop-color="${cor[1]}"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#ceu)"/>`;
  if(hora=="noite"){for(let i=0;i<40;i++)g+=`<circle cx="${rnd(i)*W}" cy="${rnd(i+50)*420}" r="${1+rnd(i+9)*2}" fill="#ffe9a0" opacity="${.5+.5*Math.abs(Math.sin(t*2+i))}"/>`;g+=`<circle cx="470" cy="120" r="46" fill="#ffe27a" ${ST(4)}/><circle cx="486" cy="108" r="40" fill="#1a1f4a" opacity=".0"/>`;}
  else{if(sol&&hora!="cinza")g+=`<g transform="translate(110,130)">`+[...Array(10)].map((_,i)=>`<path d="M0 0L${Math.cos(i*Math.PI/5+t*.2)*420} ${Math.sin(i*Math.PI/5+t*.2)*420}" stroke="rgba(255,255,200,.16)" stroke-width="34"/>`).join("")+`<circle r="44" fill="#ffd93a" ${ST(4)}/></g>`;
    const k=hora=="cinza"?"#aab2bf":"#fff",d=(t*10)%800;g+=nuvemPuf((90+d)%800-120,170,1.1,k)+nuvemPuf((400+d*.6)%800-120,290,.8,k);}
  return g;}
function agua(y0,y1,t,cor="#3f9ad8"){let g=`<rect y="${y0}" width="${W}" height="${y1-y0}" fill="${cor}" ${ST()}/>`;for(let i=0;i<9;i++){const y=y0+14+i*((y1-y0-20)/9);g+=`<path d="M0 ${y}`+[...Array(8)].map((_,k)=>`Q${k*80+40+Math.sin(t*2+i)*14} ${y+(k%2?-9:9)} ${k*80+80} ${y}`).join("")+`" fill="none" stroke="rgba(255,255,255,.45)" stroke-width="4"/>`;}return g;}
const cone=(x,y,s=1)=>`<g transform="translate(${x},${y}) scale(${s})" ${ST(3)}><path d="M-20 0L-12 -52L12 -52L20 0Z" fill="#ff7a1a"/><rect x="-24" y="-6" width="48" height="10" rx="3" fill="#2b2230"/><path d="M-15 -26L15 -26L12 -40L-12 -40Z" fill="#fff"/></g>`;
const flor=(x,y,c="#ff5a8a")=>`<g ${ST(2)}><path d="M${x} ${y}V${y-22}" fill="none"/><circle cx="${x}" cy="${y-26}" r="7" fill="${c}"/></g>`;
// ---------- PONTE (obra parada / promessa)
function bgPonte(t,o){const hora=o.hora||"dia",u=o.u||0;let g=ceu(t,hora);
  g+=`<path d="M-20 560Q100 470 220 540T460 520T620 560V600H-20Z" fill="${hora=="noite"?"#2a4a3a":"#8fd070"}" ${ST()}/>`;
  g+=[0,1,2,3,4,5].map(i=>`<g ${ST(3)}><rect x="${20+i*96}" y="${470-rnd(i+3)*70}" width="60" height="${130+rnd(i+3)*70}" fill="${["#9aa8c0","#b8c0d0","#8896b0"][i%3]}"/></g>`).join("");
  g+=agua(600,800,t,hora=="noite"?"#27508a":"#3f9ad8");
  // margem esquerda/direita + pilares
  g+=`<g ${ST(5)}><path d="M-20 640H130L170 800H-20Z" fill="#8a6a3a"/><path d="M596 640H446L406 800H596Z" fill="#8a6a3a"/>`;
  g+=`<rect x="96" y="470" width="52" height="330" fill="#bdbdbd"/><rect x="428" y="470" width="52" height="330" fill="#bdbdbd"/>`;
  g+=`<rect x="30" y="470" width="190" height="30" fill="#d6d6d6"/><rect x="356" y="470" width="190" height="30" fill="#d6d6d6"/>`;   // tabuleiro so nos cantos
  g+=`<path d="M220 470L300 440" stroke="#9a9a9a" stroke-width="10" fill="none"/><path d="M356 470L276 440" stroke="#9a9a9a" stroke-width="10" fill="none"/></g>`; // ferros pra fora
  // andaime
  g+=`<g ${ST(3)} fill="none">`+[...Array(4)].map((_,i)=>`<rect x="${34+i*46}" y="350" width="46" height="120" stroke="#e8a838"/><path d="M${34+i*46} 350L${80+i*46} 470M${80+i*46} 350L${34+i*46} 470" stroke="#e8a838"/>`).join("")+`</g>`;
  // guindaste
  const sw=Math.sin(t*1.2)*10;g+=`<g ${ST(5)}><rect x="486" y="250" width="22" height="220" fill="#f2c21b"/><path d="M497 250L330 230L330 262L497 282Z" fill="#f2c21b"/><path d="M497 250L548 240" fill="none"/><path d="M340 246V${330+sw}" stroke="#444" stroke-width="3" fill="none"/><rect x="${324+sw}" y="${330+sw}" width="30" height="22" fill="#cc3a3a"/></g>`;
  g+=`<path d="M-20 780Q140 760 300 790T620 770V1030H-20Z" fill="${hora=="noite"?"#6a5a3a":"#c9a06a"}" ${ST(5)}/><path d="M-20 860Q200 840 420 870T620 850V1030H-20Z" fill="${hora=="noite"?"#2f6a3a":"#7ec850"}" ${ST(4)}/>`;
  // grama no canteiro + cones + placa
  for(let i=0;i<9;i++)g+=flor(40+i*60+rnd(i)*20,830+rnd(i+4)*50,["#ff5a8a","#ffd02a","#fff"][i%3]);
  g+=cone(70,870,1.1)+cone(500,880,1.1)+cone(280,930,1.0);
  g+=`<g transform="translate(288,300)" ${ST(5)}><rect x="-150" y="-56" width="300" height="130" rx="8" fill="#fff"/><rect x="-136" y="-44" width="272" height="68" fill="#bfe3ff" ${ST(3)}/><path d="M-130 12Q0 -52 130 12" fill="none" stroke="#6a8aa8" stroke-width="8"/><path d="M-130 12H130" stroke="#6a8aa8" stroke-width="6"/><text y="58" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="24" fill="${OL}" stroke="none">PONTE NOVA — EM BREVE</text><rect x="-8" y="74" width="16" height="130" fill="#8a5a2a"/></g>`;
  g+=`<g transform="translate(288,790) rotate(-3)" ${ST(4)}><rect x="-128" y="-26" width="256" height="52" rx="6" fill="#ffd02a"/><text y="12" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="34" fill="${OL}" stroke="none">OBRA PARADA</text></g>`;
  if(hora=="noite")g+=`<rect width="${W}" height="${H}" fill="rgba(10,10,50,.28)"/>`;return g;}
// ---------- FILA da prefeitura
function bgFila(t,o){const n=47+Math.floor((t*0.4)%2);let g=`<rect width="${W}" height="${H}" fill="#e8dcc0"/>`;
  g+=[...Array(7)].map((_,i)=>`<rect x="${i*90-10}" y="0" width="4" height="640" fill="rgba(120,90,50,.15)"/>`).join("");
  g+=`<g ${ST(5)}><rect x="0" y="560" width="${W}" height="30" fill="#b89a6a"/>`;
  g+=`<path d="M0 790L${W} 790V${H}H0Z" fill="#d8d0c0"/>`+[...Array(14)].map((_,i)=>`<path d="M${i*90-150} ${H}L${i*40+80} 790" stroke="rgba(120,110,90,.35)" stroke-width="3" fill="none"/>`).join("")+[...Array(5)].map((_,i)=>`<path d="M0 ${800+i*i*14} H${W}" stroke="rgba(120,110,90,.35)" stroke-width="3" fill="none"/>`).join("");
  // guiches
  [60,258,456].forEach((x,i)=>{g+=`<rect x="${x-50}" y="330" width="150" height="240" fill="#a07a4a"/><rect x="${x-34}" y="350" width="118" height="130" fill="#cfeaf5"/><g transform="translate(${x+25},470) scale(.5)">${pessoa({p:"fig",x:0,y:0,s:1,busto:1,pele:PELES[i+1],camisa:["#4a4f66","#2a4a9a","#7a3a5a"][i],emo:["bravo","smile","triste"][i],cabelo:CABS[i],seed:9+i})}</g><rect x="${x-34}" y="480" width="118" height="14" fill="#6a4a2a"/><text x="${x+25}" y="322" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="26" fill="${OL}" stroke="none">GUICHÊ ${i+1}</text>`;});
  // painel senha
  g+=`<rect x="170" y="150" width="236" height="120" rx="12" fill="#1c1c24"/><text x="288" y="188" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="22" fill="#ffd02a" stroke="none">SENHA ATUAL</text><text x="288" y="252" text-anchor="middle" font-family="DejaVu Sans Mono,monospace" font-weight="900" font-size="64" fill="#ff3a3a" stroke="none">${String(n).padStart(3,"0")}</text>`;
  g+=`<circle cx="70" cy="190" r="50" fill="#fff"/><path d="M70 190V158M70 190L92 200" stroke-width="6" fill="none"/><rect x="440" y="130" width="110" height="70" fill="#fff"/><text x="495" y="172" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-weight="900" font-size="20" fill="${OL}" stroke="none">AVISO</text>`;
  g+=`</g>`;return g;}
FX2.fila=(f,t,lt)=>{const seed=f.seed||11,rows=[[700,1.1],[612,.92],[532,.78],[458,.66]],per=3;let ps=[],ropes="";
  rows.forEach(([y,s],r)=>{ropes+=`<g ${ST(3)}><rect x="30" y="${y+40*s}" width="12" height="${100*s}" fill="#d8a82a"/><rect x="534" y="${y+40*s}" width="12" height="${100*s}" fill="#d8a82a"/><path d="M42 ${y+60*s}Q288 ${y+100*s} 534 ${y+60*s}" fill="none" stroke="#c8202a" stroke-width="${7*s}"/></g>`;
    for(let k=0;k<per;k++){const idx=r*per+k,xx=(r%2?[420,288,156]:[156,288,420])[k]+(rnd(seed+idx)-.5)*40;ps.push(figurante(seed+idx,xx,y,s,{emo:["bravo","triste","smile","medo","bravo"][idx%5],gesto:idx%4==1?"ombros":undefined,olha:(idx%3)-1,fala:0}));}});
  let g="";rows.forEach((_,r)=>{const row=ps.slice(r*per,r*per+per);g=ropes.split("</g>")[r]?g:g;});
  // fundo -> frente: linhas de tras primeiro
  g="";for(let r=rows.length-1;r>=0;r--){const [y,s]=rows[r];g+=`<g ${ST(3)}><rect x="30" y="${y+40*s}" width="12" height="${100*s}" fill="#d8a82a"/><rect x="534" y="${y+40*s}" width="12" height="${100*s}" fill="#d8a82a"/><path d="M42 ${y+60*s}Q288 ${y+100*s} 534 ${y+60*s}" fill="none" stroke="#c8202a" stroke-width="${7*s}"/></g>`+ps.slice(r*per,r*per+per).map(p=>pessoa(p,t)).join("");}
  const z=ps[4];g+=`<g font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" fill="#fff" ${ST(3)}><text x="${z.x+36}" y="${z.y-70+Math.sin(t*3)*6}" font-size="38">Z</text><text x="${z.x+62}" y="${z.y-104+Math.sin(t*3+1)*6}" font-size="28">z</text></g>`;return g;};
FX2.multidao=(f,t,lt)=>{const N=f.n||8,seed=f.seed||5;let a=[];for(let k=0;k<N;k++){const y=(f.y0||600)+((k%3)/2+(rnd(seed+k)-.5)*.25)*((f.y1||720)-(f.y0||600)),q=(y-(f.y0||600))/Math.max(1,(f.y1||720)-(f.y0||600)),s=(f.s0||.8)+q*((f.s1||1.15)-(f.s0||.8)),x=(f.x0||40)+((k*0.618+.1)%1)*((f.x1||536)-(f.x0||40));a.push(figurante(seed+k,x,y,s,Object.assign({emo:f.emo||"smile"},f.over||{})));}
  a.sort((p,q)=>p.y-q.y);return a.map(p=>(f.guarda?guarda({x:p.x,y:p.y-148*p.s,s:p.s*.95,cor:CAMS[Math.floor(rnd(p.seed)*CAMS.length)]},t):"")+pessoa(p,t)).join("");};
FX2.obreiro=(f,t)=>pessoa(figurante(f.seed||3,f.x,f.y,f.s||1,{chapeu:"capacete",colete:1,acess:"bigode",emo:f.emo||"triste",gesto:f.gesto||"ombros"}),t);
FX2.zzz=(f,t)=>`<g font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" fill="#fff" ${ST(3)}><text x="${f.x}" y="${f.y+Math.sin(t*3)*6}" font-size="${f.fs||44}">Z</text><text x="${f.x+30}" y="${f.y-34+Math.sin(t*3+1)*6}" font-size="${(f.fs||44)*.75}">z</text><text x="${f.x+52}" y="${f.y-64+Math.sin(t*3+2)*6}" font-size="${(f.fs||44)*.55}">z</text></g>`;
// ---------- PREFEITURA (fachada)
function bgPrefeitura(t,o){const hora=o.hora||"dia";let g=ceu(t,hora);
  g+=`<g ${ST(6)}><rect y="800" width="${W}" height="${H-800}" fill="#9aa09a"/><rect y="760" width="${W}" height="50" fill="${hora=="noite"?"#2f6a3a":"#7ec850"}"/>`;
  g+=`<path d="M40 300L288 170L536 300Z" fill="#c8b08a"/><rect x="60" y="300" width="456" height="40" fill="#e6d6b0"/><circle cx="288" cy="255" r="34" fill="#fff"/><path d="M288 255V234M288 255L304 262" stroke-width="5" fill="none"/>`;
  g+=`<rect x="70" y="340" width="436" height="420" fill="#efe2bf"/>`+[0,1,2,3,4].map(i=>`<rect x="${86+i*92}" y="340" width="32" height="420" fill="#fff6dc"/>`).join("")+`<rect x="226" y="520" width="124" height="240" fill="#7a4a2a"/><path d="M288 520V760" stroke-width="4"/><path d="M40 760H536L560 800H16Z" fill="#d8d0b8"/>`;
  g+=`<rect x="100" y="400" width="80" height="110" fill="#bfe3ff"/><rect x="396" y="400" width="80" height="110" fill="#bfe3ff"/><rect x="190" y="360" width="196" height="46" rx="6" fill="#2a4a9a"/><text x="288" y="394" text-anchor="middle" font-family="Montserrat,DejaVu Sans,sans-serif" font-weight="900" font-size="30" fill="#fff" stroke="none">PREFEITURA</text>`;
  const w=Math.sin(t*4)*8;g+=`<rect x="526" y="120" width="8" height="190" fill="#777"/><path d="M534 130Q${560+w} 126 ${586} 138Q${560-w} 160 534 156Z" fill="#2e9a4a"/>`;g+=`</g>`;
  if(o.sol){g+=`<path d="M288 0L120 800H456Z" fill="rgba(255,240,150,.28)"/>`;}
  if(hora=="noite")g+=`<rect width="${W}" height="${H}" fill="rgba(10,10,50,.3)"/>`;return g;}
// ---------- COZINHA
function bgCozinha(t,o){let g=`<rect width="${W}" height="${H}" fill="#f4e2a8"/>`+[...Array(8)].map((_,i)=>[...Array(6)].map((_,j)=>`<rect x="${i*76}" y="${j*70+360}" width="72" height="66" fill="${(i+j)%2?"#fff4d0":"#f8e6b0"}" ${ST(1.5)}/>`).join("")).join("");
  g+=`<g ${ST(5)}><rect y="700" width="${W}" height="324" fill="#b9793f"/><rect x="40" y="130" width="170" height="220" fill="#9edcff"/><path d="M125 130V350M40 240H210" stroke-width="4"/><path d="M30 120Q60 200 30 300M220 120Q190 200 220 300" fill="#e86a7a" stroke="#c84a5a"/>`;
  g+=`<rect x="330" y="470" width="220" height="250" fill="#d0d0d8"/><rect x="346" y="500" width="188" height="14" fill="#8a8a98"/><circle cx="380" cy="440" r="22" fill="#444"/><rect x="354" y="405" width="150" height="40" rx="8" fill="#6a6a78"/><path d="M350 405h160l-14 -80h-132Z" fill="#9a9aa8"/>`;
  for(let i=0;i<4;i++){const k=((t*.7+i*.25)%1);g+=`<path d="M${400+i*26} ${330-k*90}q-14 -20 0 -40q14 -20 0 -40" fill="none" stroke="rgba(255,255,255,.75)" stroke-width="7" opacity="${1-k}"/>`;}
  g+=`<rect x="330" y="720" width="220" height="30" fill="#7a5a30"/><circle cx="100" cy="470" r="46" fill="#fff"/><path d="M100 470V438M100 470L122 480" stroke-width="5" fill="none"/><rect x="40" y="540" width="200" height="12" fill="#7a5a30"/><rect x="60" y="500" width="30" height="40" fill="#d84a4a"/><rect x="100" y="506" width="30" height="34" fill="#4a9ad8"/><rect x="140" y="500" width="30" height="40" fill="#8ac048"/></g>`;return g;}
// ---------- CASA DO PREFEITO (noite) / TELHADOS
function bgMansao(t,o){const hora=o.hora||"noite";let g=ceu(t,hora);
  g+=`<g ${ST(6)}><rect y="760" width="${W}" height="${H-760}" fill="#2f6a3a"/><path d="M60 330L288 190L516 330Z" fill="#6a3a5a"/><rect x="80" y="330" width="416" height="430" fill="#d8b890"/>`;
  [[110,380],[250,380],[390,380],[110,560],[390,560]].forEach(([x,y],i)=>g+=`<rect x="${x}" y="${y}" width="76" height="110" fill="${i==1?"#ffe27a":"#ffd86a"}"/><path d="M${x+38} ${y}V${y+110}M${x} ${y+55}H${x+76}" stroke-width="3"/>`);
  g+=`<rect x="236" y="590" width="104" height="170" fill="#6a3a1a"/><circle cx="326" cy="680" r="6" fill="#ffd02a"/>`;
  g+=`<rect y="700" width="${W}" height="14" fill="#444"/>`+[...Array(15)].map((_,i)=>`<rect x="${i*40-6}" y="650" width="12" height="130" fill="#333"/><path d="M${i*40-6} 650l6 -16l6 16Z" fill="#333"/>`).join("")+`<g transform="translate(60,640)"><rect x="-4" y="-120" width="8" height="130" fill="#555"/><circle cy="-128" r="18" fill="#ffe27a"/></g>`;
  g+=arvore(40,780,1.3)+arvore(540,780,1.2)+`</g>`;if(hora=="noite")g+=`<rect width="${W}" height="${H}" fill="rgba(10,10,50,.25)"/>`;return g;}
function bgTelhados(t,o){const u=o.u||0,e0=o.e0||0,e1=o.e1??1,ext=e0+(e1-e0)*ease(Math.min(1,u*1.4));let g=ceu(t,"noite");
  const row=(y,c,seed,h0)=>{let s="";for(let i=0;i<7;i++){const x=i*95-30,h=h0+rnd(seed+i)*60;s+=`<g ${ST(4)}><rect x="${x}" y="${y-h}" width="86" height="${h+200}" fill="${c}"/><path d="M${x-8} ${y-h}L${x+43} ${y-h-46}L${x+94} ${y-h}Z" fill="#5a3a4a"/><rect x="${x+20}" y="${y-h+20}" width="22" height="28" fill="${rnd(seed+i*3)>.5?"#ffe27a":"#2a3060"}"/></g>`;}return s;};
  g+=row(560,"#4a4f7a",3,60)+row(650,"#6a6a9a",9,70);
  g+=`<g ${ST(5)}><path d="M-20 ${470+ext*0} L${-20+620*ext} ${470+170*ext}" stroke="#7a8090" stroke-width="40" fill="none"/><path d="M-20 ${470} L${-20+620*ext} ${470+170*ext}" stroke="#a8b0c0" stroke-width="22" fill="none"/></g>`;
  g+=`<g ${ST(5)}><rect x="340" y="610" width="220" height="190" fill="#e8a838"/><path d="M326 610L450 530L574 610Z" fill="#c84a3a"/><rect x="380" y="650" width="40" height="40" fill="#ffe27a"/><rect x="470" y="650" width="40" height="40" fill="#ffe27a"/><rect x="505" y="545" width="28" height="50" fill="#8a4a3a"/></g>`;
  if(ext>.8){const w=Math.max(0,(ext-.8)/.2);g+=`<path d="M${500} ${470+170*ext*.85}V${620}" stroke="#5aa8f0" stroke-width="${6*w}" stroke-dasharray="14 12" stroke-dashoffset="${-t*80}" fill="none"/>`+chuva(380,560,190,260,t,16)+nuvemPuf(450,520,.7,"#4a4f66");}
  g+=`<rect y="770" width="${W}" height="${H-770}" fill="#2f4a3a" ${ST(5)}/><rect y="900" width="${W}" height="110" fill="#3a3f4e" ${ST(5)}/>`;return g;}
// ---------- CIDADE (panoramica)
function bgCidade(t,o){const hora=o.hora||"dia";let g=ceu(t,hora);const pan=(o.pan||0)*ease(o.u||0);
  const pred=(y,seed,cor,n)=>{let s="";for(let i=0;i<n;i++){const x=i*84-40-pan*.3,h=140+rnd(seed+i)*260,c=cor[Math.floor(rnd(seed+i*2)*cor.length)];s+=`<g ${ST(4)}><rect x="${x}" y="${y-h}" width="76" height="${h+200}" fill="${c}"/>`+[...Array(Math.floor(h/46))].map((_,j)=>`<rect x="${x+12}" y="${y-h+14+j*46}" width="18" height="26" fill="${hora=="noite"&&rnd(seed+i*9+j)>.4?"#ffe27a":"#cfeaff"}" stroke="none"/><rect x="${x+44}" y="${y-h+14+j*46}" width="18" height="26" fill="${hora=="noite"&&rnd(seed+i*7+j)>.4?"#ffe27a":"#cfeaff"}" stroke="none"/>`).join("")+`</g>`;}return s;};
  g+=pred(640,3,["#a8b4cc","#b8c0d0","#98a8c0"],8)+pred(720,17,["#d8a878","#c8887a","#a8c0a0","#e8c878"],8);
  g+=`<g ${ST(5)}><rect y="720" width="${W}" height="${H-720}" fill="#6a6f7e"/><rect y="860" width="${W}" height="12" fill="#f6e04a" stroke="none"/></g><g ${ST(5)}><rect x="${430-pan*.5}" y="330" width="70" height="330" fill="#d8c090"/><path d="M${424-pan*.5} 330L${465-pan*.5} 260L${506-pan*.5} 330Z" fill="#8a3a3a"/><circle cx="${465-pan*.5}" cy="392" r="22" fill="#fff"/></g>`;
  if(hora=="noite")g+=`<rect width="${W}" height="${H}" fill="rgba(10,10,50,.25)"/>`;return g;}
// ---------- MERCADO
function bgMercado(t,o){let g=ceu(t,o.hora||"dia");g+=casas(560,5,5)+`<g ${ST(5)}><rect y="700" width="${W}" height="${H-700}" fill="#caa070"/>`;
  [[20,"#d8584a"],[210,"#4a8fe0"],[400,"#58b840"]].forEach(([x,c],i)=>{g+=`<path d="M${x} 420L${x+170} 420L${x+150} 500L${x+20} 500Z" fill="${c}"/>`+[0,1,2,3].map(k=>`<path d="M${x+k*42} 420L${x+k*42+21} 420L${x+k*42+17} 500L${x+k*42+4} 500Z" fill="#fff" stroke="none" opacity=".8"/>`).join("")+`<rect x="${x+8}" y="500" width="8" height="230" fill="#7a5a30"/><rect x="${x+154}" y="500" width="8" height="230" fill="#7a5a30"/><rect x="${x+6}" y="640" width="160" height="70" fill="#a8783e"/>`+[0,1,2,3,4].map(k=>`<circle cx="${x+24+k*30}" cy="634" r="14" fill="${["#e84a3a","#ffd02a","#6ac048","#ff9a2a","#c84ac8"][(k+i)%5]}"/>`).join("");});
  return g+`</g>`;}
Object.assign(BG,{ponte:bgPonte,fila:bgFila,prefeitura:bgPrefeitura,cozinha:bgCozinha,mansao:bgMansao,telhados:bgTelhados,cidade:bgCidade,mercado:bgMercado});
