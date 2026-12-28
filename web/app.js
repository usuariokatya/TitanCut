"use strict";
const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)],clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const COL={rojo:"#ff4254",verde:"#34d38c",amarillo:"#ffd228",morado:"#b084ff",blanco:"#ffffff"},FMT={"16:9":[1920,1080],"9:16":[1080,1920],"1:1":[1080,1080],"4:5":[1080,1350]};
const el=(t,p={},...h)=>{const e=document.createElement(t);for(const k in p)k in e&&k!="list"?e[k]=p[k]:e.setAttribute(k,p[k]);e.append(...h);return e};
/* iconos propios, de línea, en 24x24 */
const ICO={casa:"M3 11l9-8 9 8M5 9.5V20a1 1 0 001 1h4v-6h4v6h4a1 1 0 001-1V9.5",movil:"M8 2h8a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V4a2 2 0 012-2zM11 18.5h2",monitor:"M4 4h16a1.5 1.5 0 011.5 1.5v10A1.5 1.5 0 0120 17H4a1.5 1.5 0 01-1.5-1.5v-10A1.5 1.5 0 014 4zM8 21h8M12 17v4",listo:"M12 3a9 9 0 100 18 9 9 0 000-18zM8 12.3l2.8 2.8L16 9.5",ayuda:"M12 3a9 9 0 100 18 9 9 0 000-18zM9.4 9.2a2.7 2.7 0 115 1.4c-.7 1-2.4 1.300-2.400 2.900M12 17v.01",
corazon:"M12 20.500S3.500 15.500 3.500 9.300A4.600 4.600 0 0112 6.900a4.600 4.600 0 018.500 2.400c0 6.200-8.500 11.200-8.500 11.200z",mas:"M12 5v14M5 12h14",pelicula:"M4 4h16a1 1 0 011 1v14a1 1 0 01-1 1H4a1 1 0 01-1-1V5a1 1 0 011-1zM7.500 4v16M16.500 4v16M3 8.500h4.500M3 12h18M3 15.500h4.500M16.500 8.500H21M16.500 15.500H21",reloj:"M12 3a9 9 0 100 18 9 9 0 000-18zM12 7.500V12l3 2",volver:"M20 12H4M10.500 5.500L4 12l6.500 6.500",deshacer:"M8.500 4L4 8.500 8.500 13M4 8.500h10a5.500 5.500 0 010 11h-3",rehacer:"M15.500 4L20 8.500 15.500 13M20 8.500H10a5.500 5.500 0 000 11h3",
brillo:"M11 4l1.900 5.100L18 11l-5.100 1.900L11 18l-1.900-5.100L4 11l5.100-1.900zM18.500 3v4M16.500 5h4M19 16v4M17 18h4",exportar:"M12 15V3.500M7.500 8L12 3.500 16.500 8M4 14v5a1.500 1.500 0 001.500 1.500h13A1.500 1.500 0 0020 19v-5",texto:"M5 7V5h14v2M12 5v14M9.500 19h5",volumen:"M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM15.500 9a4 4 0 010 6M18 6.500a8 8 0 010 11",pantalla:"M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5",tijeras:"M6 3.500a2.500 2.500 0 100 5 2.500 2.500 0 000-5zM6 15.500a2.500 2.500 0 100 5 2.500 2.500 0 000-5zM8 7.500L20 18M8 16.500L20 6",
ini:"M5 4v16M20 12H9M13 7.500L8.500 12l4.500 4.500",fin:"M19 4v16M4 12h11M11 7.500l4.500 4.500-4.500 4.500",papelera:"M4 6.500h16M9 6.500V4h6v2.500M6 6.500l1 13.500h10l1-13.500M10 10.500v6M14 10.500v6",izq:"M15 5l-7 7 7 7",der:"M9 5l7 7-7 7",lupa:"M10.500 4a6.500 6.500 0 100 13 6.500 6.500 0 000-13zM15.300 15.300L20.500 20.500M10.500 7.500v6M7.500 10.500h6",cambio:"M4 9a8 8 0 0114-3l2 2M20 3.500V8h-4.500M20 15a8 8 0 01-14 3l-2-2M4 20.500V16h4.500",cubo:"M12 2.800l8 4.600v9.200l-8 4.600-8-4.600V7.400zM4 7.400l8 4.600 8-4.600M12 12v9.200",
micro:"M12 3a3 3 0 013 3v5a3 3 0 01-6 0V6a3 3 0 013-3zM5.500 11a6.500 6.500 0 0013 0M12 17.500V21M9 21h6",cc:"M4.500 5h15A1.500 1.500 0 0121 6.500v11a1.500 1.500 0 01-1.500 1.500h-15A1.500 1.500 0 013 17.500v-11A1.500 1.500 0 014.500 5zM10.500 10.500a2 2 0 100 3M17 10.500a2 2 0 100 3",x:"M6 6l12 12M18 6L6 18",imagen:"M4.500 4h15A1.500 1.500 0 0121 5.500v13a1.500 1.500 0 01-1.500 1.500h-15A1.500 1.500 0 013 18.500v-13A1.500 1.500 0 014.500 4zM8.500 8a1.500 1.500 0 100 3 1.500 1.500 0 000-3zM21 15l-5-5L5.500 20",musica:"M9 18V5l11-2v13M6.500 15.500a2.500 2.500 0 100 5 2.500 2.500 0 000-5zM17.500 13.500a2.500 2.500 0 100 5 2.500 2.500 0 000-5z",gota:"M12 3s6.500 7 6.500 11.500a6.500 6.500 0 01-13 0C5.500 10 12 3 12 3z",
menos:"M5 12h.01M12 12h.01M19 12h.01",alerta:"M12 4L2.500 20h19zM12 10v4.500M12 17.300v.01",flecha:"M6 9l6 6 6-6",play:"M8 5l11 7-11 7z",pausa:"M8 5v14M16 5v14"};
const ico=n=>{const N="http://www.w3.org/2000/svg",s=document.createElementNS(N,"svg"),p=document.createElementNS(N,"path");s.setAttribute("viewBox","0 0 24 24");s.setAttribute("class","ico i-"+n);s.setAttribute("aria-hidden","true");p.setAttribute("d",ICO[n]);s.append(p);return s};
const conIcono=(n,e)=>{e.prepend(ico(n));return e};$$("[data-i]").forEach(e=>conIcono(e.dataset.i,e));
const relleno=r=>r.style.setProperty("--p",(r.value-r.min)/(r.max-r.min)*100+"%");addEventListener("input",e=>{if(e.target.type=="range")relleno(e.target)});$$("input[type=range]").forEach(relleno);
const min=s=>`${Math.floor(s/60)}:${(s%60).toFixed(1).padStart(4,"0")}`,base=r=>r.split(/[\\/]/).pop();
let tAviso;function aviso(t,mal){const a=$("#aviso");a.textContent=t;a.className="on"+(mal?" mal":"");clearTimeout(tAviso);tAviso=setTimeout(()=>a.className="",mal?6000:2600)}
async function api(r,cuerpo){let x;try{x=await fetch("/api/"+r,cuerpo?{method:"POST",headers:{"X-TitanCut":"1"},body:JSON.stringify(cuerpo)}:{})}catch{throw Error("TitanCut está cerrado. Vuelve a abrirlo.")}const j=await x.json();if(!x.ok)throw Error(j.error||"Algo ha fallado");return j}
async function copia(x){try{await navigator.clipboard.writeText(x)}catch{const a=el("textarea",{value:x});($("dialog[open]")||document.body).append(a);a.select();const ok=document.execCommand("copy");a.remove();if(!ok)throw Error("No he podido copiarlo.")}}
const intenta=f=>async(...a)=>{try{return await f(...a)}catch(e){aviso(e.message,1)}};

