import sys, json, zipfile, io, re, os, copy, base64
HERE=os.path.dirname(os.path.abspath(__file__))
REPO=os.path.abspath(os.path.join(HERE,'..','..'))
OUT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(REPO,'paquetes_locales')
os.makedirs(OUT,exist_ok=True)
# El motor original (sin parches) vive en motor_base.js; editor/motor_bundle.js es el motor ya parcheado que usa el editor.
bundle=open(HERE+'/motor_base.js').read()
mm=re.search(r'["\']([A-Za-z0-9+/=]{1000,})["\']',bundle)
motor=zipfile.ZipFile(io.BytesIO(base64.b64decode(mm.group(1))))
app=motor.read('app.js').decode(); idx=motor.read('index.html').decode()
# MathJax: versión completa (tex-svg-full.js 3.2.1, con todas las extensiones: \textcolor, \cancel, \boldsymbol...).
# La única copia está en editor/tex-svg.js; reemplaza a la del motor original, que intentaba descargar las extensiones y fallaba sin conexión.
TEXSVG=open(REPO+'/editor/tex-svg.js','rb').read()
portal=open(REPO+'/index.html',encoding='utf8').read()
def sub1(s, old, new, count=1):
    assert s.count(old)==count, (s.count(old), old[:90])
    return s.replace(old,new)
def rsub1(s, pat, new, flags=re.S):
    r=re.compile(pat,flags); assert len(r.findall(s))==1,(len(r.findall(s)),pat[:80])
    return r.sub(lambda m:new,s)

# Nombre: «Preparación matemática» (sin «PACE» en el encabezado)
idx=sub1(idx,'<title>PACE UACh · Mi ruta de matemática</title>','<title>UACh · Preparación matemática</title>')
idx=sub1(idx,'<strong>PACE <span>· UACh</span></strong><small>NIVELACIÓN MATEMÁTICA</small>','<strong><span>UACh</span></strong><small>PREPARACIÓN MATEMÁTICA</small>')
idx=sub1(idx,'<small>Nivelación matemática PACE · Valdivia, Región de Los Ríos</small>','<small>Preparación matemática · Valdivia, Región de Los Ríos</small>')
idx=sub1(idx,'Curso de nivelación · aprende a tu ritmo.','Preparación matemática · aprende a tu ritmo.')
# pie de página: sin «PACE» (25-11) y, en el Inicio, los créditos del equipo
idx=sub1(idx,'alt="" class="foot-shield">PACE · Instituto de Ciencias','alt="" class="foot-shield">Instituto de Ciencias')
idx=sub1(idx,'<span id="trackingDetails"','<span class="foot-credits">Desarrollado por: Luis González V., Henry Hughes, Bastián Viscarra</span><span id="trackingDetails"')
# Chucao en todo el curso (chucao.js / chucao.css)
CHUJS=open(HERE+'/chucao.js',encoding='utf8').read(); CHUCSS=open(HERE+'/chucao.css',encoding='utf8').read()
_k="window.addEventListener('load',function(){setTimeout(function(){try{paintMascot();}catch(e){}},400);});"
idx=sub1(idx,_k,_k+'\n'+CHUJS)
PRESCSS=open(HERE+'/presentacion.css',encoding='utf8').read()
CICSS=open(HERE+'/cierre.css',encoding='utf8').read()
NAVCSS=open(HERE+'/nav.css',encoding='utf8').read()
DGCSS=open(HERE+'/diag.css',encoding='utf8').read()+'\n'+open(HERE+'/recuerda.css',encoding='utf8').read()+'\n'+open(HERE+'/mejoras.css',encoding='utf8').read()+'\n'+open(HERE+'/paleta.css',encoding='utf8').read()+'\n'+open(HERE+'/arbol/arbol-progreso.css',encoding='utf8').read()+'\n'+open(HERE+'/arbol/arbol.css',encoding='utf8').read()+'\n'+open(HERE+'/mapa-compacto.css',encoding='utf8').read()+'\n'+open(HERE+'/meta-unidad.css',encoding='utf8').read()+'\n'+open(HERE+'/chucao5/chucao5.css',encoding='utf8').read()
idx=sub1(idx,'</head>','<style>\n'+CHUCSS+'\n'+PRESCSS+'\n'+CICSS+'\n'+NAVCSS+'\n'+DGCSS+'\n</style></head>')
# Texto dentro de fórmulas (\\text{...}) con la letra del curso: así la ñ y las tildes no salen de otra fuente (19-11-2026)
idx=sub1(idx,"svg:{fontCache:'local'}","svg:{fontCache:'local',mtextInheritFont:true}")
idx=sub1(idx,'<section id="metaView" class="view hidden" aria-label="META FINAL"></section>','<section id="metaView" class="view hidden" aria-label="META FINAL"></section>\n<section id="cierreView" class="view hidden" aria-label="Cierre del bloque"></section>\n<section id="diagView" class="view hidden" aria-label="Antes de empezar"></section>')


