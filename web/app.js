"use strict";
const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)],clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const COL={rojo:"#ff4254",verde:"#34d38c",amarillo:"#ffd228",morado:"#b084ff",blanco:"#ffffff"},FMT={"16:9":[1920,1080],"9:16":[1080,1920],"1:1":[1080,1080],"4:5":[1080,1350]};
const el=(t,p={},...h)=>{const e=document.createElement(t);for(const k in p)k in e&&k!="list"?e[k]=p[k]:e.setAttribute(k,p[k]);e.append(...h);return e};
const min=s=>`${Math.floor(s/60)}:${(s%60).toFixed(1).padStart(4,"0")}`,base=r=>r.split(/[\\/]/).pop();
let tAviso;function aviso(t,mal){const a=$("#aviso");a.textContent=t;a.className="on"+(mal?" mal":"");clearTimeout(tAviso);tAviso=setTimeout(()=>a.className="",mal?6000:2600)}
async function api(r,cuerpo){let x;try{x=await fetch("/api/"+r,cuerpo?{method:"POST",headers:{"X-TitanCut":"1"},body:JSON.stringify(cuerpo)}:{})}catch{throw Error("TitanCut está cerrado. Vuelve a abrirlo.")}const j=await x.json();if(!x.ok)throw Error(j.error||"Algo ha fallado");return j}
async function copia(x){try{await navigator.clipboard.writeText(x)}catch{const a=el("textarea",{value:x});($("dialog[open]")||document.body).append(a);a.select();const ok=document.execCommand("copy");a.remove();if(!ok)throw Error("No he podido copiarlo.")}}
const intenta=f=>async(...a)=>{try{return await f(...a)}catch(e){aviso(e.message,1)}};

/* ================= inicio ================= */
let P=null,blender=true,escenas=[];
async function pintaLista(){
  const d=await api("proyectos");blender=d.blender;escenas=d.escenas;const L=$("#lista");
  if(!d.proyectos.length){L.replaceChildren(el("div",{className:"vacio"},el("h1",{},"Graba. Suelta. Listo."),el("p",{},"Elige tus vídeos y TitanCut quita los silencios y las tomas repetidas, pone los subtítulos y los zooms. Tú solo rematas."),el("button",{className:"rojo",onclick:abreNuevo},"Nuevo proyecto")));return}
  L.replaceChildren(...d.proyectos.map(p=>{
    const v=p.vivo&&p.vivo.fase,listo=p.estado=="listo",err=p.error||p.vivo&&p.vivo.error;
    const foto=el("button",{className:"foto"+(p.formato=="9:16"?" v":""),disabled:!listo,onclick:()=>abre(p.id)});foto.setAttribute("aria-label","Abrir "+p.nombre);
    if(p.mini)foto.style.backgroundImage=`url("/media?id=${p.id}&f=mini.jpg")`;else foto.append(el("span",{},err?"No se ha podido preparar":"Preparándose"));
    const inf=el("div",{className:"inf"},el("b",{title:p.nombre},p.nombre));
    if(v){const i=el("i");i.style.width=p.vivo.pct*100+"%";inf.append(el("span",{className:"tenue"},`${p.vivo.fase} · ${Math.round(p.vivo.pct*100)} %`),el("div",{className:"prog"},i))}
    else if(err)inf.append(el("span",{className:"error"},err));
    else inf.append(el("span",{className:"tenue"},`${p.formato} · ${min(p.bruto)} → ${min(p.dur)}`));
    const b=el("div",{className:"bot"});
    if(listo)b.append(el("button",{onclick:()=>abre(p.id)},"Editar"));
    if(p.exportado&&!v)b.append(el("button",{onclick:intenta(()=>api("abrir",{id:p.id}))},"Ver vídeo exportado"));
    if(p.estado=="error"&&!v)b.append(el("button",{onclick:intenta(async()=>{await api("reintentar",{id:p.id});pintaLista()})},"Reintentar"));
    if(!v)b.append(el("button",{onclick:intenta(async()=>{if(confirm(`¿Quitar «${p.nombre}»? Tus vídeos originales no se tocan y el proyecto queda en la papelera de TitanCut.`)){await api("borrar",{id:p.id});pintaLista()}})},"Quitar"));
    inf.append(b);return el("article",{className:"p"},foto,inf)}))}
setInterval(()=>{if(!P&&!document.hidden)pintaLista().catch(()=>{})},1500);

const sel={A:[],F:[]};
function zona(id,k,tit,tipo){const z=$(id),inp=el("input",{placeholder:"o pega aquí la ruta y pulsa Intro"});
  const mete=r=>{for(const x of r)if(!sel[k].includes(x))sel[k].push(x);pinta()},lis=el("div",{className:"elegidos"});
  const pinta=()=>{lis.replaceChildren(...sel[k].map((r,i)=>el("div",{},base(r)+" ",el("button",{type:"button",title:"Quitar",onclick:()=>{sel[k].splice(i,1);pinta()}},"×"))));$("#lSep").hidden=!(modo()=="camara"&&sel.A.length>1)};
  inp.onkeydown=e=>{if(e.key=="Enter"){e.preventDefault();const v=inp.value.trim().replace(/^"|"$/g,"");if(v){mete([v]);inp.value=""}}};
  z.replaceChildren(tit,el("div",{className:"pega"},el("button",{type:"button",onclick:intenta(async()=>mete((await api("elegir",{tipo})).rutas))},"Elegir archivos"),inp),lis);pinta()}