/* ================= inicio ================= */
let P=null,blender=true,escenas=[],filtro="todos",pintado="";
const FIL={todos:["Tus proyectos",()=>1],shorts:["Tus verticales",p=>p.formato=="9:16"||p.formato=="4:5"],horizontales:["Tus horizontales",p=>p.formato=="16:9"||p.formato=="1:1"],exportados:["Tus vídeos exportados",p=>p.exportado]};
async function pintaLista(){
  const d=await api("proyectos");blender=d.blender;escenas=d.escenas;const L=$("#lista"),ya=JSON.stringify([d.proyectos,filtro]);if(ya==pintado)return;pintado=ya;
  $$("#lado [data-f]").forEach(b=>{b.setAttribute("aria-pressed",b.dataset.f==filtro);let n=b.querySelector("em");if(!n)b.append(n=el("em"));n.textContent=d.proyectos.filter(FIL[b.dataset.f][1]).length||""});
  $("#tLista").lastChild.textContent=FIL[filtro][0];const Q=d.proyectos.filter(FIL[filtro][1]);
  if(!Q.length){L.replaceChildren(el("p",{className:"tenue vacio"},d.proyectos.length?"Aquí todavía no hay ninguno.":"Aún no tienes proyectos. Elige tus vídeos y TitanCut hará el primer montaje."));return}
  L.replaceChildren(...Q.map(p=>{
    const v=p.vivo&&p.vivo.fase,listo=p.estado=="listo",err=p.error||p.vivo&&p.vivo.error;
    const foto=el("button",{className:"foto"+(p.formato=="9:16"?" v":""),disabled:!listo,onclick:()=>abre(p.id)});foto.setAttribute("aria-label","Abrir "+p.nombre);
    if(p.mini)foto.style.backgroundImage=`url("/media?id=${p.id}&f=mini.jpg")`;else foto.append(el("span",{className:"tenue"},err?"No se ha podido preparar":"Preparándose"));
    if(listo)foto.append(el("i",{className:"chip"},p.formato),el("i",{className:"chip d"},min(p.dur).replace(/\.\d$/,"")));
    const e=v?["cambio","azul",`${p.vivo.fase} · ${Math.round(p.vivo.pct*100)} %`]:err?["alerta","mal",err]:p.exportado?["listo","bien","Exportado"]:listo?["listo","","Listo para editar"]:["reloj","","En cola"];
    const O=[];if(p.exportado&&!v)O.push(["Ver vídeo exportado",()=>api("abrir",{id:p.id})]);if(p.estado=="error"&&!v)O.push(["Reintentar",async()=>{await api("reintentar",{id:p.id});pintaLista()}]);
    if(!v)O.push(["Quitar proyecto",async()=>{if(confirm(`¿Quitar «${p.nombre}»? Tus vídeos originales no se tocan y el proyecto queda en la papelera de TitanCut.`)){await api("borrar",{id:p.id});pintaLista()}}]);
    const fila=el("div",{className:"est "+e[1]},ico(e[0]),el("span",{title:e[2]},e[2]));
    if(O.length)fila.append(conIcono("menos",el("button",{className:"liso",title:"Más opciones","aria-label":"Más opciones de "+p.nombre,onclick:ev=>{const q=ev.currentTarget.getBoundingClientRect();cierraMenu();const m=el("div",{id:"menu",className:"col1"},...O.map(([t,f])=>el("button",{onclick:intenta(async()=>{cierraMenu();await f()})},t)));document.body.append(m);m.style.left=clamp(q.right-m.offsetWidth,8,innerWidth)+"px";m.style.top=(q.bottom+4+m.offsetHeight>innerHeight?q.top-m.offsetHeight-4:q.bottom+4)+"px"}})));
    const inf=el("div",{className:"inf"},el("b",{title:p.nombre},p.nombre),fila);if(v){const i=el("i");i.style.width=p.vivo.pct*100+"%";inf.append(el("div",{className:"prog"},i))}
    return el("article",{className:"p"},foto,inf)}))}