# ---------- app.js: META FINAL por unidad ----------
a=app
a=sub1(a,"sk:null,mt:null});","sk:null,mts:{}});")
a=sub1(a,"const metaCfg=()=>{const u=UNITS.find(x=>x&&x.meta&&x.meta.minutes);return u?u.meta:null;};",
"let mu=Math.max(0,UNITS.findIndex(x=>x&&x.meta&&x.meta.minutes));\nconst metaUnits=()=>UNITS.map((u,i)=>u&&u.meta&&u.meta.minutes?i:-1).filter(i=>i>=0);\nconst MT=()=>(state.mts&&state.mts[mu])||null;\nconst setMT=v=>{if(!state.mts)state.mts={};if(v)state.mts[mu]=v;else delete state.mts[mu];};\nconst metaDoneU=u=>!!(state.mts&&state.mts[u]&&state.mts[u].b>=0);\nconst metaCfg=()=>{const x=UNITS[mu];return x&&x.meta&&x.meta.minutes?x.meta:null;};")
a=sub1(a,"const metaDone=()=>!!(state.mt&&state.mt.b>=0);","const metaDone=()=>metaDoneU(mu);")
a=sub1(a,"state.mt={n,s:nowSec(),e:0,a:Array(N).fill('-'),b};","setMT({n,s:nowSec(),e:0,a:Array(N).fill('-'),b});")
a=sub1(a,"if(!save()){state.mt=prev;","if(!save()){setMT(prev);")
a=sub1(a,"if(state.mt&&!(Number.isInteger(state.mt.s)&&Array.isArray(state.mt.a)))state.mt=null;",
"if(!state.mts)state.mts={};for(const k of Object.keys(state.mts)){const t=state.mts[k];if(!(t&&Number.isInteger(t.s)&&Array.isArray(t.a)))delete state.mts[k];}")
a=sub1(a,"return p===100&&metaCfg()&&!metaDone()?99:p;};","return p===100&&metaUnits().some(u=>!metaDoneU(u))?99:p;};")
a=sub1(a,"UNITS[u].meta&&!metaDone()?99:p","UNITS[u].meta&&!metaDoneU(u)?99:p")
a=sub1(a,"(!metaCfg()||metaDone())","metaUnits().every(metaDoneU)")
a=sub1(a,"let score=metaDone()?state.mt.b:overall();","let score=(metaUnits().length&&metaUnits().every(metaDoneU))?Math.round(metaUnits().reduce((s,u)=>s+state.mts[u].b,0)/metaUnits().length):overall();")
a=sub1(a,"const MC=UNITS[selectedUnit].meta,fin=$('mapFinish');","mu=selectedUnit;const MC=UNITS[selectedUnit].meta,fin=$('mapFinish');")
a=sub1(a,"function openMeta(){selectedUnit=Math.max(0,UNITS.findIndex(u=>u&&u.meta));metaExpiryCheck();","function openMeta(){mu=selectedUnit;metaMode='off';metaPrac=null;metaExpiryCheck();")
a=sub1(a," STATIONS.forEach(s=>{\n  const r=rng("," STATIONS.filter(s=>s.unit===mu).forEach(s=>{\n  const r=rng(")
a=sub1(a,"salt+'|'+state.seed","salt+'|'+state.seed+'|U'+mu",2)
a=sub1(a,"all=STATIONS.every((s,i)=>stationDone(i)===milestoneCount(s))","all=STATIONS.every((s,i)=>s.unit!==mu||stationDone(i)===milestoneCount(s))")
a=sub1(a,"${STATIONS.length}","${STATIONS.filter(s=>s.unit===mu).length}",2)
a=sub1(a,"<h1>Evaluación de la unidad</h1>","<h1>Evaluación de la Unidad ${UNITS[mu].roman}</h1>")
# serialización por unidad
a=rsub1(a,r"\+\(state\.mt&&state\.mt\.s\?'\\nM\|'.*?:''\);",
 r"+Object.keys(state.mts||{}).filter(u=>state.mts[u]&&state.mts[u].s).sort().map(u=>{const m=state.mts[u];return '\nM'+u+'|'+m.n.toString(36)+'|'+m.s.toString(36)+'|'+(m.e||0).toString(36)+'|'+(m.a.join('')||'-')+'|'+(m.b>=0?m.b.toString(36):'-');}).join('');")
a=rsub1(a,r"let mtv=null;\{const mi=.*?lines\.splice\(mi,1\);\}\}",
 r"let mtv={};for(let mi=1;mi<lines.length;){if(/^M\d*\|/.test(lines[mi])){const m=/^M(\d*)\|([0-9a-z]{1,3})\|([0-9a-z]{1,8})\|([0-9a-z]{1,8})\|([-01]{1,120})\|([0-9a-z]{1,3}|-)$/.exec(lines[mi]);if(!m)return null;mtv[m[1]===''?String(Math.max(0,UNITS.findIndex(x=>x&&x.meta&&x.meta.minutes))):m[1]]={n:parseInt(m[2],36),s:parseInt(m[3],36),e:parseInt(m[4],36),a:m[5].split(''),b:m[6]==='-'?-1:parseInt(m[6],36)};lines.splice(mi,1);}else mi++;}")
a=sub1(a,"n.mt=mtv;","n.mts=mtv;")
a=re.sub(r"state\.mt\b","MT()",a)
assert 'state.mt.' not in a

# ---------- interacciones SCORM (estadística por pregunta) ----------
REP = r"""/* Interacciones SCORM 1.2: una fila por respuesta (id, tipo, respuesta, correcta, resultado) para el informe de Interacciones de Moodle. */
let intN=-1,intTimer=null;
function reportInt(kind,s,q,resp,ok){try{
 if(mode!=='scorm'||!connected||writeBlocked||!q||!s)return;
 if(intN<0){const c=parseInt(get('cmi.interactions._count'),10);intN=Number.isFinite(c)&&c>=0?c:0;}
 if(intN>=2000)return;
 const n=intN++,p='cmi.interactions.'+n+'.',choice=Array.isArray(q.options),L=k=>String.fromCharCode(97+k);
 const id=s.id+'.'+kind+'.'+hashStr(String(q.q)).toString(36);
 let sr='';
 if(choice){const k=(resp===undefined||resp===null||resp==='')?NaN:Number(resp);sr=Number.isInteger(k)&&k>=0&&k<26?L(k):(ok&&Number.isInteger(q.correct)?L(q.correct):'');}
 else sr=String(resp==null?'':resp).replace(/[\r\n]+/g,' ').trim().slice(0,250);
 const cr=choice?(Number.isInteger(q.correct)?L(q.correct):''):String(q.answer==null?'':q.answer).replace(/[\r\n]+/g,' ').slice(0,250);
 set(p+'id',id);set(p+'time',new Date().toTimeString().slice(0,8));set(p+'type',choice?'choice':'fill-in');
 if(cr!=='')set(p+'correct_responses.0.pattern',cr);
 set(p+'weighting','1');if(sr!=='')set(p+'student_response',sr);set(p+'result',ok?'correct':'wrong');
 clearTimeout(intTimer);intTimer=setTimeout(commit,1500);
}catch(e){}}
function mark(step){
"""
a=sub1(a,"function mark(step){\n",REP)
a=sub1(a," const q=questionAt(step);\n if(Number(b.dataset.answer)===q.correct)mark(step);",
 " const q=questionAt(step);\n {const st=STATIONS[stationIndex];reportInt(step>drawCount(st)?'A':'P',st,q,b.dataset.answer,Number(b.dataset.answer)===q.correct);window.chuReact&&chuReact(Number(b.dataset.answer)===q.correct);}\n if(Number(b.dataset.answer)===q.correct)mark(step);")