const modo=()=>$("[name=modo]:checked").value;
function zonas(){sel.A=[];sel.F=[];const v=modo()=="voz";$("#zF").hidden=!v;zona("#zA","A",v?"Tus grabaciones de voz, en orden":"Tus vídeos, en orden",v?"voz":"video");zona("#zF","F","Vídeos de fondo","video")}
const OPS=[["cortar","Quitar silencios",1],["tomas","Elegir la toma buena",1],["subs","Subtítulos",1],["zooms","Zooms",1],["fx","Efectos de sonido",1],["musica","Música",0],["marca","Marca de agua",1]];
$("#nOp").append(...OPS.map(([k,t,v])=>el("label",{},el("input",{type:"checkbox",id:"o_"+k,checked:!!v}),t)));
function abreNuevo(){$("#nErr").textContent="";$("#nNombre").value="";$("#nSep").checked=false;zonas();$("#dNuevo").showModal()}
$("#bNuevo").onclick=abreNuevo;$$("[name=modo]").forEach(r=>r.onchange=zonas);
$("#nOk").onclick=async e=>{e.preventDefault();const b=$("#nOk"),op={ritmo:$("#nRitmo").value};for(const[k]of OPS)op[k]=$("#o_"+k).checked;const c={nombre:$("#nNombre").value,formato:$("#nFormato").value,op};b.disabled=true;
  try{if(modo()=="voz"&&!sel.F.length)throw Error("Elige al menos un vídeo de fondo.");
    if($("#nSep").checked&&!$("#lSep").hidden)for(const a of sel.A)await api("nuevo",{...c,nombre:"",archivos:[a]});else await api("nuevo",{...c,archivos:sel.A,fondos:modo()=="voz"?sel.F:[]});
    $("#dNuevo").close();pintaLista()}catch(x){$("#nErr").textContent=x.message}b.disabled=false};

/* ================= estado del editor ================= */
let E,W,t=0,play=false,selC=-1,selW=null,ondas=[],L=[],S=[],G=[],total=0,his=[],fut=[],sucio=0,tGuarda,marcaV=0;
const foto=()=>JSON.stringify([E.clips,W,E.planos||null,E.rotulos]);
function cambia(f){his.push(foto());if(his.length>200)his.shift();fut=[];f();rehaz()}
function vuelve(a,b){if(!a.length)return;b.push(foto());const[c,w,p,r]=JSON.parse(a.pop());E.clips=c;W=w;if(p)E.planos=p;E.rotulos=r;selC=-1;rehaz()}
const dentro=(w,c)=>w.m==c.m&&c.s<=(w.s+w.e)/2&&(w.s+w.e)/2<c.e;
function rehaz(guardar=true){
  L=[];S=[];let a=0;E.clips.forEach((c,i)=>{const d=c.e-c.s;L.push({i,c,a,b:a+d,s:c.s});a+=d});total=a;
  if(P.modo=="voz"){let b=0;E.planos.forEach((p,i)=>{if(b<total){const f=i==E.planos.length-1?total:Math.min(total,b+p.d);S.push({i,p,a:b,b:f,s:0});b=f}});if(S.length&&b<total)S.at(-1).b=total}
  const V=[];for(const x of L)for(let i=0;i<W.length;i++)if(dentro(W[i],x.c))V.push({...W[i],i,a:x.a+Math.max(W[i].s,x.c.s)-x.c.s,b:x.a+Math.min(W[i].e,x.c.e)-x.c.s});
  G=grupos(V,E.subs.estilo);t=clamp(t,0,Math.max(0,total-.01));selC=Math.min(selC,E.clips.length-1);pintaTexto();ajustaScroll();if(!play)busca(t);
  $("#bDes").disabled=!his.length;$("#bReh").disabled=!fut.length;if(guardar)guarda()}
function guarda(){sucio=1;$("#guardado").textContent="Guardando…";clearTimeout(tGuarda);tGuarda=setTimeout(()=>envia().catch(e=>aviso(e.message,1)),500)}
const vistos=new Set();
async function envia(){clearTimeout(tGuarda);if(!P||!sucio)return;sucio=0;try{await api("guardar",{id:P.id,edicion:E,palabras:W,nombre:$("#nombre").value.trim()||P.nombre,rotulos_vistos:[...vistos]});if(!sucio)$("#guardado").textContent="Guardado"}catch(e){sucio=1;$("#guardado").textContent="Sin guardar";throw e}}
window.onbeforeunload=e=>{if(sucio){envia();e.preventDefault()}};

/* subtítulos: igual que motor/subs.py */
function grupos(V,est){const[n,an]=est=="una"?[1,99]:[4,17],r=[];let c=[];for(const w of V){if(c.length&&(w.a-c.at(-1).b>.6||w.n)){r.push(c);c=[]}c.push(w);if(c.length>=n||c.reduce((s,x)=>s+x.w.length,0)>=an||",.?!…:".includes(w.w.at(-1))){r.push(c);c=[]}}if(c.length)r.push(c);
  return r.map((g,k)=>({p:g,a:g[0].a-.04,b:Math.min(g.at(-1).b+.3,k+1<r.length?r[k+1][0].a-.04:1e9)}))}