$$("#lado [data-f]").forEach(b=>b.onclick=()=>{filtro=b.dataset.f;pintaLista().catch(e=>aviso(e.message,1))});
setInterval(()=>{if(!P&&!document.hidden)pintaLista().catch(()=>{})},1500);

const sel={A:[],F:[]},mas={};
function zona(id,k,tit,tipo){const z=$(id),inp=el("input",{placeholder:"o pega aquí la ruta y pulsa Intro"});
  const mete=r=>{for(const x of r)if(!sel[k].includes(x))sel[k].push(x);pinta()},lis=el("div",{className:"elegidos"});
  const pinta=()=>{lis.replaceChildren(...sel[k].map((r,i)=>el("div",{},base(r)+" ",el("button",{type:"button",title:"Quitar",onclick:()=>{sel[k].splice(i,1);pinta()}},"×"))));$("#lSep").hidden=!(modo()=="camara"&&sel.A.length>1)};
  mas[k]=mete;inp.onkeydown=e=>{if(e.key=="Enter"){e.preventDefault();const v=inp.value.trim().replace(/^"|"$/g,"");if(v){mete([v]);inp.value=""}}};
  z.replaceChildren(tit,el("div",{className:"pega"},el("button",{type:"button",onclick:intenta(async()=>mete((await api("elegir",{tipo})).rutas))},"Elegir archivos"),inp),lis);pinta()}
const modo=()=>$("[name=modo]:checked").value;
function zonas(){sel.A=[];sel.F=[];const v=modo()=="voz";$("#zF").hidden=!v;zona("#zA","A",v?"Tus grabaciones de voz, en orden":"Tus vídeos, en orden",v?"voz":"video");zona("#zF","F","Vídeos de fondo","video")}
const OPS=[["cortar","Quitar silencios",1],["tomas","Elegir la toma buena",1],["subs","Subtítulos",1],["zooms","Zooms",1],["fx","Efectos de sonido",1],["musica","Música",0],["marca","Marca de agua",1]];
$("#nOp").append(...OPS.map(([k,t,v])=>el("label",{},el("input",{type:"checkbox",id:"o_"+k,checked:!!v}),t)));
function abreNuevo(r){$("#nErr").textContent="";$("#nNombre").value="";$("#nSep").checked=false;if(r)$("[name=modo][value=camara]").checked=true;zonas();if(r)mas.A(r);$("#dNuevo").showModal()}
$("#bNuevo").onclick=()=>abreNuevo();
async function elige(){const r=(await api("elegir",{tipo:"video"})).rutas;if(r.length)abreNuevo(r)}$("#suelta").onclick=intenta(elige);
/* soltar archivos en la ventana: la página nunca ve las rutas, se las pide al programa */
const conArchivos=e=>[...e.dataTransfer?.types||[]].includes("Files");let tSuelta;
addEventListener("dragover",e=>{if(!conArchivos(e))return;e.preventDefault();e.dataTransfer.dropEffect=P?"none":"copy";document.body.classList.toggle("soltando",!P);clearTimeout(tSuelta);tSuelta=setTimeout(()=>document.body.classList.remove("soltando"),200)});
addEventListener("drop",intenta(async e=>{if(!conArchivos(e))return;e.preventDefault();if(P)return;const w=window.chrome?.webview;if(w?.postMessageWithAdditionalObjects)w.postMessageWithAdditionalObjects("FilesDropped",e.dataTransfer.files);
  const r=(await api("soltados",{})).rutas;if(!r.length)throw Error("No he podido leer esos archivos. Haz clic para elegirlos.");if($("#dNuevo").open)mas.A(r);else abreNuevo(r)}));$$("[name=modo]").forEach(r=>r.onchange=zonas);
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
  G=grupos(V,E.subs.estilo);t=clamp(t,0,Math.max(0,total-.01));selC=Math.min(selC,E.clips.length-1);pintaTexto();$("#dura span").textContent=`De ${min(P.medios.reduce((s,m)=>s+m.dur,0)).replace(/\.\d$/,"")} a ${min(total).replace(/\.\d$/,"")}`;ajustaScroll();if(!play)busca(t);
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
const maestro=()=>pA||pV,volumen=()=>{const x=+$("#vol").value;for(const q of[pV,pA])q?.v.forEach(v=>v.volume=x);if(E)mus.volume=clamp(E.musica.vol,0,1)*x};$("#vol").oninput=volumen;$("#bPlay").append(ico("play"));$("#bPant").hidden=!document.fullscreenEnabled;$("#bPant").onclick=()=>document.fullscreenElement?document.exitFullscreen():$("#visor").requestFullscreen().catch(()=>{});
function busca(x){t=clamp(x,0,Math.max(0,total-.01));pV.busca(t);if(pA)pA.busca(t);if(E.musica.si&&mus.duration)mus.currentTime=t%mus.duration;pinta()}
function reproduce(si){if(si&&!total)return;if(si&&t>=total-.06)busca(0);play=si;$("#bPlay").replaceChildren(ico(si?"pausa":"play"));$("#bPlay").setAttribute("aria-label",si?"Pausar":"Reproducir");if(si){pV.play();if(pA)pA.play();if(E.musica.si&&mus.src){volumen();mus.play().catch(()=>{})}}else{pV.pausa();if(pA)pA.pausa();mus.pause()}}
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
  pintaSubs();pintaTL();const rj=`${min(t)} / ${min(total)}`;if($("#reloj").textContent!=rj)$("#reloj").textContent=rj;
  const g=L.find(x=>t<x.b),w=g?W.findIndex(q=>q.m==g.c.m&&q.s-.03<=g.c.s+t-g.a&&g.c.s+t-g.a<q.e+.1):-1;if(w!=ya){$("#palabras .ya")?.classList.remove("ya");ya=w;const s=$(`#palabras [data-i="${w}"]`);if(s){s.classList.add("ya");if(play)s.scrollIntoView({block:"nearest"})}}}