a=sub1(a," const q=questionAt(step),r=PACETyped.check(q,inp.value);\n if(r.state==='ok'){mark(step);return;}",
 " const q=questionAt(step),r=PACETyped.check(q,inp.value);\n if(r.state!=='empty'&&r.state!=='invalid'){const st=STATIONS[stationIndex];reportInt(step>drawCount(st)?'A':'P',st,q,inp.value,r.state==='ok');window.chuReact&&chuReact(r.state==='ok');}\n if(r.state==='ok'){mark(step);return;}")
a=sub1(a,"if(sc>MT().b)MT().b=sc;save();",
 "if(sc>MT().b)MT().b=sc;S.qs.forEach((x,i)=>{const r=S.a[i];if(r==='-')return;const st=STATIONS.find(z=>z.id===x.sid);reportInt('M',st,x.q,metaVals[S.mode+S.n+':'+i],r==='1');});save();")

a=sub1(a,"root.innerHTML='<div class=\"mt-wrap\">'+metaHubHTML()+'</div>';","root.innerHTML='<div class=\"mt-wrap\">'+metaHubHTML()+'</div>';window.chuMeta&&chuMeta(root,false);")
a=sub1(a,"root.innerHTML='<div class=\"mt-wrap\">'+metaResHTML(S)+'</div>';","root.innerHTML='<div class=\"mt-wrap\">'+metaResHTML(S)+'</div>';window.chuMeta&&chuMeta(root,true);")

# portada: dos pantallas (Inicio con la bienvenida · Curso con las unidades)
a=sub1(a,"function openHome(){showOnly('home');","function openHome(){paceSub('curso');showOnly('home');")
a=sub1(a,"init();metaExpiryCheck();renderStreak();openHome();",
r"""function paceSub(k){var I=document.getElementById('ptInicio'),C=document.getElementById('ptCurso');if(!I||!C)return;I.hidden=k!=='inicio';C.hidden=k==='inicio';if(k!=='inicio'){var v=I.querySelector('video');if(v&&!v.paused)v.pause();}window.scrollTo(0,0);}
(function(){[].slice.call(document.querySelectorAll('[data-go-curso]')).forEach(function(l){l.addEventListener('click',function(e){e.preventDefault();paceSub('curso');var h=document.querySelector('#ptCurso h1');if(h){h.setAttribute('tabindex','-1');h.focus({preventScroll:true});}});});
var b=document.getElementById('ptBack');if(b)b.addEventListener('click',function(){paceSub('inicio');});
[].slice.call(document.querySelectorAll('[data-open-unit]')).forEach(function(l){l.addEventListener('click',function(e){e.preventDefault();openMap(Number(l.dataset.openUnit));});});
if(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches){[].forEach.call(document.querySelectorAll('.board animate'),function(x){var r=x.parentNode;r.setAttribute('width',x.getAttribute('to'));r.removeChild(x);});}})();
init();(()=>{const keep=mu;metaUnits().forEach(u=>{mu=u;metaExpiryCheck();});mu=keep;})();renderStreak();openHome();paceSub('inicio');""")