const WK=/AppleWebKit/.test(navigator.userAgent)&&!/Chrom/.test(navigator.userAgent);
const FU={titan:'"Segoe UI Black","Arial Black",sans-serif',impact:'Impact,sans-serif',arial:'"Arial Black",Arial,sans-serif'},cs=$("#cSub").getContext("2d");
function pintaSubs(){const[w,h]=FMT[P.formato],c=$("#cSub");if(c.width!=w){c.width=w;c.height=h}else if(c.height!=h)c.height=h;cs.clearRect(0,0,w,h);if(!E.subs.si)return;const g=G.find(g=>t>=g.a&&t<g.b);if(!g)return;
  const o=E.subs,z=Math.round(Math.min(w,h)*o.tam),T=g.p.map(p=>(o.mayus?p.w.toUpperCase():p.w).replace(/^[,.]+|[,.]+$/g,""));cs.font=`900 ${z}px ${FU[o.fuente]}`;cs.textAlign="center";cs.textBaseline="alphabetic";cs.lineJoin="round";
  const an=T.map(x=>cs.measureText(x).width),es=z*.42,tot=an.reduce((a,b)=>a+b,0)+es*(T.length-1),red=Math.min(1,w*.92/tot),hh=Math.floor(z*2.6),y0=clamp(h*o.y-hh/2,0,h-hh)+hh/2;let x=w/2-tot*red/2,act=0;g.p.forEach((p,j)=>{if(t>=p.a-.04)act=j});
  g.p.forEach((p,j)=>{const cx=x+an[j]*red/2;x+=(an[j]+es)*red;const u=t-p.a+.04,lim=o.estilo=="limpio";if(u<0&&!lim)return;let e=red,dy=0,rot=0,caja=false,col=p.k||"blanco";
    if(lim)col=p.k||(j==act?o.color:"blanco");else{const q=Math.min(1,u/.22)-1;e=red*Math.max(.05,1+2.7*q**3+1.7*q*q)*(1+(p.k?.08:.03)*(j==act));dy=z*.5*(1-Math.min(1,u/.2))**4;caja=p.k&&j==act;if(caja)rot=(j%2?-3:3)*(1-Math.min(1,u/.35))**4-1.5}
    cs.save();cs.translate(cx,y0+dy);cs.rotate(-rot*Math.PI/180);cs.scale(e,e);if(caja){cs.fillStyle=COL[col];cs.beginPath();cs.roundRect(-an[j]/2-z*.2,-z*.68,an[j]+z*.4,z*1.36,z*.28);cs.fill();cs.fillStyle="#110f18"}else{cs.lineWidth=z*.18;cs.strokeStyle="#110f18";cs.strokeText(T[j],0,z*.36);cs.fillStyle=COL[col]}cs.fillText(T[j],0,z*.36);cs.restore()})}

/* ================= reproductor: dos vídeos que se relevan para que el corte no se note ================= */
const url=f=>`/media?id=${P.id}&f=${f}`;
class Par{constructor(lista,src,mudo,cont,tag="video"){this.lista=lista;this.src=src;this.v=[0,1].map(()=>{const v=el(tag,{preload:"auto",playsInline:true,muted:mudo});if(tag=="video")cont.append(v);return v});this.k=0;this.it=null;this.sig=null}
  en(x){const l=this.lista();return l.find(i=>x<i.b)||l.at(-1)}
  pon(v,it,x){const u=url(this.src(it));if(v._u!=u){v.src=u;v._u=u}const q=it.s+clamp(x-it.a,0,it.b-it.a);if(Math.abs(v.currentTime-q)>.02)v.currentTime=q}
  clave(i){return i&&this.src(i)+"|"+i.s+"|"+i.a.toFixed(3)}
  busca(x){const it=this.en(x);if(!it)return;this.v[1-this.k].pause();this.it=it;this.pon(this.v[this.k],it,x);this.sig=null;this.ve()}
  ve(){this.v[this.k].classList.add("on");this.v[1-this.k].classList.remove("on")}
  prepara(){const l=this.lista(),n=l[l.indexOf(this.it)+1];if(n&&this.clave(n)!=this.sig){this.sig=this.clave(n);const o=this.v[1-this.k];o.pause();this.pon(o,n,n.a)}}
  pasa(x){const n=this.en(x);if(this.clave(n)!=this.sig)return this.busca(x),this.play();this.v[this.k].pause();this.k=1-this.k;this.it=n;this.sig=null;this.ve();this.play()}
  play(){const v=this.v[this.k];if(play&&v.paused&&!v.ended)v.play().catch(()=>{})}
  pausa(){this.v.forEach(v=>v.pause())}
  fin(){this.pausa();this.v.forEach(v=>{v.removeAttribute("src");v.load();v.remove()})}}
let pV,pA,mus=new Audio();mus.loop=true;
const maestro=()=>pA||pV;
function busca(x){t=clamp(x,0,Math.max(0,total-.01));pV.busca(t);if(pA)pA.busca(t);if(E.musica.si&&mus.duration)mus.currentTime=t%mus.duration;pinta()}
function reproduce(si){if(si&&!total)return;if(si&&t>=total-.06)busca(0);play=si;$("#bPlay").textContent=si?"❚❚":"▶";$("#bPlay").setAttribute("aria-label",si?"Pausar":"Reproducir");if(si){pV.play();if(pA)pA.play();if(E.musica.si&&mus.src){mus.volume=clamp(E.musica.vol,0,1);mus.play().catch(()=>{})}}else{pV.pausa();if(pA)pA.pausa();mus.pause()}}
function avanza(){if(!P)return;requestAnimationFrame(avanza);if(play){const M=maestro(),v=M.v[M.k],it=M.it;if(!v.seeking&&v.readyState>1){const n=it.a+v.currentTime-it.s;if(n>=it.b-.012||v.ended){if(L.indexOf(it)==L.length-1){t=total;reproduce(false)}else{t=it.b+.0001;M.pasa(t)}}else t=Math.max(it.a,n)}else M.play();
    M.prepara();if(pA){if(t>=pV.it.b&&pV.lista().indexOf(pV.it)<S.length-1)pV.pasa(t);else pV.play();pV.prepara()}
    const x=t*esc-vx;if(x>tl.clientWidth*.9||x<0)$("#scroll").scrollLeft=t*esc-tl.clientWidth*.15}
  pinta()}
const cf=$("#fondo").getContext("2d");
function pinta(){if(!P)return;const v=pV.v[pV.k],it=pV.it;let z="no",p=0;if(it){z=P.modo=="voz"?it.p.z||"lento":it.c.z||"no";p=clamp((t-it.a)/(it.b-it.a),0,1)}
  const k=!E.zooms?1:z=="cerca"?1.12:z=="lento"?1/(1-.1*p):1;for(const q of pV.v)q.style.transform=k==1?"":`scale(${k})`;
  if(E.relleno=="borroso"&&v.readyState>1)try{cf.drawImage(v,0,0,64,36)}catch{}
  const r=E.rotulos.find(r=>t>=r.t&&t<r.t+r.d),R=$("#rot");if(r){const u=url(r.archivo.replace(".mov",WK?"_mac.mov":".webm"));if(R._u!=u){R.src=u;R._u=u}R.style.visibility="visible";if(Math.abs(R.currentTime-(t-r.t))>(play?.15:.02))R.currentTime=t-r.t;if(play&&R.paused)R.play().catch(()=>{});if(!play)R.pause()}else{R.style.visibility="hidden";R.pause()}
  if(P.modo=="voz"&&document.activeElement!=$("#sZoom"))$("#sZoom").value=z;
  pintaSubs();pintaTL();$("#reloj").textContent=`${min(t)} / ${min(total)}`;
  const g=L.find(x=>t<x.b),w=g?W.findIndex(q=>q.m==g.c.m&&q.s-.03<=g.c.s+t-g.a&&g.c.s+t-g.a<q.e+.1):-1;if(w!=ya){$("#palabras .ya")?.classList.remove("ya");ya=w;const s=$(`#palabras [data-i="${w}"]`);if(s){s.classList.add("ya");if(play)s.scrollIntoView({block:"nearest"})}}}