let ya=-1;
function encaja(){if(!P)return;mide();const[w,h]=FMT[P.formato],v=$("#visor"),k=Math.min((v.clientWidth-16)/w,(v.clientHeight-74)/h);Object.assign($("#marco").style,{width:w*k+"px",height:h*k+"px"});const m=E.marca,i=$("#wm"),b=Math.min(w,h)*k,g=b*.03+"px";i.hidden=!m.si;Object.assign(i.style,{width:b*m.tam+"px",opacity:m.op,left:m.pos[1]=="i"?g:"auto",right:m.pos[1]=="d"?g:"auto",top:m.pos[0]=="a"?g:"auto",bottom:m.pos[0]=="b"?g:"auto"});$("#capas").className=E.relleno;$("#fondo").hidden=E.relleno!="borroso";ajustaScroll();pinta()}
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
/* las filas miden lo que midan sus rótulos de la izquierda */
let FI={},altoTL=200;const mide=()=>{for(const k of["voz","sub","ani","vid"]){const e=$("#pistas ."+k);FI[k]={y:e.offsetTop,h:e.offsetHeight}}altoTL=tl.clientHeight};
const enFila=(k,y)=>y>=FI[k].y&&y<FI[k].y+FI[k].h;
/* miniaturas: una imagen por vídeo, 20 por fila, una cada max(1, dur/200) segundos (igual que en proyectos.py) */
let tiras={};function tira(f,dur){let q=tiras[f];if(!q){q=tiras[f]={paso:Math.max(1,Math.ceil(dur/200)),dur,im:new Image()};q.im.onload=()=>{q.ok=1;if(P)pinta()};q.im.src=`/tira?id=${P.id}&f=${f}`}return q.ok?q:null}
function pintaTira(f,dur,s0,a,b,w){const y=FI.vid.y,h=FI.vid.h,q=tira(f,dur);cx.fillStyle="#262631";cx.fillRect(a,y,b-a,h);if(!q)return;const cw=q.im.naturalWidth/20,an=cw*h/60,k0=Math.max(0,Math.floor(-a/an));
  for(let k=k0;a+k*an<Math.min(b,w);k++){const n=clamp(Math.round((s0+(k+.5)*an/esc)/q.paso),0,Math.max(0,Math.floor((q.dur-.4)/q.paso)));cx.drawImage(q.im,n%20*cw,Math.floor(n/20)*60,cw,60,a+k*an,y,an,h)}}
