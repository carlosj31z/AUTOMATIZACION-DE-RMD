// Pruebas de «Seguimiento» (bloque ==SEGDIA== del userscript, v1.170.0): ingresados y autorizados por día del mes para el Excel
// Doc. Técnica (v1.174.0: los ya autorizados no cuentan como ingresados) y lectura del cuadro comprimido de Status RMD. Sin portal: node tampermonkey/pruebas/qa_seguimiento_diario.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
process.env.TZ = 'America/Lima';
const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = fs.readFileSync(path.join(aqui, '..', 'rmd-ui-mejoras.user.js'), 'utf8');
const a = fuente.indexOf('// ==SEGDIA-INICIO=='), b = fuente.indexOf('// ==SEGDIA-FIN==');
const plantaDe = (pl) => (/\bATE\b/.test(pl) ? 'ATE' : /\bLIMA\b/.test(pl) ? 'LIMA' : '');
const S = new Function('plantaDe', fuente.slice(a, b) + '\nreturn { segDiaDe, segDiasMes, segArmarMes, segArmarDiario, segValorKv };')(plantaDe);
let fallas = 0;
const ok = (n, c, d = '') => { console.log((c ? 'PASA  ' : 'FALLA ') + n + (c ? '' : ' — ' + d)); if (!c) fallas++; };
const md = (mdId, pl, estado, extra) => ({ mdId, codigo: String(2202609000 + mdId), version: 1, sucursalId: { contenido: 'PLANTA ' + pl }, estadoIdRmd: { contenido: estado }, ...extra });
const mds = [
  md(1, 'ATE', 'Ingresado', { fechaRegistro: new Date('2026-12-01T15:00:00Z') }),
  md(2, 'ATE', 'Autorizado', { fechaRegistro: new Date('2026-12-01T16:00:00Z'), fechaAutorizacion: new Date('2026-12-01T20:00:00Z') }),   // ingresó y autorizó el mismo día: ya no es ingresado (v1.174.0)
  md(3, 'ATE', 'Autorizado', { fechaRegistro: new Date('2026-11-20T16:00:00Z'), fechaAutorizacion: new Date('2026-12-01T00:00:00Z') }),   // fecha sin hora = 01/12
  md(4, 'LIMA', 'Suspendido', { fechaAutorizacion: new Date('2026-12-01T18:00:00Z') }),                                                    // ya no Autorizado: no cuenta
  md(5, 'LIMA', 'Ingresado', { fechaRegistro: new Date('2026-12-02T03:00:00Z') }),                                                         // 01/12 22:00 en Lima
  md(6, 'LIMA', 'Ingresado', { fechaRegistro: new Date('2026-12-02T06:00:00Z') }),                                                         // 02/12 en Lima
];
const d = S.segArmarDiario(mds.concat([mds[1]]), '2026-12-01');
ok('ingresados ATE (registro del día, sin repetir, sin los ya autorizados)', d.P1.ing.length === 1 && d.P1.ing[0].mdId === 1, d.P1.ing.length);
ok('el autorizado del mismo día sigue en autorizados', d.P1.aut.some((x) => x.mdId === 2));
ok('autorizados ATE (estado Autorizado y fecha del día; fecha sin hora es ese día)', d.P1.aut.length === 2, d.P1.aut.length);
ok('LIMA: suspendido no cuenta como autorizado', d.P2.aut.length === 0);
ok('LIMA: registro a las 22:00 de Lima es del día; el de la madrugada siguiente no', d.P2.ing.length === 1, d.P2.ing.length);
ok('diciembre tiene 31 días y febrero 2028 tiene 29', S.segDiasMes('2026-12').length === 31 && S.segDiasMes('2026-12')[30] === '2026-12-31' && S.segDiasMes('2028-02').length === 29);
const mes = S.segArmarMes(mds.concat([md(7, 'ATE', 'Ingresado', { fechaRegistro: new Date('2026-11-30T15:00:00Z') })]), '2026-12');
ok('mes: cada RMD en su día (01/12 y 02/12 en LIMA)', (mes.P2.ing['2026-12-01'] || []).length === 1 && (mes.P2.ing['2026-12-02'] || []).length === 1, JSON.stringify(Object.keys(mes.P2.ing)));
ok('mes: lo de noviembre no entra', !Object.keys(mes.P1.ing).some((x) => x < '2026-12-01'));
ok('mes: autorizados ATE del 01/12 = 2', (mes.P1.aut['2026-12-01'] || []).length === 2);
const gz = async (o) => { const s = new Blob([JSON.stringify(o)]).stream().pipeThrough(new CompressionStream('gzip')); return { __gz: Buffer.from(await new Response(s).arrayBuffer()).toString('base64') }; };
const cuadro = { v: 1, mes: '2026-12', dias: S.segDiasMes('2026-12'), filas: [{ t: 'cab', nom: 'Del backlog' }], tsv: 'Planta\tPendientes' };
ok('cuadro de Status RMD comprimido se lee igual', JSON.stringify(await S.segValorKv(await gz(cuadro))) === JSON.stringify(cuadro));
ok('cuadro sin comprimir se lee tal cual', (await S.segValorKv(cuadro)) === cuadro);
console.log(fallas ? `\n${fallas} falla(s)` : '\nTodo pasa'); process.exit(fallas ? 1 : 0);