let ya=-1;
function encaja(){if(!P)return;const[w,h]=FMT[P.formato],v=$("#visor"),k=Math.min((v.clientWidth-16)/w,(v.clientHeight-72)/h);Object.assign($("#marco").style,{width:w*k+"px",height:h*k+"px"});const m=E.marca,i=$("#wm"),b=Math.min(w,h)*k,g=b*.03+"px";i.hidden=!m.si;Object.assign(i.style,{width:b*m.tam+"px",opacity:m.op,left:m.pos[1]=="i"?g:"auto",right:m.pos[1]=="d"?g:"auto",top:m.pos[0]=="a"?g:"auto",bottom:m.pos[0]=="b"?g:"auto"});$("#capas").className=E.relleno;$("#fondo").hidden=E.relleno!="borroso";ajustaScroll();pinta()}
addEventListener("resize",encaja);

/* ================= texto ================= */
function pintaTexto(){const D=$("#palabras"),f=document.createDocumentFragment();let p=null;W.forEach((w,i)=>{if(!p||W[i-1].m!=w.m||w.n)f.append(p=el("p"));const s=el("span",{},w.w);s.dataset.i=i;if(!E.clips.some(c=>dentro(w,c)))s.className="off";if(w.k){s.dataset.k=w.k;s.classList.add("k-"+w.k)}p.append(s," ")});if(!W.length)f.append(el("p",{className:"tenue"},"No he oído voz en este vídeo. Puedes editarlo desde la línea de tiempo."));D.replaceChildren(f);ya=-1;marcaSel()}
function marcaSel(){$$("#palabras .sel").forEach(e=>e.classList.remove("sel"));if(!selW)return;const[a,b]=selW[0]<selW[1]?selW:[selW[1],selW[0]];for(let i=a;i<=b;i++)$(`#palabras [data-i="${i}"]`)?.classList.add("sel")}
let arr=false;$("#palabras").onpointerdown=e=>{const i=e.target.dataset.i;cierraMenu();if(i==null){selW=null;return marcaSel()}arr=true;selW=e.shiftKey&&selW?[selW[0],+i]:[+i,+i];marcaSel()};
$("#palabras").onpointerover=e=>{if(arr&&e.target.dataset.i!=null){selW[1]=+e.target.dataset.i;marcaSel()}};
addEventListener("pointerup",e=>{if(!arr)return;arr=false;const[a]=selW,w=W[a],x=L.find(x=>dentro(w,x.c));if(selW[0]==selW[1]&&x){reproduce(false);busca(x.a+Math.max(0,w.s-x.c.s)+.01)}menu(e.clientX,e.clientY)});
function cierraMenu(){$("#menu")?.remove()}
function menu(x,y){cierraMenu();const[a,b]=[Math.min(...selW),Math.max(...selW)],hay=W.slice(a,b+1).some(w=>E.clips.some(c=>dentro(w,c))),m=el("div",{id:"menu"});
  m.append(el("button",{onclick:()=>{quitaPalabras(a,b,hay);cierraMenu()}},hay?"Quitar del vídeo":"Recuperar"));
  if(a==b)m.append(el("button",{onclick:()=>{const n=prompt("Corregir la palabra:",W[a].w);cierraMenu();if(n&&n.trim())cambia(()=>W[a].w=n.trim())}},"Corregir"));
  for(const k of["rojo","verde","amarillo","morado"]){const c=el("button",{className:"col",title:"Destacar en "+k,onclick:()=>{cambia(()=>{const q=W[a].k==k;for(let i=a;i<=b;i++)q?delete W[i].k:W[i].k=k});cierraMenu()}});c.style.background=COL[k];c.setAttribute("aria-label","Destacar en "+k);c.setAttribute("aria-pressed",W[a].k==k);m.append(c)}
  document.body.append(m);m.style.left=clamp(x-40,8,innerWidth-m.offsetWidth-8)+"px";m.style.top=clamp(y+16,8,innerHeight-m.offsetHeight-8)+"px"}
addEventListener("pointerdown",e=>{if(!e.target.closest("#menu,#palabras"))cierraMenu()});
function resta(m,s,e){const N=[];for(const c of E.clips){if(c.m!=m||c.e<=s||c.s>=e){N.push(c);continue}if(s-c.s>.12)N.push({...c,e:s});if(c.e-e>.12)N.push({...c,s:e})}return N}
function quitaPalabras(a,b,quitar){cambia(()=>{for(let i=a;i<=b;){let j=i;while(j<b&&W[j+1].m==W[i].m)j++;const m=W[i].m;let s=W[i].s,e=W[j].e;
    const an=i&&W[i-1].m==m?W[i-1].e:0,de=j+1<W.length&&W[j+1].m==m?W[j+1].s:P.medios[m].dur;s=Math.max(s-.05,Math.min(s,(an+s)/2));e=Math.min(e+.06,Math.max(e,(de+e)/2));
    if(quitar)E.clips=resta(m,s,e);else{const T=E.clips.filter(c=>c.m==m&&c.e>=s-.03&&c.s<=e+.03);if(T.length){s=Math.min(s,...T.map(c=>c.s));e=Math.max(e,...T.map(c=>c.e))}let k=E.clips.findIndex(c=>T.includes(c)||c.m>m||c.m==m&&c.s>s);if(k<0)k=E.clips.length;
      E.clips=[...E.clips.slice(0,k).filter(c=>!T.includes(c)),{m,s,e,z:T[0]?.z||"no"},...E.clips.slice(k).filter(c=>!T.includes(c))]}i=j+1}});selW=null;marcaSel()}

