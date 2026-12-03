// Pruebas de «INACTIVO solo a la vista» (bloque ==INACTIVOS== del userscript, v1.127.0): la lista embebida es la del repo
// (docs/rmd_a_inactivo_2026-11-11.csv: los 1 328 del análisis de suspendidos, v1.135.3) y solo se muestra INACTIVO si el RMD sigue Suspendido. Sin portal: solo Node 18+.
//     node tampermonkey/pruebas/qa_inactivos.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = fs.readFileSync(path.join(aqui, '..', 'rmd-ui-mejoras.user.js'), 'utf8');
const bloque = (ini, fin) => { const a = fuente.indexOf(ini), b = fuente.indexOf(fin); if (a < 0 || b < a) throw new Error('no encuentro el bloque ' + ini); return fuente.slice(a, b); };
const I = new Function(bloque('// ==INACTIVOS-INICIO==', '// ==INACTIVOS-FIN==')
  + '\nreturn { INACTIVO_IDS, INACTIVO_CODIGOS, INACTIVO_FECHA, ESTADO_INACTIVO, esInactivo, estadoConInactivo };')();
const { grupo } = new Function(bloque('// ==MISMOV-INICIO==', '// ==MISMOV-FIN==') + '\nreturn { grupo: misMovGrupo };')();

let fallas = 0;
const ok = (nombre, cond, detalle = '') => { console.log((cond ? 'PASA  ' : 'FALLA ') + nombre + (cond || !detalle ? '' : ' — ' + detalle)); if (!cond) fallas++; };

const leerCsv = (n) => fs.readFileSync(path.join(aqui, '..', '..', 'docs', n), 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/).filter(Boolean).map((l) => l.split(';'));
const viejo = leerCsv('rmd_a_inactivo_2026-11-07.csv');
const csv = fs.readFileSync(path.join(aqui, '..', '..', 'docs', 'rmd_a_inactivo_2026-11-11.csv'), 'utf8').replace(/^﻿/, '').split(/\r?\n/).filter(Boolean).map((l) => l.split(';'));
const cab = csv[0], iL = cab.indexOf('listo'), iId = cab.indexOf('md_id'), filas = csv.slice(1);
const si = filas.filter((c) => /^S[IÍ]$/.test(c[iL])), idsNuevos = new Set(si.map((c) => c[iId]));
// del CSV del 07/11, los listo = NO que la decisión final no pasa a INACTIVO (Cancelado, el MD Autorizado duplicado de MEJORAL MIGRAÑA)
const no = viejo.slice(1).filter((c) => !/^S[IÍ]$/.test(c[0]) && c[4] && !idsNuevos.has(c[4]) && !filas.some((f) => f[iId] === c[4])).map((c) => { const r = []; r[iId] = c[4]; return r; });

ok('I1 La lista embebida tiene los 1 324 md_id (ATE 888, LIMA 436; v1.168.0 sin los 4 con versión Autorizada más nueva), con la fecha del listado', I.INACTIVO_IDS.size === si.length && si.length === 1324 && si.filter((c) => c[1] === 'ATE').length === 888 && I.INACTIVO_FECHA === '2026-11-11', `${I.INACTIVO_IDS.size} / ${si.length} ${I.INACTIVO_FECHA}`);
ok('I2 v1.178.0 (pedido de Carlos 03/12): un md_id de la lista que sigue Suspendido ya NO se ve INACTIVO (solo el Inactivo real de SAP)', si.every((c) => !I.esInactivo(c[iId], 'Suspendido') && I.estadoConInactivo(c[iId], 'Suspendido') === 'Suspendido'));
ok('I3 Los 2 del CSV del 07/11 que no están en la decisión final (Cancelado y MD Autorizado duplicado) no se marcan', no.length === 2 && no.every((c) => !I.esInactivo(c[iId], 'Suspendido')), String(no.length));
const id = si[0][iId];
ok('I4 Solo si el estado de hoy es Suspendido: Autorizado, Ingresado, Cancelado o vacío se ven tal cual', ['Autorizado', 'Ingresado', 'Cancelado', 'Solicitado', '', null].every((e) => !I.esInactivo(id, e)) && I.estadoConInactivo(id, 'Autorizado') === 'Autorizado');
ok('I5 Un mdId que no está en la lista sigue Suspendido; sin mdId no se marca', I.estadoConInactivo('00000000-0000-0000-0000-000000000000', 'Suspendido') === 'Suspendido' && !I.esInactivo(null, 'Suspendido') && !I.esInactivo('', 'Suspendido'));
ok('I6 estadoConInactivo deja Suspendido tal cual (v1.178.0) y ESTADO_INACTIVO sigue siendo «INACTIVO»', I.estadoConInactivo(id, 'Suspendido') === 'Suspendido' && I.ESTADO_INACTIVO === 'INACTIVO');
ok('I7 Mis movimientos: INACTIVO tiene su grupo «Inactivo» (Suspendido sigue en el suyo)', grupo('INACTIVO') === 'Inactivo' && grupo('Suspendido') === 'Suspendido' && grupo('Cancelado') === 'Otros');
ok('I8 La lista del userscript no trae nombres de producto (solo hexadecimal)', /const INACTIVO_IDS_HEX = '[0-9a-f]+';/.test(fuente));

