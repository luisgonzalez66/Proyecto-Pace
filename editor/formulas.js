/* PACE UACh · Detector de fórmulas que MathJax no puede dibujar (30-11-2026).
 * Recorre los textos de la unidad, encuentra las fórmulas ($…$, $$…$$, \(…\), \[…\] y los campos «matemática»)
 * y le pide a MathJax que las interprete. Informa:
 *  · comandos que MathJax no conoce (p. ej. \fracc, \tikz),
 *  · errores de escritura (llaves sin cerrar, argumentos que faltan…),
 *  · signos $ sin pareja (en montos, escribir «CLP 3000», no «$3000»).
 * No bloquea la exportación: son avisos que aparecen en «Revisar errores» y al exportar.
 * Usa el MathJax cargado por el editor (tex-svg.js, versión completa, con todas las extensiones). */
window.PACEFormulas=(()=>{
 'use strict';
 // Campos que no son texto para el estudiante o no pasan por MathJax.
 const SKIP=new Set(['id','kind','type','answer','html','svg','origen','symbol','value','src','alt']);
 // Campos cuyo contenido completo es una fórmula (el motor los muestra como $$…$$).
 const RAW=new Set(['math']);
 const SECTION={learn:'Aprende',practice:'Practica',checks:'Aplica',check:'Aplica',diag:'Antes de empezar',explore:'Explora',recuerda:'Recuerda'};
 // Ubicación legible: Aprende · ejemplo 2 · paso 3 · auxiliar · matemática
 function where(path){
  const out=[];let i=0;const sec=SECTION[path[0]];if(sec)out.push(sec);else out.push({title:'Título',subtitle:'Subtítulo',concept:'Concepto',example:'Ejemplo de texto',example2:'Ejemplo de texto 2',example3:'Ejemplo de texto 3',example4:'Ejemplo de texto 4'}[path[0]]||path[0]);
  for(i=1;i<path.length;i++){const k=path[i],nx=path[i+1];
   if(k==='steps'){out.push('ejemplo 1');continue;}
   if(k==='more'&&typeof nx==='number'){out.push('ejemplo '+(nx+2));i++;continue;}
   if(k==='items'&&typeof nx==='number'){out.push('paso '+(nx+1));i++;continue;}
   if(k==='fade'){out.push('completar el paso');continue;}
   if(k==='blank'){out.push('espacio');continue;}
   if(k==='errors'&&typeof nx==='number'){out.push('error frecuente '+(nx+1));i++;continue;}
   if(k==='options'&&typeof nx==='number'){out.push('alternativa '+String.fromCharCode(65+nx));i++;continue;}
   if(k==='fb'&&typeof nx==='number'){out.push('aviso de la alternativa '+String.fromCharCode(65+nx));i++;continue;}
   if(typeof k==='number'){out.push((path[i-1]==='recuerda'?'recuadro ':'pregunta ')+(k+1));continue;}
   out.push({side:'auxiliar',math:'matemática',why:'explicación',q:'enunciado',solution:'desarrollo',title:'título',text:'texto',goal:'objetivo',idea:'idea',warn:'cuidado',caption:'pie de figura',figure:'figura',ask:'pregunta',hint:'pista',prompt:'indicación',okmsg:'mensaje de acierto',after:'texto posterior',msg:'mensaje',desc:'descripción',instr:'instrucciones',titulo:'título',texto:'texto',ejemplo:'ejemplo'}[k]||k);}
  return out.join(' · ');}
 // Busca el cierre de una fórmula respetando llaves y \$ (como MathJax con processEscapes).
 function close(s,from,end){let d=0;for(let j=from;j<s.length;j++){const c=s[j];
  if(c==='\\'){if(d===0&&s.startsWith(end,j))return j;j++;continue;}
  if(c==='{')d++;else if(c==='}'){if(d>0)d--;}
  else if(d===0&&s.startsWith(end,j))return j;}
  return -1;}
 // Divide un texto en fórmulas. Devuelve [{tex,display}] y, si hay un delimitador sin pareja, {open:'$'}.
 function scan(s){const out=[];let i=0;
  while(i<s.length){const c=s[i];
   if(c==='\\'){const n=s[i+1];
    if(n==='('||n==='['){const end=n==='('?'\\)':'\\]',j=close(s,i+2,end);if(j<0){out.push({open:'\\'+n});return out;}out.push({tex:s.slice(i+2,j),display:n==='['});i=j+2;continue;}
    i+=2;continue;}
   if(c==='$'){const dd=s[i+1]==='$',end=dd?'$$':'$',j=close(s,i+(dd?2:1),end);
    if(j<0){out.push({open:end});return out;}
    out.push({tex:s.slice(i+(dd?2:1),j),display:dd});i=j+end.length;continue;}
   i++;}
  return out;}
 // Todas las fórmulas de una estación: [{path,where,tex,display}] y avisos de delimitadores.
 function formulas(st){const out=[];
  (function walk(v,path){
   if(typeof v==='string'){const k=path[path.length-1];if(SKIP.has(k)||!v.trim())return;
    if(RAW.has(k)){out.push({path,tex:v,display:true});return;}
    for(const f of scan(v))out.push(Object.assign({path,src:v},f));return;}
   if(Array.isArray(v)){v.forEach((x,i)=>walk(x,path.concat(i)));return;}
   if(v&&typeof v==='object')for(const k of Object.keys(v)){if(!SKIP.has(k))walk(v[k],path.concat(k));}
  })(st,[]);
  return out;}
 const ready=()=>!!(window.MathJax&&MathJax.tex2mml&&MathJax.startup&&MathJax.startup.document);
 const unesc=s=>s.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&amp;/g,'&');
 // null si MathJax la entiende; si no, el motivo.
 function problem(tex,display){
  let mml;
  try{mml=MathJax.tex2mml(tex,{display});}
  catch(e){if(e&&e.retry)return 'usa una extensión que no está disponible sin conexión';return 'MathJax no la pudo leer'+(e&&e.message?': '+e.message:'');}
  const er=/data-mjx-error="([^"]*)"/.exec(mml);if(er)return traduce(unesc(er[1]));
  const un=/<mtext[^>]*mathcolor="red"[^>]*>(\\[A-Za-z]+|\\.)<\/mtext>/.exec(mml);if(un)return 'comando no reconocido '+unesc(un[1]);
  // MathJax acepta cualquier nombre de color, pero el navegador ignora los que no conoce y la fórmula sale en negro.
  const cr=/\\(?:textcolor|color|colorbox|fcolorbox\{[^{}]*\})\{([^{}]*)\}/g;let c;
  while((c=cr.exec(tex))){const n=c[1].trim();if(n&&window.CSS&&CSS.supports&&!CSS.supports('color',n))return 'color «'+n+'» no reconocido: usa nombres en inglés (red, blue, green…) o un código como #d33';}
  return null;}
 // Mensajes de MathJax más frecuentes, en español.
 function traduce(m){const R=[
  [/^Undefined control sequence (\S+)/,'comando no reconocido $1'],
  [/^Missing close brace/,'falta cerrar una llave «}»'],
  [/^Extra close brace or missing open brace/,'sobra una llave «}» o falta abrir una «{»'],
  [/^Missing argument for (\S+)/,'falta un argumento para $1'],
  [/^Extra open brace or missing close brace/,'sobra una llave «{» o falta cerrar una «}»'],
  [/^Missing \\right/,'falta \\right'],[/^Extra \\right/,'sobra \\right'],[/^Extra \\left/,'falta \\right para un \\left'],
  [/^Double exponent/,'exponente doble: usa llaves, por ejemplo x^{a^b}'],[/^Double subscripts/,'subíndice doble: usa llaves, por ejemplo x_{a_b}'],
  [/^Misplaced &/,'«&» fuera de una tabla o sistema'],[/^Unknown environment '([^']*)'/,'entorno desconocido «$1»'],
  [/^Can't use (\S+) in/,'no se puede usar $1 en este lugar'],
  [/^Invalid color/,'color no válido'],[/^Undefined color model/,'modelo de color no válido']];
  for(const [r,t] of R){const x=r.exec(m);if(x)return t.replace('$1',x[1]||'');}return 'MathJax indica: '+m;}
 // Revisa una unidad. stationIndex opcional. Devuelve [{station,where,tex,msg}].
 function check(unit,only){
  const out=[];if(!unit||!Array.isArray(unit.stations))return out;
  unit.stations.forEach((st,i)=>{if(only!=null&&i!==only)return;const seen=new Set();
   for(const f of formulas(st)){const at=where(f.path);
    if(f.open){const k=at+'|open';if(seen.has(k))continue;seen.add(k);
     out.push({station:i,path:f.path,where:at,tex:'',msg:f.open==='$'?'una fórmula que empieza con $ no se cierra: revisa que tenga su $ de cierre y que las llaves { } estén completas (si es un monto, escribe «CLP 3000» en vez de «$3000»)':'una fórmula que empieza con '+f.open+' no se cierra: revisa que tenga su '+({'$$':'$$','\\(':'\\)','\\[':'\\]'}[f.open]||'cierre')+' y que las llaves { } estén completas'});continue;}
    if(!ready())continue;const p=problem(f.tex,f.display);if(!p)continue;const k=at+'|'+p;if(seen.has(k))continue;seen.add(k);
    out.push({station:i,path:f.path,where:at,tex:f.tex,msg:p});}});
  return out;}
 return {check,formulas,problem,scan,ready};
})();
