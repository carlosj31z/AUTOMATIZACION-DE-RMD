"""Matraz de la receta (v1.175.0, pedido de Carlos): vista del matraz y de su ventana sobre la maqueta de qa_local (sin portal ni SAP).

Comprueba que los cuatro estados del matraz (verde, rojo, gris y comparando) se pintan con su color, que la ventana muestra lo
diferente a SAP con el botón «Sacar y meter la receta» y que, si todo coincide, no lo ofrece. Deja capturas en /tmp/qa_matraz_*.png.

    python tampermonkey/pruebas/qa_matraz.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, types
from playwright.sync_api import sync_playwright
from util import SCRIPT
# de qa_local solo se toma la maqueta (importarlo correria todas sus pruebas)
_ql = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qa_local.py'), encoding='utf-8').read()
Q = types.SimpleNamespace(MAQUETA=re.search(r'MAQUETA = r"{3}(.*?)"{3}', _ql, re.S).group(1), URL='https://maqueta.local/cp.portal/ui5appruntime.html', src=SCRIPT.read_text(encoding='utf-8'))

RES = []
def ok(nombre, cond, det=""):
    RES.append(bool(cond)); print(("PASA  " if cond else "FALLA ") + nombre + (f" — {det}" if det and not cond else ""), flush=True)

DIF = """{ recetas: [
  { receta: '1000123 / V01', codigo: '1000123', verid: 'V01', texto: 'GRAVAMIN 50MG/5ML INY', mdRecetaId: 'r1', sap: 6, rmd: 6, textoCab: null, ruta: null, rutaAvisa: false,
    ultima: { fecha: new Date(Date.UTC(2026, 10, 28)), cambio: '500001234' },
    dif: [ { tipo: 'cambia', comp: '2000456', desc: 'AGUA PARA INYECCION', antes: { q: 1600, u: 'L' }, ahora: { q: 1650, u: 'L' }, fecha: new Date(Date.UTC(2026, 10, 28)), cambio: '500001234', texto: '' },
           { tipo: 'nuevo', comp: '2000999', desc: 'NITROGENO GAS', ahora: { q: 2, u: 'KG' }, fecha: new Date(Date.UTC(2026, 10, 28)), cambio: '500001234', texto: '' } ] },
  { receta: '1000124 / V02', codigo: '1000124', verid: 'V02', texto: 'GRAVAMIN AMPOLLA', mdRecetaId: 'r2', sap: 4, rmd: 4, dif: [], textoCab: null, ruta: null, rutaAvisa: false, ultima: null } ] }"""

with sync_playwright() as p:
    try: br = p.chromium.launch(channel="chrome", headless=True)
    except Exception: br = p.chromium.launch(executable_path=os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium"), headless=True)   # sandbox sin Chrome
    if True:
        pg = br.new_page(); errores = []; pg.on("pageerror", lambda e: errores.append(str(e)[:200]))
        pg.route("**/ui5appruntime.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=Q.MAQUETA))
        pg.add_init_script("window.__rmdSinInicio = true"); pg.goto(Q.URL); pg.evaluate(Q.src); pg.wait_for_timeout(800)
    pg.set_viewport_size({"width": 1200, "height": 900})
    # 1. los cuatro estados en una celda como la de la lista
    pg.evaluate("""() => { const m = window.__rmdStats.matraz, d = document.createElement('div'); d.id = 'demo'; d.style.cssText = 'position:fixed;left:20px;top:20px;padding:12px;background:#1d232a;display:flex;gap:18px;z-index:5';
      d.innerHTML = ['ok', 'cambio', 'pend', 'rev'].map((k) => `<span class="rmd-obs-celda"><span class="rmd-obs-carpeta"></span><span class="rmd-matraz" data-md="x" data-est="${k}">${m.svg()}</span></span>`).join('');
      document.body.appendChild(d); }""")
    pg.wait_for_timeout(300)
    colores = pg.evaluate("() => [...document.querySelectorAll('#demo .rmd-matraz')].map((e) => getComputedStyle(e.querySelector('.rmd-mz-liq')).fill)")
    ok("cuatro estados con colores distintos (verde, rojo, gris, azul)", len(set(colores)) == 4 and 'rgb(31, 157, 85)' in colores and 'rgb(224, 53, 43)' in colores, str(colores))
    pg.locator('#demo').screenshot(path='/tmp/qa_matraz_estados.png')
    ok("Suspendido o Solicitado no llevan matraz", pg.evaluate("() => window.__rmdStats.matraz.html('x', 'Suspendido').includes('rmd-mz-nada') && !window.__rmdStats.matraz.html('x', 'Ingresado').includes('rmd-mz-nada')"))
    pg.evaluate("() => document.getElementById('demo').remove()")
    # 2. ventana con diferencias
    pg.evaluate("""(dif) => { const res = eval('(' + dif + ')'); res.t = Date.now(); res.cambiadas = res.recetas.filter((x) => x.dif.length);
      window.__rmdStats.matraz.ventana({ mdId: 'm1', codigo: '2202609595', version: 4, descripcion: 'GRAVAMIN 50mg/5mL INY PEBD (1 600 L) VTE 2', nivelTxt: 'FABRICACION', estadoIdRmd: { contenido: 'Ingresado' } },
        () => new Promise((r) => setTimeout(() => r(res), 300))); }""", DIF)
    pg.wait_for_timeout(200)
    ok("mientras compara: matraz azul", pg.evaluate("() => document.querySelector('.rmd-mz-cab').dataset.est") == 'rev')
    pg.wait_for_timeout(600)
    est = pg.evaluate("""() => ({ est: document.querySelector('.rmd-mz-cab').dataset.est, ver: document.querySelector('.rmd-mz-veredicto').textContent,
      sm: [...document.querySelectorAll('.rmd-modal-pie button')].filter((b) => !b.hidden).map((b) => b.textContent), filas: document.querySelectorAll('.rmd-mz-rec.cambio .rmd-rec-tabla tbody tr').length,
      okRec: document.querySelectorAll('.rmd-mz-rec.ok').length, accion: !document.querySelector('.rmd-mz-accion').hidden, nota: document.querySelector('.rmd-mz-nota').value })""")
    ok("con diferencias: matraz rojo y veredicto «cambió en SAP»", est['est'] == 'cambio' and 'cambió en SAP' in est['ver'], str(est))
    ok("muestra las 2 diferencias de la receta cambiada y la otra como «Coincide»", est['filas'] == 2 and est['okRec'] == 1, str(est))
    ok("ofrece «Sacar y meter la receta» y la explicación", 'Sacar y meter la receta' in est['sm'] and est['accion'], str(est))
    ok("línea para Observaciones propuesta pero sin marcar", pg.evaluate("() => !document.querySelector('.rmd-mz-nota-si').checked"))
    pg.locator('.rmd-modal').screenshot(path='/tmp/qa_matraz_ventana_cambio.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # 3. ventana sin diferencias
    pg.evaluate("""(dif) => { const res = eval('(' + dif + ')'); res.recetas.forEach((x) => { x.dif = []; }); res.t = Date.now(); res.cambiadas = [];
      window.__rmdStats.matraz.ventana({ mdId: 'm2', codigo: '2202609592', version: 7, descripcion: 'XILONEST SP AL 2% INY VIA20mL', nivelTxt: 'ENVASE', estadoIdRmd: { contenido: 'Autorizado' } }, async () => res); }""", DIF)
    pg.wait_for_timeout(400)
    est = pg.evaluate("() => ({ est: document.querySelector('.rmd-mz-cab').dataset.est, sm: document.querySelector('.rmd-mz-sm').hidden, ver: document.querySelector('.rmd-mz-veredicto').textContent })")
    ok("sin diferencias: matraz verde, «Todo en orden» y sin botón de sacar y meter", est['est'] == 'ok' and est['sm'] and 'Todo en orden' in est['ver'], str(est))
    pg.locator('.rmd-modal').screenshot(path='/tmp/qa_matraz_ventana_ok.png')
    ok("sin errores de página", not errores, str(errores[:3]))
    br.close()
print(f"\n{sum(RES)}/{len(RES)} pruebas pasan")
sys.exit(0 if all(RES) else 1)