# ---------- Estación por pantallas · cero scroll (propuesta de Henry V4) ----------
ZSJS=open(HERE+'/zs.js',encoding='utf8').read()
# ---------- Presentación (18-11-2026): mapa con el bloque en curso abierto, tarjetas con avance, horas con coma ----------
PRESJS=open(HERE+'/presentacion.js',encoding='utf8').read()
# ---------- Cierre de bloque con práctica mixta (19-11-2026) ----------
CIJS=open(HERE+'/cierre.js',encoding='utf8').read()
NAVJS=open(HERE+'/nav.js',encoding='utf8').read()
DGJS=open(HERE+'/diag.js',encoding='utf8').read()+'\n'+open(HERE+'/recuerda.js',encoding='utf8').read()+'\n'+open(HERE+'/extras.js',encoding='utf8').read()+'\n'+open(HERE+'/mejoras.js',encoding='utf8').read()+'\n'+open(HERE+'/arbol/arbol-progreso.js',encoding='utf8').read()+'\n'+open(HERE+'/arbol/arbol.js',encoding='utf8').read()+'\n'+open(HERE+'/mapa-compacto.js',encoding='utf8').read()+'\n'+open(HERE+'/meta-unidad.js',encoding='utf8').read()+'\n'+open(HERE+'/meta-respuestas.js',encoding='utf8').read()+'\n'+open(HERE+'/tiempo-aprende.js',encoding='utf8').read()+'\n'+'var CHU5_TOT='+json.dumps({f'u{n}':len(json.load(open(f'{REPO}/unidades/u{n}/unidad_0{n}.json',encoding='utf8'))['stations']) for n in '123'})+';\n'+open(HERE+'/chucao5/chucao5_img.js',encoding='utf8').read()+'\n'+open(HERE+'/chucao5/chucao5.js',encoding='utf8').read()
a=sub1(a,"let segments=[{label:'Inicio',action:()=>openHome()}];","let segments=[{label:'Unidades',action:()=>openHome()}];")
a=sub1(a,"for(let id of ['homeView','mapView','stationView','metaView'])","for(let id of ['homeView','mapView','stationView','metaView','cierreView','diagView'])")
a=sub1(a,"if(view==='meta')segments.push({label:'META FINAL'});","if(view==='meta')segments.push({label:'META FINAL'});\n if(view==='cierre')segments.push({label:'Cierre del bloque'});\n if(view==='diag')segments.push({label:'Antes de empezar'});")
a=sub1(a,'<div class="station-list">${cards(items)}</div>','<div class="station-list">${cards(items)}</div>${cierreCard(g,items)}')
a=sub1(a,"if(PHONE.matches&&groups.length&&(activeGroup<0||activeGroup>=groups.length)){const ls=STATIONS.findIndex(x=>x.id===state.last);activeGroup=ls>=0&&STATIONS[ls].unit===selectedUnit?STATIONS[ls].group:0;}",
 "if(groups.length&&(activeGroup<0||activeGroup>=groups.length)){const ls=STATIONS.findIndex(x=>x.id===state.last);if(ls>=0&&STATIONS[ls].unit===selectedUnit)activeGroup=STATIONS[ls].group;else{const f=unitItems.find(x=>stationDone(x.i)<milestoneCount(x.s));activeGroup=f?f.s.group:0;}}")
a=sub1(a,"activeGroup=(activeGroup===g&&!PHONE.matches)?-1:g;","activeGroup=g;")
a=sub1(a,"const note=avail?(pct===100?'Completada':pct>0?pct+'% de avance':'Lista para explorar'):'En preparación';",
 "const nT=ownStations(i).length,nD=ownStations(i).filter(x=>stationDone(x.i)===milestoneCount(x.s)).length;const note=avail?(pct===100?'Completada · '+nT+' de '+nT+' estaciones':pct>0?'En curso · '+nD+' de '+nT+' estaciones':'No iniciada · 0 de '+nT+' estaciones'):'En preparación';")
a=sub1(a,"Math.round(ownStations(i).reduce((n,x)=>n+(x.s.minutes||0),0)/60*10)/10+' h previstas'",
 "String(Math.round(ownStations(i).reduce((n,x)=>n+(x.s.minutes||0),0)/60*10)/10).replace('.',',')+' h previstas'")
a=sub1(a,'T.keys(q.kind).map(','zsKeys(T.keys(q.kind)).map(')
# Sorteo estratificado por modalidad (23-11-2026, propuesta de Henry): ver sorteo.js
# META FINAL: si el estudiante falló u omitió «Antes de empezar» en una estación, su pregunta de nivel 2 es la misma del diagnóstico (comparación antes/después).
SORTEOJS=open(HERE+'/sorteo.js',encoding='utf8').read()
a=rsub1(a,r"function drawnIndices\(s\)\{\n const n=s\.practice\.length.*?return out;\}",SORTEOJS)
a=sub1(a,"const drawnChecks=s=>windowIdx(s,checkBank(s).length,checkCount(s),'#c',roundOf(s));","const drawnChecks=s=>{const B=checkBank(s),n=B.length,d=checkCount(s);if(d>=n)return [...Array(n).keys()];return stratDraw(s,B,()=>0,[d],'#c',roundC(s)).sort((x,y)=>x-y);};")
# 24-11-2026 (H7): rondas de Practica y de Aplica por separado. state.rx[id] = {p, c (rondas extra), P, C (sección ya acreditada)}.
a=sub1(a,"const roundOf=s=>Object.hasOwn(state.rd,s.id)?state.rd[s.id]:0;","const roundOf=s=>Object.hasOwn(state.rd,s.id)?state.rd[s.id]:0;\nconst rxOf=s=>(state&&state.rx&&state.rx[s.id])||{};const roundP=s=>roundOf(s)+(rxOf(s).p|0);const roundC=s=>roundOf(s)+(rxOf(s).c|0);")
# 43 · las respuestas de la META llevan el número de intento oficial: id «estación.M<n>.hash»
a=sub1(a,"reportInt('M',st,x.q,","reportInt('M'+(S.n+1),st,x.q,")
# 50 · aviso al llegar al máximo de 2000 interacciones por intento SCORM
a=sub1(a,"if(intN>=2000)return;","if(intN>=2000){if(typeof mjIntFull==='function')mjIntFull();return;}")
a=sub1(a,"const stationDone=i=>Object.hasOwn(state.dn,STATIONS[i].id)?milestoneCount(STATIONS[i]):rawDone(i);","const stationDone=i=>{const s=STATIONS[i];if(Object.hasOwn(state.dn,s.id))return milestoneCount(s);const x=(state.rx&&state.rx[s.id])||{};if(!x.P&&!x.C)return rawDone(i);const b=stationBits(i),dp=drawCount(s),cnt=t=>[...t].filter(c=>c==='1').length;return (b[0]==='1'?1:0)+(x.P?dp:cnt(b.slice(1,1+dp)))+(x.C?checkCount(s):cnt(b.slice(1+dp)));};")
# H10: texto de la META oficial
a=sub1(a,"No aprueba ni reprueba: el curso se completa al entregar tu primer intento oficial.","Esta evaluación no determina tu aprobación o reprobación. Al entregar tu primer intento oficial, habrás completado la META FINAL de esta unidad. El curso se completa al terminar las estaciones y la META FINAL de las tres unidades.")
a=sub1(a,"const M=metaCfg(),mix=(M&&M.mix)||[2,3,'a'],out=[];","const M=metaCfg(),mix=(M&&M.mix)||[2,'x'],out=[];")
# META de 60 min (24-11-2026): 2 preguntas por estación. mix [2,'x']: nivel 2 (o la misma de «Antes de empezar») + 'x', que alterna
# entre estaciones nivel 3 / problema tipo Aplica. Alternativas/escrita también alternan según estación y casillero.
a=sub1(a," STATIONS.filter(s=>s.unit===mu).forEach(s=>{\n  const r=rng(((state.seed||0)^hashStr(s.id+'M'+salt))>>>0);"," STATIONS.filter(s=>s.unit===mu).forEach((s,si)=>{\n  const r=rng(((state.seed||0)^hashStr(s.id+'M'+salt))>>>0);")
a=sub1(a,"const META_OPTS=[20,30,40,60,120];","const META_OPTS=[20,30,40,60];")
a=sub1(a,"mix.forEach(m=>{let q=null;if(m==='a'){const ap=checkBank(s).filter(x=>x);q=ap[Math.floor(r()*ap.length)]||null;}else q=take(by[m-1])||take(all);if(q)out.push({sid:s.id,st:s.title,q});});",
 "mix.forEach((m0,k)=>{const m=m0==='x'?(si%2===0?3:'a'):m0,want=((k===0?si:(si>>1)+1)%2===0)?'A':'E',isW=x=>x&&(x.type==='input'?'E':'A')===want;let q=null;if(m==='a'){const ap=checkBank(s).filter(x=>x),pr=ap.filter(isW),src=pr.length?pr:ap;q=src[Math.floor(r()*src.length)]||null;}else if(m===2&&typeof dgQ==='function'&&['0','?'].includes((state.dg||{})[s.id])&&dgQ(s))q=dgQ(s);else q=take(by[m-1].filter(isW))||take(by[m-1])||take(all);if(q)out.push({sid:s.id,st:s.title,q});});")