ok('I9 v1.178.0: los códigos de la lista Suspendidos ya no se ven INACTIVO (PALDOLOR 2202301015 y PILOCARP SOF 18529 incluidos)', !I.esInactivo(null, 'Suspendido', '1072') && !I.esInactivo('', 'Suspendido', 12104) && I.estadoConInactivo(null, 'Suspendido', '2202402803') === 'Suspendido' && si.some((c) => c[2] === '2202301015') && si.some((c) => c[2] === '18529') && si.filter((c) => c[2] === '2202301015' || c[2] === '18529').every((c) => !I.esInactivo(c[iId], 'Suspendido', c[2])), String(I.INACTIVO_CODIGOS.size));
ok('I11 La lista de 208 códigos queda como registro (sin efecto en pantalla)', I.INACTIVO_CODIGOS.size === 208 && !I.esInactivo(null, 'Suspendido', '13033') && !I.esInactivo(null, 'Ingresado', '2202608376'));
ok('I10 Por código no atrapa prefijos ni otros estados (10720, 107, 2202507417 Ingresado)', !I.esInactivo(null, 'Suspendido', '10720') && !I.esInactivo(null, 'Suspendido', '107') && !I.esInactivo(null, 'Ingresado', '2202507417') && !I.esInactivo(null, 'Suspendido', ''));

// v1.168.0: estado real «Inactivo» (996) en SAP: es una última versión (no deja ver la anterior Suspendida) y sale como INACTIVO
{
  const ini = fuente.indexOf("  const estadoUV = (m) =>"), fin = fuente.indexOf('  // v1.127.0: la última versión de los master de la lista del equipo');
  const norm = (t) => String(t || '').replace(/\s+/g, ' ').trim(), SIN_ACENTOS = (t) => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase();
  const ESTADOS_UV = ['Autorizado', 'Ingresado', 'Suspendido', 'Inactivo'], ESTADOS_SOLIC_UV = ['Solicitado', 'Solicitud Aprobada'];
  ok('I12 ESTADOS_UV del userscript incluye Inactivo', /const ESTADOS_UV = \['Autorizado', 'Ingresado', 'Suspendido', 'Inactivo'\]/.test(fuente));
  const U = new Function('norm', 'SIN_ACENTOS', 'ESTADOS_UV', 'ESTADOS_SOLIC_UV', 'ESTADO_INACTIVO', fuente.slice(ini, fin) + '\nreturn ultimasVersiones;')(norm, SIN_ACENTOS, ESTADOS_UV, ESTADOS_SOLIC_UV, 'INACTIVO');
  const md = (codigo, version, estado, extra = {}) => ({ mdId: 'id' + codigo, codigo, version, estadoIdRmd: { contenido: estado }, descripcion: 'PRODUCTO ' + codigo, sucursalId_iMaestraId: 67, nivelTxt: 'FABRICACION', ...extra });
  const r = U([md('1', 1, 'Suspendido'), md('2', 2, 'Inactivo', { codigoversionprincipal: '1' }), md('3', 1, 'Autorizado', { codDefectoReceta: 'X' }), md('4', 1, 'Inactivo', { codDefectoReceta: 'X' })]);
  const de = (c) => r.find((x) => x.md.codigo === c);
  ok('I13 Inactivo real = última versión de su master (la v1 Suspendida no reaparece) y sale como INACTIVO', r.length === 3 && de('2') && de('2').estado === 'INACTIVO' && de('2').inactivoSap && !de('1'), JSON.stringify(r.map((x) => [x.md.codigo, x.estado])));
  ok('I14 Un master Inactivo no reemplaza a otro (no es «vivo»): el Autorizado del mismo material sigue siendo el vivo', de('3').estado === 'Autorizado' && !de('3').reemplazo && !de('4').reemplazo);
}

console.log(fallas ? `\n${fallas} falla(s)` : '\nTodo pasa');
process.exit(fallas ? 1 : 0);
