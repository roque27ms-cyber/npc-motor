/**
 * NPC Latino — Bandeja y Mesa.
 * Dos implementaciones del mismo script:
 *  - «Bandeja del motor» (acceso: cualquier usuario): la API que usa el motor de GitHub (doGet/doPost con JSON).
 *  - «Mesa NPC» (acceso: solo yo): la webapp para revisar, producir y publicar (doGet sin parámetros).
 * La Mesa solo se muestra al dueño de la hoja aunque alguien abra la URL de la API.
 */
const HOJA_ID = '1OQpFYzlixmS9iBKabzO3ppUzhxJ_P0R4nxsjMRXre8w';
const CLAVE = '';  // opcional
const DUENO = 'roque27ms@gmail.com';
const REPO = 'roque27ms-cyber/npc-motor';
const COLUMNAS = ['id', 'Fecha (RD)', 'Puntaje', 'Tema', 'Por qué', 'Fuentes', 'Enlace principal',
                  '¿Producir?', 'Estado', 'Artículo (WordPress)', 'Imagen', 'Texto para Instagram',
                  'Foto', 'Categoría', 'Editor', 'Verificación', '¿Publicar?', 'Web', 'Instagram (hora)',
                  'Instagram (estado)'];
const CAMPOS = ['id', 'fecha', 'puntaje', 'tema', 'motivo', 'fuentes', 'enlace', 'producir', 'estado', 'articulo',
                'imagen', 'texto_ig', 'foto', 'categoria', 'editor', 'verificacion', 'publicar', 'web', 'ig_hora',
                'ig_estado'];

function hoja_(nombre, encabezado) {
  const libro = SpreadsheetApp.openById(HOJA_ID);
  let h = libro.getSheetByName(nombre);
  if (!h) {
    h = libro.insertSheet(nombre);
    h.appendRow(encabezado);
    h.setFrozenRows(1);
  }
  const actual = h.getRange(1, 1, 1, encabezado.length).getValues()[0];
  if (actual.join('|') !== encabezado.join('|')) {
    h.getRange(1, 1, 1, encabezado.length).setValues([encabezado])
      .setFontWeight('bold').setBackground('#1d4f9c').setFontColor('#ffffff');
  }
  return h;
}

function bandeja_() {
  return hoja_('Bandeja', COLUMNAS);
}

function filas_() {
  const h = bandeja_();
  const n = h.getLastRow() - 1;
  if (n < 1) return [];
  return h.getRange(2, 1, n, COLUMNAS.length).getValues().map(function (r) {
    const o = {};
    CAMPOS.forEach(function (c, i) { o[c] = r[i] instanceof Date ? Utilities.formatDate(r[i], 'America/Santo_Domingo', 'yyyy-MM-dd HH:mm') : String(r[i]).trim(); });
    return o;
  });
}

function actualizar_(id, campos) {
  const h = bandeja_();
  const v = h.getRange(1, 1, h.getLastRow(), 1).getValues();
  for (let i = 1; i < v.length; i++) {
    if (String(v[i][0]) === String(id)) {
      Object.keys(campos).forEach(function (k) {
        let c = COLUMNAS.indexOf(k);
        if (c < 0) c = CAMPOS.indexOf(k);
        if (c >= 0) h.getRange(i + 1, c + 1).setValue(campos[k]);
      });
      return true;
    }
  }
  return false;
}

function salida_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function esDueno_() {
  try { return Session.getActiveUser().getEmail().toLowerCase() === DUENO; } catch (e) { return false; }
}

function doGet(e) {
  const p = (e && e.parameter) || {};
  if (!p.api && esDueno_()) {
    return HtmlService.createHtmlOutput(MESA_HTML).setTitle('Mesa NPC')
      .addMetaTag('viewport', 'width=device-width, initial-scale=1');
  }
  if (CLAVE && p.clave !== CLAVE) return salida_({ error: 'clave' });
  const filas = filas_().map(function (f) {
    return { id: f.id, publicar: f.producir, producir: f.producir, estado: f.estado, aprobada: f.publicar,
             web: f.web, ig_hora: f.ig_hora, ig_estado: f.ig_estado, puntaje: f.puntaje, categoria: f.categoria,
             articulo: f.articulo, imagen: f.imagen, texto_ig: f.texto_ig, foto: f.foto,
             fecha: f.fecha, motivo: f.motivo, editor: f.editor, verificacion: f.verificacion };
  });
  return salida_({ filas: filas });
}

