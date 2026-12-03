// v1.177.0: contador distinto al asociar recetas (excepción REA de Acondicionado) e INSUMOS en el lugar 4.
// node tampermonkey/pruebas/qa_contador_insumos.mjs
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const src = readFileSync(new URL('../rmd-ui-mejoras.user.js', import.meta.url), 'utf8');
const corte = (desde, hasta) => { const i = src.indexOf(desde), j = src.indexOf(hasta, i); assert.ok(i > 0 && j > i, desde); return src.slice(i, j); };
const norm = (t) => (t || '').replace(/\s+/g, ' ').trim();
const window = { __rmdStats: {} };
const codigo = corte('  const esEstrInsumos = ', '  function parchearOrdenEstructuras') +
  corte('  const contadorDe = ', '  function gestionarPuestoRecetas');
new Function('norm', 'window', codigo)(norm, window);
const S = window.__rmdStats;
let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };
// contador
ok(S.contadoresDistintos([{ Alnal: '6' }], [{ Alnal: '0006' }], { descripcion: 'DEXTROSA', nivelTxt: 'ACONDICIONADO' }).distintas.length === 0, 'mismo contador con ceros');
ok(S.contadoresDistintos([{ Alnal: '6' }], [{ Alnal: '5' }], { descripcion: 'DEXTROSA', nivelTxt: 'ACONDICIONADO' }).distintas.length === 1, 'contador distinto avisa');
ok(S.contadoresDistintos([], [{ Alnal: '5' }, { Alnal: '6' }], { descripcion: 'X', nivelTxt: 'ENVASE' }).distintas.length === 1, 'distintos entre las nuevas');
ok(S.contadoresDistintos([{ Alnal: '6' }], [{ Alnal: '5' }], { descripcion: 'REACONDICIONADO DEXTROSA', nivelTxt: 'ACONDICIONADO' }).excepcion, 'REA de Acondicionado no avisa');
ok(S.contadoresDistintos([{ Alnal: '6' }], [{ Alnal: '5' }], { descripcion: 'REACONDICIONADO DEXTROSA', nivelTxt: 'ENVASE' }).distintas.length === 1, 'REA de otra etapa sí avisa');
// INSUMOS al lugar 4
const e = (o, d) => ({ orden: o, activo: true, estructuraId: { descripcion: d, tipoEstructuraId_iMaestraId: d === 'INSUMOS' ? 488 : 484 } });
const ordenar = (l, m) => { if (m) m.insumos.orden = m.orden; return l.slice().sort((a, b) => a.orden - b.orden).map((x) => x.estructuraId.descripcion); };
const NOMBRES = ['PRECAUCIONES', 'NOTAS', 'EQUIPOS', 'CONDICIONES', 'PROCEDIMIENTO', 'FIRMAS'];
let l = [...NOMBRES.map((d, i) => e(i + 1, d)), e(7, 'INSUMOS')];
ok(ordenar(l, S.insumosAlCuarto(l))[3] === 'INSUMOS', 'del final al lugar 4');
l = [e(1, 'PRECAUCIONES'), e(2, 'INSUMOS'), e(3, 'NOTAS'), e(4, 'EQUIPOS'), e(5, 'CONDICIONES')];
ok(ordenar(l, S.insumosAlCuarto(l)).join() === 'PRECAUCIONES,NOTAS,EQUIPOS,INSUMOS,CONDICIONES', 'del lugar 2 al 4');
l = [e(1, 'PRECAUCIONES'), e(2, 'NOTAS'), e(3, 'EQUIPOS'), e(4, 'INSUMOS'), e(5, 'CONDICIONES')];
ok(S.insumosAlCuarto(l) === null, 'ya en el 4');
l = [e(1, 'PRECAUCIONES'), e(2, 'NOTAS'), e(3, 'INSUMOS')];
ok(S.insumosAlCuarto(l) === null, 'menos de 4 estructuras');
l = [e(1, 'PRECAUCIONES'), Object.assign(e(2, 'X'), { activo: false }), e(3, 'NOTAS'), e(4, 'EQUIPOS'), e(5, 'CONDICIONES'), e(6, 'INSUMOS')];
ok(ordenar(l.filter((x) => x.activo), S.insumosAlCuarto(l)).join() === 'PRECAUCIONES,NOTAS,EQUIPOS,INSUMOS,CONDICIONES', 'cuenta solo activas');
console.log(`qa_contador_insumos: ${n}/${n} OK`);