# «Omitir» en Antes de empezar (23-11-2026): respuesta «?» y resultado «neutral» (no «wrong»), también en preguntas de alternativas.
a=sub1(a,"if(choice){const k=(resp===undefined||resp===null||resp==='')?NaN:Number(resp);","if(kind==='D'&&resp==='?'){sr='?';}else if(choice){const k=(resp===undefined||resp===null||resp==='')?NaN:Number(resp);")
a=sub1(a,"set(p+'result',ok?'correct':'wrong');","set(p+'result',(kind==='D'&&resp==='?')?'neutral':(ok?'correct':'wrong'));")
# Aviso según la alternativa elegida (23-11-2026, sugerencia #13): campo opcional q.fb, paralelo a q.options.
a=sub1(a,"else{let el=box.querySelector('.feedback');el.textContent='Todavía no. Revisa el procedimiento e inténtalo nuevamente.';el.className='feedback incorrect';}","else{let el=box.querySelector('.feedback'),k=Number(b.dataset.answer),f=Array.isArray(q.fb)?q.fb[k]:'';if(f){el.innerHTML='Todavía no. '+rich(f);typesetMath(el);}else el.textContent='Todavía no. Revisa el procedimiento e inténtalo nuevamente.';el.className='feedback incorrect';b.classList.add('tried');}")
# Numeración dentro de cada unidad (23-11-2026, sugerencia #15): «II·4» en lugar del número global.
a=sub1(a,"<span class=\"route-marker\" aria-hidden=\"true\"><b>${String(i+1).padStart(2,'0')}</b></span>","<span class=\"route-marker\" aria-hidden=\"true\"><b>${String(stLocal(i)).padStart(2,'0')}</b></span>")
a=sub1(a,"$('stationNo').textContent=String(stationIndex+1).padStart(2,'0');","$('stationNo').textContent=stLabel(stationIndex);")
a=sub1(a,"init();(()=>{const keep=mu;","function stLocal(i){const u=STATIONS[i].unit;let n=0;for(let j=0;j<=i;j++)if(STATIONS[j].unit===u)n++;return n;}\nfunction stLabel(i){const u=UNITS[STATIONS[i].unit];return (u?u.roman+'·':'')+stLocal(i);}\ninit();(()=>{const keep=mu;")
a=sub1(a,'function renderStation(){','function renderStation0(){')
a=sub1(a,'function showOnly(next){','function showOnly0(next){')
a=sub1(a,'init();(()=>{const keep=mu;',ZSJS+"\nfunction renderStation(){renderStation0();zsAfter();}\nfunction showOnly(next){showOnly0(next);document.body.classList.toggle('zs',next==='station');document.documentElement.classList.toggle('zs',next==='station');if(next==='station')zsRefit();}\nzsToast();\n"+PRESJS+"\n"+CIJS+"\n"+NAVJS+"\n"+DGJS+"\ninit();(()=>{const keep=mu;")

# ---------- Guardado tolerante (27-11-2026): un avance de otra versión ya no bloquea el guardado (ver guardado.js) ----------
GUARDJS=open(HERE+'/guardado.js',encoding='utf8').read()
a=sub1(a,'function restore(raw){',GUARDJS+'\nfunction restore(raw){')
a=sub1(a,"if(raw){let result=restore(raw);if(!result){writeBlocked=true;sync('⚠ Datos no reconocidos','error');tracking('Datos previos conservados; no se sobrescriben');return;}",
 "if(raw){let result=restore(raw)||salvage(raw);if(!result){result={val:emptyState(),migrated:true};restoredNote='avance de otra versión no legible: parte de cero';}else if(result.salvaged){restoredNote='avance de una versión anterior recuperado en lo posible';}")
