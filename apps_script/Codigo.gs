/**
 * Bandeja de NPC Latino: el puente entre el motor (GitHub) y la hoja de Google.
 * Se publica como aplicación web («cualquier persona»). La URL de la aplicación es larga e imposible de adivinar
 * y vive como secreto en GitHub (NPC_BANDEJA_URL); CLAVE agrega un candado opcional.
 *
 * Pestaña «Bandeja»: el motor agrega las candidatas; tú escribes «Sí» en ¿Publicar?.
 * Pestaña «Salud»: fuentes que fallaron en la última corrida.
 */
const HOJA_ID = '1OQpFYzlixmS9iBKabzO3ppUzhxJ_P0R4nxsjMRXre8w';
const CLAVE = '';  // opcional: si la llenas, ponla también en el secreto NPC_BANDEJA_CLAVE
const COLUMNAS = ['id', 'Fecha (RD)', 'Puntaje', 'Tema', 'Por qué', 'Fuentes', 'Enlace principal',
                  '¿Publicar?', 'Estado', 'Artículo (WordPress)', 'Imagen', 'Texto para Instagram'];

function hoja_(nombre, encabezado) {
  const libro = SpreadsheetApp.openById(HOJA_ID);
  let h = libro.getSheetByName(nombre);
  if (!h) {
    h = libro.insertSheet(nombre);
    h.appendRow(encabezado);
    h.setFrozenRows(1);
    h.getRange(1, 1, 1, encabezado.length).setFontWeight('bold').setBackground('#1d4f9c').setFontColor('#ffffff');
  }
  return h;
}

function bandeja_() {
  const h = hoja_('Bandeja', COLUMNAS);
  if (!h.getRange('H2:H').getDataValidation()) {
    h.getRange('H2:H').setDataValidation(
      SpreadsheetApp.newDataValidation().requireValueInList(['Sí', 'No'], true).setAllowInvalid(false).build());
    h.setColumnWidth(4, 420); h.setColumnWidth(5, 260); h.setColumnWidth(12, 380); h.hideColumns(1);
  }
  return h;
}

function salida_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function doGet(e) {
  if (CLAVE && e.parameter.clave !== CLAVE) return salida_({ error: 'clave' });
  const h = bandeja_();
  const v = h.getDataRange().getValues();
  const filas = v.slice(1).map(function (r) {
    return { id: String(r[0]), publicar: String(r[7]).trim(), estado: String(r[8]).trim() };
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
          while (f.length < COLUMNAS.length) f.push('');
          return f;
        }));
      }
      return salida_({ agregadas: nuevas.length });
    }
    if (d.accion === 'actualizar') {
      const v = h.getRange(1, 1, h.getLastRow(), 1).getValues();
      for (let i = 1; i < v.length; i++) {
        if (String(v[i][0]) === String(d.id)) {
          Object.keys(d.campos).forEach(function (k) {
            const c = COLUMNAS.indexOf(k);
            if (c >= 0) h.getRange(i + 1, c + 1).setValue(d.campos[k]);
          });
          return salida_({ ok: true });
        }
      }
      return salida_({ error: 'no existe' });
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