function ajustaScroll(){const w=tl.clientWidth||800,m=w/Math.max(total,1)*.96;esc=m*(Math.max(1,200/m))**($("#escala").value/100);$("#scroll div").style.width=Math.max(w,total*esc+80)+"px"}
$("#scroll").onscroll=e=>{vx=e.target.scrollLeft;if(P)pinta()};$("#escala").oninput=()=>{ajustaScroll();$("#scroll").scrollLeft=t*esc-tl.clientWidth/2;pinta()};
tl.addEventListener("wheel",e=>{e.preventDefault();if(e.ctrlKey){const s=$("#escala");s.value=+s.value-Math.sign(e.deltaY)*5;relleno(s);s.oninput()}else $("#scroll").scrollLeft+=e.deltaY+e.deltaX},{passive:false});
function pintaTL(){const d=devicePixelRatio,w=tl.clientWidth,h=altoTL;if(!FI.voz)return;if(tl.width!=Math.round(w*d)||tl.height!=Math.round(h*d)){tl.width=Math.round(w*d);tl.height=Math.round(h*d)}cx.setTransform(d,0,0,d,0,0);cx.clearRect(0,0,w,h);cx.font="12px 'Segoe UI',system-ui,sans-serif";cx.textBaseline="middle";
  const X=s=>s*esc-vx,caja=(a,b,f,r=5)=>{cx.beginPath();cx.roundRect(a,f.y,Math.max(2,b-a-2),f.h,Math.min(r,(b-a)/3));},rot=(x,a,b,f,c="#fff")=>{if(b-a<26)return;cx.save();cx.beginPath();cx.rect(a,f.y,b-a-7,f.h);cx.clip();cx.fillStyle=c;cx.fillText(x,Math.max(a,0)+8,f.y+f.h/2+.5);cx.restore()},borde=()=>{cx.strokeStyle="#fff";cx.lineWidth=2;cx.stroke()};
  const paso=[.5,1,2,5,10,15,30,60,120,300,600].find(p=>p*esc>84)||900;for(let s=Math.max(0,Math.floor(vx/esc/paso)*paso);X(s)<w;s+=paso/5){const g=Math.abs(s/paso-Math.round(s/paso))<.01;cx.fillStyle=g?"#73737f":"#3b3b46";cx.fillRect(X(s),g?17:20,1,g?8:5);if(g){cx.fillStyle="#b4b5c0";cx.fillText(min(Math.round(s*10)/10).replace(/\.0$/,""),X(s)+5,11)}}
  for(const k in FI){cx.fillStyle="#17171e";cx.fillRect(0,FI[k].y,w,FI[k].h)}
  const cam=P.modo!="voz";
  for(const x of L){const a=X(x.a),b=X(x.b),f=FI.voz;if(b<0||a>w)continue;cx.save();caja(a,b,f);cx.fillStyle=x.i==selC?"#1f5fae":"#12365f";cx.fill();cx.clip();const o=ondas[x.c.m];if(o){cx.fillStyle=x.i==selC?"#cfe5ff":"#4da0ff";for(let q=Math.max(0,Math.floor(a));q<Math.min(w,b-2);q+=2){const u=(o[Math.floor((x.c.s+(q-a)/esc)*50)]/255||0)*(f.h-8);cx.fillRect(q,f.y+f.h/2-u/2,1.4,Math.max(1,u))}}cx.restore();
    if(cam){cx.save();caja(a,b,FI.vid);cx.clip();pintaTira(`ligera_${x.c.m}.mp4`,P.medios[x.c.m].dur,x.c.s,a,b,w);if(b-a>64&&x.c.z&&x.c.z!="no"){const T=x.c.z=="cerca"?"Cerca":"Zoom lento",n=cx.measureText(T).width;cx.fillStyle="#000b";cx.fillRect(a,FI.vid.y+FI.vid.h-17,n+13,17);cx.fillStyle="#fff";cx.fillText(T,a+6,FI.vid.y+FI.vid.h-8)}cx.restore()}
    if(x.i==selC)for(const f of cam?[FI.voz,FI.vid]:[FI.voz]){caja(a+1,b-1,f);borde();cx.fillStyle="#fff";cx.fillRect(a+1,f.y+f.h/2-9,4,18);cx.fillRect(b-6,f.y+f.h/2-9,4,18)}}
  for(const g of G){const a=X(g.a+.04),b=X(Math.min(g.b,total));if(b<0||a>w)continue;caja(a,b,FI.sub);cx.fillStyle=E.subs.si?"#5b2a86":"#2b2b35";cx.fill();rot(g.p.map(p=>p.w).join(" "),a,b,FI.sub,E.subs.si?"#fff":"#8d8e9a")}
  for(const s of S){const a=X(s.a),b=X(s.b);if(b<0||a>w)continue;cx.save();caja(a,b,FI.vid);cx.clip();pintaTira(s.p.archivo,+s.p.archivo.match(/_(\d+)\.mp4$/)[1]/100,0,a,b,w);cx.restore();if(plano()==s){caja(a+1,b-1,FI.vid);cx.strokeStyle="#ffffffa0";cx.lineWidth=1.5;cx.stroke()}}
  E.rotulos.forEach((r,i)=>{const a=X(r.t),b=X(r.t+r.d);if(b<0||a>w)return;caja(a,b,FI.ani);cx.fillStyle="#1c5236";cx.fill();cx.save();cx.clip();cx.fillStyle=COL[r.color]||"#fff";cx.fillRect(a,FI.ani.y,5,FI.ani.h);cx.restore();rot(r.texto.replace(/\|/g," "),a+4,b,FI.ani);if(i==selR){caja(a+1,b-1,FI.ani);borde()}});
  const c=X(t);cx.fillStyle="#ff3049";cx.fillRect(c-1,8,2,h);cx.beginPath();cx.moveTo(c-7,1);cx.lineTo(c+7,1);cx.lineTo(c+7,9);cx.lineTo(c,17);cx.lineTo(c-7,9);cx.fill()}