a=sub1(a,"else if(previousScore!==''&&Number.isFinite(Number(previousScore))&&Number(previousScore)>0){writeBlocked=true;sync('⚠ Faltan datos detallados','error');tracking('Hay calificación previa sin detalle; escritura bloqueada');return;}",
 "else if(previousScore!==''&&Number.isFinite(Number(previousScore))&&Number(previousScore)>0){restoredNote='intento previo sin detalle: el avance parte de cero';}")
a=sub1(a,"(restored?' · sesión recuperada':''));","(restored?' · sesión recuperada':'')+(restoredNote?' · '+restoredNote:''));")
a=sub1(a,"'La conexión SCORM no está disponible. No se puede iniciar otra ronda.'","noSaveMsg()",2)
a=sub1(a,"'La conexión SCORM no está disponible. No se registra avance.'","noSaveMsg()")
a=sub1(a,"'La conexión SCORM no está disponible. No se puede iniciar.'","noSaveMsg()")

# ---------- index.html: portada en dos pantallas (Inicio y Curso) ----------
# Inicio = encabezado con pizarra + Bienvenida + Cómo se estudia + Tour (todo tomado de index.html del repositorio).
# Curso  = la bienvenida del motor (retoma tu ruta y avance) + las tarjetas de unidades.
vi0=portal.index('<div id="vInicio" class="view">')+len('<div id="vInicio" class="view">')
vi1=portal.index('<div id="vCurso"')
inicio=portal[vi0:vi1].rstrip()
assert inicio.endswith('</div>'); inicio=inicio[:-len('</div>')]
inicio=inicio.replace('href="#curso"','href="#" data-go-curso')
inicio=sub1(inicio,'<img class="chu" alt=""','<img class="chu" data-mascot alt=""')
for n in (1,2,3):
    inicio=re.sub(rf'href="unidades/u{n}/html/index.html[^"]*"',f'href="#" data-open-unit="{n-1}"',inicio)
assert 'unidades/u' not in inicio and 'href="#curso"' not in inicio
wel=re.search(r'      <section class="welcome".*?\n      </section>\n',idx,re.S).group(0)
wel2=sub1(wel,'<h1>Aprende a<br><em>tu ritmo.</em></h1>','<h1>Tu ruta de<br><em>aprendizaje.</em></h1>')
wel2=sub1(wel2,'<p>Elige una unidad y comienza.</p>','<p>Retoma donde quedaste o elige una unidad.</p>')
old=re.search(r'(      <div class="section-heading">.*?</div>\n      <div class="units-grid" id="unitsGrid"></div>)',idx,re.S); assert old
i2=sub1(idx,wel+old.group(1),
 '<div class="pt" id="ptInicio">'+inicio+'</div>\n'
 '<div id="ptCurso" hidden><div class="pt"><button type="button" class="back" id="ptBack"><span aria-hidden="true">←</span> Volver al inicio</button></div>\n'
 +wel2+old.group(1)+'\n</div>')
# CSS de la portada, acotado a .pt (se omiten reglas generales de la página y fuentes que el motor ya trae)
st=portal[portal.index('<style>')+7:portal.index('</style>')]
def blocks(t):
    out=[];i=0;n=len(t)
    while i<n:
        j=t.find('{',i)
        if j<0: break
        sel=t[i:j].strip();d=0;k=j
        while True:
            if t[k]=='{': d+=1
            elif t[k]=='}':
                d-=1
                if d==0: break
            k+=1
        out.append((sel,t[j+1:k]));i=k+1
    return out
SKIP=re.compile(r'^(\*|html|body|main|:root|footer|\.top\b|\.stripe|\.credits|a\.ucard|\.ucard|\.units\b|\.home-tabs|\.htab|\.hp\[|\.view\[|\.rt-|\.wel-route)')
def scope(sel): return ','.join('.pt '+x.strip() for x in sel.split(','))
def conv(bl):
    o=[]
    for sel,body in bl:
        if sel.startswith('@font-face'):
            if 'Kalam' in body: o.append(sel+'{'+body+'}')
        elif sel.startswith('@keyframes'): o.append(sel+'{'+body+'}')
        elif sel.startswith('@media'):
            inner=conv(blocks(body))
            if inner: o.append(sel+'{'+''.join(inner)+'}')
        else:
            keep=[x for x in sel.split(',') if not SKIP.match(x.strip())]
            if keep: o.append(scope(','.join(keep))+'{'+body+'}')
    return o
css=('.pt{--navy:#2b2a6b;--teal:#4b49a3;--coral:#c2406f;--green:#2f9a78;--sun:#f0b54a;--paper:#f6f1e7;--muted:#5b6070;margin-top:8px;color:var(--navy);font-family:Nunito,system-ui,sans-serif;font-weight:600;line-height:1.5}\n'
     '#ptInicio{padding-top:6px}.pt h1,.pt h2,.pt .cta-end b{font-family:Fraunces,Georgia,serif}.pt .wel-card{font-family:inherit}\n'
     'body:has(#homeView:not(.hidden)){background-image:linear-gradient(rgba(43,42,107,.055) 1px,transparent 1px),linear-gradient(90deg,rgba(43,42,107,.055) 1px,transparent 1px);background-size:26px 26px}\n'
     '.pt .back{font:inherit;cursor:pointer}\n'
     +'\n'.join(conv(blocks(st))))
