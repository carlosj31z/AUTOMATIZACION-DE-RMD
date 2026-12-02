// Pruebas de «Seguimiento» (bloque ==SEGDIA== del userscript, v1.169.0): números del día para el Excel Doc. Técnica (filas 5 a 10)
// y autorizados del backlog / solicitudes del mes de Status RMD. Sin portal: node tampermonkey/pruebas/qa_seguimiento_diario.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
process.env.TZ = 'America/Lima';
const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = fs.readFileSync(path.join(aqui, '..', 'rmd-ui-mejoras.user.js'), 'utf8');
const a = fuente.indexOf('// ==SEGDIA-INICIO=='), b = fuente.indexOf('// ==SEGDIA-FIN==');
const plantaDe = (pl) => (/\bATE\b/.test(pl) ? 'ATE' : /\bLIMA\b/.test(pl) ? 'LIMA' : '');
const S = new Function('plantaDe', fuente.slice(a, b) + '\nreturn { segDiaDe, segDiaStatus, segArmarDiario, segArmarBacklog, segCopiaDiario, segCopiaBacklog };')(plantaDe);
let fallas = 0;
const ok = (n, c, d = '') => { console.log((c ? 'PASA  ' : 'FALLA ') + n + (c ? '' : ' — ' + d)); if (!c) fallas++; };
const md = (mdId, pl, estado, extra) => ({ mdId, codigo: String(2202609000 + mdId), version: 1, sucursalId: { contenido: 'PLANTA ' + pl }, estadoIdRmd: { contenido: estado }, ...extra });
const mds = [
  md(1, 'ATE', 'Ingresado', { fechaRegistro: new Date('2026-12-01T15:00:00Z') }),
  md(2, 'ATE', 'Autorizado', { fechaRegistro: new Date('2026-12-01T16:00:00Z'), fechaAutorizacion: new Date('2026-12-01T20:00:00Z') }),   // ingresó y autorizó el mismo día
  md(3, 'ATE', 'Autorizado', { fechaRegistro: new Date('2026-11-20T16:00:00Z'), fechaAutorizacion: new Date('2026-12-01T00:00:00Z') }),   // fecha sin hora = 01/12
  md(4, 'LIMA', 'Suspendido', { fechaAutorizacion: new Date('2026-12-01T18:00:00Z') }),                                                    // ya no Autorizado: no cuenta
  md(5, 'LIMA', 'Ingresado', { fechaRegistro: new Date('2026-12-02T03:00:00Z') }),                                                         // 01/12 22:00 en Lima
  md(6, 'LIMA', 'Ingresado', { fechaRegistro: new Date('2026-12-02T06:00:00Z') }),                                                         // 02/12 en Lima
];
const d = S.segArmarDiario(mds.concat([mds[1]]), '2026-12-01');
ok('ingresados ATE (registro del día, sin repetir)', d.P1.ing.length === 2, d.P1.ing.length);
ok('autorizados ATE (estado Autorizado y fecha del día; fecha sin hora es ese día)', d.P1.aut.length === 2, d.P1.aut.length);
ok('LIMA: suspendido no cuenta como autorizado', d.P2.aut.length === 0);
ok('LIMA: registro a las 22:00 de Lima es del día; el de la madrugada siguiente no', d.P2.ing.length === 1, d.P2.ing.length);
ok('copia del Excel: 6 números en orden, revisados vacíos si no se escriben', S.segCopiaDiario(d, { P1: 3, P2: '' }) === '2\r\n2\r\n3\r\n1\r\n0\r\n', JSON.stringify(S.segCopiaDiario(d, { P1: 3, P2: '' })));
const aut = { 'P1|R1|1': { p: 'P1', fa: '2026-12-01', org: 'BACKLOG' }, 'P1|R2|1': { p: 'P1', fa: '2026-12-01T18:00:00.000Z', org: 'SOLICITUD DEL MES' },
  'P2|R3|1': { p: 'P2', fa: '2026-12-02T03:30:00.000Z', org: 'BACKLOG' }, 'P2|R4|1': { p: 'P2', fa: '2026-11-30', org: 'BACKLOG' } };
const bk = S.segArmarBacklog(aut, '2026-12-01');
ok('backlog: por planta y origen como Status RMD', bk.P1.bk.length === 1 && bk.P1.mes.length === 1 && bk.P2.bk.length === 1 && bk.P2.mes.length === 0, JSON.stringify(bk));
ok('copia del backlog: ATE backlog, ATE solicitudes, LIMA backlog, LIMA solicitudes', S.segCopiaBacklog(bk) === '1\r\n1\r\n1\r\n0');
console.log(fallas ? `\n${fallas} falla(s)` : '\nTodo pasa'); process.exit(fallas ? 1 : 0);