let selR=-1;const plano=()=>S.find(s=>t<s.b);
const enClip=y=>enFila("voz",y)||P.modo!="voz"&&enFila("vid",y);
tl.onpointerdown=e=>{const x=e.offsetX,y=e.offsetY,s=(x+vx)/esc,clip=enClip(y);tl.setPointerCapture(e.pointerId);const r=E.rotulos.findIndex(r=>enFila("ani",y)&&s>=r.t&&s<r.t+r.d);selR=r;if(r>=0){selC=-1;arrT={k:"r",r,d:s-E.rotulos[r].t,f:foto(),mov:0};return pinta()}
  if(clip&&selC>=0&&L[selC]){const c=L[selC],a=c.a*esc-vx,b=c.b*esc-vx,q=Math.abs(x-a)<8?"s":Math.abs(x-b)<8?"e":0;if(q){reproduce(false);arrT={k:q,x,f:foto(),v:c.c[q],c:c.c};return}}
  const c=L.find(c=>s>=c.a&&s<c.b);selC=clip&&c?c.i:-1;if(selC>=0)$("#sZoom").value=c.c.z||"no";arrT={k:"t"};if(play)reproduce(false);busca(s)};
tl.onpointermove=e=>{if(!arrT){const c=L[selC],x=e.offsetX;tl.style.cursor=c&&enClip(e.offsetY)&&(Math.abs(x-c.a*esc+vx)<8||Math.abs(x-c.b*esc+vx)<8)?"ew-resize":"default";return}const s=(e.offsetX+vx)/esc;
  if(arrT.k=="t")busca(s);else if(arrT.k=="r"){arrT.mov=1;E.rotulos[arrT.r].t=clamp(s-arrT.d,0,Math.max(0,total-.5));pinta()}else{const c=arrT.c,v=arrT.v+(e.offsetX-arrT.x)/esc;if(arrT.k=="s")c.s=clamp(v,0,c.e-.12);else c.e=clamp(v,c.s+.12,P.medios[c.m].dur);arrT.mov=1;const q=$("#scroll").scrollLeft,z=esc;rehaz(false);esc=z;$("#scroll").scrollLeft=q;busca(arrT.k=="s"?L[selC].a:L[selC].b-.03)}};
tl.onpointerup=()=>{if(arrT?.mov){his.push(arrT.f);fut=[];rehaz()}arrT=null};
function parte(){const x=L.find(x=>t<x.b);if(!x||t-x.a<.1||x.b-t<.1)return;const m=+(x.c.s+t-x.a).toFixed(3);cambia(()=>E.clips.splice(x.i,1,{...x.c,e:m},{...x.c,s:m}));selC=x.i+1;pinta()}
function recorta(q){const x=L.find(x=>t<x.b),m=x&&x.c.s+t-x.a;if(!x||m-x.c.s<.05||x.c.e-m<.05)return;cambia(()=>{E.clips[x.i]={...x.c,[q]:m}});busca(q=="s"?x.a:L[x.i].b)}
function borra(){if(selR>=0){cambia(()=>E.rotulos.splice(selR,1));selR=-1;return pinta()}if(selW){const a=Math.min(...selW),b=Math.max(...selW);cierraMenu();return quitaPalabras(a,b,true)}if(selC<0)return aviso("Elige un clip en la línea de tiempo.");if(E.clips.length<2)return aviso("No puedes borrar el último clip.",1);const a=L[selC].a;cambia(()=>E.clips.splice(selC,1));selC=-1;busca(a)}
function mueve(d){const n=selC+d;if(selC<0)return aviso("Elige un clip en la línea de tiempo.");if(n<0||n>=E.clips.length)return;cambia(()=>{const[c]=E.clips.splice(selC,1);E.clips.splice(n,0,c)});selC=n;busca(L[n].a)}
$("#bPartir").onclick=parte;$("#bIni").onclick=()=>recorta("s");$("#bFin").onclick=()=>recorta("e");$("#bBorrar").onclick=borra;$("#bIzq").onclick=()=>mueve(-1);$("#bDer").onclick=()=>mueve(1);$("#bPlay").onclick=()=>reproduce(!play);$("#bDes").onclick=()=>vuelve(his,fut);$("#bReh").onclick=()=>vuelve(fut,his);
$("#sZoom").onchange=e=>{const v=e.target.value;if(P.modo=="voz"){const s=plano();return cambia(()=>s.p.z=v)}if(selC<0)return aviso("Elige un clip en la línea de tiempo.");cambia(()=>E.clips[selC]={...E.clips[selC],z:v})};
$("#bPlano").onclick=intenta(async()=>{const s=plano(),b=$("#bPlano");if(!s)return;b.disabled=true;b.lastChild.textContent="Buscando…";try{await envia();const r=await api("plano",{id:P.id,j:s.i});cambia(()=>E.planos[s.i]={...r.plano,z:s.p.z});busca(s.a+.01)}finally{b.disabled=false;b.lastChild.textContent="Otro plano"}});
addEventListener("keydown",e=>{if(!P||e.target.matches("input:not([type=range]):not([type=checkbox]),textarea,select")||$("dialog[open]"))return;const k=e.key.toLowerCase(),c=e.ctrlKey||e.metaKey;const f=c&&k=="z"&&!e.shiftKey?()=>vuelve(his,fut):c&&(k=="y"||k=="z")?()=>vuelve(fut,his):c?0:k==" "?()=>reproduce(!play):k=="s"?parte:k=="q"?()=>recorta("s"):k=="w"?()=>recorta("e"):k=="delete"||k=="backspace"?borra:k=="arrowleft"?()=>busca(t-(e.shiftKey?1:1/30)):k=="arrowright"?()=>busca(t+(e.shiftKey?1:1/30)):0;if(f){e.preventDefault();if(k==" ")document.activeElement.blur();f()}});