css+='\n'+open(HERE+'/zs.css',encoding='utf8').read()
i2=sub1(i2,'</head>','<style>\n'+css+'\n</style></head>')
FIT=r'''<script>/* Ventana emergente de SiveducMD (Moodle): el curso ocupa toda la ventana, sin marco ni barras dobles.
 Solo actua si corre dentro de un marco del mismo sitio abierto como ventana emergente. */
(function(){try{
 if(window.parent===window)return;
 var fe=window.frameElement; if(!fe)return;
 var P=window.parent, T=window.top, pop=false;
 try{pop=!!T.opener||/display=popup/.test(P.location.search);}catch(e){}
 if(!pop)return;
 try{T.moveTo(0,0);T.resizeTo(screen.availWidth,screen.availHeight);}catch(e){}
 function apply(){try{
  var d=P.document; fe.classList.add('pace-fill');
  /* Alto real visible (en el celular 100vh incluye la barra del navegador y tapa los botones de abajo) */
  var vv=T.visualViewport,h=Math.round((vv&&vv.height)||T.innerHeight||0),w=Math.round((vv&&vv.width)||T.innerWidth||0);
  if(h>0){fe.style.setProperty('height',h+'px','important');fe.style.setProperty('width',(w>0?w+'px':'100vw'),'important');}
  if(!d.getElementById('pace-fill-css')){
   var st=d.createElement('style'); st.id='pace-fill-css';
   st.textContent='html,body{overflow:hidden!important;height:100%!important;margin:0!important}'+
    'iframe.pace-fill{position:fixed!important;top:0!important;left:0!important;width:100vw!important;height:100vh!important;height:100dvh!important;max-width:none!important;max-height:none!important;margin:0!important;border:0!important;background:#fff!important;z-index:2147483000!important}';
   (d.head||d.documentElement).appendChild(st);
  }
 }catch(e){}}
 apply(); setInterval(apply,1000);
 try{T.addEventListener('resize',apply);T.addEventListener('orientationchange',function(){setTimeout(apply,200);});if(T.visualViewport){T.visualViewport.addEventListener('resize',apply);T.visualViewport.addEventListener('scroll',apply);}}catch(e){}
}catch(e){}})();</script>'''
i2=sub1(i2,'<style>\n'+css+'\n</style></head>','<style>\n'+css+'\n</style>'+FIT+'</head>')

# ---------- datos ----------
units=[json.load(open(f'{REPO}/unidades/u{n}/unidad_0{n}.json')) for n in '123']
# «Recuerda»: copia en cada recuadro la idea de la estación de origen (así funciona aunque la página tenga una sola unidad)
_ALL={s['id']:(u,s) for u in units for s in u['stations']}
for u in units:
    for s in u['stations']:
        for r in s.get('recuerda') or []:
            if r.get('origen') in _ALL:
                ou,os_=_ALL[r['origen']];L=os_.get('learn') or {}
                r['ver']={'roman':ou['roman'],'title':os_['title'],'goal':L.get('goal',''),'idea':L.get('idea') or os_.get('concept',''),'figure':L.get('figure')}
META=['id','roman','title','subtitle','icon','groups','hints','meta']
def datajs(us,scope):
    sts=[];metas=[]
    for i,u in enumerate(us):
        u=copy.deepcopy(u)
        for s in u['stations']:
            s['unit']=i
            for md in s.get('media') or []: assert md.get('type')=='video_url'
            sts.append(s)
        m={k:u[k] for k in META if k in u}; m['ready']=True; metas.append(m)
    ids=[s['id'] for s in sts]; assert len(ids)==len(set(ids))
    L=[('PACE_BUILD',{'scope':scope,'showWeek4':False}),('UNITS',metas),('STATIONS',sts),('LEGACY_STATION_IDS',[])]
    return '// PACE UACh V3.1 · curso completo\n'+'\n'.join(f'const {k}={json.dumps(v,ensure_ascii=False,separators=(",",":"))};' for k,v in L)+'\n'

# Explora (26-11-2026): dentro del iframe del recurso, la flecha ← (fuera de campos y deslizadores) se avisa al curso para volver a Aplica.
EXKEY="<script>document.addEventListener('keydown',function(e){var t=e.target;if(e.key!=='ArrowLeft'||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.defaultPrevented)return;if(t&&(/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)||t.isContentEditable||/slider|spinbutton/.test((t.getAttribute&&t.getAttribute('role'))||'')))return;try{parent.postMessage({type:'explora-key',key:'ArrowLeft'},'*');}catch(_){}});</script>"
EXLIT=json.dumps(EXKEY).replace('</','<\\/')   # literal JS con «<\/script>»: no cierra el <script> en la versión de un solo archivo
a=a.replace("fr.srcdoc=e.html;","fr.srcdoc=e.html+"+EXLIT+";")
a=a.replace("setTimeout(()=>{fr.srcdoc=e.html;},30)","setTimeout(()=>{fr.srcdoc=e.html+"+EXLIT+";},30)")
# «Tu respuesta» en la revisión de la META FINAL (meta-respuestas.js), 26-11-2026
a=sub1(a,'<p><b>Respuesta correcta:</b> <span class="math-content">${rich(corr)}</span></p>','${(window.mjTuResp?mjTuResp(S,i,q,st):\'\')}<p><b>Respuesta correcta:</b> <span class="math-content">${rich(corr)}</span></p>')
tour={n:open(f'{REPO}/tour/{n}','rb').read() for n in ('tour_curso.mp4','tour_curso.webm','tour_poster.jpg')}
man=motor.read('imsmanifest.xml').decode().replace('PACE_MATEMATICA_MODULAR_V7','PACE_CURSO_COMPLETO_U1_U2_U3_V4').replace('PACE UACh · Plataforma de nivelación · editable modular','PACE UACh · Curso de preparación matemática (Unidades I, II y III)')
man=sub1(man,'</resource></resources>',''.join(f'<file href="tour/{n}"/>' for n in tour)+'</resource></resources>')
path=OUT+'/SCORM_CURSO_COMPLETO.zip'
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('imsmanifest.xml',man); z.writestr('index.html',i2); z.writestr('app.js',a)
    for f in ['styles.css','contract.js','content_text.js']: z.writestr(f,motor.read(f))
    z.writestr('mathjax/tex-svg.js',TEXSVG)
    z.writestr('data.js',datajs(units,'curso_completo'))
    for n,b in tour.items(): z.writestr('tour/'+n,b)