/* ================= línea de tiempo ================= */
const tl=$("#tl"),cx=tl.getContext("2d");let esc=60,vx=0,arrT=null;
const VY=24,VH=82,PY=114,RY=146;
function ajustaScroll(){const w=tl.clientWidth||800,m=w/Math.max(total,1)*.96;esc=m*(Math.max(1,200/m))**($("#escala").value/100);$("#scroll div").style.width=Math.max(w,total*esc+80)+"px"}
$("#scroll").onscroll=e=>{vx=e.target.scrollLeft;if(P)pinta()};$("#escala").oninput=()=>{ajustaScroll();$("#scroll").scrollLeft=t*esc-tl.clientWidth/2;pinta()};
tl.addEventListener("wheel",e=>{e.preventDefault();if(e.ctrlKey){const s=$("#escala");s.value=+s.value-Math.sign(e.deltaY)*5;s.oninput()}else $("#scroll").scrollLeft+=e.deltaY+e.deltaX},{passive:false});
function pintaTL(){const d=devicePixelRatio,w=tl.clientWidth,h=170;if(tl.width!=Math.round(w*d)){tl.width=Math.round(w*d);tl.height=h*d}cx.setTransform(d,0,0,d,0,0);cx.clearRect(0,0,w,h);cx.font="11px 'Segoe UI',system-ui,sans-serif";cx.textBaseline="middle";
  const X=s=>s*esc-vx,paso=[.5,1,2,5,10,15,30,60,120,300,600].find(p=>p*esc>70)||900;cx.fillStyle="#8b8d95";for(let s=Math.floor(vx/esc/paso)*paso;X(s)<w;s+=paso){cx.fillRect(X(s),14,1,6);cx.fillText(min(s).replace(/\.0$/,""),X(s)+4,10)}
  for(const x of L){const a=X(x.a),b=X(x.b);if(b<0||a>w)continue;cx.fillStyle=x.i==selC?"#3a5c3e":"#22382a";cx.fillRect(a,VY,Math.max(1,b-a-1),VH);const o=ondas[x.c.m];if(o){cx.fillStyle="#7cc486";for(let q=Math.max(0,Math.floor(a));q<Math.min(w,b-1);q+=2){const v=o[Math.floor((x.c.s+(q-a)/esc)*50)]/255||0;const u=v*(VH-10);cx.fillRect(q,VY+VH/2-u/2,1.4,Math.max(1,u))}}
    if(b-a>46&&x.c.z&&x.c.z!="no"&&P.modo!="voz"){cx.fillStyle="#fff";cx.fillText(x.c.z=="cerca"?"cerca":"zoom",a+6,VY+10)}if(x.i==selC){cx.strokeStyle="#fff";cx.lineWidth=2;cx.strokeRect(a+1,VY+1,Math.max(1,b-a-3),VH-2);cx.fillStyle="#fff";cx.fillRect(a,VY,5,VH);cx.fillRect(b-6,VY,5,VH)}}
  for(const g of G){const a=X(g.a+.04),b=X(Math.min(g.b,total));if(b<0||a>w)continue;cx.fillStyle="#2b2b30";cx.fillRect(a,PY,Math.max(1,b-a-1),24);if(b-a>30){cx.save();cx.beginPath();cx.rect(a,PY,b-a-4,24);cx.clip();cx.fillStyle="#f5f5f5";cx.fillText(g.p.map(p=>p.w).join(" "),a+5,PY+12);cx.restore()}}
  for(const s of S){const a=X(s.a),b=X(s.b);if(b<0||a>w)continue;cx.fillStyle=plano()==s?"#6a4a4e":"#3d2a2d";cx.fillRect(a,RY,Math.max(1,b-a-1),20);if(b-a>60){cx.fillStyle="#eee";cx.fillText("Plano "+(s.i+1),a+5,RY+10)}}
  E.rotulos.forEach((r,i)=>{const a=X(r.t),b=X(r.t+r.d);cx.fillStyle=COL[r.color]||"#fff";cx.fillRect(a,PY,b-a,24);cx.fillStyle="#111";cx.save();cx.beginPath();cx.rect(a,PY,b-a-3,24);cx.clip();cx.fillText("3D "+r.texto,a+5,PY+12);cx.restore();if(i==selR){cx.strokeStyle="#fff";cx.lineWidth=2;cx.strokeRect(a+1,PY+1,b-a-2,22)}});
  cx.fillStyle="#ff3049";cx.fillRect(X(t)-1,0,2,h);cx.beginPath();cx.moveTo(X(t)-6,0);cx.lineTo(X(t)+6,0);cx.lineTo(X(t),9);cx.fill()}
let selR=-1;const plano=()=>S.find(s=>t<s.b);
tl.onpointerdown=e=>{const x=e.offsetX,y=e.offsetY,s=(x+vx)/esc;tl.setPointerCapture(e.pointerId);const r=E.rotulos.findIndex(r=>y>PY&&y<RY&&s>=r.t&&s<r.t+r.d);selR=r;if(r>=0){selC=-1;arrT={k:"r",r,d:s-E.rotulos[r].t,f:foto(),mov:0};return pinta()}
  if(y>VY&&y<VY+VH&&selC>=0&&L[selC]){const c=L[selC],a=c.a*esc-vx,b=c.b*esc-vx,q=Math.abs(x-a)<8?"s":Math.abs(x-b)<8?"e":0;if(q){reproduce(false);arrT={k:q,x,f:foto(),v:c.c[q],c:c.c};return}}
  const c=L.find(c=>s>=c.a&&s<c.b);selC=y>VY&&y<VY+VH&&c?c.i:-1;if(selC>=0)$("#sZoom").value=c.c.z||"no";arrT={k:"t"};if(play)reproduce(false);busca(s)};