/* ================= ajustes ================= */
const abiertas=new Set(["Subtítulos"]);function ajustes(){const A=$("#ajustes"),o=(ob,k,x)=>{ob[k]=x;rehaz();encaja()};
  const chk=(t,ob,k,f)=>el("label",{},t,el("input",{type:"checkbox",checked:!!ob[k],onchange:e=>{o(ob,k,e.target.checked);f&&f()}}));
  const pc=x=>Math.round(x*100)+" %",ran=(t,ob,k,a,b,s,f,ver=pc)=>{const n=el("output",{},ver(ob[k])),i=el("input",{type:"range",min:a,max:b,step:s,oninput:e=>{o(ob,k,+e.target.value);n.textContent=ver(ob[k]);f&&f()}});i.value=ob[k];relleno(i);return el("label",{className:"ran"},t,i,n)};
  const sl=(t,ob,k,L,f)=>{const s=el("select",{onchange:e=>{o(ob,k,e.target.value);f&&f()}},...L.map(([v,n])=>el("option",{value:v},n)));s.value=ob[k];return el("label",{},t,s)};
  const sec=(t,i,[ob,k],...h)=>{const s=conIcono(i,el("summary",{},el("span",{},t)));if(ob)s.append(el("input",{type:"checkbox",checked:!!ob[k],title:"Mostrar","aria-label":"Mostrar "+t.toLowerCase(),onclick:e=>e.stopPropagation(),onchange:e=>o(ob,k,e.target.checked)}));s.append(ico("flecha"));
    const d=el("details",{open:abiertas.has(t),ontoggle:()=>abiertas[d.open?"add":"delete"](t)},s,el("div",{className:"aj"},...h));return d};
  const cols=(t,ob,k)=>{const c=el("div",{className:"colores"}),p=()=>c.replaceChildren(...Object.keys(COL).map(x=>{const b=el("button",{className:"col",title:x,"aria-label":x,"aria-pressed":ob[k]==x,onclick:()=>{o(ob,k,x);p()}});b.style.background=COL[x];return b}));p();return el("div",{className:"lin"},t,c)};
  const s=E.subs,m=E.musica,w=E.marca,rt=el("select",{},...[["tranquilo","Tranquilo"],["normal","Normal"],["apurado","Apurado"]].map(([v,n])=>el("option",{value:v},n)));rt.value=P.op.ritmo;
  const tm=el("input",{type:"checkbox",checked:P.op.tomas});
  A.replaceChildren(
    sec("Subtítulos","cc",[s,"si"],sl("Estilo",s,"estilo",[["titan","Palabra en caja"],["una","Una palabra"],["limpio","Frase limpia"]],ajustes),sl("Letra",s,"fuente",[["titan","Gruesa"],["impact","Impact"],["arial","Arial Black"]]),...(s.estilo=="limpio"?[cols("Color",s,"color")]:[]),chk("Mayúsculas",s,"mayus"),ran("Tamaño",s,"tam",.03,.14,.002,0,x=>Math.round(x*1000)),ran("Altura",s,"y",.08,.94,.01)),
    sec("Corte automático","tijeras",[],el("label",{},"Ritmo",rt),el("label",{},"Elegir la toma buena",tm),el("button",{onclick:intenta(async()=>{await envia();const r=await api("recortar",{id:P.id,ritmo:rt.value,tomas:tm.checked,cortar:true});P.op.ritmo=rt.value;P.op.tomas=tm.checked;selC=-1;cambia(()=>E.clips=r.clips);aviso("Corte rehecho. Con Deshacer vuelves al anterior.")})},"Volver a cortar")),
    sec("Imagen","imagen",[],chk("Zooms",E,"zooms"),sl("Si no encaja",E,"relleno",[["llenar","Llenar"],["borroso","Fondo borroso"]]),sl("Fotogramas",E,"fps",[[30,"30 por segundo"],[60,"60 por segundo"]])),
    sec("Sonido","musica",[],chk("Mejorar la voz",E,"mejorar"),chk("Efectos de sonido",E,"fx"),chk("Música",m,"si",()=>{if(m.si&&!m.ruta)$("#bMus").click();else poneMusica()}),ran("Volumen",m,"vol",.02,.5,.01,volumen,x=>Math.round(x*100)+" %"),el("span",{className:"ruta"},m.ruta?base(m.ruta):"Sin canción elegida"),
      el("button",{id:"bMus",onclick:intenta(async()=>{const r=(await api("elegir",{tipo:"musica"})).rutas;if(r[0]){m.ruta=r[0];m.si=true}else if(!m.ruta)m.si=false;rehaz();await envia();poneMusica();ajustes()})},"Elegir canción"),el("span",{className:"ruta"},"Los efectos y la voz mejorada se oyen al exportar.")),
    sec("Marca de agua","gota",[w,"si"],sl("Esquina",w,"pos",[["ad","Arriba derecha"],["ai","Arriba izquierda"],["bd","Abajo derecha"],["bi","Abajo izquierda"]]),ran("Tamaño",w,"tam",.08,.45,.01),ran("Opacidad",w,"op",.15,1,.05),el("span",{className:"ruta"},w.ruta?base(w.ruta):"TitanCut by TitanKatya19"),
      el("button",{onclick:intenta(async()=>{const r=(await api("elegir",{tipo:"imagen"})).rutas;if(r[0]){w.ruta=r[0];rehaz();await envia();poneMarca();ajustes()}})},"Usar mi propia imagen"),...(w.ruta?[el("button",{onclick:intenta(async()=>{w.ruta="";rehaz();await envia();poneMarca();ajustes()})},"Volver a la de TitanCut")]:[])));
  A.querySelectorAll("select").forEach(x=>{if(x.value=="30"||x.value=="60")x.onchange=e=>{E.fps=+e.target.value;rehaz()}})}