function doPost(e) {
  const d = JSON.parse(e.postData.contents);
  if (CLAVE && d.clave !== CLAVE) return salida_({ error: 'clave' });
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const h = bandeja_();
    if (d.accion === 'agregar') {
      const ids = h.getRange(2, 1, Math.max(h.getLastRow() - 1, 1), 1).getValues().map(function (r) { return String(r[0]); });
      const nuevas = d.filas.filter(function (f) { return ids.indexOf(String(f[0])) < 0; });
      if (nuevas.length) {
        h.insertRowsAfter(1, nuevas.length);
        h.getRange(2, 1, nuevas.length, COLUMNAS.length).setValues(nuevas.map(function (f) {
          f = f.slice(0, COLUMNAS.length);
          while (f.length < COLUMNAS.length) f.push('');
          return f;
        }));
      }
      return salida_({ agregadas: nuevas.length });
    }
    if (d.accion === 'actualizar') {
      return salida_(actualizar_(d.id, d.campos) ? { ok: true } : { error: 'no existe' });
    }
    if (d.accion === 'salud') {
      const s = hoja_('Salud', ['Fuente', 'Tipo', 'Problema', 'Revisado (RD)']);
      if (s.getLastRow() > 1) s.getRange(2, 1, s.getLastRow() - 1, 4).clearContent();
      if (d.filas.length) s.getRange(2, 1, d.filas.length, 4).setValues(d.filas);
      return salida_({ ok: true });
    }
    return salida_({ error: 'acción desconocida' });
  } finally {
    lock.releaseLock();
  }
}

// ---------------- funciones que usa la Mesa (google.script.run) ----------------
function mesaDatos() {
  if (!esDueno_()) throw new Error('Sin acceso');
  return { filas: filas_().slice(0, 300), repo: REPO, ahora: Utilities.formatDate(new Date(), 'America/Santo_Domingo', 'yyyy-MM-dd HH:mm') };
}

function mesaAccion(id, tipo) {
  if (!esDueno_()) throw new Error('Sin acceso');
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const c = {
      producir: { 'producir': 'Sí', 'estado': '' },
      descartar: { 'producir': 'No', 'estado': 'Descartada' },
      publicar: { 'publicar': 'Sí' },
      rehacer: { 'producir': 'Sí', 'estado': '', 'articulo': '', 'imagen': '', 'texto_ig': '', 'verificacion': '' },
      quitar: { 'publicar': 'No', 'estado': 'Descartada' }
    }[tipo];
    if (!c) throw new Error('Acción desconocida');
    actualizar_(id, c);
  } finally {
    lock.releaseLock();
  }
  despertarMotor_();
  return true;
}

// Reloj: despierta el motor cada 15 min (GitHub no dispara su propio horario en este repo).
// Ejecuta instalarReloj() una vez desde el editor para activarlo.
function relojMotor() { despertarMotor_(); }

function instalarReloj() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'relojMotor') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('relojMotor').timeBased().everyMinutes(15).create();
  return despertarMotor_();
}

function despertarMotor_() {
  // Si hay un token de GitHub guardado (Propiedades del script → GITHUB_TOKEN), el motor arranca ya mismo.
  const t = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!t) return false;
  try {
    const r = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + '/actions/workflows/motor.yml/dispatches', {
      method: 'post', contentType: 'application/json', muteHttpExceptions: true,
      headers: { Authorization: 'Bearer ' + t, Accept: 'application/vnd.github+json' },
      payload: JSON.stringify({ ref: 'main' })
    });
    return r.getResponseCode() === 204 ? true : 'GitHub respondió ' + r.getResponseCode();
  } catch (e) { return false; }
}