tl.onpointermove=e=>{if(!arrT){const c=L[selC],x=e.offsetX;tl.style.cursor=c&&e.offsetY>VY&&e.offsetY<VY+VH&&(Math.abs(x-c.a*esc+vx)<8||Math.abs(x-c.b*esc+vx)<8)?"ew-resize":"default";return}const s=(e.offsetX+vx)/esc;
  if(arrT.k=="t")busca(s);else if(arrT.k=="r"){arrT.mov=1;E.rotulos[arrT.r].t=clamp(s-arrT.d,0,Math.max(0,total-.5));pinta()}else{const c=arrT.c,v=arrT.v+(e.offsetX-arrT.x)/esc;if(arrT.k=="s")c.s=clamp(v,0,c.e-.12);else c.e=clamp(v,c.s+.12,P.medios[c.m].dur);arrT.mov=1;const q=$("#scroll").scrollLeft,z=esc;rehaz(false);esc=z;$("#scroll").scrollLeft=q;busca(arrT.k=="s"?L[selC].a:L[selC].b-.03)}};
tl.onpointerup=()=>{if(arrT?.mov){his.push(arrT.f);fut=[];rehaz()}arrT=null};
function parte(){const x=L.find(x=>t<x.b);if(!x||t-x.a<.1||x.b-t<.1)return;const m=+(x.c.s+t-x.a).toFixed(3);cambia(()=>E.clips.splice(x.i,1,{...x.c,e:m},{...x.c,s:m}));selC=x.i+1;pinta()}
function recorta(q){const x=L.find(x=>t<x.b),m=x&&x.c.s+t-x.a;if(!x||m-x.c.s<.05||x.c.e-m<.05)return;cambia(()=>{E.clips[x.i]={...x.c,[q]:m}});busca(q=="s"?x.a:L[x.i].b)}
function borra(){if(selR>=0){cambia(()=>E.rotulos.splice(selR,1));selR=-1;return pinta()}if(selW){const a=Math.min(...selW),b=Math.max(...selW);cierraMenu();return quitaPalabras(a,b,true)}if(selC<0)return aviso("Elige un clip en la línea de tiempo.");if(E.clips.length<2)return aviso("No puedes borrar el último clip.",1);const a=L[selC].a;cambia(()=>E.clips.splice(selC,1));selC=-1;busca(a)}
function mueve(d){const n=selC+d;if(selC<0)return aviso("Elige un clip en la línea de tiempo.");if(n<0||n>=E.clips.length)return;cambia(()=>{const[c]=E.clips.splice(selC,1);E.clips.splice(n,0,c)});selC=n;busca(L[n].a)}
$("#bPartir").onclick=parte;$("#bIni").onclick=()=>recorta("s");$("#bFin").onclick=()=>recorta("e");$("#bBorrar").onclick=borra;$("#bIzq").onclick=()=>mueve(-1);$("#bDer").onclick=()=>mueve(1);$("#bPlay").onclick=()=>reproduce(!play);$("#bDes").onclick=()=>vuelve(his,fut);$("#bReh").onclick=()=>vuelve(fut,his);
$("#sZoom").onchange=e=>{const v=e.target.value;if(P.modo=="voz"){const s=plano();return cambia(()=>s.p.z=v)}if(selC<0)return aviso("Elige un clip en la línea de tiempo.");cambia(()=>E.clips[selC]={...E.clips[selC],z:v})};
$("#bPlano").onclick=intenta(async()=>{const s=plano(),b=$("#bPlano");if(!s)return;b.disabled=true;b.textContent="Buscando…";try{await envia();const r=await api("plano",{id:P.id,j:s.i});cambia(()=>E.planos[s.i]={...r.plano,z:s.p.z});busca(s.a+.01)}finally{b.disabled=false;b.textContent="Otro plano"}});
addEventListener("keydown",e=>{if(!P||e.target.matches("input:not([type=range]):not([type=checkbox]),textarea,select")||$("dialog[open]"))return;const k=e.key.toLowerCase(),c=e.ctrlKey||e.metaKey;const f=c&&k=="z"&&!e.shiftKey?()=>vuelve(his,fut):c&&(k=="y"||k=="z")?()=>vuelve(fut,his):c?0:k==" "?()=>reproduce(!play):k=="s"?parte:k=="q"?()=>recorta("s"):k=="w"?()=>recorta("e"):k=="delete"||k=="backspace"?borra:k=="arrowleft"?()=>busca(t-(e.shiftKey?1:1/30)):k=="arrowright"?()=>busca(t+(e.shiftKey?1:1/30)):0;if(f){e.preventDefault();if(k==" ")document.activeElement.blur();f()}});