const poneMarca=()=>$("#wm").src=`/marca-propia?id=${P.id}&v=${++marcaV}`,poneMusica=()=>{if(E.musica.ruta){const u=`/musica?id=${P.id}&r=${encodeURIComponent(base(E.musica.ruta))}`;if(mus._u!=u){mus.src=u;mus._u=u}}if(!E.musica.si)mus.pause()};

/* ================= abrir y cerrar ================= */
const abre=intenta(async id=>{const p=await api("proyecto?id="+id);ondas=await Promise.all(p.medios.map(async(_,m)=>new Uint8Array(await(await fetch(`/media?id=${id}&f=onda_${m}.bin`)).arrayBuffer())));
  P=p;E=p.edicion;W=p.palabras;t=0;selC=selR=-1;selW=null;his=[];fut=[];sucio=0;vistos.clear();E.rotulos.forEach(r=>vistos.add(r.archivo));$("#inicio").hidden=true;$("#editor").hidden=false;$("#nombre").value=p.nombre;document.title=p.nombre+" · TitanCut";$("#guardado").textContent="";$("#bPlano").hidden=p.modo!="voz";tiras={};$("#pistas .vid").lastChild.textContent=p.modo=="voz"?"Planos":"Vídeo";$("#escala").value=20;relleno($("#escala"));$("#scroll").scrollLeft=0;
  const voz=p.modo=="voz",C=$("#capas");C.replaceChildren();pV=voz?new Par(()=>S,i=>i.p.archivo,true,C):new Par(()=>L,i=>`ligera_${i.c.m}.mp4`,false,C);pA=voz?new Par(()=>L,i=>`audio_${i.c.m}.wav`,false,null,"audio"):null;
  volumen();poneMarca();poneMusica();ajustes();mide();rehaz(false);encaja();requestAnimationFrame(avanza);if(p.vivo&&p.vivo.fase)sigue()});
async function cierra(){reproduce(false);await envia();pV.fin();pA?.fin();mus.removeAttribute("src");mus._u=0;P=null;document.title="TitanCut";$("#editor").hidden=true;$("#inicio").hidden=false;pintado="";pintaLista()}
$("#bVolver").onclick=intenta(cierra);
$("#nombre").onchange=()=>guarda();
let siguiendo=false;async function sigue(){if(siguiendo)return;siguiendo=true;const id=P.id;try{while(P&&P.id==id){const v=await api("vivo?id="+id);if(v.error){aviso(v.error,1);api("olvidar",{id});$("#guardado").textContent="";break}if(!v.fase){const p=await api("proyecto?id="+id),n=p.edicion.rotulos.filter(r=>!vistos.has(r.archivo));for(const r of n){vistos.add(r.archivo);if(!E.rotulos.some(x=>x.archivo==r.archivo))E.rotulos.push(r)}if(n.length){pinta();aviso("Animación lista")}else if(p.exportado!=P.exportado){P.exportado=p.exportado;aviso("Exportado: "+base(p.exportado));api("abrir",{id})}$("#guardado").textContent="";break}
      $("#guardado").textContent=`${v.fase} · ${Math.round(v.pct*100)} %`;await new Promise(r=>setTimeout(r,700))}}catch(e){aviso(e.message,1)}siguiendo=false}

$$("[data-cierra]").forEach(b=>b.onclick=()=>b.closest("dialog").close());
$$("[data-d]").forEach(b=>b.onclick=()=>{const d=b.dataset.d;if(P)reproduce(false);if(d=="exportar")$("#xInfo").textContent=`${min(total)} en ${FMT[P.formato].join(" × ")}, ${E.clips.length} clips.`;if(d=="rotulo"&&!blender)return aviso("Para las animaciones 3D instala Blender (gratis, blender.org) y reinicia TitanCut.",1);if(d=="rotulo")eligeEsc(esc3);if(d=="version")$("#vFormato").value=P.formato=="16:9"?"9:16":"16:9";if(d=="claude"){$("#cErr").textContent="";$("#cResp").value="";$("#cTam").textContent="";}$("#d_"+d).showModal()});
$("#xOk").onclick=intenta(async()=>{await envia();await api("exportar",{id:P.id,maxima:$("[name=cal]:checked").value=="1"});sigue()});
let esc3="titular";function eligeEsc(id){const s=escenas.find(x=>x.id==id);if(!s)return;const otra=esc3!=id||!$("#rCampos").children.length;esc3=id;
  $("#rEsc").replaceChildren(...escenas.map(x=>{const b=el("button",{type:"button",onclick:()=>eligeEsc(x.id)},el("img",{src:`/web/escenas/${x.id}.jpg`,alt:""}),el("span",{},x.nombre));b.setAttribute("aria-pressed",x.id==id);return b}));$("#rFoto img").src=`/web/escenas/${id}.jpg`;$("#rFondoL").hidden=id=="rotulo";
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