const MESA_HTML = `<!doctype html><html lang="es"><head><meta charset="utf-8">
<style>
:root{--azul:#0b4fa0;--azul2:#083b78;--naranja:#ff6a13;--fondo:#0a1e3c;--tarjeta:#112a52;--texto:#eef3ff;--gris:#9fb3d6}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--fondo);color:var(--texto)}
header{position:sticky;top:0;z-index:5;background:var(--azul2);padding:12px 16px;display:flex;align-items:center;gap:12px;flex-wrap:wrap;border-bottom:3px solid var(--naranja)}
header h1{font-size:18px;margin:0;letter-spacing:.5px}header h1 b{color:var(--naranja)}
.meta{margin-left:auto;font-size:13px;color:var(--gris)}.meta strong{color:#fff;font-size:16px}
nav{display:flex;gap:6px;padding:10px 16px;background:var(--azul2);overflow-x:auto}
nav button{background:transparent;border:1px solid #2b4f86;color:var(--texto);padding:8px 14px;border-radius:20px;font-weight:600;white-space:nowrap;cursor:pointer}
nav button.on{background:var(--naranja);border-color:var(--naranja)}nav span{background:#fff2;border-radius:10px;padding:1px 7px;margin-left:6px;font-size:12px}
main{padding:14px;display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(320px,1fr))}
.t{background:var(--tarjeta);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;border:1px solid #1d3d70}
.t img{width:100%;aspect-ratio:16/9;object-fit:cover;background:#061428}.t img.pieza{aspect-ratio:4/5}
.c{padding:12px;display:flex;flex-direction:column;gap:8px;flex:1}
.tema{font-weight:700;font-size:15px;line-height:1.3}.sub{font-size:12px;color:var(--gris)}
.chips{display:flex;gap:6px;flex-wrap:wrap}.chip{font-size:11px;padding:3px 8px;border-radius:10px;background:#fff1}
.chip.p{background:var(--naranja);color:#fff;font-weight:700}.chip.ok{background:#2ecc7133;color:#8ff0b5}.chip.mal{background:#ff5a5a33;color:#ffb3b3}
.acc{display:flex;gap:8px;margin-top:auto}.acc button{flex:1;padding:10px;border:0;border-radius:10px;font-weight:700;cursor:pointer;font-size:14px}
.si{background:var(--naranja);color:#fff}.no{background:#ffffff14;color:var(--texto)}.ver{background:#ffffff14;color:var(--texto);text-decoration:none;text-align:center;padding:10px;border-radius:10px;font-weight:700;font-size:14px;flex:1}
.vacio{color:var(--gris);padding:30px;text-align:center;grid-column:1/-1}
details{font-size:13px;color:#d6e1f7}details summary{cursor:pointer;color:var(--gris)}.cuerpo{max-height:340px;overflow:auto;background:#0b1f40;padding:8px;border-radius:8px;margin-top:6px}
.cuerpo a{color:#8fc1ff}.bloque{grid-column:1/-1;font-weight:800;color:var(--naranja);margin-top:6px}
.toast{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#000c;padding:10px 16px;border-radius:10px;display:none}
</style></head><body>
<header><h1><b>NPC</b> · Mesa</h1><div class="meta">Instagram hoy: <strong id="hoy">–</strong>/10 · Web hoy: <strong id="web">–</strong></div></header>
<nav id="nav"></nav><main id="main"><div class="vacio">Cargando…</div></main><div class="toast" id="toast"></div>
<script>
let D=null, vista='bandeja';
const VISTAS=[['bandeja','Bandeja'],['produccion','En producción'],['revision','Revisión'],['cola','Cola Instagram'],['hechas','Publicadas']];
function esc(s){return String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function grupo(f){
  if(f.estado==='Descartada'||f.producir==='No')return 'fuera';
  if(f.publicar==='Sí')return (f.ig_estado==='Publicada'||/^No va/.test(f.ig_estado||''))?'hechas':'cola';
  if(f.producir==='Sí'&&(!f.estado||/Redactando/.test(f.estado)))return 'produccion';
  // Revisión = solo lo que Claude ya verificó (OK) y espera tu aprobación.
  if(f.producir==='Sí'&&/Borrador/.test(f.estado)&&/^OK/i.test(f.verificacion||''))return 'revision';
  if(f.producir==='Sí'&&/Borrador/.test(f.estado)&&!f.verificacion)return 'produccion';
  if(f.producir==='Sí')return 'fuera';
  return 'bandeja';
}
function cargar(){google.script.run.withSuccessHandler(d=>{D=d;pintar()}).withFailureHandler(e=>toast('Error: '+e.message)).mesaDatos()}
function toast(t){const x=document.getElementById('toast');x.textContent=t;x.style.display='block';setTimeout(()=>x.style.display='none',2500)}
function accion(id,tipo){toast('Listo, el motor se encarga…');google.script.run.withSuccessHandler(cargar).mesaAccion(id,tipo);
  const f=D.filas.find(x=>x.id===id); if(f){if(tipo==='producir'){f.producir='Sí';f.estado=''}if(tipo==='descartar'||tipo==='quitar')f.estado='Descartada';if(tipo==='publicar')f.publicar='Sí';if(tipo==='rehacer'){f.estado='';f.articulo='';f.imagen=''}} pintar()}
function pieza(f){return 'https://raw.githubusercontent.com/'+D.repo+'/main/estado/piezas/'+f.id+'.png?v='+encodeURIComponent(f.articulo.length+f.estado.length)}
async function verNota(id,el){if(el.dataset.ok)return;el.dataset.ok=1;try{const r=await fetch('https://raw.githubusercontent.com/'+D.repo+'/main/estado/notas/'+id+'.json?v='+Date.now());const n=await r.json();
 el.querySelector('.cuerpo').innerHTML='<b>'+esc(n.titulo)+'</b><br><small>Frase clave: '+esc(n.frase_clave)+' · SEO: '+esc(n.titulo_seo)+'</small>'+n.cuerpo_html+'<hr><b>Instagram:</b><br>'+esc(n.caption).replace(/\\n/g,'<br>')+'<br>'+esc((n.hashtags||[]).join(' '))}catch(e){el.querySelector('.cuerpo').textContent='No se pudo cargar la nota.'}}
function tarjeta(f,g){
  const editor=f.editor?'<div class="sub">🧠 Editor: '+esc(f.editor)+'</div>':'';
  const verif=f.verificacion?'<span class="chip '+(/^OK/i.test(f.verificacion)?'ok':'mal')+'">'+esc(f.verificacion.slice(0,90))+'</span>':'';
  let img=f.foto?'<img loading="lazy" src="'+esc(f.foto)+'" onerror="this.remove()">':'';
  let acc='', listo=/Borrador/.test(f.estado);
  if(g==='bandeja')acc='<button class="si" onclick="accion(\\''+f.id+'\\',\\'producir\\')">Producir</button><button class="no" onclick="accion(\\''+f.id+'\\',\\'descartar\\')">Descartar</button>';
  if(g==='produccion')acc='<div class="sub">⏳ '+esc(/Borrador/.test(f.estado)?'Redactada: Claude la está verificando':(f.estado||'En cola del motor'))+'</div>';
  if(g==='revision'){if(listo)img='<img class="pieza" loading="lazy" src="'+pieza(f)+'" onerror="this.remove()">';
    acc=(listo?'<button class="si" onclick="accion(\\''+f.id+'\\',\\'publicar\\')">Publicar</button>':'')+'<button class="no" onclick="accion(\\''+f.id+'\\',\\'rehacer\\')">Rehacer</button><button class="no" onclick="accion(\\''+f.id+'\\',\\'quitar\\')">Descartar</button>';}
  if(g==='cola'||g==='hechas'){img='<img class="pieza" loading="lazy" src="'+pieza(f)+'" onerror="this.remove()">';acc=(f.web&&f.web.indexOf('http')===0?'<a class="ver" target="_blank" href="'+esc(f.web)+'">Ver en la web</a>':'<div class="sub">⏳ Publicando en la web…</div>');}
  const nota=(g==='revision'&&listo)||g==='cola'?'<details ontoggle="verNota(\\''+f.id+'\\',this)"><summary>Leer el artículo y el texto de Instagram</summary><div class="cuerpo">Cargando…</div></details>':'';
  return '<div class="t">'+img+'<div class="c"><div class="chips"><span class="chip p">'+esc(f.puntaje)+'</span>'+(f.categoria?'<span class="chip">'+esc(f.categoria)+'</span>':'')+(f.ig_hora?'<span class="chip">IG '+esc(f.ig_hora)+'</span>':'')+verif+(/por revisar/i.test((f.imagen||'')+' '+(f.ig_estado||''))?'<span class="chip mal">⚠️ Portada por revisar</span>':'')+'</div><div class="tema">'+esc(f.tema)+'</div><div class="sub">'+esc(f.motivo)+' · '+esc(f.fecha)+'</div>'+editor+(g==='revision'&&!listo?'<div class="sub">⚠️ '+esc(f.estado)+'</div>':'')+nota+'<div class="acc">'+acc+'</div></div></div>';
}
function pintar(){
  const gs={};D.filas.forEach(f=>{const g=grupo(f);(gs[g]=gs[g]||[]).push(f)});
  document.getElementById('nav').innerHTML=VISTAS.map(([k,n])=>'<button class="'+(k===vista?'on':'')+'" onclick="vista=\\''+k+'\\';pintar()">'+n+'<span>'+((gs[k]||[]).length)+'</span></button>').join('');
  const hoy=D.ahora.slice(0,10);
  document.getElementById('hoy').textContent=D.filas.filter(f=>f.ig_estado==='Publicada'&&String(f.ig_hora).slice(0,10)===hoy).length;
  document.getElementById('web').textContent=D.filas.filter(f=>f.web&&f.web.indexOf('http')===0&&String(f.ig_hora).slice(0,10)===hoy).length;
  let lista=(gs[vista]||[]);
  // Lo más reciente arriba (la fecha viene «2026-12-06 7:15»: se rellena la hora para comparar bien).
  const fk=f=>String(f.fecha||'').replace(/ (\d):/,' 0$1:');
  if(vista!=='cola')lista.sort((a,b)=>fk(b).localeCompare(fk(a)));
  if(vista==='cola')lista.sort((a,b)=>String(a.ig_hora).localeCompare(String(b.ig_hora)));
  const m=document.getElementById('main');
  if(!lista.length){m.innerHTML='<div class="vacio">Nada por aquí.</div>';return}
  let html='',bloque='';
  lista.forEach(f=>{if(vista==='cola'){const h=+String(f.ig_hora).slice(11,13);const b=String(f.ig_hora).slice(0,10)+' · '+(h<12?'Mañana':h<18?'Tarde':'Noche');if(b!==bloque){bloque=b;html+='<div class="bloque">'+esc(b)+'</div>'}}html+=tarjeta(f,vista)});
  m.innerHTML=html;
}
cargar();setInterval(cargar,60000);
</script></body></html>`;