/* ================= ajustes ================= */
function ajustes(){const A=$("#ajustes"),o=(ob,k,x)=>{ob[k]=x;rehaz();encaja()};
  const chk=(t,ob,k,f)=>el("label",{},t,el("input",{type:"checkbox",checked:!!ob[k],onchange:e=>{o(ob,k,e.target.checked);f&&f()}}));
  const ran=(t,ob,k,a,b,s,f)=>el("label",{},t,el("input",{type:"range",min:a,max:b,step:s,value:ob[k],oninput:e=>{o(ob,k,+e.target.value);f&&f()}}));
  const sl=(t,ob,k,L)=>{const s=el("select",{onchange:e=>o(ob,k,e.target.value)},...L.map(([v,n])=>el("option",{value:v},n)));s.value=ob[k];return el("label",{},t,s)};
  const sec=(t,ab,...h)=>{const d=el("details",{open:ab},el("summary",{},t),el("div",{className:"aj"},...h));return d};
  const s=E.subs,m=E.musica,w=E.marca,rt=el("select",{},...[["tranquilo","Tranquilo"],["normal","Normal"],["apurado","Apurado"]].map(([v,n])=>el("option",{value:v},n)));rt.value=P.op.ritmo;
  const tm=el("input",{type:"checkbox",checked:P.op.tomas});
  A.replaceChildren(
    sec("Subtítulos",true,chk("Mostrar",s,"si"),sl("Estilo",s,"estilo",[["titan","Titan (palabra en caja)"],["una","Una palabra"],["limpio","Frase limpia"]]),sl("Letra",s,"fuente",[["titan","Gruesa"],["impact","Impact"],["arial","Arial Black"]]),sl("Color activo",s,"color",Object.keys(COL).map(c=>[c,c[0].toUpperCase()+c.slice(1)])),chk("Mayúsculas",s,"mayus"),ran("Tamaño",s,"tam",.03,.14,.002),ran("Altura",s,"y",.08,.94,.01)),
    sec("Corte automático",false,el("label",{},"Ritmo",rt),el("label",{},"Elegir la toma buena",tm),el("button",{onclick:intenta(async()=>{await envia();const r=await api("recortar",{id:P.id,ritmo:rt.value,tomas:tm.checked,cortar:true});P.op.ritmo=rt.value;P.op.tomas=tm.checked;selC=-1;cambia(()=>E.clips=r.clips);aviso("Corte rehecho. Con Deshacer vuelves al anterior.")})},"Volver a cortar")),
    sec("Imagen",false,chk("Zooms",E,"zooms"),sl("Si no encaja",E,"relleno",[["llenar","Llenar"],["borroso","Fondo borroso"]]),sl("Fotogramas",E,"fps",[[30,"30 por segundo"],[60,"60 por segundo"]])),
    sec("Sonido",false,chk("Mejorar la voz",E,"mejorar"),chk("Efectos de sonido",E,"fx"),chk("Música",m,"si",()=>{if(m.si&&!m.ruta)$("#bMus").click();else poneMusica()}),ran("Volumen",m,"vol",.02,.5,.01,()=>mus.volume=m.vol),el("span",{className:"ruta"},m.ruta?base(m.ruta):"Sin canción elegida"),
      el("button",{id:"bMus",onclick:intenta(async()=>{const r=(await api("elegir",{tipo:"musica"})).rutas;if(r[0]){m.ruta=r[0];m.si=true}else if(!m.ruta)m.si=false;rehaz();await envia();poneMusica();ajustes()})},"Elegir canción"),el("span",{className:"ruta"},"Los efectos y la voz mejorada se oyen al exportar.")),
    sec("Marca de agua",false,chk("Mostrar",w,"si"),sl("Esquina",w,"pos",[["ad","Arriba derecha"],["ai","Arriba izquierda"],["bd","Abajo derecha"],["bi","Abajo izquierda"]]),ran("Tamaño",w,"tam",.08,.45,.01),ran("Opacidad",w,"op",.15,1,.05),el("span",{className:"ruta"},w.ruta?base(w.ruta):"TitanCut by TitanKatya19"),
      el("button",{onclick:intenta(async()=>{const r=(await api("elegir",{tipo:"imagen"})).rutas;if(r[0]){w.ruta=r[0];rehaz();await envia();poneMarca();ajustes()}})},"Usar mi propia imagen"),...(w.ruta?[el("button",{onclick:intenta(async()=>{w.ruta="";rehaz();await envia();poneMarca();ajustes()})},"Volver a la de TitanCut")]:[])));
  A.querySelectorAll("select").forEach(x=>{if(x.value=="30"||x.value=="60")x.onchange=e=>{E.fps=+e.target.value;rehaz()}})}
const poneMarca=()=>$("#wm").src=`/marca-propia?id=${P.id}&v=${++marcaV}`,poneMusica=()=>{if(E.musica.ruta){const u=`/musica?id=${P.id}&r=${encodeURIComponent(base(E.musica.ruta))}`;if(mus._u!=u){mus.src=u;mus._u=u}}if(!E.musica.si)mus.pause()};

/* ================= abrir y cerrar ================= */
const abre=intenta(async id=>{const p=await api("proyecto?id="+id);ondas=await Promise.all(p.medios.map(async(_,m)=>new Uint8Array(await(await fetch(`/media?id=${id}&f=onda_${m}.bin`)).arrayBuffer())));
  P=p;E=p.edicion;W=p.palabras;t=0;selC=selR=-1;selW=null;his=[];fut=[];sucio=0;vistos.clear();E.rotulos.forEach(r=>vistos.add(r.archivo));$("#inicio").hidden=true;$("#editor").hidden=false;$("#nombre").value=p.nombre;document.title=p.nombre+" · TitanCut";$("#guardado").textContent="";$("#bPlano").hidden=p.modo!="voz";$("#escala").value=20;$("#scroll").scrollLeft=0;
  const voz=p.modo=="voz",C=$("#capas");C.replaceChildren();pV=voz?new Par(()=>S,i=>i.p.archivo,true,C):new Par(()=>L,i=>`ligera_${i.c.m}.mp4`,false,C);pA=voz?new Par(()=>L,i=>`audio_${i.c.m}.wav`,false,null,"audio"):null;
  poneMarca();poneMusica();ajustes();rehaz(false);encaja();requestAnimationFrame(avanza);if(p.vivo&&p.vivo.fase)sigue()});