print(path, os.path.getsize(path)//1024,'KB')

# ---------- páginas de cada unidad para el sitio (unidades/uN/html), con la misma capa de pantallas ----------
# Uso: python3 herramientas/curso_completo/construir_curso.py <salida> sitio   (escribe en <repo>/unidades/uN/html)
if 'sitio' in sys.argv[2:]:
    zscss=open(HERE+'/zs.css',encoding='utf8').read()
    idx_u=sub1(idx,'</head>','<style>\n'+zscss+'\n</style></head>')
    VER='v'+__import__('time').strftime('%m%d%H%M')  # cambia en cada regeneración: evita que el navegador use archivos viejos en caché
    idx_u=idx_u.replace('?v=sim2','?'+VER)
    TOT={f'u{n}':len(json.load(open(f'{REPO}/unidades/u{n}/unidad_0{n}.json',encoding='utf8'))['stations']) for n in '123'}
    portal2=re.sub(r'var PACE_TOT=\{[^}]*\};',lambda m:'var PACE_TOT='+json.dumps(TOT)+';',portal)
    open(REPO+'/index.html','w',encoding='utf8').write(re.sub(r'(html/index\.html)\?[A-Za-z0-9=]+',r'\1?'+VER,portal2))
    for i,n in enumerate('123'):
        d=f'{REPO}/unidades/u{n}/html'
        os.makedirs(d+'/mathjax',exist_ok=True)
        open(d+'/index.html','w',encoding='utf8').write(idx_u)
        open(d+'/app.js','w',encoding='utf8').write(a)
        for f in ['styles.css','contract.js','content_text.js']: open(d+'/'+f,'wb').write(motor.read(f))
        open(d+'/mathjax/tex-svg.js','wb').write(TEXSVG)
        dj=datajs([units[i]],'individual_u'+n).replace('curso completo','generado desde u'+n,1)
        dj=re.sub(r'const PACE_BUILD=\{[^}]*\};',lambda m:'const PACE_BUILD={"scope":"individual_u'+n+'","showWeek4":false,"portal":"../../../index.html#curso"};',dj)
        open(d+'/data.js','w',encoding='utf8').write(dj)
        print('sitio',d)
    # Vista de prueba del curso completo (para el equipo): el mismo curso integrado del SCORM, sin SiveducMD.
    # Guarda el avance solo en este navegador (clave propia, separada de las páginas de cada unidad).
    d=f'{REPO}/curso-completo'
    os.makedirs(d+'/mathjax',exist_ok=True)
    banda=('<div id="vistaPrueba" role="note" style="position:relative;z-index:50;background:#2b2a6b;color:#fff;font:700 13px/1.35 Nunito,system-ui,sans-serif;'
           'padding:7px 14px;text-align:center;border-bottom:3px solid #e7a933">VISTA DE PRUEBA DEL CURSO COMPLETO · para el equipo docente · '
           'el avance se guarda solo en este navegador y no se envía a SiveducMD · <a href="../index.html" style="color:#ffd987">Volver al sitio</a></div>')
    i3=i2.replace('tour/tour_','../tour/tour_')
    # la franja solo en vistas que se desplazan (inicio, «Todas las unidades», mapa); en estación/META/diagnóstico
    # (pantallas a la medida, sin desplazamiento) se oculta para no empujar los botones fuera de la pantalla.
    i3=sub1(i3,'</head>','<meta name="robots" content="noindex"><style>#vistaPrueba{display:none}body:has(#homeView:not(.hidden)) #vistaPrueba,body:has(#mapView:not(.hidden)) #vistaPrueba{display:block}</style></head>')
    i3=re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+banda,i3,count=1)
    i3=re.sub(r'\?v=sim2','?'+VER,i3)
    open(d+'/index.html','w',encoding='utf8').write(i3)
    open(d+'/app.js','w',encoding='utf8').write(a)
    for f in ['styles.css','contract.js','content_text.js']: open(d+'/'+f,'wb').write(motor.read(f))
    open(d+'/mathjax/tex-svg.js','wb').write(TEXSVG)
    open(d+'/data.js','w',encoding='utf8').write(datajs(units,'curso_completo'))
    print('sitio',d)

# ---------- catálogo de estaciones para el editor («Recuerda»: elegir la estación de origen en otras unidades) ----------
_cat=[{'id':st['id'],'u':uu['id'],'r':uu['roman'],'n':k+1,'t':st['title']} for uu in units for k,st in enumerate(uu['stations'])]
open(REPO+'/editor/catalogo_estaciones.js','w',encoding='utf8').write('/* Generado por construir_curso.py: estaciones de las tres unidades, en el orden del curso. */\nwindow.PACE_CATALOGO='+json.dumps(_cat,ensure_ascii=False)+';\n')

# ---------- motor del editor: el HTML y el SCORM que genera el editor salen con la misma presentación ----------
# Uso: python3 herramientas/curso_completo/construir_curso.py <salida> motor   (reescribe editor/motor_bundle.js)
if 'motor' in sys.argv[2:]:
    zscss=open(HERE+'/zs.css',encoding='utf8').read()
    idx_m=sub1(idx,'</head>','<style>\n'+zscss+'\n</style></head>')
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        for info in motor.infolist():
            data=motor.read(info.filename)
            if info.filename=='app.js': data=a.encode('utf8')
            elif info.filename=='index.html': data=idx_m.encode('utf8')
            elif info.filename=='mathjax/tex-svg.js': data=TEXSVG
            z.writestr(info.filename,data)
    open(REPO+'/editor/motor_bundle.js','w').write('window.PACE_MOTOR_ZIP_BASE64="'+base64.b64encode(buf.getvalue()).decode()+'";')
    print('motor', REPO+'/editor/motor_bundle.js', len(buf.getvalue())//1024,'KB')