async function cierra(){reproduce(false);await envia();pV.fin();pA?.fin();mus.removeAttribute("src");mus._u=0;P=null;document.title="TitanCut";$("#editor").hidden=true;$("#inicio").hidden=false;pintaLista()}
$("#bVolver").onclick=intenta(cierra);
$("#nombre").onchange=()=>guarda();
let siguiendo=false;async function sigue(){if(siguiendo)return;siguiendo=true;const id=P.id;try{while(P&&P.id==id){const v=await api("vivo?id="+id);if(v.error){aviso(v.error,1);api("olvidar",{id});$("#guardado").textContent="";break}if(!v.fase){const p=await api("proyecto?id="+id),n=p.edicion.rotulos.filter(r=>!vistos.has(r.archivo));for(const r of n){vistos.add(r.archivo);if(!E.rotulos.some(x=>x.archivo==r.archivo))E.rotulos.push(r)}if(n.length){pinta();aviso("Animación lista")}else if(p.exportado!=P.exportado){P.exportado=p.exportado;aviso("Exportado: "+base(p.exportado));api("abrir",{id})}$("#guardado").textContent="";break}
      $("#guardado").textContent=`${v.fase} · ${Math.round(v.pct*100)} %`;await new Promise(r=>setTimeout(r,700))}}catch(e){aviso(e.message,1)}siguiendo=false}

$$("[data-d]").forEach(b=>b.onclick=()=>{const d=b.dataset.d;if(P)reproduce(false);if(d=="exportar")$("#xInfo").textContent=`${min(total)} en ${FMT[P.formato].join(" × ")}, ${E.clips.length} clips.`;if(d=="rotulo"&&!blender)return aviso("Para las animaciones 3D instala Blender (gratis, blender.org) y reinicia TitanCut.",1);if(d=="rotulo")eligeEsc(esc3);if(d=="version")$("#vFormato").value=P.formato=="16:9"?"9:16":"16:9";if(d=="claude"){$("#cErr").textContent="";$("#cResp").value="";$("#cTam").textContent="";}$("#d_"+d).showModal()});
$("#xOk").onclick=intenta(async()=>{await envia();await api("exportar",{id:P.id,maxima:$("[name=cal]:checked").value=="1"});sigue()});
let esc3="titular";function eligeEsc(id){const s=escenas.find(x=>x.id==id);if(!s)return;const otra=esc3!=id||!$("#rCampos").children.length;esc3=id;
  $("#rEsc").replaceChildren(...escenas.map(x=>{const b=el("button",{type:"button",onclick:()=>eligeEsc(x.id)},el("img",{src:`/web/escenas/${x.id}.jpg`,alt:""}),x.nombre);b.setAttribute("aria-pressed",x.id==id);return b}));$("#rFondoL").hidden=id=="rotulo";
  if(otra){rc=s.color;pc();$("#rCampos").replaceChildren(...s.campos.map(([n,ej])=>el("label",{className:"campo"},n,el("input",{maxLength:60,value:ej}))))}}
let rc="amarillo";const rC=$("#rColor"),pc=()=>rC.replaceChildren(...Object.keys(COL).map(k=>{const b=el("button",{type:"button",className:"col",title:k,onclick:()=>{rc=k;pc()}});b.style.background=COL[k];b.setAttribute("aria-label",k);b.setAttribute("aria-pressed",k==rc);return b}));pc();
$("#rOk").onclick=intenta(async()=>{await envia();await api("rotulo",{id:P.id,escena:esc3,campos:$$("#rCampos input").map(x=>x.value),color:rc,fondo:$("#rFondo").checked,t});sigue()});
$("#vOk").onclick=intenta(async()=>{await envia();const l=+$("#vLargo").value,r=await api("version",{id:P.id,formato:$("#vFormato").value,desde:l?t:0,largo:l});await cierra();await abre(r.id);aviso("Versión creada")});
const encargo=()=>`Eres mi editor de vídeo. Abajo tienes el guion transcrito, una frase numerada por línea; la x tras el número indica que ya está quitada.
Devuelve SOLO un JSON, sin explicación, con lo que cambiarías:
{"quitar":[números],"poner":[números],"destacar":{"palabra":"rojo|verde|amarillo|morado"},"lento":[números],"corregir":{"mal transcrita":"bien"}${blender?',"animaciones":[{"frase":número,"escena":"nombre","campos":["texto"],"color":"opcional"}]':""}}
- quitar: repeticiones, frases a medias, relleno que no aporta. Si hay dos tomas, deja la mejor.
- poner: frases quitadas por error.
- destacar: entre 1 y 2 palabras clave por frase importante (rojo malo, verde bueno, amarillo atención, morado nombres).
- lento: las pocas frases que merecen un acercamiento lento.
- corregir: solo errores claros de transcripción, palabra a palabra.
${blender?"- animaciones: una cada 10-15 segundos como mucho, solo en momentos clave y con textos muy cortos. Empieza al decirse esa frase. Escenas y sus campos, en orden:\n"+escenas.map(s=>`  ${s.id}: ${s.campos.map(c=>c[0]).join(" | ")}`).join("\n")+"\n":""}
GUION
`;
$("#cCopiar").onclick=intenta(async()=>{await envia();const x=encargo()+(await api("guion?id="+P.id)).texto;await copia(x);$("#cTam").textContent=`Copiado: unos ${Math.ceil(x.length/3.3/100)*100} tokens`});
$("#cOk").onclick=async()=>{try{const x=$("#cResp").value,a=x.indexOf("{"),b=x.lastIndexOf("}");let plan;try{plan=JSON.parse(x.slice(a,b+1))}catch{throw Error("Eso no parece la respuesta de Claude. Pega el texto que va de { a }.")}await envia();const r=await api("aplicar",{id:P.id,plan});cambia(()=>{E.clips=r.clips;W=r.palabras});$("#d_claude").close();aviso(r.animaciones?`Cambios aplicados. Blender hará ${r.animaciones} animaciones.`:"Cambios aplicados. Con Deshacer vuelves atrás.");if(r.animaciones)sigue()}catch(e){$("#cErr").textContent=e.message}};
$("#redes").append(...[["Instagram @katyaaath","https://instagram.com/katyaaath"],["TikTok @TitanKatya19","https://www.tiktok.com/@TitanKatya19"],["Twitch TitanKatya19","https://www.twitch.tv/TitanKatya19"],["Kick TitanKatya19","https://kick.com/TitanKatya19"]].map(([n,u])=>el("a",{href:u,target:"_blank",rel:"noopener"},n)));
pintaLista().catch(e=>aviso(e.message,1));
