"""Pruebas locales del userscript sobre una MAQUETA del DOM del portal: no necesitan sesión, ni el portal, ni escriben nada.

Lanzan su propio Chrome (headless, perfil temporal) y sirven la maqueta desde una ruta simulada `.../ui5appruntime.html`, que es la que el script exige.
Usan ratón y teclado reales (eventos de confianza), así que el aviso de cambios sin guardar se comprueba igual que en el portal.
La maqueta imita solo lo que el script lee: diálogo con cabecera, barra de la tabla, tabla de pasos con casillas, pie con Cancelar y mensajes del portal.
No sustituye a `qa_estricto.py` (portal real), pero sirve cuando no hay sesión y cubre la lógica: aviso propio, guardado sin falsos avisos y predecesores.

    python tampermonkey/pruebas/qa_local.py
"""
import json, os, re, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from util import SCRIPT
from playwright.sync_api import sync_playwright

src = SCRIPT.read_text(encoding="utf-8")
URL = "https://maqueta.local/cp.portal/ui5appruntime.html"
RES = []


def registrar(nombre, ok, detalle=""):
    RES.append((nombre, bool(ok), detalle)); print(("PASA  " if ok else "FALLA ") + nombre + (f" — {detalle}" if detalle else ""), flush=True)


def prueba(nombre):
    def deco(fn):
        solo = os.environ.get("QA_SOLO")                                   # QA_SOLO=LN57,LN28 corre solo esas pruebas
        if solo and not any(nombre.startswith(x.strip() + " ") for x in solo.split(",")): return fn
        try:
            r = fn()
            if r is None or r is True: registrar(nombre, True)
            elif r is False: registrar(nombre, False)
            else: registrar(nombre, r[0], r[1])
        except Exception as e:
            registrar(nombre, False, "EXCEPCIÓN " + str(e)[:220]); traceback.print_exc(limit=2)
        return fn
    return deco


MAQUETA = r"""<!doctype html><html class="sapUiTheme-sap_fiori_3_dark"><head><meta charset="utf-8"><title>maqueta</title>
<style>body{margin:0;background:#1d232a;color:#fafafa;font:14px Arial} .sapMDialog{position:absolute;left:40px;top:30px;width:1330px;background:#29313a;border:1px solid #3a4552} .sapMCb{display:inline-block;width:16px;height:16px;border:1px solid #9aa;box-sizing:border-box;vertical-align:middle} .sapMCb[aria-checked=true]{background:#1b8dec}
.sapMDialog header{padding:10px 16px;height:24px} .sapMDialogScrollCont{width:auto} table{border-collapse:collapse} td,th{padding:4px 6px;text-align:left} footer{padding:10px;text-align:right}
.sapMMessageDialog{left:500px;top:300px;width:360px;padding:12px} input{width:60px}</style></head><body class="sapUiBody"><div id="sap-ui-static"></div><div id="app"></div>
<script>
const esc = (t) => String(t == null ? '' : t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const entrada = (v, dis) => `<td class="sapMListTblCell"><div class="sapMInputBase"><div class="sapMInputBaseContentWrapper"><input class="sapMInputBaseInner" value="${esc(v)}" ${dis ? 'disabled' : ''}></div></div></td>`;
const casilla = (on) => `<td class="sapMListTblCell"><div role="checkbox" class="sapMCb" tabindex="0" aria-checked="${!!on}"><div class="sapMCbBg"></div></div></td>`;
window.__maq = {
  ruido: { decimal: '0' },                                             // lo que el "portal" reescribe tras guardar
  mensaje(titulo, texto) {
    const m = document.createElement('div'); m.className = 'sapMDialog sapMMessageDialog'; m.setAttribute('role', 'alertdialog');
    m.innerHTML = `<header><h2 class="sapMTitle">${esc(titulo)}</h2></header><section>${esc(texto)}</section><footer><button>OK</button></footer>`;
    m.querySelector('button').addEventListener('click', () => m.remove()); document.body.appendChild(m);
  },
  dialogo(titulo, filas, opciones) {
    opciones = opciones || {};
    const d = document.createElement('div'); d.className = 'sapMDialog sapMDialogOpen'; d.setAttribute('role', 'dialog'); d.id = '__dialog' + (++window.__maq.n);
    const cuerpo = filas.map((f, k) => `<tr class="sapMLIB sapMListTblRow" id="__item${window.__maq.n}-${k}"><td class="sapMListTblHighlightCell"></td>
      <td class="sapMListTblSelCol"><div role="checkbox" class="sapMCb" tabindex="0" aria-checked="false"><div class="sapMCbBg"></div></div></td>
      ${entrada(f.orden != null ? f.orden : k + 1)}${entrada(f.dep || '')}<td class="sapMListTblCell">${esc(f.cod || 1000 + k)}</td><td class="sapMListTblCell"><span class="sapMText">${esc(f.desc)}</span></td>
      ${entrada(f.tipo, false)}${entrada(f.decimal || '')}${casilla(f.cc)}${casilla(f.edit)}${opciones.pmop ? casilla(f.pmop) : ''}</tr>`).join('');
    d.innerHTML = `<header><div class="sapMBar"><div class="sapMBarMiddle"><h2 class="sapMTitle">${esc(titulo)}</h2></div></div></header>
      <section class="sapMDialogSection"><div class="sapMDialogScrollCont">
        <div class="sapMListHdr sapMTB"><div class="sapMTitle"><span>Pasos (${filas.length})</span></div><div class="sapMTBSpacer"></div><div class="sapMTBSeparator"></div>
          <button title="Imprimir">P</button><button title="Adicionar Pasos RMD">+</button><button title="Guardar">G</button><button title="Eliminar">X</button></div>
        <table class="sapMListTbl sapMListUl sapMListModeMultiSelect" id="__tbl${window.__maq.n}-listUl"><thead><tr><th class="sapMListTblHighlightCol"></th><th class="sapMListTblSelCol"></th>
          <th>Orden</th><th>Depende</th><th>Código</th><th>Descripción</th><th>Tipo Dato</th><th>Decimal</th><th>Estado CC</th><th>Edit</th>${opciones.pmop ? '<th>PM OP</th>' : ''}</tr></thead><tbody>${cuerpo}</tbody></table>
      </div></section><footer><button id="cancelar${window.__maq.n}">Cancelar</button></footer>`;
    d.addEventListener('click', (e) => {                                  // comportamiento mínimo de UI5: casillas y botones (en fase de burbuja, como UI5)
      const c = e.target.closest('[role=checkbox]'); if (c) { c.setAttribute('aria-checked', c.getAttribute('aria-checked') === 'true' ? 'false' : 'true'); return; }
      const b = e.target.closest('button'); if (!b) return;
      if (b.textContent.trim() === 'Cancelar') d.remove();
      else if (b.title === 'Guardar') {                                   // el "portal" guarda: pasa un rato y reescribe valores (ruido) y responde
        opciones.guardados = (opciones.guardados || 0) + 1;
        setTimeout(() => {
          const t = d.querySelectorAll('tbody tr')[1]; if (t && opciones.ruido !== false) t.querySelectorAll('input')[3].value = window.__maq.ruido.decimal;
          if (opciones.respuesta !== 'ninguna') window.__maq.mensaje(opciones.respuesta === 'fallo' ? 'Advertencia' : 'Éxito', opciones.respuesta === 'fallo' ? 'Faltan campos obligatorios.' : 'Se guardaron correctamente los cambios.');
        }, opciones.retraso || 300);
      }
    });
    document.getElementById('app').appendChild(d); return d.id;
  },
  n: 0,
};
</script></body></html>"""

PRECAUCIONES = [
    {"desc": "EVITAR EL INGRESO AL AREA DE TRABAJO SI PRESENTA SINTOMAS DE ENFERMEDAD", "tipo": "Verificación Check"},
    {"desc": "USAR DURANTE EL PROCESO EL UNIFORME COMPLETO", "tipo": "Verificación Check", "dep": "1000 (1)"},
    {"desc": "EN DETERMINADOS PASOS USAR GUANTES DE CAÑA ALTA", "tipo": "Verificación Check", "dep": "1001 (2)"},
    {"desc": "CUIDAR SUS IMPLEMENTOS DE TRABAJO", "tipo": "Verificación Check", "dep": "1002 (3)"},
    {"desc": "CONTROLAR QUE SUS COMPAÑEROS REALICEN LO MISMO.", "tipo": "Verificación Check"},                # sin predecesor
]


def contexto(p):
    br = p.chromium.launch(**({"executable_path": os.environ["QA_CHROME"]} if os.environ.get("QA_CHROME") else {"channel": "chrome"}), headless=True)
    pg = br.new_page(viewport={"width": 1415, "height": 886})
    errores = []; pg.on("pageerror", lambda e: errores.append(str(e)[:200]))
    pg.route("**/ui5appruntime.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=MAQUETA))
    pg.add_init_script("window.__rmdSinInicio = true")   # (la maqueta no es un arranque del portal: sin la espera de inicio; LN37 la enciende a propósito)
    pg.goto(URL); pg.evaluate(src); pg.wait_for_timeout(800)
    return br, pg, errores


def abrir(pg, filas, titulo="2202609081 - PRODUCTO DE PRUEBA", **opciones):
    """Crea el diálogo de pasos en la maqueta (pasando opciones al 'portal': respuesta='exito'|'fallo'|'ninguna', ruido=False)."""
    pg.evaluate("([t, f, o]) => { window.__opc = o; window.__maq.dialogo(t, f, window.__opc); }", [titulo, filas, opciones])
    pg.wait_for_timeout(1500)
    return pg.evaluate("[...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop().id")


def n_dialogos(pg): return pg.evaluate("document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)').length")
def cerrar_todo(pg):
    for _ in range(6):
        if pg.evaluate("!!document.querySelector('.rmd-modal-aviso')"): pg.locator(".rmd-modal-aviso button").first.click(); pg.wait_for_timeout(500)
        pg.evaluate("document.querySelectorAll('.sapMMessageDialog').forEach(x=>x.remove())")
        if n_dialogos(pg) == 0: return
        pg.evaluate("document.querySelectorAll('.sapMDialog').forEach(x=>x.remove())")


def aviso(pg):
    return pg.evaluate("""() => { const m = document.querySelector('.rmd-modal-aviso'); if (!m) return null; const q = m.getBoundingClientRect(), f = m.closest('.rmd-modal-fondo').getBoundingClientRect();
      return { titulo: (m.querySelector('h3')||{}).textContent, botones: [...m.querySelectorAll('button')].map(b => b.textContent.trim()), cx: Math.round(q.left + q.width / 2), cy: Math.round(q.top + q.height / 2),
               vw: innerWidth, vh: innerHeight, fondo: [Math.round(f.width), Math.round(f.height)], foco: document.activeElement && document.activeElement.textContent.trim() }; }""")


def tocar_casilla(pg, k=1, columna="ESTADO CC"):
    pg.evaluate("""([k, c]) => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(); const ths = [...d.querySelectorAll('thead th')].map(x => x.textContent.trim().toUpperCase());
      const tr = d.querySelectorAll('tbody tr')[k]; window.__casilla = tr.children[ths.indexOf(c)].querySelector('[role=checkbox]'); window.__casilla.id = 'casilla-prueba'; }""", [k, columna])
    pg.locator("#casilla-prueba").click(); pg.evaluate("document.getElementById('casilla-prueba').removeAttribute('id')"); pg.wait_for_timeout(350)


def cancelar(pg):
    pg.locator(".sapMDialog:not(.sapMMessageDialog) footer button", has_text="Cancelar").last.click(); pg.wait_for_timeout(800)


def sucia(pg): return pg.evaluate("(window.__rmdStats.sucias().pop() || [null])[0]")
def guardar(pg): pg.locator(".sapMDialog:not(.sapMMessageDialog) button[title=Guardar]").last.click(); pg.wait_for_timeout(200)


def leer_alertas(pg):
    return pg.evaluate("""() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(); const ths = [...d.querySelectorAll('thead th')].map(x => x.textContent.trim().toUpperCase());
      const iD = ths.indexOf('DEPENDE'), iDes = ths.indexOf('DESCRIPCIÓN'); return { lista: window.__rmdStats.listas().pop(), cuenta: (d.querySelector('#rmd-filtro-bar .rmd-alerta') || {}).textContent,
        filas: [...d.querySelectorAll('tbody tr')].map((tr, k) => ({ k, falta: tr.children[iD].classList.contains('rmd-falta'), aviso: tr.children[iD].title, faltaDes: tr.children[iDes].classList.contains('rmd-falta'), avisoDes: tr.children[iDes].title })) }; }""")


with sync_playwright() as p:
    br, pg, errores = contexto(p)

    # ───────── M. Aviso de cambios sin guardar ─────────
    abrir(pg, PRECAUCIONES)
    @prueba("LM1 Tocar una casilla y pulsar Cancelar muestra el aviso propio, centrado en la página, con botones claros (no el cuadro del navegador)")
    def _():
        nativos = []; pg.on("dialog", lambda dlg: (nativos.append(dlg.message), dlg.dismiss()))
        tocar_casilla(pg, 1); cancelar(pg); av = aviso(pg)
        centrado = bool(av) and abs(av["cx"] - av["vw"] / 2) <= 2 and abs(av["cy"] - av["vh"] / 2) <= 2 and av["fondo"] == [av["vw"], av["vh"]]
        return (bool(av) and av["titulo"] == "Tienes cambios sin guardar" and av["botones"] == ["Descartar y cerrar", "Seguir editando"] and centrado and not nativos and n_dialogos(pg) == 1 and av["foco"] == "Seguir editando"), str(av) + f" nativos={nativos}"
    @prueba("LM2 'Seguir editando', Escape y Enter conservan el trabajo; 'Descartar y cerrar' cierra")
    def _():
        pg.locator(".rmd-modal-aviso button", has_text="Seguir editando").click(); pg.wait_for_timeout(500)
        a = (aviso(pg) is None, n_dialogos(pg) == 1, sucia(pg))
        cancelar(pg); e1 = aviso(pg) is not None; pg.keyboard.press("Escape"); pg.wait_for_timeout(500); b_ = (aviso(pg) is None, n_dialogos(pg) == 1)
        cancelar(pg); e2 = aviso(pg) is not None; pg.keyboard.press("Enter"); pg.wait_for_timeout(500); c = (aviso(pg) is None, n_dialogos(pg) == 1)
        cancelar(pg); pg.locator(".rmd-modal-aviso button", has_text="Descartar y cerrar").click(); pg.wait_for_timeout(800); d_ = (aviso(pg) is None, n_dialogos(pg) == 0)
        return (a == (True, True, True) and e1 and b_ == (True, True) and e2 and c == (True, True) and d_ == (True, True)), f"{a} {e1} {b_} {e2} {c} {d_}"
    @prueba("LM3 Tab entre los dos botones del aviso y Enter sobre el botón enfocado no descartan por error")
    def _():
        abrir(pg, PRECAUCIONES); tocar_casilla(pg, 1); cancelar(pg); f0 = aviso(pg)["foco"]; pg.keyboard.press("Tab"); pg.wait_for_timeout(200); f1 = aviso(pg)["foco"]
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400); ok = aviso(pg) is None and n_dialogos(pg) == 1
        cerrar_todo(pg); return (f0 == "Seguir editando" and f1 == "Descartar y cerrar" and ok), f"{f0} -> {f1}"
    @prueba("LM4 Guardar y luego Cancelar NO avisa aunque el portal cambie valores tras guardar: ni con Cancelar inmediato ni pasado un rato (aviso falso corregido)")
    def _():
        res = []
        for espera in (0, 1800):
            abrir(pg, PRECAUCIONES, respuesta="exito"); tocar_casilla(pg, 1); guardar(pg)
            if espera: pg.wait_for_timeout(espera)
            antes = sucia(pg); cancelar(pg); av = aviso(pg); res.append((antes, av is None, n_dialogos(pg) == 0)); cerrar_todo(pg)
        return all(x == (False, True, True) for x in res), str(res)
    @prueba("LM5 Ctrl+S no hace nada (se retiró en la v1.57): no guarda y el aviso de cambios sin guardar sigue")
    def _():
        abrir(pg, PRECAUCIONES, respuesta="exito"); tocar_casilla(pg, 1); g0 = pg.evaluate("window.__opc.guardados || 0")
        pg.keyboard.press("Control+s"); pg.wait_for_timeout(1500); g1 = pg.evaluate("window.__opc.guardados || 0"); cancelar(pg)
        ok = g1 == g0 and aviso(pg) is not None; cerrar_todo(pg); return ok, f"guardados {g0}->{g1}"
    @prueba("LM6 Si el portal responde con una Advertencia al guardar (no se guardó), la ventana vuelve a contar como sin guardar")
    def _():
        abrir(pg, PRECAUCIONES, respuesta="fallo"); tocar_casilla(pg, 1); guardar(pg); pg.wait_for_timeout(1200)
        pg.locator(".sapMMessageDialog button").click(); pg.wait_for_timeout(400)
        s_ = sucia(pg); cancelar(pg); av = aviso(pg); cerrar_todo(pg)
        return (s_ is True and av is not None), f"sucia={s_} aviso={av and av['titulo']}"
    @prueba("LM7 Éxito al guardar: el mensaje NO se cierra solo (se cierra con OK) y la ventana queda limpia")
    def _():
        abrir(pg, PRECAUCIONES, respuesta="exito"); tocar_casilla(pg, 1); guardar(pg); pg.wait_for_timeout(2600)
        sigue = pg.evaluate("!!document.querySelector('.sapMMessageDialog')")
        pg.evaluate("() => { const b = [...document.querySelectorAll('.sapMMessageDialog button')].find((x) => /^OK$/.test(x.textContent.trim())); if (b) b.click(); }"); pg.wait_for_timeout(400)
        cancelar(pg); ok = aviso(pg) is None and n_dialogos(pg) == 0; cerrar_todo(pg)
        return (sigue and ok), f"mensaje abierto tras 2,6 s={sigue}"
    @prueba("LM8 Cambios del portal sin que la persona toque nada (cargar, refrescar) no cuentan; marcar filas y escribir en el filtro local tampoco")
    def _():
        abrir(pg, PRECAUCIONES)
        pg.evaluate("() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(); d.querySelectorAll('tbody tr')[2].querySelectorAll('input')[3].value = '9'; }"); pg.wait_for_timeout(1600)
        pg.locator(".sapMDialog:not(.sapMMessageDialog) tbody tr").nth(3).locator("td.sapMListTblSelCol").click(); pg.wait_for_timeout(300)
        pg.locator("#rmd-filtro-bar input.rmd-filtro").last.fill("USAR"); pg.wait_for_timeout(500)
        cancelar(pg); ok = aviso(pg) is None and n_dialogos(pg) == 0; cerrar_todo(pg); return ok, ""
    @prueba("LM9 Teclear en una celda cuenta como editar; volver a dejar el valor original no avisa")
    def _():
        abrir(pg, PRECAUCIONES)
        celda = pg.locator(".sapMDialog:not(.sapMMessageDialog) tbody tr").nth(2).locator("input").nth(3); celda.click(); celda.type("3"); pg.wait_for_timeout(300)
        cancelar(pg); con = aviso(pg) is not None
        if con: pg.locator(".rmd-modal-aviso button", has_text="Seguir editando").click(); pg.wait_for_timeout(400)
        celda.press("End"); celda.press("Backspace"); pg.wait_for_timeout(300); cancelar(pg); sin = aviso(pg) is None and n_dialogos(pg) == 0; cerrar_todo(pg)
        return (con and sin), f"con cambios={con} revertido sin aviso={sin}"
    @prueba("LM10 Con 'Avisar cambios sin guardar' apagado, Cancelar cierra sin avisar")
    def _():
        abrir(pg, PRECAUCIONES); tocar_casilla(pg, 1)
        pg.evaluate("window.__rmdStats.panel.abrir(true)"); pg.locator("#rmd-ui-panel label:has-text('Avisar cambios sin guardar') input").click(); pg.wait_for_timeout(500)
        pg.evaluate("window.__rmdStats.panel.cerrar()"); cancelar(pg); ok = aviso(pg) is None and n_dialogos(pg) == 0; cerrar_todo(pg)
        pg.evaluate("window.__rmdStats.panel.abrir(true)"); pg.locator("#rmd-ui-panel label:has-text('Avisar cambios sin guardar') input").click(); pg.wait_for_timeout(300)
        pg.evaluate("window.__rmdStats.panel.cerrar()"); return ok, ""

    # ───────── N. Predecesor obligatorio y textos ─────────
    @prueba("LN1 Precauciones: el primer paso (cabeza de la cadena) no necesita predecesor; los demás con tipo de dato sí (se marca la celda Depende y cuenta en el aviso)")
    def _():
        abrir(pg, PRECAUCIONES); a = leer_alertas(pg)
        ok = a["lista"] == "PRECAUCIONES" and not a["filas"][0]["falta"] and not any(f["falta"] for f in a["filas"][1:4]) and a["filas"][4]["falta"] and "Falta el predecesor" in a["filas"][4]["aviso"]
        cerrar_todo(pg); return ok, f"{a['cuenta']!r} " + str([f["falta"] for f in a["filas"]])
    @prueba("LN2 Un 'Sin tipo de dato' sin predecesor no se marca; uno con tipo sí; Rendimiento (MuestraCC/Entrega) no lleva predecesores")
    def _():
        filas = [{"desc": "FECHA / HORA INICIO :", "tipo": "Notificacion", "dep": "99 (5)"}, {"desc": "MOLIENDA:", "tipo": "Sin tipo de dato"}, {"desc": "MOLER LA MEZCLA", "tipo": "Realizado por"}]
        abrir(pg, filas); a = leer_alertas(pg); cerrar_todo(pg)
        rend = [{"desc": "CANTIDAD TEORICA", "tipo": "Fórmula"}, {"desc": "CANTIDAD MUESTREADA (kg):", "tipo": "MuestraCC"}, {"desc": "CANTIDAD ENTREGADA", "tipo": "Entrega"}]
        abrir(pg, rend); b_ = leer_alertas(pg); cerrar_todo(pg)
        return ([f["falta"] for f in a["filas"]] == [False, False, True] and not any(f["falta"] for f in b_["filas"]) and b_["lista"] == "RENDIMIENTO"), f"{[f['falta'] for f in a['filas']]} rendimiento={[f['falta'] for f in b_['filas']]}"
    @prueba("LN3 Pasos condicionales o en paralelo (EN CASO QUE, PARALELAMENTE, EN PARALELO, BAJO LA SUPERVISION, ENTREGAR LA DOCUMENTACION ORDENADA Y FIRMADA) pueden ir sin predecesor; otros no")
    def _():
        textos = ["EN CASO QUE SE DETECTE UN DESVIO, AVISAR", "PARALELAMENTE TRITURAR EL EXCIPIENTE", "EN PARALELO PESAR LA MATERIA PRIMA", "BAJO LA SUPERVISION DEL JEFE, MUESTREAR",
                  "ENTREGAR LA DOCUMENTACION ORDENADA Y FIRMADA AL JEFE O SUPERVISOR.", "MEDIR EL PESO DEL GRANEL."]
        filas = [{"desc": "FECHA / HORA INICIO :", "tipo": "Notificacion", "dep": "99 (5)"}] + [{"desc": t, "tipo": "Realizado por"} for t in textos]
        abrir(pg, filas); a = leer_alertas(pg); cerrar_todo(pg)
        return [f["falta"] for f in a["filas"]] == [False, False, False, False, False, False, True], str([f["falta"] for f in a["filas"]])
    @prueba("LN64 Repetidos y reglas de Carlos (v1.146.0; v1.165.0: el paso repetido solo con los mismos procesos menores): paso igual al anterior y palabra duplicada seguida se marcan en la Descripción y cuentan como incoherencias; procesos menores de Calidad en Operaciones con tipo de dato piden Estado CC y Edit; «TOMAR LA MUESTRA DESDE…» va sin tipo de dato")
    def _():
        filas = [{"desc": "FECHA / HORA INICIO :", "tipo": "Notificacion", "dep": "99 (5)"}, {"desc": "SELLAR LAS CAJAS.", "tipo": "Realizado por", "dep": "1000 (1)"},
                 {"desc": "SELLAR LAS  CAJAS", "tipo": "Realizado por", "dep": "1001 (2)"}, {"desc": "VERIFICAR QUE COINCIDAN COINCIDAN CON LA INFORMACION.", "tipo": "Realizado por", "dep": "1002 (3)"}]
        abrir(pg, filas); a = leer_alertas(pg); cerrar_todo(pg)
        des = [f["faltaDes"] for f in a["filas"]]   # (la cuenta lleva además el MARCAR Edit de la Notificación de la 1.ª fila)
        r = pg.evaluate("""() => { const R = (o) => window.__rmdStats.reglasDeFila(Object.assign({ esPM: true, chk: { 'EDIT': false, 'ESTADO CC': false } }, o)).map((x) => x.col + ':' + x.clase).sort().join(',');
          return { ceo: R({ padre: 'CALIDAD EN OPERACIONES REGISTRA LOS RESULTADOS:', tipo: 'Texto', desc: 'DESCRIPCION (ASPECTO): MASA BLANCA.' }),
                   otro: R({ padre: 'MOLER LA MEZCLA', tipo: 'Texto', desc: 'DESCRIPCION (ASPECTO): MASA BLANCA.' }),
                   sin: R({ padre: 'CALIDAD EN OPERACIONES REGISTRA LOS RESULTADOS:', tipo: 'Sin tipo de dato', desc: 'NOTA: X' }),
                   muestra: R({ padre: 'EL PERSONAL DE CALIDAD EN OPERACIONES INGRESA A LA SALA Y REALIZA EL MUESTREO', tipo: 'Verificación Check', desc: 'TOMAR LA MUESTRA DESDE LA VALVULA.', chk: { 'EDIT': true, 'ESTADO CC': false } }) }; }""")
        # v1.165.0 (regla de Carlos): el paso repetido solo se marca si además sus procesos menores son los mismos; en la maqueta no se leen procesos menores,
        # así que «SELLAR LAS CAJAS» seguido ya no se marca (la regla con procesos menores la prueba qa_repetidos.mjs)
        ok = (des == [False, False, False, True] and "Paso repetido" not in (a["filas"][2]["avisoDes"] or "") and "COINCIDAN COINCIDAN" in a["filas"][3]["avisoDes"] and "2 incoherencias" in (a["cuenta"] or "")
              and r["ceo"] == "EDIT:rmd-marcar,ESTADO CC:rmd-marcar" and r["otro"] == "EDIT:rmd-marcar" and r["sin"] == "" and r["muestra"] == "TIPO DATO:rmd-falta")
        return ok, f"{des} {a['cuenta']!r} {r}"
    @prueba("LN66 CC ACO Planta 2 (v1.149.0, pedido de Carlos): en la tabla de Pasos de un RMD de Acondicionado de LIMA, «Y REGISTRAR EN LA SOLAPA CORRESPONDIENTE» se marca en la Descripción con el texto sugerido; el proceso menor que es solo esa frase pide retirarse; en otra etapa o planta no se marca")
    def _():
        r = pg.evaluate("""() => { const R = (o) => window.__rmdStats.reglasDeFila(Object.assign({ esPM: true, tipo: 'Verificación Check', chk: {} }, o)).filter((x) => /SOLAPA/.test(x.msg)).map((x) => x.col + ':' + x.msg);
          const T = 'CONTAR LAS CAJAS DE LOS CUATRO LADOS POR CADA PISO Y REGISTRAR EN LA SOLAPA CORRESPONDIENTE.';
          return { aco: R({ desc: T, etapa: 'ACONDICIONADO', planta: 'PLANTA LIMA' }), solo: R({ desc: 'REGISTRAR EN LA SOLAPA CORRESPONDIENTE', etapa: 'ACONDICIONADO', planta: 'PLANTA LIMA' }),
                   env: R({ desc: T, etapa: 'ENVASE', planta: 'PLANTA LIMA' }), ate: R({ desc: T, etapa: 'ACONDICIONADO', planta: 'PLANTA ATE' }), sin: R({ desc: T }) }; }""")
        ok = (len(r["aco"]) == 1 and "DESCRIPCION:" in r["aco"][0] and "«CONTAR LAS CAJAS DE LOS CUATRO LADOS POR CADA PISO.»" in r["aco"][0]
              and len(r["solo"]) == 1 and "retirar este proceso menor" in r["solo"][0] and not r["env"] and not r["ate"] and not r["sin"])
        return ok, str(r)
    @prueba("LN4 'VERIFICAR QUE EL GRANEL TENGA LA APROBACION DE CONTROL DE CALIDAD O CALIDAD EN OPERACIONES, SEGUN APLIQUE.' y 'FINALMENTE ENTREGAR EL FORMATO DE INSPECCION… A CONTROL DE CALIDAD PARA SU APROBACION EN EL SISTEMA…' son correctos; los demás 'CONTROL DE CALIDAD' se alertan")
    def _():
        textos = [("VERIFICAR QUE EL GRANEL TENGA LA APROBACION DE CONTROL DE CALIDAD O CALIDAD EN OPERACIONES, SEGUN APLIQUE.", False),
                  ("VERIFICAR QUE EL GRANEL TENGA LA APROBACION DE CALIDAD EN OPERACIONES O CONTROL DE CALIDAD, SEGUN APLIQUE.", False),
                  ("VERIFICAR QUE EL GRANEL TENGA LA APROBACION DE CONTROL DE CALIDAD O CONTROL DE PROCESO, SEGUN APLIQUE.", True),
                  ("AVISAR AL CONTROL DE CALIDAD", True), ("AVISAR A CALIDAD EN OPERACIONES", False), ("MUESTRA PARA CONTROL DE CALIDAD (kg):", True),
                  ("FINALMENTE ENTREGAR EL FORMATO DE INSPECCION EN LINEAS DE PRODUCCION (FPRO-250 VIGENTE) A CONTROL DE CALIDAD PARA SU APROBACION EN EL SISTEMA, ASI COMO EL SOBRE TECNICO CON LA DOCUMENTACION AL AREA DE ASEGURAMIENTO DE LA CALIDAD.", False),
                  ("FINALMENTE ENTREGAR EL FORMATO DE INSPECCION EN LINEAS DE PRODUCCION (FPRO-250 VIGENTE) A CONTROL DE CALIDAD PARA SU APROBACION EN EL SISTEMA, ASI COMO EL SOBRE TECNICO CON LA DOCUMENTACION AL AREA DE ASEGURAMIENTO DE LA CALIDAD. AVISAR AL CONTROL DE CALIDAD.", True),
                  ("ESPERAR RESULTADOS DE CONTROL DE CALIDAD PARA CONTINUAR.", True)]
        filas = [{"desc": t, "tipo": "Verificación Check", "dep": f"{1000 + k} ({k + 1})"} for k, (t, _) in enumerate(textos)]
        filas[0]["dep"] = "999 (1)"
        abrir(pg, filas); a = leer_alertas(pg); cerrar_todo(pg)
        obtenido = [f["faltaDes"] for f in a["filas"]]; return obtenido == [x for _, x in textos], str(obtenido)

    @prueba("LN5 Si al paso sin predecesor se le marcó Estado CC, el aviso recuerda que el portal vacía el predecesor al marcar esa casilla")
    def _():
        filas = [{"desc": "FECHA / HORA INICIO :", "tipo": "Notificacion", "dep": "99 (5)"}, {"desc": "EL PERSONAL DE CALIDAD EN OPERACIONES INGRESA A LA SALA", "tipo": "Realizado por", "cc": True},
                 {"desc": "MOLER LA MEZCLA", "tipo": "Realizado por"}]
        abrir(pg, filas); a = leer_alertas(pg); cerrar_todo(pg)
        return (a["filas"][1]["falta"] and "al marcar Estado CC" in a["filas"][1]["aviso"] and a["filas"][2]["falta"] and "Estado CC" not in a["filas"][2]["aviso"]), f"{a['filas'][1]['aviso'][-70:]!r} | {a['filas'][2]['aviso'][-40:]!r}"

    @prueba("LN6 PM OP: si algún paso la tiene marcada, la columna deja de ocultarse y la celda pide DESMARCAR (cuenta en el aviso); sin ninguna marcada sigue oculta")
    def _():
        filas = [{"desc": "FECHA / HORA INICIO :", "tipo": "Notificacion", "dep": "99 (5)"}, {"desc": "MOLER LA MEZCLA", "tipo": "Verificación Check", "dep": "1000 (1)", "pmop": True},
                 {"desc": "TAMIZAR LA MEZCLA", "tipo": "Verificación Check", "dep": "1001 (2)"}]
        LEER = """() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(); const ths = [...d.querySelectorAll('thead th')]; const i = ths.findIndex(x => x.textContent.trim().toUpperCase() === 'PM OP');
          const trs = [...d.querySelectorAll('tbody tr')]; return { visible: i >= 0 && getComputedStyle(ths[i]).display !== 'none', marcadas: trs.map(tr => tr.children[i].classList.contains('rmd-desmarcar')), aviso: (trs[1].children[i].title || ''), cuenta: (d.querySelector('#rmd-filtro-bar .rmd-alerta') || {}).textContent }; }"""
        abrir(pg, filas, pmop=True); a = pg.evaluate(LEER); cerrar_todo(pg)
        filas[1]["pmop"] = False
        abrir(pg, filas, pmop=True); b_ = pg.evaluate(LEER); cerrar_todo(pg)
        ok = a["visible"] and a["marcadas"] == [False, True, False] and "DESMARCAR PM OP" in a["aviso"] and "incoherencia" in (a["cuenta"] or "") and not b_["visible"] and not any(b_["marcadas"])
        return ok, f"marcada={a} | sin marcar={b_}"
    @prueba("LN7 'En minúsculas': la descripción se redacta con mayúscula inicial, tildes, unidades (también 'pH'/'mL' ya escritos así), códigos completos, siglas, áreas con mayúscula y punto final")
    def _():
        casos = [("ADICION DE CLOROCRESOL.-", "Adición de clorocresol."), ("FECHA / HORA INICIO:", "Fecha / hora inicio:"),
                 ("VERIFICAR EN LA ETIQUETA DE LIMPIO (FPRO-201 VIGENTE) LA FECHA DE LIMPIEZA", "Verificar en la etiqueta de limpio (FPRO-201 vigente) la fecha de limpieza."),
                 ("MEDIR 1000ML DE AGUA A 25 °C CON PH 7 EN EL EQUIPO PV1-PHM-09", "Medir 1000 mL de agua a 25 °C con pH 7 en el equipo PV1-PHM-09."),
                 ("NITROGENACION DE LA SOLUCION EN LA 2DA ETAPA. VERIFICAR LA PRESION", "Nitrogenación de la solución en la 2da etapa. Verificar la presión."),
                 ("ESPERAR LA CONFORMIDAD DEL RESULTADO DE pH PARA PROCEDER CON LA FILTRACION DEL PRODUCTO.", "Esperar la conformidad del resultado de pH para proceder con la filtración del producto."),
                 ("EL PERSONAL DE CONTROL DE CALIDAD MUESTREA (100 mL) PARA ANALISIS DE BIOCARGA, SEGUN LO INDICADO EN EL PROCEDIMIENTO PCMB-200 VIGENTE.",
                  "El personal de Control de Calidad muestrea (100 mL) para análisis de biocarga, según lo indicado en el procedimiento PCMB-200 vigente."),
                 ("ELIMINAR LOS PRIMEROS 200 mL DEL FILTRADO SEGUN EL INSTRUCTIVO IPRO-P202 VIGENTE", "Eliminar los primeros 200 mL del filtrado según el instructivo IPRO-P202 vigente."),
                 ("EL PERSONAL DE CALIDAD EN OPERACIONES REALIZA EL MUESTREO SEGUN POE PCPR-202 VIGENTE.", "El personal de Calidad en Operaciones realiza el muestreo según POE PCPR-202 vigente."),
                 ("PROVISTO DE UN AGITADOR ELECTRICO, AGREGAR:", "Provisto de un agitador eléctrico, agregar:")]
        obtenido = [pg.evaluate("(t) => window.__rmdStats.pasoEnMinusculas(t)", t) for t, _ in casos]
        return obtenido == [e for _, e in casos], str([o for o, (_, e) in zip(obtenido, casos) if o != e] or obtenido[-5:])
    @prueba("LN8 Botón 'Aa' en 'Editar Paso' (va con 'Pasar a minúsculas', activa por defecto; ya no es experimental): aparece aunque el texto en MAYÚSCULAS lleve 'pH' o 'mL' (antes no salía), redacta como 'En minúsculas' y recuerda que el portal no deja grabar pasos de RMD autorizados")
    def _():
        texto = "ESPERAR LA CONFORMIDAD DEL RESULTADO DE pH PARA PROCEDER CON LA FILTRACION DEL PRODUCTO."
        detector = pg.evaluate("(ts) => ts.map(t => window.__rmdStats.casiTodoMayus(t))", [texto, "EL PERSONAL DE CONTROL DE CALIDAD MUESTREA (100 mL) PARA ANALISIS", "FECHA / HORA INICIO:", "Esperar la conformidad del resultado de pH.", "Adición de clorocresol."])
        pg.evaluate("""(t) => { const d = document.createElement('div'); d.className = 'sapMDialog sapMDialogOpen'; d.setAttribute('role', 'dialog'); d.id = '__dialogEditar';
          d.innerHTML = `<header><div class="sapMBar"><div class="sapMBarMiddle"><h2 class="sapMTitle">Editar Paso</h2></div></div></header><section class="sapMDialogSection"><div class="sapMDialogScrollCont">
            <label for="taDescPaso">Descripción Paso:</label><div class="sapMInputBase"><textarea id="taDescPaso" rows="3" style="width:600px"></textarea></div></div></section><footer><button>Cancelar</button></footer>`;
          d.querySelector('textarea').value = t; document.getElementById('app').appendChild(d); }""", texto)
        pg.wait_for_timeout(1500)
        hay = pg.evaluate("!!document.querySelector('#__dialogEditar .rmd-aa')")
        if hay: pg.locator("#__dialogEditar .rmd-aa").click(); pg.wait_for_timeout(400)
        valor = pg.evaluate("document.getElementById('taDescPaso').value"); aviso_ = pg.evaluate("[...document.querySelectorAll('.rmd-toast')].map(t => t.textContent).join(' ')")
        pg.evaluate("document.getElementById('__dialogEditar').remove()")
        ok = detector == [True, True, True, False, False] and hay and valor == "Esperar la conformidad del resultado de pH para proceder con la filtración del producto." and "RMDs Autorizados" in aviso_
        return ok, f"detector={detector} botón={hay} {valor!r} aviso={'RMDs Autorizados' in aviso_}"
    @prueba("LN9 Biocarga: un paso mayor que la menciona no alerta 'CONTROL DE CALIDAD' (lo hace Control de Calidad); otro paso sí, y un proceso menor también")
    def _():
        filas = [{"desc": "FECHA / HORA INICIO :", "tipo": "Notificacion", "dep": "99 (5)"},
                 {"desc": "EL PERSONAL DE CONTROL DE CALIDAD MUESTREA (100 mL) PARA ANALISIS DE BIOCARGA, SEGUN LO INDICADO EN EL PROCEDIMIENTO PCMB-200 VIGENTE.", "tipo": "Realizado por", "dep": "1000 (1)"},
                 {"desc": "ESPERAR RESULTADOS DE CONTROL DE CALIDAD PARA CONTINUAR.", "tipo": "Realizado por", "dep": "1001 (2)"}]
        abrir(pg, filas); a = leer_alertas(pg); cerrar_todo(pg)
        pm = pg.evaluate("""() => { const r = (esPM) => window.__rmdStats.reglasDeFila({ esPM, tipo: 'Números', desc: 'MUESTRA DE BIOCARGA PARA CONTROL DE CALIDAD (mL):', chk: {}, dec: '2' }).filter(x => x.col === 'DESCRIPCION').length;
          return [r(true), r(false)]; }""")
        obtenido = [f["faltaDes"] for f in a["filas"]]
        return (obtenido == [False, False, True] and pm == [1, 0]), f"lista={obtenido} proceso menor/paso mayor={pm}"

    @prueba("LN10 Orden de estructuras: con INSUMOS al final se marca solo INSUMOS (y se dice dónde va); un orden igual al de los autorizados no marca nada")
    def _():
        refs = [["PRE", "NOTAS", "EQUIPOS", "INSUMOS", "COND", "PROC", "ESPEC", "FIRMAS"]] * 3 + [["PRE", "NOTAS", "EQUIPOS", "INSUMOS", "PROC", "COND", "FIRMAS"], ["PRE", "EQUIPOS", "INSUMOS", "PROC", "ESPEC", "FIRMAS"]]
        mal = pg.evaluate("([r]) => window.__rmdStats.estructurasFueraDeOrden(['PRE', 'NOTAS', 'EQUIPOS', 'COND', 'PROC', 'ESPEC', 'FIRMAS', 'INSUMOS'], r)", [refs])
        bien = pg.evaluate("([r]) => window.__rmdStats.estructurasFueraDeOrden(['PRE', 'NOTAS', 'EQUIPOS', 'INSUMOS', 'COND', 'PROC', 'ESPEC', 'FIRMAS'], r).fuera", [refs])
        nueva = pg.evaluate("([r]) => window.__rmdStats.estructurasFueraDeOrden(['PRE', 'EQUIPOS', 'INSUMOS', 'OTRA', 'PROC'], r).fuera", [refs])   # una estructura sin referencia no cuenta
        e = mal["esperado"]; i = e.index("INSUMOS")
        return (mal["fuera"] == ["INSUMOS"] and e[i - 1] == "EQUIPOS" and e[i + 1] == "COND" and bien == [] and nueva == []), f"fuera={mal['fuera']} esperado={e} bien={bien} nueva={nueva}"
    @prueba("LN11 La ventana raíz del RMD ('Estructura de RMD') conserva el tamaño del portal: sin las clases de tamaño del script")
    def _():
        pg.evaluate("""() => { const d = document.createElement('div'); d.className = 'sapMDialog sapMDialogOpen'; d.setAttribute('role', 'dialog'); d.id = '__dialogRaiz';
          d.innerHTML = `<header><div class="sapMBar"><div class="sapMBarMiddle"><h2 class="sapMTitle">2202609081 - PRODUCTO DE PRUEBA</h2></div></div></header><section class="sapMDialogSection"><div class="sapMDialogScrollCont">
            <div class="sapMList"><div class="sapMTB"><h2 class="sapMTitle"><span>Estructura de RMD (3)</span></h2></div><table class="sapMListTbl" id="__raiz-listUl"><thead><tr><th>Orden</th><th>Descripción</th><th>Código</th><th>Items</th><th>Repite</th><th>Num.</th><th>Acc.</th></tr></thead>
            <tbody>${['PRECAUCIONES', 'INSUMOS', 'PROCEDIMIENTO'].map((t, k) => `<tr class="sapMLIB sapMListTblRow"><td>${k + 1}</td><td>${t}</td><td>${k + 1}</td><td>3</td><td>Ingresado</td><td>SI</td><td></td></tr>`).join('')}</tbody></table></div></div></section><footer><button>Cerrar</button></footer>`;
          document.getElementById('app').appendChild(d); }""")
        pg.wait_for_timeout(1200)
        clases = pg.evaluate("[...document.getElementById('__dialogRaiz').classList].filter(c => c.startsWith('rmd-'))")
        pasos = abrir(pg, PRECAUCIONES); clasesPasos = pg.evaluate("(id) => [...document.getElementById(id).classList].filter(c => c.startsWith('rmd-'))", pasos)
        pg.evaluate("document.getElementById('__dialogRaiz').remove()"); cerrar_todo(pg)
        return (clases == [] and "rmd-g" in clasesPasos), f"raíz={clases} pasos={clasesPasos}"
    @prueba("LN12 RMD en vivo: se detecta el tramo cambiado (paso agregado con renumeración = su fila entera, número cambiado, minúsculas, contenido quitado) y no una fecha")
    def _():
        r = pg.evaluate("""() => { const V = window.__rmdStats.vivo;
          const doc = (pasos, fecha) => ({ content: [{ text: 'PROCEDIMIENTO' }, { text: 'Impreso ' + (fecha || '01/09/2026 10:00') }, { table: { body: pasos.map((p, i) => ['4.' + (i + 1), p, { text: '' }]) } }, 'FIN'] });
          const base = ['PESAR 10 kg', 'MEZCLAR', 'TAMIZAR', 'ENVASAR'], s = (d) => V.bloquesDoc(d.content).map(b => b.s);
          const t = (a, b) => V.tramoCambiado(s(a), s(b));
          const agregado = t(doc(base), doc(['PESAR 10 kg', 'MEZCLAR', 'PASO NUEVO', 'TAMIZAR', 'ENVASAR']));
          const bl = s(doc(['PESAR 10 kg', 'MEZCLAR', 'PASO NUEVO', 'TAMIZAR', 'ENVASAR']));
          return { agregado, textoAgregado: bl.slice(agregado.desde, agregado.hasta), numero: t(doc(base), doc(['PESAR 12 kg', 'MEZCLAR', 'TAMIZAR', 'ENVASAR'])),
            quitado: t(doc(base), doc(['PESAR 10 kg', 'TAMIZAR', 'ENVASAR'])), soloFecha: t(doc(base), doc(base, '02/09/2026 11:30')), igual: t(doc(base), doc(base)),
            minusculas: t(doc(base), doc(['PESAR 10 kg', 'Mezclar', 'TAMIZAR', 'ENVASAR'])) }; }""")
        ok = (r["agregado"]["tipo"] == "nuevo" and r["textoAgregado"] == ["4.3", "PASO NUEVO"]
              and r["numero"] and r["numero"]["tipo"] == "cambio" and r["quitado"] and r["quitado"]["tipo"] == "borrado"
              and r["soloFecha"] is None and r["igual"] is None and r["minusculas"] and r["minusculas"]["tipo"] == "cambio")
        return ok, json.dumps(r, ensure_ascii=False)[:600]
    @prueba("LN13 Ctrl+K no abre nada (se retiró en la v1.57); saludo según la hora")
    def _():
        abrir(pg, PRECAUCIONES)
        pg.keyboard.press("Control+k"); pg.wait_for_timeout(500)
        a = pg.evaluate("!!document.querySelector('.rmd-paleta-fondo')")
        h = pg.evaluate("[5, 11, 12, 18, 19, 23, 2].map(x => window.__rmdStats.productividad.saludoDelMomento(x))")
        cerrar_todo(pg)
        return (not a and h == ["Buenos días", "Buenos días", "Buenas tardes", "Buenas tardes", "Buenas noches", "Buenas noches", "Buenas noches"]), f"paleta={a} saludos={h}"
    @prueba("LN14 Recetas: la comparación con SAP separa cantidad cambiada, material reemplazado por otra versión ('… x25' → '… x25 H v.1'), nuevo y quitado, y el detalle lo muestra en tabla")
    def _():
        r = pg.evaluate("""() => { const S = window.__rmdStats;
          const rmd = [{ Component: '100', Maktx: 'CJA PRODUCTO x25', CompQty: '0.34', CompUnit: 'MLL' }, { Component: '200', Maktx: 'FOLLETO PRODUCTO', CompQty: '0.34', CompUnit: 'MLL' },
                       { Component: '300', Maktx: 'GRANEL', CompQty: '500', CompUnit: 'kg' }, { Component: '400', Maktx: 'TAPA VIEJA', CompQty: '1', CompUnit: 'UN' }];
          const sap = [{ Component: '110', Maktx: 'CJA PRODUCTO x25 H v.1', CompQty: '0.34', CompUnit: 'MLL' }, { Component: '200', Maktx: 'FOLLETO PRODUCTO', CompQty: '0.34', CompUnit: 'MLL' },
                       { Component: '300', Maktx: 'GRANEL', CompQty: '520', CompUnit: 'kg' }, { Component: '500', Maktx: 'CINTA EMBALAJE', CompQty: '0.5', CompUnit: 'ROL' }];
          const d = S.diferenciasBom(sap, rmd);
          const html = S.detalleRecetaHtml({ receta: 'X / 1', texto: 'PRUEBA', dif: d, sap: 4, rmd: 4, ruta: null, rutaAvisa: false });
          const div = document.createElement('div'); div.innerHTML = html;
          return { tipos: d.map(x => x.tipo + ':' + x.comp + (x.compAntes ? '<' + x.compAntes : '')), filas: div.querySelectorAll('tbody tr').length, delta: (div.querySelector('.rmd-rec-delta') || {}).textContent, reemplazo: (div.querySelector('tr.rmd-rec-reemplazo') || {}).innerText }; }""")
        ok = (r["tipos"] == ["cambia:300", "reemplazo:110<100", "nuevo:500", "quitado:400"] and r["filas"] == 4 and r["delta"] == "(+20)" and "100" in (r["reemplazo"] or "") and "110" in (r["reemplazo"] or ""))
        return ok, json.dumps(r, ensure_ascii=False)

    # ───────── R. Reglas de revisión (v1.34) ─────────
    FILAS_REGLAS = [
        {"desc": "SEGÚN IPRO-P123 Y FPRO-250 VIGENTES", "tipo": "Verificación Check"},
        {"desc": "USAR GUANTES DE CAÑA ALTA", "tipo": "Verificación Check", "dep": "1000 (1)"},
        {"desc": "PESAR LOS INSUMOS", "tipo": "Verificación Check", "dep": "1001 (2)"},
    ]
    MARCAS_JS = """() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(); const ths = [...d.querySelectorAll('thead th')].map(x => x.textContent.trim().toUpperCase()), iDes = ths.indexOf('DESCRIPCIÓN');
      return { filas: [...d.querySelectorAll('tbody tr')].map(tr => ({ texto: tr.children[iDes].textContent, marcas: [...tr.children[iDes].querySelectorAll('mark.rmd-regla')].map(m => ({ t: m.textContent, c: m.className, etq: m.dataset.etq || '', title: m.title })) })),
        barra: (d.querySelector('#rmd-filtro-bar .rmd-alerta') || {}).textContent || '' }; }"""
    @prueba("LN15 Reglas de revisión en una lista: el documento que no está en la lista de vigentes se resalta en rojo con etiqueta y motivo, su advertencia suma en la barra, una regla 'Resaltar' marca sin avisar y el texto de la fila no cambia")
    def _():
        pg.evaluate("""async () => { const R = window.__rmdStats.reglas; await R.listo();
          await R.fijar(R.motor.predeterminadas().concat([{ nombre: 'Guantes', tipo: 'frase', buscar: 'guantes', condicion: 'marcar', accion: 'resaltar', color: 'verde' }]));
          await R.ponerVigentes(['FPRO-250', 'IPRO-P100'], 'lista de prueba.xls'); }""")
        abrir(pg, FILAS_REGLAS); pg.wait_for_timeout(600)
        r = pg.evaluate(MARCAS_JS)
        m0, m1 = r["filas"][0]["marcas"], r["filas"][1]["marcas"]
        ok = (len(m0) == 1 and m0[0]["t"] == "IPRO-P123" and "rmd-c-rojo" in m0[0]["c"] and "aviso" in m0[0]["c"] and m0[0]["etq"] == "no vigente"
              and "no está en la lista de documentos vigentes" in m0[0]["title"] and len(m1) == 1 and m1[0]["t"] == "GUANTES" and "rmd-c-verde" in m1[0]["c"] and "aviso" not in m1[0]["c"]
              and not r["filas"][2]["marcas"] and r["filas"][0]["texto"] == FILAS_REGLAS[0]["desc"] and "1 aviso de reglas" in r["barra"])
        return ok, json.dumps(r, ensure_ascii=False)[:900]
    @prueba("LN16 Reglas: al apagar 'Reglas de revisión' en el panel desaparecen los resaltados (y la advertencia de la barra); al encenderla vuelven")
    def _():
        pg.evaluate("window.__rmdStats.panel.abrir(true)"); pg.wait_for_timeout(200)
        pg.locator("#rmd-ui-panel input[data-k=reglasrev]").click(); pg.wait_for_timeout(700)
        apagada = pg.evaluate(MARCAS_JS)
        pg.locator("#rmd-ui-panel input[data-k=reglasrev]").click(); pg.wait_for_timeout(700)
        encendida = pg.evaluate(MARCAS_JS)
        pg.evaluate("document.getElementById('rmd-ui-panel').open = false")
        ok = (all(not f["marcas"] for f in apagada["filas"]) and "aviso de reglas" not in apagada["barra"] and apagada["filas"][0]["texto"] == FILAS_REGLAS[0]["desc"]
              and len(encendida["filas"][0]["marcas"]) == 1 and "1 aviso de reglas" in encendida["barra"])
        return ok, f"apagada={apagada['barra']!r} {[len(f['marcas']) for f in apagada['filas']]} encendida={encendida['barra']!r}"
    @prueba("LN17 Ventana 'Reglas de revisión' (botón del panel): crear una regla con prueba en vivo (la acción pasa sola a 'advertencia' con 'No debe aparecer'), desactivarla, duplicarla, subirla y eliminarla; «Guardar regla» la guarda sin pulsar el Guardar de SAP")
    def _():
        pg.evaluate("document.getElementById('rmd-ui-panel').open = true"); pg.wait_for_timeout(200)
        pg.locator("#rmd-ui-panel .rmd-abrir-reglas").click(); pg.wait_for_timeout(500)
        panel_cerrado = pg.evaluate("!document.getElementById('rmd-ui-panel').open")
        pg.locator(".rmd-reglas .rmd-rg-barra button", has_text="Nueva regla").click(); pg.wait_for_timeout(300)
        pg.locator(".rmd-reglas [data-k=nombre]").fill("Prueba borrador")
        pg.locator(".rmd-reglas [data-k=buscar]").fill("borrador; xxx")
        pg.locator(".rmd-reglas [data-k=condicion]").select_option("noDebe"); pg.wait_for_timeout(150)
        accion = pg.locator(".rmd-reglas [data-k=accion]").input_value()
        pg.locator(".rmd-reglas .rmd-rg-prueba").fill("ESTE PASO ES UN BORRADOR (XXX)"); pg.wait_for_timeout(200)
        prueba_ = pg.evaluate("[...document.querySelectorAll('.rmd-reglas .rmd-rg-res mark')].map(m => m.textContent)")
        aviso_prueba = pg.evaluate("(document.querySelector('.rmd-reglas .rmd-rg-res .rmd-rg-ayuda') || {}).textContent")
        guardados_sap = pg.evaluate("window.__opc.guardados || 0")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Guardar regla").click(); pg.wait_for_timeout(600)
        tras_ctrl_s = pg.evaluate("({ vista: document.querySelector('.rmd-reglas h3').textContent, sap: window.__opc.guardados || 0, nombres: window.__rmdStats.reglas.lista().map(r => r.nombre) })")
        fila = lambda nombre: pg.locator(".rmd-rg-fila").filter(has=pg.locator("b", has_text=re.compile("^" + re.escape(nombre) + "$")))
        fila("Prueba borrador").locator(".rmd-switch").click(); pg.wait_for_timeout(400)
        inactiva = pg.evaluate("window.__rmdStats.reglas.lista().find(r => r.nombre === 'Prueba borrador').activa === false")
        fila("Prueba borrador").locator("button[data-a=duplicar]").click(); pg.wait_for_timeout(400)
        fila("Prueba borrador (copia)").locator("button[data-a=subir]").click(); pg.wait_for_timeout(400)
        orden = pg.evaluate("window.__rmdStats.reglas.lista().map(r => r.nombre)")
        fila("Prueba borrador (copia)").locator("button[data-a=eliminar]").click(); pg.wait_for_timeout(300)
        pg.locator(".rmd-modal-aviso button", has_text="Eliminar").click(); pg.wait_for_timeout(400)
        final = pg.evaluate("window.__rmdStats.reglas.lista().map(r => r.nombre)")
        g = pg.evaluate("window.__rmdStats.reglas.guardados()")
        ok = (panel_cerrado and accion == "advertencia" and prueba_ == ["BORRADOR", "XXX"] and "aviso" in (aviso_prueba or "") and tras_ctrl_s["vista"] == "Reglas de revisión" and tras_ctrl_s["sap"] == guardados_sap
              and "Prueba borrador" in tras_ctrl_s["nombres"] and inactiva and orden.index("Prueba borrador (copia)") == orden.index("Prueba borrador") - 1
              and "Prueba borrador (copia)" not in final and "Prueba borrador" in final and "Prueba borrador" in (g["ls"] or "") and isinstance(g["db"], dict) and any(r["nombre"] == "Prueba borrador" for r in g["db"]["reglas"]))
        return ok, json.dumps({"accion": accion, "prueba": prueba_, "aviso": aviso_prueba, "ctrlS": tras_ctrl_s, "orden": orden, "final": final}, ensure_ascii=False)[:900]
    @prueba("LN18 Exportar configuración descarga un .json (reglas + lista); Importar (reemplazar) lo recupera; la lista de vigentes se carga desde un CSV con vista previa y se busca un código; todo sigue al recargar la página")
    def _():
        import tempfile
        tmp = tempfile.mkdtemp()
        with pg.expect_download() as dl:
            pg.locator(".rmd-reglas .rmd-rg-barra button", has_text="Exportar configuración").click()
        ruta_json = os.path.join(tmp, dl.value.suggested_filename); dl.value.save_as(ruta_json)
        exportado = json.load(open(ruta_json, encoding="utf-8"))
        antes = pg.evaluate("window.__rmdStats.reglas.lista().map(r => r.nombre)")
        pg.evaluate("window.__rmdStats.reglas.fijar([])"); pg.wait_for_timeout(300)
        with pg.expect_file_chooser() as fc:
            pg.locator(".rmd-reglas .rmd-rg-barra button", has_text="Importar configuración").click()
        fc.value.set_files(ruta_json); pg.wait_for_timeout(600)
        vista_imp = pg.evaluate("document.querySelector('.rmd-reglas .rmd-modal-cuerpo').innerText")
        pg.locator(".rmd-reglas input[name=rmd-rg-modo][value=reemplazar]").check()
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Importar").click(); pg.wait_for_timeout(600)
        despues = pg.evaluate("window.__rmdStats.reglas.lista().map(r => r.nombre)")
        csv = os.path.join(tmp, "vigentes prueba.csv")
        open(csv, "w", encoding="utf-8").write("Código;Título;Estado\nFPRO-250;INSPECCIÓN EN LÍNEAS;Aprobado\nIPRO-P123;LIMPIEZA DE SALAS;Revisión\nPOL-CAL-001;POLÍTICA;Aprobado\n")
        pg.locator(".rmd-reglas .rmd-rg-tabs button[data-p=vigentes]").click(); pg.wait_for_timeout(300)
        with pg.expect_file_chooser() as fc2:
            pg.locator(".rmd-reglas .rmd-rg-barra button[data-a=cargar]").click()
        fc2.value.set_files(csv); pg.wait_for_timeout(600)
        previa = pg.evaluate("document.querySelector('.rmd-reglas .rmd-modal-cuerpo').innerText")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Usar esta lista").click(); pg.wait_for_timeout(600)
        vig = pg.evaluate("window.__rmdStats.reglas.vigentes()")
        pg.locator(".rmd-reglas .rmd-rg-q").fill("IPRO-P999"); pg.wait_for_timeout(200)
        no_esta = pg.evaluate("(document.querySelector('.rmd-reglas .rmd-rg-vig-res') || {}).innerText || ''")
        pg.locator(".rmd-reglas .rmd-rg-q").fill("limpieza"); pg.wait_for_timeout(200)
        por_titulo = pg.evaluate("[...document.querySelectorAll('.rmd-reglas .rmd-rg-vig-res tbody tr')].map(t => t.children[0].textContent)")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Cerrar").click(); pg.wait_for_timeout(300)
        cerrar_todo(pg)
        # recargar la página: las reglas y la lista siguen (localStorage + IndexedDB)
        pg.reload(); pg.evaluate(src); pg.wait_for_timeout(1500)
        tras = pg.evaluate("async () => { const R = window.__rmdStats.reglas; await R.listo(); return { reglas: R.lista().map(r => r.nombre), vig: R.vigentes() }; }")
        ok = (exportado.get("app") == "rmd-ui-mejoras" and len(exportado["reglas"]) == len(antes) and exportado["vigentes"]["n"] == 2 and "regla(s)" in vista_imp
              and despues == antes and "3 documentos" in previa and vig and vig["n"] == 3 and vig["archivo"] == "vigentes prueba.csv"
              and "IPRO-P999 no está en la lista" in no_esta and por_titulo == ["IPRO-P123"] and tras["reglas"] == antes and tras["vig"] and tras["vig"]["n"] == 3)
        return ok, json.dumps({"exportado": [len(exportado["reglas"]), exportado.get("vigentes", {}).get("n")], "antes": antes, "despues": despues, "previa": previa[:160], "vig": vig, "noEsta": no_esta[:80], "porTitulo": por_titulo, "tras": tras}, ensure_ascii=False)[:1200]

    @prueba("LN19 Equipos calificados (v1.35): la pestaña carga la lista (vista previa con estados y cuántos sin calificación), aplica los estados que cuentan como calificados y 'Restablecer' la quita; al soltar un archivo se reconoce solo")
    def _():
        import tempfile
        tmp = tempfile.mkdtemp()
        csv = os.path.join(tmp, "calificados prueba.csv")
        open(csv, "w", encoding="utf-8").write("DEPARTAMENTO: GARANTÍA DE LA CALIDAD\n\nCODIGO MIF;CÓDIGO SAP;DESCRIPCIÓN;TIPO EQUIPO;(OQ) - ESTADO DE CALIFICACION:;(PQ) - ESTADO DE CALIFICACION:;ESTADO GENERAL\n"
                                                "PL1-PV1-E025;10000312;AUTOCLAVE HOGNER;EQU;CALIFICADO;PROGRAMAR PQ;EN PROCESO\nPL1-PV1-E030;10000234;TANQUE REACTOR;EQU;CALIFICADO;CALIFICADO;CALIFICADO\n"
                                                "PL1-CPE-SL01;;SALA DE PESADAS;SAL;CALIFICADO;CALIFICADO;CALIFICADO\nPL1-CPE-SL01;;SALA DE PESADAS;HVAC;PENDIENTE;PENDIENTE;PENDIENTE\n")
        pg.evaluate("window.__rmdStats.reglas.abrir('calificados')"); pg.wait_for_timeout(500)
        vacia = pg.evaluate("({ pestana: document.querySelector('.rmd-reglas .rmd-rg-tabs button.activa').dataset.p, restablecer: document.querySelector('.rmd-reglas [data-a=restablecer-calif]').disabled, todo: [...document.querySelectorAll('.rmd-reglas .rmd-modal-pie button')].map(b => b.textContent) })")
        with pg.expect_file_chooser() as fc:
            pg.locator(".rmd-reglas .rmd-rg-barra button[data-a=cargar-calif]").click()
        fc.value.set_files(csv); pg.wait_for_timeout(700)
        previa = pg.evaluate("document.querySelector('.rmd-reglas .rmd-modal-cuerpo').innerText")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Usar esta lista").click(); pg.wait_for_timeout(600)
        cal = pg.evaluate("window.__rmdStats.reglas.calificados()")
        info = pg.evaluate("[window.__rmdStats.reglas.infoEquipo('PL1-PV1-E025'), window.__rmdStats.reglas.infoEquipo('', '000010000234'), window.__rmdStats.reglas.infoEquipo('PL1-CPE-SL01')]")
        regla_ok = pg.evaluate("window.__rmdStats.reglas.compiladas().find(c => c.id === 'pred-sincalificar')")
        pg.locator(".rmd-reglas .rmd-rg-estados-ok").fill("CALIFICADO; NO REQUIERE; EN PROCESO"); pg.locator(".rmd-reglas button[data-a=estados-ok]").click(); pg.wait_for_timeout(500)
        tras_ok = pg.evaluate("[window.__rmdStats.reglas.calificados().estadosOk, window.__rmdStats.reglas.infoEquipo('PL1-PV1-E025').ok]")
        pg.locator(".rmd-reglas .rmd-rg-qcal").fill("PL1-CPE-SL01"); pg.wait_for_timeout(200)
        busca_ = pg.evaluate("(document.querySelector('.rmd-reglas .rmd-rg-cal-res') || {}).innerText || ''")
        pg.locator(".rmd-reglas [data-a=restablecer-calif]").click(); pg.wait_for_timeout(300)
        pg.locator(".rmd-modal-aviso button", has_text="Restablecer").click(); pg.wait_for_timeout(600)
        tras_rest = pg.evaluate("window.__rmdStats.reglas.calificados()")
        # soltar el archivo en la pestaña Reglas: se reconoce como lista de calificados por su columna ESTADO GENERAL
        pg.locator(".rmd-reglas .rmd-rg-tabs button[data-p=reglas]").click(); pg.wait_for_timeout(200)
        b64 = __import__("base64").b64encode(open(csv, "rb").read()).decode()
        pg.evaluate("""(b64) => { const bin = atob(b64), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
          const dt = new DataTransfer(); dt.items.add(new File([u8], 'soltado.csv', { type: 'text/csv' })); const fondo = document.querySelector('.rmd-reglas-fondo');
          fondo.dispatchEvent(new DragEvent('dragover', { dataTransfer: dt, bubbles: true, cancelable: true })); fondo.dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true, cancelable: true })); }""", b64)
        pg.wait_for_timeout(800)
        soltado = pg.evaluate("document.querySelector('.rmd-reglas h3').textContent")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Cancelar").click(); pg.wait_for_timeout(300)
        ok = (vacia["pestana"] == "calificados" and vacia["restablecer"] and "Restablecer todo…" in vacia["todo"] and "4 filas de equipos" in previa and "EN PROCESO" in previa
              and cal and cal["n"] == 4 and cal["codigos"] == 3 and info[0]["ok"] is False and info[0]["estado"] == "EN PROCESO" and info[1]["ok"] is True and info[2]["ok"] is False and "HVAC: PENDIENTE" in info[2]["detalle"]
              and regla_ok["ok"] and tras_ok[1] is True and "sin calificación" in busca_ and tras_rest is None and soltado == "Cargar la lista de equipos calificados")
        return ok, json.dumps({"vacia": vacia, "previa": previa[:220], "cal": cal, "info": info, "regla": regla_ok, "trasOk": tras_ok, "busca": busca_[:120], "trasRest": tras_rest, "soltado": soltado}, ensure_ascii=False)[:1500]
    @prueba("LN20 'Restablecer esta regla' devuelve una predeterminada a su configuración (en el formulario, se guarda con Guardar) y 'Restablecer todo' deja solo las predeterminadas y sin listas")
    def _():
        pg.evaluate("""async () => { const R = window.__rmdStats.reglas; await R.fijar(R.motor.predeterminadas().map(r => r.predeterminada === 'novigente' ? { ...r, color: 'azul', etiqueta: 'OJO' } : r).concat([{ nombre: 'Mía', buscar: 'x' }]));
          await R.ponerVigentes(['FPRO-250']); await R.ponerCalificados([['PL1-PV1-E025', '10000312', 'AUTOCLAVE', 'EN PROCESO']]); }""")
        pg.locator(".rmd-reglas .rmd-rg-tabs button[data-p=reglas]").click(); pg.wait_for_timeout(300)
        fila = pg.locator(".rmd-rg-fila").filter(has=pg.locator("b", has_text=re.compile("^Documento no vigente$")))
        fila.locator(".rmd-rg-info").click(); pg.wait_for_timeout(300)
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Restablecer esta regla").click(); pg.wait_for_timeout(300)
        form = pg.evaluate("({ etq: document.querySelector('.rmd-reglas [data-k=etiqueta]').value, color: (document.querySelector('.rmd-reglas input[name=rmd-rg-color]:checked') || {}).value })")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Guardar regla").click(); pg.wait_for_timeout(500)
        nv = pg.evaluate("window.__rmdStats.reglas.lista().find(r => r.predeterminada === 'novigente')")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Restablecer todo").click(); pg.wait_for_timeout(300)
        pg.locator(".rmd-modal-aviso button", has_text="Restablecer todo").click(); pg.wait_for_timeout(700)
        fin = pg.evaluate("({ reglas: window.__rmdStats.reglas.lista().map(r => r.nombre), vig: window.__rmdStats.reglas.vigentes(), cal: window.__rmdStats.reglas.calificados() })")
        pg.locator(".rmd-reglas .rmd-modal-pie button", has_text="Cerrar").click(); pg.wait_for_timeout(300)
        ok = (form == {"etq": "no vigente", "color": "rojo"} and nv["color"] == "rojo" and nv["etiqueta"] == "no vigente" and "Mía" not in fin["reglas"] and len(fin["reglas"]) == 5 and fin["vig"] is None and fin["cal"] is None)
        return ok, json.dumps({"form": form, "nv": [nv["color"], nv["etiqueta"]], "fin": fin}, ensure_ascii=False)
    # ── v1.37: cambios de recetas en SAP ──
    HALLAZGOS_JS = """() => { const F = (y, m, d) => new Date(Date.UTC(y, m, d)), dif = (tipo, comp, desc, ahora, antes, fecha, cambio) => ({ tipo, comp, desc, ahora, antes, fecha, cambio, texto: tipo + comp });
      const h = (o) => ({ mdRecetaId: 'R' + o.cod + o.rec, mdId: 'M' + o.cod, codigo: o.cod, version: o.v, estado: o.estado, linaje: o.cod, descripcion: o.desc, etapa: 'ENVASE', area: 'SOL', planta: 'PLANTA ATE',
        receta: o.rec + ' / 1101', matnr: o.rec, verid: '1101', texto: 'RECETA ' + o.rec, sap: 9, rmd: 7, dif: o.dif || [], ruta: o.ruta || null, rutaAvisa: !!o.ruta, ultima: null, tipos: [(o.dif || []).length && 'lista', o.ruta && 'ruta'].filter(Boolean),
        fechaSap: o.fecha || null, huella: o.hu, detectado: o.det });
      return [
        h({ cod: '2202600001', v: 2, estado: 'Ingresado', desc: 'PRODUCTO UNO 500 mg TAB', rec: '6000000400', hu: 'a1', det: Date.UTC(2026, 8, 29, 15, 32), fecha: F(2026, 7, 17),
            dif: [dif('nuevo', '1100011265', 'CINTA EMB C/LOGO 48mm', { q: 0.5, u: 'ROL' }, null, F(2026, 7, 17), '500000002071'), dif('cambia', '1100002760', 'ETIQUETA ROL', { q: 2, u: 'ROL' }, { q: 1, u: 'ROL' }, F(2026, 7, 10), '500000002001')] }),
        h({ cod: '2202600002', v: 4, estado: 'Autorizado', desc: 'PRODUCTO DOS 10 mL INY', rec: '6000003774', hu: 'b1', det: Date.UTC(2026, 8, 29, 16, 5),
            ruta: { existe: true, cambios: [{ campo: 'Puesto de trabajo (línea)', asociada: 'AAPVAC01', sap: 'AAPVAC02', anterior: null, clave: 'Mdv01', avisa: true }], anteriorVersion: null, puestosRuta: [], entran: [], salen: [], faltan: [] } }),
        h({ cod: '2202600003', v: 1, estado: 'Ingresado', desc: 'PRODUCTO TRES SUS', rec: '6000005791', hu: 'c1', det: Date.UTC(2026, 8, 28, 20, 0), fecha: F(2026, 8, 14),
            dif: [dif('quitado', '1100009999', 'FRASCO 120 mL', null, { q: 1, u: 'UN' }, null, null)], ruta: { existe: false, cambios: [], anteriorVersion: null, puestosRuta: [], entran: [], salen: [], faltan: [] } }),
        h({ cod: '2202600003', v: 1, estado: 'Ingresado', desc: 'PRODUCTO TRES SUS', rec: '6000005835', hu: 'c2', det: Date.UTC(2026, 8, 28, 20, 0), fecha: F(2026, 8, 14),
            dif: [dif('reemplazo', '1100012482', 'FOLLETO H v.1', { q: 0.34, u: 'MLL' }, { q: 0.34, u: 'MLL' }, F(2026, 8, 14), '500000002100')] }),
      ]; }"""
    @prueba("LN21 Cambios de recetas en SAP (v1.37; sin hoja de ruta desde v1.121.0): la ventana agrupa por RMD (una fila por RMD aunque tenga varias recetas), cuenta por estado y por tipo, filtra, busca por componente, despliega el detalle con la fecha del cambio en SAP y marca lo ya observado")
    def _():
        res = {}
        pg.evaluate("async (js) => { const S = window.__rmdStats.recetasSap; window.__resp = await S.respaldo(); await S.poner(eval('(' + js + ')')(), { ing: Date.now(), aut: Date.now() }); }", HALLAZGOS_JS)
        res["grupos"] = pg.evaluate("window.__rmdStats.recetasSap.grupos().map(g => [g.codigo, g.estado, [...g.tipos].sort().join('+'), g.recetas.length])")
        pg.evaluate("window.__rmdStats.recetasSap.abrir()"); pg.wait_for_selector(".rmd-cr .rmd-cr-t tbody tr.rmd-cr-fila", timeout=5000); pg.wait_for_timeout(300)
        leer = lambda: pg.evaluate("({ filas: [...document.querySelectorAll('.rmd-cr .rmd-cr-fila')].map(r => r.dataset.md), chips: [...document.querySelectorAll('.rmd-cr-chips button')].map(b => b.textContent.replace(/\\s+/g, ' ').trim()) })")
        res["inicio"] = leer()
        pg.locator(".rmd-cr-chips button[data-f=Autorizado]").click(); pg.wait_for_timeout(200); res["autorizados"] = leer()["filas"]
        res["ruta"] = pg.evaluate("document.querySelectorAll('.rmd-cr-chips button[data-f=ruta]').length")   # v1.121.0: sin revisión de la hoja de ruta
        pg.locator(".rmd-cr-chips button[data-f=todos]").click(); pg.locator(".rmd-cr-buscar").fill("cinta"); pg.wait_for_timeout(250); res["buscar"] = leer()["filas"]
        pg.locator(".rmd-cr-buscar").fill(""); pg.wait_for_timeout(200)
        pg.locator(".rmd-cr-fila[data-md=M2202600001] button[data-a=ver]").click(); pg.wait_for_timeout(250)
        res["detalle"] = pg.evaluate("(() => { const d = document.querySelector('.rmd-cr-detalle'); return d && { cab: [...d.querySelectorAll('thead th')].map(x => x.textContent).slice(-1)[0], fechas: (d.innerText.match(/\\d{2}\\/\\d{2}\\/\\d{4}/g) || []).slice(0, 4), tieneAsociada: /Asociada a este RMD/.test(d.innerText) }; })()")
        # marcar uno como ya observado: aparece ✓, no se puede seleccionar y «seleccionar todos» no lo toma
        pg.evaluate("async () => { const S = window.__rmdStats.recetasSap, d = await S.datos(), g = S.grupos().find(x => x.codigo === '2202600001'); d.obs[g.mdId + '|' + g.huella] = { t: Date.now(), linea: '20260929CJ Actualización de Lista de Materiales' }; S.estado.ver++; }")
        pg.locator(".rmd-cr-chips button[data-f=Ingresado]").click(); pg.wait_for_timeout(250)
        res["observado"] = pg.evaluate("(() => { const f = document.querySelector('.rmd-cr-fila[data-md=M2202600001]'); return { texto: f.querySelector('.rmd-cr-obs').textContent.trim(), bloqueada: f.querySelector('input[data-a=sel]').disabled }; })()")
        pg.locator(".rmd-cr-t th input[data-a=todas]").check(); pg.wait_for_timeout(250)
        res["seleccion"] = pg.evaluate("({ marcadas: [...document.querySelectorAll('.rmd-cr-t td input[data-a=sel]:checked')].map(i => i.closest('tr').dataset.md) })")
        # borrar lo guardado (con confirmación)
        pg.locator(".rmd-cr .rmd-modal-pie button", has_text="Borrar lo guardado").click(); pg.wait_for_timeout(300)
        pg.locator(".rmd-modal-aviso button", has_text="Borrar").click(); pg.wait_for_timeout(700)
        res["tras_borrar"] = pg.evaluate("({ grupos: window.__rmdStats.recetasSap.grupos().length, texto: (document.querySelector('.rmd-cr-tabla') || {}).innerText })")
        pg.locator(".rmd-cr .rmd-modal-pie button", has_text="Cerrar").click(); pg.wait_for_timeout(300)
        pg.evaluate("async () => { await window.__rmdStats.recetasSap.restaurar(window.__resp); }")
        i = res["inicio"]
        # v1.121.0: lo guardado de la hoja de ruta se ignora (2202600002 solo tenía hoja de ruta: sale; 2202600003 queda solo con la lista)
        ok = (res["grupos"] == [["2202600003", "Ingresado", "lista", 2], ["2202600001", "Ingresado", "lista", 1]]   # (por fecha en SAP: la más reciente primero)
              and i["chips"] == ["Todos 2", "Ingresados 2", "Autorizados 0", "Lista de materiales 2"] and len(i["filas"]) == 2
              and res["autorizados"] == [] and res["ruta"] == 0 and res["buscar"] == ["M2202600001"]
              and res["detalle"] and res["detalle"]["cab"] == "Cambio en SAP" and "17/08/2026" in res["detalle"]["fechas"] and not res["detalle"]["tieneAsociada"]
              and res["observado"]["texto"].startswith("✓") and res["observado"]["bloqueada"] and res["seleccion"]["marcadas"] == ["M2202600003"]
              and res["tras_borrar"]["grupos"] == 0 and "Pulsa" in res["tras_borrar"]["texto"])
        return ok, json.dumps(res, ensure_ascii=False, default=str)[:1500]
    @prueba("LN22 Revisión de recetas frente a SAP (v1.37, con lecturas de mentira): detecta componentes nuevos, con otra cantidad, quitados y reemplazados con su fecha; ya no avisa puesto de trabajo ni hoja de ruta (v1.121.0); no avisa lo que coincide ni lo que no se pudo leer; la huella cambia con lo que cambia")
    def _():
        r = pg.evaluate("""() => { const S = window.__rmdStats.recetasSap;
          const md = (id, cod, est) => [id, { mdId: id, codigo: cod, version: 3, estado: est, linaje: cod, descripcion: 'PRODUCTO ' + cod, etapa: 'ENVASE', area: 'SOL', planta: 'PLANTA ATE' }];
          const porMd = new Map([md('m1', '2202600011', 'Ingresado'), md('m2', '2202600012', 'Autorizado'), md('m3', '2202600013', 'Ingresado'), md('m4', '2202600014', 'Ingresado'), md('m5', '2202600015', 'Ingresado')]);
          const rc = (matnr, o = {}) => ({ Matnr: matnr, Werks: '1020', Verid: '1101', Stlal: '01', Mdv01: 'AAPVAC01', Plnnr: '304', Alnal: '4', Text1: 'RECETA ' + matnr, ...o });
          const recs = [{ mdRecetaId: 'r1', mdId_mdId: 'm1', recetaId: rc('600001') }, { mdRecetaId: 'r2', mdId_mdId: 'm2', recetaId: rc('600002') }, { mdRecetaId: 'r3', mdId_mdId: 'm3', recetaId: rc('600003') },
            { mdRecetaId: 'r4', mdId_mdId: 'm4', recetaId: rc('600004') }, { mdRecetaId: 'r5', mdId_mdId: 'm5', recetaId: rc('600005') }];
          const copias = { r1: [['C1', '2', 'KG', 'UNO'], ['C2', '5', 'L', 'DOS'], ['C3', '1', 'UN', 'TRES ROL v.1']], r2: [['C1', '2', 'KG', 'UNO']], r3: [['C1', '2', 'KG', 'UNO']], r4: [], r5: [['C1', '2', 'KG', 'UNO']] };
          const sap = (c) => ({ Component: c[0], CompQty: c[1], CompUnit: c[2], Maktx: c[3], ValidFrom: c[4] || '28.12.2022', ChangeNo: c[5] || '' });
          const bom = new Map([['600001|1020|1', [sap(['C1', '3', 'KG', 'UNO', '17.08.2026', '500000002071']), sap(['C3', '1', 'UN', 'TRES ROL H v.1', '17.08.2026', '500000002071']), sap(['C9', '4', 'UN', 'NUEVO', '02.09.2026', '500000002150'])]],
            ['600002|1020|1', [sap(['C1', '2', 'KG', 'UNO'])]], ['600003|1020|1', [sap(['C1', '2', 'KG', 'UNO'])]], ['600004|1020|1', [sap(['C1', '2', 'KG', 'UNO'])]], ['600005|1020|1', null]]);
          const v = (matnr, o = {}) => [matnr + '|1020|1101', { Matnr: matnr, Werks: '1020', Verid: '1101', Mdv01: 'AAPVAC01', Plnnr: '304', Alnal: '4', Stlal: '1', ...o }];
          const versiones = new Map([v('600001'), v('600002', { Mdv01: 'AAPVAC09' }), v('600004'), v('600005')]);   // 600003: la versión ya no existe
          const verOk = new Set(['600001|1020', '600002|1020', '600003|1020', '600004|1020', '600005|1020']);
          const h = S.comparar(recs, porMd, copias, bom, versiones, verOk), por = Object.fromEntries(h.map(x => [x.mdRecetaId, x]));
          const h2 = S.comparar(recs, porMd, { ...copias, r1: [...copias.r1, ['C7', '1', 'UN', 'OTRO']] }, bom, versiones, verOk);
          return { cuantos: h.map(x => x.mdRecetaId), r1: por.r1.dif.map(d => d.tipo + ':' + d.comp).sort(), r1tipos: por.r1.tipos, r1fecha: por.r1.fechaSap.toISOString().slice(0, 10), r1cambio: por.r1.dif.map(d => d.cambio).filter(Boolean).sort(),
            r2: !!por.r2, r3: !!por.r3, r4: !!por.r4, r5: !!por.r5,
            huellaIgual: S.comparar(recs, porMd, copias, bom, versiones, verOk).find(x => x.mdRecetaId === 'r1').huella === por.r1.huella, huellaDistinta: h2.find(x => x.mdRecetaId === 'r1').huella !== por.r1.huella }; }""")
        # v1.121.0: sin revisión de la hoja de ruta: r2 (otro puesto) y r3 (versión de fabricación que ya no existe) no se avisan
        ok = (r["cuantos"] == ["r1"] and r["r1"] == ["cambia:C1", "nuevo:C9", "quitado:C2"] and r["r1tipos"] == ["lista"]   # (C3 solo cambió de descripción: no es una diferencia)
              and r["r1fecha"] == "2026-09-02" and r["r1cambio"] == ["500000002071", "500000002150"] and not r["r2"] and not r["r3"]
              and not r["r4"] and not r["r5"] and r["huellaIgual"] and r["huellaDistinta"])
        return ok, json.dumps(r, ensure_ascii=False, default=str)
    @prueba("LN22b Texto de la lista de materiales (v1.67, lecturas de mentira): si el texto que el PDF imprime bajo los insumos (TextoCab) cambió en SAP, avisa dentro de «Lista de materiales» con el texto del RMD y el de SAP (detalle, resumen y Excel); no avisa por espacios ni por signos de puntuación sueltos (sí por números: 8.0 → 80) ni si no se leyó el texto; Acondicionado y Envase no se consideran")
    def _():
        r = pg.evaluate("""async () => { const S = window.__rmdStats.recetasSap;
          const md = (id, cod) => [id, { mdId: id, codigo: cod, version: 5, estado: 'Ingresado', linaje: cod, descripcion: 'PRODUCTO ' + cod, etapa: 'FABRICACION', area: 'OFT', planta: 'PLANTA ATE' }];
          const porMd = new Map([md('m6', '2202600016'), md('m7', '2202600017'), md('m8', '2202600018'), md('m9', '2202600019')]);
          const rc = (matnr, o = {}) => ({ Matnr: matnr, Werks: '1020', Verid: '1001', Stlal: '1', Mdv01: 'FSOFFA01', Plnnr: '842', Alnal: '1', Text1: 'RECETA ' + matnr, ...o });
          const recs = [{ mdRecetaId: 'r6', mdId_mdId: 'm6', recetaId: rc('700006', { TextoCab: 'CLORURO DE ZINC: Higroscópico.' }) }, { mdRecetaId: 'r7', mdId_mdId: 'm7', recetaId: rc('700007', { TextoCab: 'Proteger  de la humedad. ' }) },
            { mdRecetaId: 'r8', mdId_mdId: 'm8', recetaId: rc('700008') }, { mdRecetaId: 'r9', mdId_mdId: 'm9', recetaId: rc('700009', { TextoCab: null }) }];
          const copia = [['C1', '2', 'KG', 'UNO']], copias = { r6: copia, r7: copia, r8: copia, r9: copia }, sap1 = [{ Component: 'C1', CompQty: '2', CompUnit: 'KG', Maktx: 'UNO', ValidFrom: '30.01.2023', ChangeNo: '' }];
          const bom = new Map(['700006', '700007', '700008', '700009'].map((m) => [m + '|1020|1', sap1]));
          const v = (matnr, t) => [matnr + '|1020|1001', { Matnr: matnr, Werks: '1020', Verid: '1001', Mdv01: 'FSOFFA01', Plnnr: '842', Alnal: '1', Stlal: '1', TextoCab: t }];
          const nuevo = ' CLORURO DE ZINC: Higroscópico.  Proteger de la humedad. Dispensar el mismo día de la fabricación.';
          const versiones = new Map([v('700006', nuevo), v('700007', ' Proteger de la humedad'), v('700008', 'OTRO TEXTO'), v('700009', 'Nota nueva')]);
          const verOk = new Set(['700006|1020', '700007|1020', '700008|1020', '700009|1020']);
          const dec = (a, b) => !!S.comparar([{ mdRecetaId: 'rx', mdId_mdId: 'm6', recetaId: rc('700006', { TextoCab: a }) }], porMd, { rx: copia }, bom, new Map([v('700006', b)]), verOk).length;
          const conEtapa = (et) => S.comparar([{ mdRecetaId: 'ry', mdId_mdId: 'm6', recetaId: rc('700006', { TextoCab: 'A' }) }], new Map([['m6', { ...porMd.get('m6'), etapa: et }]]), { ry: copia }, bom, new Map([v('700006', 'B')]), verOk).length;
          const etapas = ['FABRICACION', 'RECUBRIMIENTO', 'ACONDICIONADO', 'ENVASE'].map(conEtapa);
          const signos = [dec('Peso de envasado: 8.0 g', 'Peso de envasado: 8.0 g.'), dec('"ESTADO PERUANO" Peso', '"ESTADO PERUANO" . Peso'), dec('Lote, Fecha', 'Lote Fecha'), dec('Peso 8.0 g', 'Peso 80 g'), dec('1,5 kg', '15 kg'), dec('EAN 13 N° 775', 'EAN 13 N° 776')];
          const h = S.comparar(recs, porMd, copias, bom, versiones, verOk), por = Object.fromEntries(h.map(x => [x.mdRecetaId, x]));
          const otra = S.comparar(recs, porMd, copias, bom, new Map([...versiones, v('700006', nuevo + ' Más.')]), verOk).find(x => x.mdRecetaId === 'r6');
          const det = window.__rmdStats.detalleRecetaHtml(por.r6), caja = document.createElement('div'); caja.innerHTML = det;
          window.__resp = await S.respaldo(); await S.poner(h, { ing: Date.now(), aut: Date.now() });
          const g = S.grupos().find(x => x.codigo === '2202600016');
          const x = await S.excel(); await S.restaurar(window.__resp);
          return { cuantos: h.map(x => x.mdRecetaId), r6: por.r6 && { tipos: por.r6.tipos, dif: por.r6.dif.length, texto: por.r6.textoCab, fecha: por.r6.fechaSap }, r9: por.r9 && por.r9.textoCab,
            huellaDistinta: otra && otra.huella !== por.r6.huella, detalle: caja.innerText.replace(/\\s+/g, ' ').trim(), sinTablaComp: !caja.querySelector('th[title]'), tipoGrupo: g && [...g.tipos], signos, etapas, b64: x.base64 }; }""")
        import base64, io, zipfile
        z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r.pop("b64")))); todo = "".join(z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".xml"))
        r["excel"] = ["Texto de la lista cambiado en SAP" in todo, "Dispensar el mismo día" in todo, "Lista de materiales: cambió el texto de la lista" in todo]
        ok = (r["cuantos"] == ["r6", "r9"] and r["r6"] and r["r6"]["tipos"] == ["lista"] and r["r6"]["dif"] == 0 and r["r6"]["fecha"] is None
              and r["r6"]["texto"] == {"antes": "CLORURO DE ZINC: Higroscópico.", "ahora": "CLORURO DE ZINC: Higroscópico. Proteger de la humedad. Dispensar el mismo día de la fabricación."}
              and r["r9"] == {"antes": "", "ahora": "Nota nueva"} and r["huellaDistinta"] and "Texto de la lista de materiales · cambió en SAP" in r["detalle"] and "Dispensar el mismo día" in r["detalle"]
              and r["sinTablaComp"] and r["tipoGrupo"] == ["lista"] and all(r["excel"]) and r["signos"] == [False, False, False, True, True, True] and r["etapas"] == [1, 1, 0, 0])
        return ok, json.dumps(r, ensure_ascii=False, default=str)[:1500]
    # datos de mentira de dos versiones de un RMD (lo que devuelven las lecturas del servicio) — los usan LN23 y LN25
    TZ_DATOS_JS = """() => { const T = window.__rmdStats.trazabilidad;
      const cat = { estructura: new Map([['E1', 'PROCEDIMIENTO']]), etiqueta: new Map([['T1', 'FABRICACION']]), tipos: new Map(), estados: new Map() };
      const f = (o = {}) => ({ activo: true, fechaRegistro: new Date('2026-09-24T22:20:09Z'), usuarioRegistro: 'NCUELLARL', fechaActualiza: null, usuarioActualiza: null, ...o });
      const paso = (id, cod, orden, o = {}) => f({ mdEstructuraPasoId: id, mdEsEtiquetaId_mdEsEtiquetaId: 'et', estructuraId_estructuraId: 'E1', pasoId: { codigo: cod, descripcion: 'PASO ' + cod }, orden, valorInicial: null, tab: false, tipoDatoId: { contenido: 'Números' }, tipoDatoId_iMaestraId: 432, ...o });
      const dA = { etiquetas: [f({ mdEsEtiquetaId: 'et', estructuraId_estructuraId: 'E1', etiquetaId_etiquetaId: 'T1', orden: 1, conforme: true })],
        pasos: [paso('a1', 100, 1, { valorInicial: '1.0' }), paso('a2', 200, 2), paso('a3', 300, 3), paso('a5', 500, 5)],
        pm: [f({ mdEstructuraPasoInsumoPasoId: 'am1', pasoId_mdEstructuraPasoId: 'a1', pasoHijoId: { codigo: 900, descripcion: 'PM 900' }, orden: 1, cantidadInsumo: '5' }), f({ mdEstructuraPasoInsumoPasoId: 'am3', pasoId_mdEstructuraPasoId: 'a3', pasoHijoId: { codigo: 901, descripcion: 'PM 901' }, orden: 1 })],
        recetas: [f({ mdRecetaId: 'ra', recetaId: { Matnr: '600001', Verid: '1101', Werks: '1020', Text1: 'RECETA UNO' } })],
        insumos: [f({ estructuraRecetaInsumoId: 'ia1', mdRecetaId_mdRecetaId: 'ra', Component: 'C1', ItemNo: '0010', CompQty: '2', CompUnit: 'KG', Maktx: 'UNO' })], espec: [] };
      const dB = { etiquetas: dA.etiquetas,
        pasos: [paso('b1', 100, 1, { valorInicial: 2, tab: true }), paso('b3', 350, 3), paso('b4', 400, 4), paso('b5', 500, 6)],
        pm: [f({ mdEstructuraPasoInsumoPasoId: 'bm1', pasoId_mdEstructuraPasoId: 'b1', pasoHijoId: { codigo: 900, descripcion: 'PM 900' }, orden: 1, cantidadInsumo: '6' }), f({ mdEstructuraPasoInsumoPasoId: 'bm3', pasoId_mdEstructuraPasoId: 'b3', pasoHijoId: { codigo: 901, descripcion: 'PM 901' }, orden: 1 })],
        recetas: dA.recetas,
        insumos: [f({ estructuraRecetaInsumoId: 'ib1', mdRecetaId_mdRecetaId: 'ra', Component: 'C1', ItemNo: '0010', CompQty: '3', CompUnit: 'KG', Maktx: 'UNO' }), f({ estructuraRecetaInsumoId: 'ib2', mdRecetaId_mdRecetaId: 'ra', Component: 'C2', ItemNo: '0020', CompQty: '1', CompUnit: 'UN', Maktx: 'DOS' })], espec: [] };
      const mdA = { mdId: 'mA', codigo: '2202600001', version: 2, descripcion: 'PRODUCTO', observacion: 'linea uno\\nlinea dos', fechaAutorizacion: new Date('2026-09-24T22:20:50Z') };
      const mdB = { mdId: 'mB', codigo: '2202600002', version: 3, descripcion: 'PRODUCTO NUEVO', observacion: 'linea uno\\nlinea tres', fechaAutorizacion: new Date('2026-09-24T22:20:50Z') };
      const A = T.normalizar(mdA, dA, cat), B = T.normalizar(mdB, dB, cat);
      return { T, A, B, cat }; }"""
    @prueba("LN23 Historial de cambios entre versiones (v1.38, datos de mentira): agregados, quitados, modificados y reemplazados (Cambiar paso) por sección; el cambio solo de orden se marca; los procesos menores de un paso agregado o reemplazado no se repiten; observaciones por línea; usuario y fecha de cada fila y «al autorizar»")
    def _():
        r = pg.evaluate(TZ_DATOS_JS.replace("return { T, A, B, cat }; }", """const c = T.comparar(A, B); return { c: c.map(x => [x.seccion, x.tipo, x.campo, x.antes, x.despues, x.soloOrden, x.quien, x.alAutorizar, x.elemento]),
          igual: T.comparar(A, A).length, orden: A.pasos.map(p => p.key).slice(0, 2) }; }"""))
        c = {(x[0], x[1], x[2]): x for x in r["c"]}
        def hay(*k): return k in c
        ok = (not any(x[0] == "Cabecera" for x in r["c"])            # (v1.53: la cabecera ya no se compara)
              and c[("Pasos", "Modificado", "Val. Inicial")][3:5] == ["1", "2"] and c[("Pasos", "Modificado", "Tab")][3:5] == ["No", "Sí"]
              and hay("Pasos", "Reemplazado", "Paso") and "300" in c[("Pasos", "Reemplazado", "Paso")][3] and "350" in c[("Pasos", "Reemplazado", "Paso")][4]
              and hay("Pasos", "Agregado", "Paso") and "Paso 400" in c[("Pasos", "Agregado", "Paso")][8])
        quitado = [x for x in r["c"] if x[0] == "Pasos" and x[1] == "Quitado"]
        orden = [x for x in r["c"] if x[0] == "Pasos" and x[2] == "Orden"]
        pms = [x for x in r["c"] if x[0] == "Procesos menores"]
        ins = [x for x in r["c"] if x[0] == "Insumos"]
        ok = ok and len(quitado) == 1 and "Paso 200" in quitado[0][8]          # el paso 200 desapareció (y no tiene reemplazo)
        ok = ok and len(orden) == 1 and orden[0][5] is True and orden[0][3:5] == ["5", "6"]     # el 500 solo cambió de orden
        ok = ok and [x[1:5] for x in pms] == [["Modificado", "Cantidad insumos", "5", "6"]]      # los PM de los pasos 300→350 (reemplazado) no se repiten
        ok = ok and sorted((x[1], x[2]) for x in ins) == [("Agregado", "Insumo"), ("Modificado", "Cantidad")]
        ok = ok and all(x[6] == "NCUELLARL" and x[7] is True for x in r["c"] if x[0] == "Pasos" and x[1] in ("Modificado", "Agregado", "Reemplazado")) and r["igual"] == 0
        return ok, json.dumps(r, ensure_ascii=False, default=str)[:1800]
    @prueba("LN24 Historial por guardado (v1.38, datos de mentira): el «antes» sale de los guardados anteriores de la misma fila, los guardados parciales se acumulan, los que no cambian nada se distinguen, las líneas de observación se listan, y solo cuentan los guardados de esa fila")
    def _():
        r = pg.evaluate("""() => { const T = window.__rmdStats.trazabilidad, cat = { tipos: new Map([[432, 'Números'], [433, 'Texto']]), estados: new Map([[456, 'Sin iniciar'], [457, 'En proceso']]) }, fmt = T.formato(cat);
          const ev = (min, p, acc = 'UPDATE') => ({ ts: new Date(Date.UTC(2026, 8, 29, 10, min)), accion: acc, p });
          const paso = T.difEventos([ev(0, { usuarioActualiza: 'AA', orden: 1, valorInicial: '1', tab: false, tipoDatoId_iMaestraId: 432, mdEstructuraPasoId: 'x' }), ev(5, { usuarioActualiza: 'BB', orden: 2, mdEstructuraPasoId: 'x' }),
            ev(10, { usuarioActualiza: 'BB', orden: 2, valorInicial: '1', tab: false, tipoDatoId_iMaestraId: 432, mdEstructuraPasoId: 'x' }), ev(15, { usuarioActualiza: 'CC', tab: true, depende: '123', tipoDatoId_iMaestraId: 433, valorInicial: null, mdEstructuraPasoId: 'x' })], fmt);
          const cab = T.difEventos([ev(0, { usuarioActualiza: 'AA', observacion: 'a\\nb', estadoIdProceso_iMaestraId: 456, mdId: 'm' }), ev(9, { usuarioActualiza: 'AA', observacion: 'a\\nb\\nc', estadoIdProceso_iMaestraId: 457, mdId: 'm' }), ev(20, { usuarioActualiza: 'DD', observacion: 'a\\nc', mdId: 'm' })], fmt);
          const filas = [{ timestamp: '2026-09-29T10:30:00Z', eventAction: 'UPDATE', value: JSON.stringify({ mdEstructuraPasoId: 'x', orden: 3 }) }, { timestamp: '2026-09-29T10:10:00Z', eventAction: 'UPDATE', value: JSON.stringify({ mdEstructuraPasoId: 'x', orden: 2 }) },
            { timestamp: '2026-09-29T10:20:00Z', eventAction: 'UPDATE', value: JSON.stringify({ mdEstructuraPasoId: 'otro', dependeMdEstructuraPasoId: 'x', orden: 9 }) }, { timestamp: '2026-09-29T10:10:00Z', eventAction: 'UPDATE', value: JSON.stringify({ mdEstructuraPasoId: 'x', orden: 2 }) }, { timestamp: '', eventAction: 'UPDATE', value: 'no es json' }];
          const parseados = T.parsear(filas, 'mdEstructuraPasoId', 'x');
          return { paso: paso.map(e => [e.usuario, e.primero, e.cambios.map(c => c.campo + ':' + c.antes + '>' + c.despues)]), cab: cab.map(e => [e.usuario, e.cambios.map(c => c.campo + ':' + c.antes + '>' + c.despues)]), parseados: parseados.map(e => e.p.orden) }; }""")
        ok = (r["paso"] == [["AA", True, []], ["BB", False, ["Orden:1>2"]], ["BB", False, []], ["CC", False, ["Tab:No>Sí", "Depende del paso:(no registrado)>123", "Tipo Dato:Números>Texto", "Val. Inicial:1>(vacío)"]]]
              and r["cab"] == [["AA", []], ["AA", ["Observaciones (línea agregada):>c", "Estado del proceso:Sin iniciar>En proceso"]], ["DD", ["Observaciones (línea quitada):b>"]]] and r["parseados"] == [2, 3])
        return ok, json.dumps(r, ensure_ascii=False)
    @prueba("LN25 Excel de la trazabilidad (v1.38, datos de mentira): hojas Historia del producto, Diferencia entre versiones, Historial post autorización, Estados e Información con las mismas cantidades que se ven; la fila «al autorizar» lo dice")
    def _():
        r = pg.evaluate(TZ_DATOS_JS.replace("return { T, A, B, cat }; }", """const c = T.comparar(A, B), h = [{ rotulo: 'PROCEDIMIENTO › FABRICACION › Paso 100', entradas: [{ ts: new Date(), accion: 'UPDATE', usuario: 'JQUISPEP', primero: false, cambios: [{ campo: 'Tab', antes: 'No', despues: 'Sí' }, { campo: 'Orden', antes: '1', despues: '2' }] }, { ts: new Date(), accion: 'UPDATE', usuario: 'JQUISPEP', primero: false, cambios: [] }] }];
          const x = T.excel({ codigo: '2202600002', descripcion: 'PRODUCTO NUEVO', cambios: c, comparacion: 'v2 → v3', historial: h, estados: [['Ingresado', '28/09/2026 03:26:22', 'JQUISPEP']] });
          return x.libro.generar().then(b => { let s = ''; for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000)); return { nombre: x.nombre, cambios: x.cambios, filas: x.filas, n: c.length, b64: btoa(s) }; }); }"""))
        import base64, io, zipfile
        z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r.pop("b64"))))
        hojas = re.findall(r'<sheet name="([^"]+)"', z.read("xl/workbook.xml").decode("utf-8"))
        compartidas = "".join(z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".xml"))
        ok = (hojas == ["Historia del producto", "Diferencia entre versiones", "Historial post autorización", "Estados", "Información"] and r["cambios"] == r["n"] and r["filas"] == 3 and r["nombre"].startswith("Trazabilidad RMD 2202600002 ")
              and "el registro al autorizar" in compartidas and "Guardado sin cambios" in compartidas and "JQUISPEP" in compartidas)
        return ok, f"{r}; hojas={hojas}"
    @prueba("LN25b «Cambió y volvió» (v1.68, guardados de mentira): una fila igual a la versión anterior que se cambió y se devolvió muestra cada cambio con su usuario; una fila vuelta a agregar marca su paso inicial como no registrado; volver a guardar lo mismo no es un cambio; un guardado sin usuario toma el del guardado vecino")
    def _():
        r = pg.evaluate("""() => { const R = window.__rmdStats.tzPost.revEntradas, campos = ['pasoHijoId_pasoId', 'valorInicial', 'valorFinal', 'edit'];
          const base = { pasoHijoId_pasoId: 'P87680', valorInicial: '2', valorFinal: '4', edit: true }, ev = (min, p) => ({ ts: new Date(Date.UTC(2026, 8, 4, 13, min)), p });
          const copia = R([ev(0, { usuarioActualiza: 'ANA', orden: 3 }), ev(1, { usuarioActualiza: 'ANA', valorInicial: '2', valorFinal: '3', edit: true }), ev(9, { usuarioActualiza: 'BETO', valorFinal: '4', edit: true })], base, campos, false);
          const otra = R([ev(1, { usuarioActualiza: 'ANA', valorInicial: '2', valorFinal: '3' }), ev(30, { pasoHijoId_pasoId: 'P87680' }), ev(30, { usuarioActualiza: 'BETO', valorFinal: '4' })], base, campos, true);
          const igual = R([ev(2, { usuarioActualiza: 'ANA', valorInicial: '2.0', valorFinal: '4', edit: true })], base, campos, false);
          const txt = (es) => es.map((y) => y.usuario + ': ' + y.cambios.map((c) => `${c.k} ${c.desconocido ? '?' : c.antes}→${c.despues}`).join(', '));
          return { copia: txt(copia), otra: txt(otra), igual: igual.length }; }""")
        ok = (r["copia"] == ["ANA: valorFinal 4→3", "BETO: valorFinal 3→4"] and r["otra"] == ["ANA: valorFinal 4→3", "BETO: pasoHijoId_pasoId ?→P87680", "BETO: valorFinal 3→4"] and r["igual"] == 0)
        return ok, json.dumps(r, ensure_ascii=False)
    @prueba("LN25c Etiqueta del paso frente a su lista y a la etapa (v1.69): con etiqueta en la lista, la del paso del catálogo debe ser la misma; en una lista sin etiqueta solo avisa si el paso es de la etiqueta de otra etapa (no si es de una etiqueta cualquiera ni de la misma etapa); sin etapa conocida no adivina")
    def _():
        r = pg.evaluate("""() => { const S = window.__rmdStats.etiquetasPaso;
          return [S.choca('FAB', 'FAB', 'FABRICACION', 'FABRICACION'), S.choca('FAB', 'ENV', 'ENVASE', 'FABRICACION'), S.choca('INSP', 'ACO', 'ACONDICIONADO', 'INSPECCIÓN'), S.choca(null, 'FAB', 'FABRICACION', 'ENVASE'),
            S.choca(null, 'FAB', 'FABRICACION', 'FABRICACION'), S.choca(null, 'PRE', 'PREPARACION DEL MATERIAL DE ENVASE', 'FABRICACION'), S.choca(null, 'INSF', 'INSPECCION DE FRASCOS', 'INSPECCIÓN'), S.choca(null, 'ENV', 'ENVASE', ''),
            S.etapa('Inspección de partículas visibles'), S.etapa('ENVASE'), S.etapa('PREPARACION DEL MATERIAL DE ENVASE')]; }""")
        ok = r == [False, True, True, True, False, False, False, False, "INSPECCION", "ENVASE", ""]
        return ok, json.dumps(r, ensure_ascii=False)
    @prueba("LN25d Crear un paso solo para este RMD aplica las validaciones del Grabar del portal (v1.70): rango y decimales obligatorios según el tipo, Clave Modelo en Notificación y lapso no modificable si el paso está en un RMD Autorizado o Suspendido; con los mismos mensajes")
    def _():
        r = pg.evaluate("""() => { const llamadas = [], antes = window.sap;
          window.sap = { ui: { require: () => null }, m: { MessageBox: { Icon: { ERROR: 'ERROR' }, alert: (t, o) => llamadas.push(['alert', t, o && o.title]), warning: (t) => llamadas.push(['warning', t]), error: (t) => llamadas.push(['error', t]) } } };
          try {
            const v = window.__rmdStats.validarComoGrabar, txt = { sMissingPasoRango: 'Debe completar los campos obligatorios para el tipo de dato seleccionado.', txtMessageLapsoNoModif: 'No se puede modificar o eliminar el lapso si ya se encuentra en un RMD Autorizado.' };
            const b = { aConstantes: [{ codigoSap: 'IDTIPODATONOTIFICACION', contenido: '500' }, { codigoSap: 'IDESTRMDAUTORIZADO', contenido: '465' }], getView: () => ({ getModel: () => ({ getResourceBundle: () => ({ getText: (k) => txt[k] || k }) }) }) };
            const lm = (p) => ({ getProperty: (k) => !!p[k] }), sinUso = { bloquean: [], enEste: true }, ing = { estadoIdRmd_iMaestraId: 467 }, aut = { estadoIdRmd_iMaestraId: 465 };
            const dd = (x) => ({ tipoDatoId_iMaestraId: 501, valorInicial: '1', valorFinal: '2', margen: '0', decimales: '1', tipoLapsoId_motivoLapsoId: 'L1', clvModelo: '', ...x });
            const res = [
              v(b, lm({ '/editableEditRango': true }), dd({ margen: '' }), dd({}), sinUso, ing),
              v(b, lm({ '/editableEditDecimales': true }), dd({ decimales: null }), dd({}), sinUso, ing),
              v(b, lm({}), dd({ tipoDatoId_iMaestraId: 500 }), dd({}), sinUso, ing),
              v(b, lm({}), dd({ tipoDatoId_iMaestraId: 500, clvModelo: 'PROCESO' }), dd({}), sinUso, ing),
              v(b, lm({}), dd({ tipoLapsoId_motivoLapsoId: 'L2' }), dd({}), { bloquean: [{ codigo: 'X' }], enEste: false }, ing),
              v(b, lm({}), dd({ tipoLapsoId_motivoLapsoId: 'L2' }), dd({}), sinUso, aut),
              v(b, lm({}), dd({ tipoLapsoId_motivoLapsoId: 'L2' }), dd({}), sinUso, ing),
              v(b, lm({ '/editableEditRango': true }), dd({}), dd({}), sinUso, ing)];
            return { res, llamadas };
          } finally { window.sap = antes; } }""")
        ok = (r["res"] == [False, False, False, True, False, False, True, True] and [x[0] for x in r["llamadas"]] == ["alert", "alert", "warning", "error", "error"]
              and r["llamadas"][0][1].startswith("Debe completar") and r["llamadas"][0][2] == "Error" and r["llamadas"][2][1] == "Debes seleccionar un campo de Clave Modelo." and r["llamadas"][3][1].startswith("No se puede modificar o eliminar el lapso"))
        return ok, json.dumps(r, ensure_ascii=False)[:500]
    @prueba("LN25e Última versión de cada master (v1.72): producto por la descripción; de cada linaje (versión principal, versión anterior o misma descripción/planta/área/etapa) la versión más alta Autorizada, Ingresada o Suspendida; sin solicitudes ni Cancelados; «Reemplazado por» y el Excel con sus 3 hojas (Pendientes, Última versión, Por producto)")
    def _():
        r = pg.evaluate("""async () => { const U = window.__rmdStats.ultimaVersion, e = (c) => ({ contenido: c });
          const md = (o) => ({ mdId: 'id' + o.codigo, codigo: o.codigo, version: o.v, estadoIdRmd: e(o.e), descripcion: o.d || 'RAQUIFEROL D3 CB 100 000 UI CAP BLANDA-14.000 kg', nivelTxt: o.n || 'FABRICACION', sucursalId_iMaestraId: 68, sucursalId: { contenido: 'PLANTA LIMA' },
            areaRmdTxt: 'CAPSULAS BLANDAS', codigoversionprincipal: o.p || '', mdIdVersionAnt: o.a || null, codDefectoReceta: o.mat || '', observacion: o.obs || '', fechaRegistro: new Date(2026, 0, o.v), fechaActualiza: new Date(2026, 1, o.v) });
          const mds = [md({ codigo: '100', v: 1, e: 'Suspendido', obs: 'linea 1' }), md({ codigo: '101', v: 2, e: 'Autorizado', p: '100' }), md({ codigo: '102', v: 3, e: 'Ingresado', a: 'id101', obs: 'linea 1\\nPENDIENTE CC 26-300' }), md({ codigo: '103', v: 4, e: 'Solicitado', p: '100' }),
            md({ codigo: '200', v: 1, e: 'Autorizado', d: 'DEXTROSA 5% INY PEBD 1000mL CJAx12 - ACO3', n: 'ACONDICIONADO', mat: '6000' }), md({ codigo: '201', v: 2, e: 'Cancelado', p: '200', d: 'DEXTROSA 5% INY PEBD 1000mL CJAx12 - ACO3', n: 'ACONDICIONADO', mat: '6000' }),
            md({ codigo: '300', v: 1, e: 'Suspendido', d: 'DEXTROSA 5% INY PEBD 1L CJA x12 viejo', n: 'ACONDICIONADO', mat: '6000' }), md({ codigo: '400', v: 1, e: 'Solicitud Aprobada', d: 'NUEVO' }),
            md({ codigo: '500', v: 2, e: 'Suspendido', d: 'LEVOCERT 5 mg TAB NUC' }), md({ codigo: '499', v: 1, e: 'Suspendido', d: 'LEVOCERT 5 mg TAB NUC' })];
          const us = U.ultimas(mds).map((x) => [x.md.codigo, x.estado, x.versiones, x.autVigente && x.autVigente.codigo, x.posterior.map((y) => y.codigo).join(','), x.reemplazo && x.reemplazo.codigo]).sort();
          const prods = ['DEXTROSA 5% INY PEBD 1000mL CJAx12 - ACO3', 'SOLUTRES 150mg/mL INY AMP1mL - INH', 'LEVOCERT 5 mg TAB NUC', 'LEVOCERT 5mg TAB B10 CJA x100', 'LINEA GOTAS OFTALMICAS PV2 - TANQUE REACTOR AUSTAR', 'SOLICARE 9‰ INY (9 000 L)FA01', 'AMOXIDIN CL 600 PVO SUS'].map(U.producto);
          const x = U.armar(U.ultimas(mds), {}, new Date(2026, 9, 16), ['prueba']), u8 = await x.libro.generar();
          return { us, prods, hojas: x.libro && u8.length > 1000, conteo: x.conteo, productos: x.productos }; }""")
        esperado = [['102', 'Ingresado', 4, '101', '103', None], ['200', 'Autorizado', 2, None, '', None], ['300', 'Suspendido', 1, None, '', '200'], ['500', 'Suspendido', 2, None, '', None]]
        ok = (r["us"] == esperado and r["prods"] == ['DEXTROSA 5%', 'SOLUTRES 150mg/mL', 'LEVOCERT 5mg', 'LEVOCERT 5mg', 'LINEA GOTAS OFTALMICAS PV2', 'SOLICARE 9‰', 'AMOXIDIN CL 600'] and r["hojas"] and r["conteo"] == {"a": 1, "i": 1, "s": 2, "x": 0, "n": 4})
        return ok, json.dumps(r, ensure_ascii=False)[:600]
    @prueba("LN25g Última versión (v1.125.0): fecha de suspensión = la ÚLTIMA «Suspendido» de MD_TRAZABILIDAD (no la fechaActualiza del MD) y hoja «Solicitados» con las solicitudes abiertas (Solicitado y Solicitud Aprobada, no Rechazada) y la última versión de su master")
    def _():
        r = pg.evaluate("""async () => { const U = window.__rmdStats.ultimaVersion, e = (c) => ({ contenido: c });
          const md = (o) => ({ mdId: 'id' + (o.codigo || o.sol), codigo: o.codigo || null, codigoSolicitud: o.sol || null, version: o.v, estadoIdRmd: e(o.e), descripcion: o.d || 'RAQUIFEROL D3 CAP BLANDA', nivelTxt: 'FABRICACION', sucursalId_iMaestraId: 68, sucursalId: { contenido: 'PLANTA LIMA' },
            areaRmdTxt: 'CAPSULAS BLANDAS', codigoversionprincipal: o.p || '', observacion: '', fechaRegistro: new Date(2025, 0, 1), fechaActualiza: new Date(2026, 9, 1), fechaSolicitud: o.fs || null });
          const mds = [md({ codigo: '100', v: 1, e: 'Autorizado' }), md({ codigo: '101', v: 2, e: 'Suspendido', p: '100' }), md({ sol: 'S-1', v: 3, e: 'Solicitado', p: '100', fs: new Date(2026, 8, 1) }),
            md({ codigo: '200', v: 1, e: 'Suspendido', d: 'OTRO TAB' }), md({ sol: 'S-2', v: 1, e: 'Solicitud Aprobada', d: 'NUEVO PRODUCTO', fs: new Date(2026, 9, 1) }), md({ sol: 'S-3', v: 1, e: 'Solicitud Rechazada', d: 'RECHAZADO' })];
          const tr = (id, f, est) => ({ idTrazabilidad: Math.random(), mdId_mdId: id, fechaRegistro: f, activo: true, estadoTrazab: e(est) });
          const susp = U.suspension([tr('id101', new Date(2025, 6, 10), 'Suspendido'), tr('id101', new Date(2025, 11, 5), 'Suspendido'), tr('id101', new Date(2026, 0, 1), 'Autorizado'), tr('id200', new Date(2026, 2, 3), 'Suspendido'), tr('id200', new Date(2026, 4, 3), 'Suspendido', ), { ...tr('id200', new Date(2026, 6, 1), 'Suspendido'), activo: false }]);
          const items = U.ultimas(mds); items.forEach((x) => { x.fSusp = susp.get(x.md.mdId) || null; });
          const sols = items.solicitados; sols.forEach((y) => { y.fSuspUlt = y.ultima ? susp.get(y.ultima.mdId) || null : null; });
          const x = U.armar(items, {}, new Date(2026, 10, 7), [], sols), u8 = await x.libro.generar();
          return { s101: susp.get('id101').toISOString().slice(0, 10), s200: susp.get('id200').toISOString().slice(0, 10), sols: sols.map((y) => [y.md.codigoSolicitud, y.estado, y.ultima && y.ultima.codigo]).sort(),
            solic101: items.find((x) => x.md.codigo === '101').solicitudes.map((y) => y.codigoSolicitud), n: x.solicitados, ok: u8.length > 1000 }; }""")
        ok = (r["s101"] == "2025-12-05" and r["s200"] == "2026-05-03" and r["sols"] == [["S-1", "Solicitado", "101"], ["S-2", "Solicitud Aprobada", None]] and r["solic101"] == ["S-1"] and r["n"] == 2 and r["ok"])
        return ok, json.dumps(r, ensure_ascii=False)[:600]
    @prueba("LN25h Solicitados del mes (v1.126.0): entra lo registrado en el mes, se quita si su master se suspendió el mes anterior, se suma el suspendido en el mes sin versión nueva (una vez por master); sin Cancelados ni Rechazados; hoja en el Excel y marca en Pendientes")
    def _():
        r = pg.evaluate("""async () => { const U = window.__rmdStats.ultimaVersion, e = (c) => ({ contenido: c });
          const md = (o) => ({ mdId: 'id' + (o.codigo || o.sol), codigo: o.codigo || null, codigoSolicitud: o.sol || null, version: o.v, estadoIdRmd: e(o.e), descripcion: o.d, nivelTxt: 'FABRICACION', sucursalId_iMaestraId: 68, sucursalId: { contenido: 'PLANTA LIMA' },
            areaRmdTxt: 'SOLIDOS', codigoversionprincipal: o.p || '', observacion: '', fechaRegistro: o.fr, fechaActualiza: o.fr });
          const nov = (d) => new Date(2026, 10, d), oct = (d) => new Date(2026, 9, d), ant = new Date(2025, 0, 1);
          const mds = [
            md({ codigo: 'A1', v: 1, e: 'Autorizado', d: 'AAA TAB', fr: ant }), md({ sol: 'A2', v: 2, e: 'Solicitado', p: 'A1', d: 'AAA TAB', fr: nov(3) }),            // registrado en nov → cuenta
            md({ codigo: 'B1', v: 1, e: 'Suspendido', d: 'BBB TAB', fr: ant }), md({ codigo: 'B2', v: 2, e: 'Ingresado', p: 'B1', d: 'BBB TAB', fr: nov(4) }),              // B1 suspendido en oct → se quita
            md({ codigo: 'C1', v: 1, e: 'Suspendido', d: 'CCC TAB', fr: ant }),                                                                                     // suspendido en nov sin versión nueva → suma
            md({ codigo: 'D1', v: 1, e: 'Suspendido', d: 'DDD TAB', fr: ant }), md({ sol: 'D2', v: 2, e: 'Solicitud Aprobada', p: 'D1', d: 'DDD TAB', fr: nov(5) }),     // suspendido en nov y solicitado en nov → una sola vez
            md({ codigo: 'E1', v: 1, e: 'Autorizado', d: 'EEE TAB', fr: nov(2) }),                                                                                  // registrado y autorizado en nov → cuenta, no pendiente
            md({ codigo: 'F1', v: 1, e: 'Cancelado', d: 'FFF TAB', fr: nov(2) }), md({ sol: 'G1', v: 1, e: 'Solicitud Rechazada', d: 'GGG TAB', fr: nov(2) }),         // no entran
            md({ codigo: 'H1', v: 1, e: 'Suspendido', d: 'HHH TAB', fr: ant }), md({ codigo: 'H2', v: 2, e: 'Ingresado', p: 'H1', d: 'HHH TAB', fr: oct(20) })];        // registrado en oct → no entra
          const susp = new Map([['idB1', oct(15)], ['idC1', nov(6)], ['idD1', nov(1)], ['idH1', oct(10)]]);
          const items = U.ultimas(mds), lista = U.delMes(items.linajes, susp, 2026, 11);
          const res = lista.map((z) => [z.md.codigo || z.md.codigoSolicitud, z.cuenta, z.pendiente, z.criterio.split(':')[0].split(' (')[0]]).sort();
          const x = U.armar(items, {}, nov(7), [], items.solicitados, { etiqueta: 'noviembre 2026', lista }), u8 = await x.libro.generar();
          return { res, dm: x.delMes, ok: u8.length > 1000, hojas: x.libro.hojas ? x.libro.hojas.map((h) => h.nombre) : null }; }""")
        esperado = [["A2", True, True, "Registrado en el mes"], ["B2", False, True, "Quitado"], ["C1", True, True, "Suspendido en el mes"], ["D2", True, True, "Registrado en el mes"], ["E1", True, False, "Registrado en el mes"]]
        ok = r["res"] == esperado and r["dm"] == {"cuentan": 4, "pendientes": 3, "quitados": 1} and r["ok"]
        return ok, json.dumps(r, ensure_ascii=False)[:700]
    @prueba("LN25i INACTIVO solo el real (v1.178.0; antes a la vista, v1.127.0): en «Última versión» la última versión Suspendida de un master de la lista sale INACTIVO (no en Pendientes ni como suspendido; las versiones anteriores y los no listados igual), y el Exportado original cambia una copia de la fila, no la del portal")
    def _():
        r = pg.evaluate("""async () => { const U = window.__rmdStats.ultimaVersion, e = (c) => ({ contenido: c });
          const LISTADO = 'cfde1928-939b-4f03-b62d-6ce56faa1770', LISTADO2 = 'fd20b7ab-a18d-44fb-aca0-2610e75a8ae3';   // dos md_id de docs/rmd_a_inactivo_2026-11-07.csv
          const md = (id, o) => ({ mdId: id, codigo: o.codigo, version: o.v, estadoIdRmd: e(o.e), descripcion: o.d, nivelTxt: 'ACONDICIONADO', sucursalId_iMaestraId: 67, sucursalId: { contenido: 'PLANTA ATE' },
            areaRmdTxt: 'LIQUIDOS', codigoversionprincipal: o.p || '', observacion: '', fechaRegistro: new Date(2025, 0, 1), fechaActualiza: new Date(2025, 0, 1) });
          const mds = [md(LISTADO, { codigo: '10589', v: 1, e: 'Suspendido', d: 'AAA JBE' }),                                     // listado, última versión Suspendida → INACTIVO
            md('x-2', { codigo: 'B1', v: 1, e: 'Suspendido', d: 'BBB JBE' }),                                                          // no listado → Suspendido
            md(LISTADO2, { codigo: '10778', v: 1, e: 'Suspendido', d: 'CCC SOL' }), md('x-4', { codigo: 'C2', v: 2, e: 'Ingresado', d: 'CCC SOL', p: '10778' })];   // listado pero con versión nueva: no es la última
          const items = U.ultimas(mds), n = U.inactivos(items);
          const est = items.map((x) => [x.md.codigo, x.estado]).sort();
          const x = U.armar(items, {}, new Date(2026, 10, 7), [], []), u8 = await x.libro.generar();
          const fila = { mdId: LISTADO, codigo: '10589', estadoIdRmd: { contenido: 'Suspendido' } }, otra = { mdId: 'x-2', estadoIdRmd: { contenido: 'Suspendido' } };
          const st = { workbook: { columns: [{ label: 'Código', property: 'codigo' }, { label: 'Estado', property: 'estadoIdRmd/contenido' }] }, dataSource: [fila, otra] };
          const nx = window.__rmdStats.inactivosEnFilasExport(st);
          return { n, est, conteo: x.conteo, ok: u8.length > 1000, nx, exp: st.dataSource.map((f) => f.estadoIdRmd.contenido), original: fila.estadoIdRmd.contenido, misma: st.dataSource[1] === otra }; }""")
        # v1.178.0 (pedido de Carlos 03/12/2026): solo el Inactivo real de SAP se ve INACTIVO; un Suspendido de la lista queda Suspendido.
        ok = (r["n"] == 0 and r["est"] == [["10589", "Suspendido"], ["B1", "Suspendido"], ["C2", "Ingresado"]] and not r["conteo"].get("x") and r["conteo"]["s"] == 2 and r["ok"]
              and r["nx"] == 0 and r["exp"] == ["Suspendido", "Suspendido"] and r["original"] == "Suspendido" and r["misma"])
        return ok, json.dumps(r, ensure_ascii=False)[:600]
    @prueba("LN25j Cabecera con código corto (v1.127.1): «10589 - …» lleva la etiqueta del Estado como «2202609081 - …», sin los demás ajustes de ventana (su tamaño no cambia)")
    def _():
        cerrar_todo(pg)
        def medir(titulo):
            abrir(pg, PRECAUCIONES[:2], titulo=titulo)
            pg.evaluate("""() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), s = d.querySelector('section');
              s.insertAdjacentHTML('afterbegin', '<label for="estmaq" aria-label="Estado del RMD">Estado del RMD</label><input id="estmaq" value="Suspendido">'); }""")
            pg.wait_for_timeout(1500)
            r = pg.evaluate("""() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), b = d.querySelector('.rmd-estado');
              return { etiqueta: b ? b.textContent : null, ancho: Math.round(d.getBoundingClientRect().width), ajustada: d.className }; }""")
            cerrar_todo(pg); return r
        corto, largo = medir("10589 - LORATADINA DE PRUEBA"), medir("2202609081 - PRODUCTO DE PRUEBA")
        ok = (corto["etiqueta"] or "").startswith("Suspendido") and (largo["etiqueta"] or "").startswith("Suspendido") and "rmd-g" not in corto["ajustada"] and "rmd-g" in largo["ajustada"]
        return ok, json.dumps({"corto": corto, "largo": largo}, ensure_ascii=False)[:500]
    @prueba("LN25f Festividades del Perú (v1.73): calendario con la hora de Lima (como máximo 2 semanas antes; si se cruzan, la de fecha más cercana; Químico Farmacéutico el 13/5), textos e insignias SVG válidas; en el portal sin animaciones")
    def _():
        r = pg.evaluate("""() => { const F = window.__rmdStats.fiestas, d = (y, m, dd) => new Date(Date.UTC(y, m - 1, dd));
          const casos = [[2026, 10, 16], [2026, 10, 17], [2026, 12, 10], [2026, 12, 11], [2026, 12, 30], [2027, 1, 1], [2027, 2, 11], [2027, 5, 8], [2027, 5, 12], [2027, 5, 13], [2027, 6, 19], [2027, 7, 28], [2026, 11, 15], [2028, 5, 13], [2028, 5, 14]]
            .map(([y, m, dd]) => { const f = F.deHoy({ hoy: d(y, m, dd), forzada: null }); return f ? [f.id, F.texto(f), F.esDia(f)] : null; });
          let max = 0; for (let t = Date.UTC(2026, 0, 1); t < Date.UTC(2029, 0, 1); t += 864e5) { const f = F.deHoy({ hoy: new Date(t), forzada: null }); if (f) max = Math.max(max, F.faltan(f)); }
          const ins = Object.values(F.FIESTAS).map((f) => { const s = F.svgInsignia(f), doc = new DOMParser().parseFromString(s, 'image/svg+xml'); return !doc.querySelector('parsererror') && s.length > 300; });
          return { casos, max, ins, felic: F.felicitacion(F.FIESTAS.patrias), n: Object.keys(F.FIESTAS).length, sinAnimar: typeof F.lanzar === 'undefined' }; }""")
        ids = [c[0] if c else None for c in r["casos"]]
        ok = (ids == [None, "halloween", None, "navidad", "anionuevo", "anionuevo", "sanvalentin", "madre", "quimico", "quimico", "padre", "patrias", None, "quimico", "madre"]
              and r["casos"][3][1] == "Faltan 14 días para Navidad" and r["casos"][9][1] == "¡Feliz Día del Químico Farmacéutico!" and r["casos"][9][2] is True
              and r["max"] == 14 and all(r["ins"]) and r["n"] == 9 and r["felic"] == "¡Felices Fiestas Patrias!" and r["sinAnimar"])
        return ok, json.dumps(r, ensure_ascii=False)[:700]
    @prueba("LN26 Cantidades con el separador de miles mal leído al copiar la receta (v1.39): SAP 42094.000 y la copia «42.094000» (o 5000 → «5.000000») NO son un cambio; una cantidad realmente distinta, una unidad distinta o un valor menor de 1000 sí lo son")
    def _():
        r = pg.evaluate("""() => { const f = window.__rmdStats.diferenciasBom, c = (comp, q, u = 'AMP') => ({ Component: comp, CompQty: q, CompUnit: u, Maktx: 'M ' + comp });
          const sap = [c('C4', '42094.000'), c('C5', '2.000'), c('C6', '5000.000'), c('C7', '1500.000'), c('C8', '900.000'), c('C9', '3000.000', 'KG'), c('C10', '1234567.000')];
          const rmd = [c('C4', '42.094000'), c('C5', '2.000000'), c('C6', '5.000000'), c('C7', '1.000000'), c('C8', '0.900000'), c('C9', '3.000000', 'L'), c('C10', '1.234567')];
          return f(sap, rmd).map(d => d.tipo + ':' + d.comp).sort(); }""")
        return r == ["cambia:C7", "cambia:C8", "cambia:C9"], str(r)
    # ---- Plantilla para Producción (v1.40): un RMD de mentira y su catálogo ----
    PP_GUARDADO = []
    PP_DATOS_JS = """() => {
      const P = (id, codigo, texto, orden, o = {}) => ({ id, pasoId: 'X' + codigo, codigo, texto, orden, tipo: 446, vi: null, vf: null, margen: null, depende: null, rpor: false, vb: false, etqCat: 'G-DOC', pm: [], ...o });
      const arbol = { estructuras: [
        { id: 'E1', estructuraId: 'S-PREC', nombre: 'PRECAUCIONES', tipo: 484, numeracion: false, verificadoPor: true, orden: 1, etiquetas: [], pasos: [P('P1', '1001', 'USAR GUANTES.', 1, { etqCat: null })], equipos: [], utensilios: [], insumos: [], espec: [] },
        { id: 'E2', estructuraId: 'S-EQ', nombre: 'EQUIPOS / INSTRUMENTOS / MATERIALES', tipo: 485, numeracion: true, verificadoPor: true, orden: 2, etiquetas: [], pasos: [], equipos: [{ id: 'Q1', equipoId: 'EQ1', codigo: '10000675', ref: 'PL1-SEL-E013', desc: 'REACTOR DE 400 L', orden: 1 }], utensilios: [], insumos: [], espec: [] },
        { id: 'E3', estructuraId: 'S-PROC', nombre: 'PROCEDIMIENTO', tipo: 487, numeracion: true, orden: 3, pasos: [], equipos: [], utensilios: [], insumos: [], espec: [], etiquetas: [
          { id: 'T1', etiquetaId: 'G-DOC', nombre: 'DOCUMENTACION', orden: 1, conforme: true, pasos: [P('P10', '2001', 'FECHA / HORA INICIO:', 1, { tipo: 436, edit: true }), P('P11', '2002', 'VERIFICAR EL DESPEJE DE LA SALA.', 2, { pm: [{ id: 'M1', pasoId: 'Y1', codigo: '3001', texto: 'N° DE REPORTE:', orden: 1, tipo: 433, etqCat: 'G-DOC' }] }),
            P('P12', '2003', 'AGITAR DURANTE 10 MINUTOS.', 3, { tipo: 443, vi: '40', vf: '60', margen: '1' }), P('P13', '2004', 'FECHA / HORA FINAL:', 4, { tipo: 436, depende: '2003' })] },
          { id: 'T2', etiquetaId: 'G-FAB', nombre: 'FABRICACION', orden: 2, pasos: [P('P20', '2005', 'CONDICIONES AMBIENTALES:', 1, { tipo: 432 }), P('P21', '2005', 'CONDICIONES AMBIENTALES:', 2, { etqCat: 'G-FAB', rpor: true })] }] },
        { id: 'E4', estructuraId: 'S-INS', nombre: 'INSUMOS', tipo: 488, numeracion: true, verificadoPor: true, orden: 4, etiquetas: [], pasos: [], equipos: [], utensilios: [], espec: [], insumos: [
          { comp: '1000000846', desc: 'BROMURO DE ROCURONIO APIROGENO', cant: '0.300', um: 'KGP', aiPrio: '00' }, { comp: '2500000010', desc: 'AGUA PARA INYECCION CSP', cant: '30', um: 'L', aiPrio: '01' }, { comp: '9999999', desc: 'NO SE IMPRIME', cant: '1', um: 'UN', aiPrio: '02' }] },
        { id: 'E5', estructuraId: 'S-ESP', nombre: 'ESPECIFICACIONES DE PRODUCTO EN PROCESO: GRANEL', tipo: 486, numeracion: true, orden: 5, etiquetas: [], pasos: [], equipos: [], utensilios: [], insumos: [], espec: [
          { id: 'S1', ensayo: 'pH (25 °C):', grupoId: 1, grupo: 'PRUEBAS ESPECIFICAS', especificacion: '3.80 - 4.20' }, { id: 'S2', ensayo: 'DESCRIPCION (Aspecto):', grupoId: 2, grupo: 'CARACTERISTICAS FISICAS', especificacion: 'Solución transparente, incolora.' }] },
        { id: 'E6', estructuraId: 'S-FIR', nombre: 'VERIFICACION DE FIRMAS', tipo: 489, numeracion: true, orden: 6, etiquetas: [], pasos: [], equipos: [], utensilios: [], insumos: [], espec: [] }] };
      const cat = { pasos: [['1001', 'S-PREC', '', 446, 'USAR GUANTES.'], ['2001', 'S-PROC', 'G-DOC', 436, 'FECHA / HORA INICIO:'], ['2002', 'S-PROC', 'G-DOC', 446, 'VERIFICAR EL DESPEJE DE LA SALA.'], ['2003', 'S-PROC', 'G-DOC', 443, 'AGITAR DURANTE 10 MINUTOS.'],
          ['2004', 'S-PROC', 'G-DOC', 436, 'FECHA / HORA FINAL:'], ['2005', 'S-PROC', 'G-DOC', 446, 'CONDICIONES AMBIENTALES:'], ['2010', 'S-PROC', 'G-DOC', 443, 'AGITAR DURANTE 15 MINUTOS.'], ['2011', 'S-PROC', 'G-FAB', 446, 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.'],
          ['2012', 'S-PROC', 'G-DOC', 446, 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.'], ['3001', 'S-PROC', 'G-DOC', 433, 'N° DE REPORTE:']],
        estructuras: [['S-PREC', 'PRECAUCIONES'], ['S-EQ', 'EQUIPOS / INSTRUMENTOS / MATERIALES'], ['S-PROC', 'PROCEDIMIENTO'], ['S-INS', 'INSUMOS'], ['S-ESP', 'ESPECIFICACIONES'], ['S-FIR', 'FIRMAS']], etiquetas: [['G-DOC', 'DOCUMENTACION'], ['G-FAB', 'FABRICACION']],
        equipos: [['EQ1', '10000675', 'PL1-SEL-E013', 'REACTOR DE 400 L'], ['EQ2', '40100796', 'SEL-BAL-08', 'BALANZA-OHAUS-R31P30']], utensilios: [['U1', 'SEL-U005', 'BALDE DE ACERO INOXIDABLE DE 10 L']], agrupadores: [], tipos: { 443: 'Rango' } };
      const md = { mdId: 'MD1', codigo: '2202600001', version: 3, descripcion: 'PRODUCTO DE PRUEBA 10 mg', nivelTxt: 'FABRICACION', areaRmdTxt: 'SOLUCIONES', sucursalId: { contenido: 'PLANTA ATE' }, estado: 'Autorizado', observacion: '', rptaValidacion: 'RVP-19-13-00', codigoversionprincipal: '2202600001' };
      return { arbol, cat, md }; }"""
    @prueba("LN27 Plantilla para Producción · núcleo (v1.40, datos de mentira): numeración como el PDF (solo estructuras con «numeración»; pasos con su orden y renumerados si la lista cambia), buscador (igual y parecidos, primero la misma etiqueta), buscador por parte de palabra, letra mal puesta y código, resaltado y parecidos, lista de cambios (agregar, quitar, cambiar a un paso existente, rango, mover, proceso menor, equipos, comentario) y avisos (duplicado nuevo, «Control de Calidad» con las excepciones del FPRO-250 y la biocarga, rango invertido, predecesor, etiqueta distinta ya en SAP)")
    def _():
        r = pg.evaluate("((d) => { const N = window.__rmdStats.plantilla.nucleo, base = d.arbol, W = JSON.parse(JSON.stringify(base));" + """
          const n0 = N.numerar(base.estructuras), numBase = ['E1', 'E2', 'E3', 'T1', 'P10', 'P13', 'T2', 'P21'].map((k) => k + '=' + (n0.get(k) || ''));
          const filas = N.desempacarPasos(window.__rmdStats.plantilla.paquete(d.md, base, d.cat, 'PRUEBA').catalogo), B = N.crearBuscador(filas);
          const exacto = B.exactos('agitar durante 15 minutos').map((f) => f.codigo), parecidos = B.buscar('VERIFICAR LIMPIEZA EQUIPOS', { estr: 'S-PROC', etq: 'G-FAB' }).map((x) => x.f.codigo);
          const parte = B.buscar('limp', { max: 5 }).map((x) => x.f.codigo), tipo = B.buscar('limpeza equipos', { max: 5 }).map((x) => x.f.codigo), codigoB = B.buscar('2010', { max: 3 }).map((x) => x.f.codigo), res = N.resaltar('Verificar la LIMPIEZA de equipos', ['limp']).filter((x) => x[1]).map((x) => x[0]), sim = B.parecidos('VERIFICAR LA LIMPIEZA DE LOS EQUIPOS Y ACCESORIOS', { max: 2 }).map((x) => x.f.codigo);
          const T1 = W.estructuras[2].etiquetas[0], T2 = W.estructuras[2].etiquetas[1];
          Object.assign(T1.pasos[1], { texto: 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.', codigo: '2012', pasoId: null, nuevo: false, etqCat: 'G-DOC' });   // P11 → paso existente 2012
          T1.pasos[2].quitado = true;                                                                                                                         // P12 (P13 depende de él)
          T1.pasos.splice(1, 0, { id: 'n:1', texto: 'ENJUAGAR CON AGUA PURIFICADA.', codigo: null, nuevo: true, pm: [] });                                    // nuevo tras P10
          const p13 = T1.pasos.splice(4, 1)[0]; T1.pasos.splice(2, 0, p13);                                                                                   // P13 sube
          T1.pasos[3].pm.push({ id: 'n:2', texto: 'MUESTRA PARA CONTROL DE CALIDAD:', codigo: null, nuevo: true });                                           // proceso menor nuevo en P11
          T2.pasos.push({ id: 'n:3', texto: 'FECHA / HORA INICIO:', codigo: '2001', nuevo: false, etqCat: 'G-DOC', pm: [] });                                 // otra etiqueta
          T2.pasos.push({ id: 'n:4', texto: 'VARIADOR EN POSICION', codigo: null, nuevo: true, tipo: 443, vi: '60', vf: '40', pm: [] });                       // rango invertido
          T2.pasos.push({ id: 'n:5', texto: 'CONDICIONES AMBIENTALES:', codigo: '2005', nuevo: false, etqCat: 'G-DOC', pm: [] });                              // duplicado nuevo
          T2.pasos.push({ id: 'n:7', texto: 'FINALMENTE ENTREGAR EL FORMATO DE INSPECCION EN LINEAS DE PRODUCCION (FPRO-250 VIGENTE) A CONTROL DE CALIDAD PARA SU APROBACION EN EL SISTEMA.', codigo: null, nuevo: true, pm: [] });
          T2.pasos.push({ id: 'n:8', texto: 'EL PERSONAL DE CONTROL DE CALIDAD MUESTREA (100 mL) PARA ANALISIS DE BIOCARGA.', codigo: null, nuevo: true,
            pm: [{ id: 'n:9', texto: 'MUESTRA DE BIOCARGA PARA CONTROL DE CALIDAD (mL):', codigo: null, nuevo: true }] });                                  // excepciones de «Control de Calidad»
          W.estructuras[1].equipos[0].quitado = true; W.estructuras[1].equipos.push({ id: 'n:6', equipoId: 'EQ2', codigo: '40100796', ref: 'SEL-BAL-08', desc: 'BALANZA-OHAUS-R31P30' });
          T2.comentario = 'Revisar con el jefe de sección.'; T2.pasos[0].vb = true; T1.pasos.find((y) => y.id === 'P10').rpor = true;                  // quién firma
          const c = N.cambios(base, W), n1 = N.numerar(W.estructuras, base.estructuras), av = N.avisos(W, { buscador: B, etiquetas: new Map(d.cat.etiquetas), base: base.estructuras });
          const avs = (id) => (av.get(id) || []).map((a) => a.nivel + ':' + a.texto.slice(0, 40));
          return { numBase, exacto, parte, tipo, codigoB, res, sim, parecidos: parecidos.slice(0, 2), cambios: c.map((x) => [x.clase, x.accion, x.id, x.numero, !!x.nuevo].join('|')), numNuevo: ['P10', 'n:1', 'P13', 'P11', 'P20', 'n:5'].map((k) => k + '=' + (n1.get(k) || '')),
            av: { n1: avs('n:1'), n2: avs('n:2'), n3: avs('n:3'), n4: avs('n:4'), n5: avs('n:5'), n7: avs('n:7'), n8: avs('n:8'), n9: avs('n:9'), P12: avs('P12'), P21: avs('P21'), P20: avs('P20') } }; })""" + "((" + PP_DATOS_JS + ")())")
        c = set(r["cambios"])
        ok = (r["numBase"] == ["E1=", "E2=1", "E3=2", "T1=2.1", "P10=2.1.1", "P13=2.1.4", "T2=2.2", "P21=2.2.2"] and r["exacto"] == ["2010"] and r["parecidos"][0] == "2011" and "2012" in r["parte"] and "2012" in r["tipo"] and r["codigoB"][0] == "2010" and r["res"] == ["LIMPIEZA"] and "2012" in r["sim"]
              and {"paso|cambiar|P11|2.1.4|false", "paso|quitar|P12|2.1.3|false", "paso|agregar|n:1|2.1.2|true", "pm|agregar|n:2|2.1.4 › proceso menor 2|true", "equipo|quitar|Q1|1|false", "equipo|agregar|n:6|1|false", "etiqueta|comentario|T2|2.2|false", "paso|casillas|P20|2.2.1|false", "paso|casillas|P10|2.1.1|false"} <= c
              and any(x.startswith("paso|mover|") for x in c) and r["numNuevo"] == ["P10=2.1.1", "n:1=2.1.2", "P13=2.1.3", "P11=2.1.4", "P20=2.2.1", "n:5=2.2.5"]
              and any(a.startswith("info:Paso nuevo") for a in r["av"]["n1"]) and any("CANTIDAD MUESTREADA" in a for a in r["av"]["n2"]) and any(a.startswith("aviso:En el catálogo este paso es de DOC") for a in r["av"]["n3"])
              and not any("Debe decir" in a for a in r["av"]["n7"] + r["av"]["n8"]) and any(a.startswith("aviso:Debe decir «CALIDAD EN OPERACIONES»") for a in r["av"]["n9"])
              and any(a.startswith("error:El valor inicial es mayor") for a in r["av"]["n4"]) and any(a.startswith("aviso:El paso 2005 ya está en esta lista") for a in r["av"]["n5"])
              and any("depende" in a for a in r["av"]["P12"]) and r["av"]["P21"] and all("Paso repetido" in a for a in r["av"]["P21"]) and any(a.startswith("info:Ya está así en SAP") for a in r["av"]["P20"]))
        return ok, json.dumps(r, ensure_ascii=False)[:1900]
    PP_CTX = br.new_context(accept_downloads=True)
    @prueba("LN28 Plantilla para Producción · el archivo (v1.41, borrador): se abre sin SAP con la numeración del PDF; cambiar un texto enlaza solo el paso existente igual; un texto nuevo queda «★ Se creará»; quitar, deshacer, mover, agregar equipo, comentario; «Guardar borrador» pide la solicitud y descarga el archivo, que al volver a abrirlo trae todo")
    def _():
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { estadoFechaPor: 'Autorizado/ 2026-09-24 /NCUELLARL' }); return P.html(await P.empacar(paq), null, 'Prueba'); }", pg.evaluate("(" + PP_DATOS_JS + ")()"))
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200])); e.on("dialog", lambda dlg: dlg.accept())
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        nums = e.evaluate("() => [...document.querySelectorAll('.pp-c-num, .pp-c-guion')].map(x => x.textContent.trim()).filter(Boolean)")
        acc = lambda n, a: e.evaluate("([n, a]) => { const tr = [...document.querySelectorAll('tr.pp-paso')].find(tr => (tr.querySelector('.pp-c-num') || {}).textContent === n + '.-'); tr.querySelector('.pp-acc [data-a=' + a + ']').click(); }", [n, a])
        acc("2.1.3", "editar"); e.wait_for_timeout(120); e.fill("#m-texto", "agitar durante 15 minutos."); e.wait_for_timeout(500); est1 = e.inner_text("#m-estado"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(300)
        acc("2.1.1", "agregar"); e.wait_for_timeout(120); e.fill("#m-texto", "ENJUAGAR CON AGUA PURIFICADA."); e.wait_for_timeout(500); est2 = e.inner_text("#m-estado"); e.click(".pp-reg-op[data-reg=leer]"); e.click(".pp-modal [data-a=aceptar]")   # v1.134.0: qué anota Producción; e.wait_for_timeout(300)
        acc("2.1.5", "quitar"); e.wait_for_timeout(200); quitados1 = e.evaluate("document.querySelectorAll('.pp-paso.qui').length")
        e.click("[data-a=deshacer]"); e.wait_for_timeout(200); quitados2 = e.evaluate("document.querySelectorAll('.pp-paso.qui').length")
        acc("2.1.5", "subir"); e.wait_for_timeout(200)
        e.evaluate("() => document.querySelector('[data-a=agregar-equipo]').click()"); e.fill("#m-q", "balanza"); e.wait_for_timeout(300); e.click("#m-res .pp-sug-it >> nth=0"); e.wait_for_timeout(200)
        e.evaluate("() => { const h = [...document.querySelectorAll('.pp-etq-tit')].find(x => /^2\\.2\\.-/.test(x.textContent.trim())); h.querySelector('[data-a=comentar]').click(); }"); e.fill("#m-com", "Revisar con el jefe."); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(200)
        estado = e.evaluate("() => { const s = window.__pp.estado(); return { contar: s.contar, tags: [...document.querySelectorAll('.pp-tag')].map(t => t.textContent.trim()), panel: document.querySelectorAll('.pp-cmb').length }; }")
        e.click("[data-a=guardar]"); e.wait_for_selector(".pp-modal [data-k=nombre]"); pide = e.evaluate("document.querySelector('.pp-modal h3').textContent")
        e.fill("[data-k=nombre]", "Ana Prueba"); e.fill("[data-k=area]", "Fabricación"); e.fill("[data-k=motivo]", "Ajuste de tiempos")
        with e.expect_download() as dl: e.click(".pp-modal [data-a=aceptar]")
        ruta = dl.value.path(); guardado = open(ruta, encoding="utf-8").read(); nombre = dl.value.suggested_filename
        e2 = PP_CTX.new_page(); e2.set_content(guardado); e2.wait_for_selector(".pp-doc", timeout=15000); otra = e2.evaluate("() => ({ contar: window.__pp.estado().contar, sol: window.__pp.estado().SOL.nombre })"); e2.close(); e.close()
        ok = (not errs and "2.1.4.-" in nums and "Se usará el paso 2010" in est1 and "Paso nuevo" in est2 and quitados1 == 1 and quitados2 == 0 and any(t.startswith("★ Se creará") or t.startswith("★ Paso nuevo") for t in estado["tags"]) and "Paso 2010" in estado["tags"]
              and estado["contar"]["total"] >= 5 and estado["contar"]["nuevos"] == 1 and "Solicitud" in pide and nombre.startswith("Borrador RMD 2202600001 v3 ") and otra["contar"] == estado["contar"] and otra["sol"] == "Ana Prueba")
        PP_GUARDADO.append(guardado)
        return ok, json.dumps({ "nums": nums[:8], "est1": est1, "est2": est2, "quitados": [quitados1, quitados2], "estado": estado, "nombre": nombre, "reabierta": otra, "errores": errs[:3] }, ensure_ascii=False)[:1800]
    @prueba("LN29 Plantilla para Producción · leer el borrador (v1.41): el portal lee el archivo guardado (datos y borrador, con la huella), rehace la misma lista de cambios, une las filas con otra versión del master por estructura / etiqueta / código, y arma el Excel del plan (Cambios, Pasos nuevos, Cambiado en SAP, Solicitud); un archivo sin borrador se rechaza con un mensaje claro")
    def _():
        if not PP_GUARDADO: return False, "LN28 no dejó archivo"
        r = pg.evaluate("""async ([h, d0]) => { const P = window.__rmdStats.plantilla, N = P.nucleo, { datos, prop } = await P.leer(h);
          const c = N.cambios(datos.arbol, prop.trabajo), otra = JSON.parse(JSON.stringify(datos.arbol));
          const re = (x) => { x.id = 'V2-' + x.id; (x.pasos || []).forEach(re); (x.etiquetas || []).forEach(re); (x.pm || []).forEach(re); (x.equipos || []).forEach(re); (x.utensilios || []).forEach(re); }; otra.estructuras.forEach(re);
          const mapa = P.mapear(datos.arbol, otra);
          const an = { cambios: c, avisos: N.avisos(prop.trabajo, { etiquetas: new Map(datos.catalogo.etq), base: datos.arbol.estructuras }), nuevos: [], enSap: [], conflictos: [], destino: null };
          const x = P.excel(datos, prop, an), b = await x.libro.generar(); let s = ''; for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000));
          let sinProp = ''; try { await P.leer(P.html(await P.empacar(P.paquete(d0.md, d0.arbol, d0.cat, 'X')), null, 'x')); } catch (e) { sinProp = e.message; }
          return { tipo: datos.tipo, huella: prop.base.huella === datos.huella, cambios: c.length, resumen: prop.resumen, mapa: [mapa.size, mapa.get('P11'), mapa.get('T2'), mapa.get('Q1')], nombre: x.nombre, b64: btoa(s), sinProp }; }""", [PP_GUARDADO[0], pg.evaluate("(" + PP_DATOS_JS + ")()")])
        import base64, io, zipfile
        z = zipfile.ZipFile(io.BytesIO(base64.b64decode(r.pop("b64")))); hojas = re.findall(r'<sheet name="([^"]+)"', z.read("xl/workbook.xml").decode("utf-8"))
        ok = (r["tipo"] == "plantilla-rmd" and r["huella"] and r["cambios"] == r["resumen"]["cambios"] and r["mapa"][1:] == ["V2-P11", "V2-T2", "V2-Q1"] and r["mapa"][0] >= 12
              and hojas == ["Cambios", "Pasos nuevos", "Cambiado en SAP", "Solicitud"] and "todavía no tiene un borrador" in r["sinProp"])
        return ok, f"{r}; hojas={hojas}"
    @prueba("LN30 Borrador de Producción · la hoja como el PDF (v1.41, datos de mentira): encabezado de 8 columnas con sus textos y «Estado / Fecha / Por», validación, cuadros con guion y VERIFICADO POR, equipos e insumos con sus columnas (sin los insumos que el PDF no imprime), etiqueta «conforme» con su nota, casillas según el tipo (dato, check, Realizado Por), especificaciones agrupadas y firmas; y el destino de la importación es solo un RMD Ingresado")
    def _():
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { estadoFechaPor: 'Autorizado/ 2026-09-24 /NCUELLARL' }); return P.html(await P.empacar(paq), null, 'Prueba'); }", pg.evaluate("(" + PP_DATOS_JS + ")()"))
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        r = e.evaluate("""() => { const enc = document.querySelector('.pp-enc'), txt = (s) => [...document.querySelectorAll(s)].map((x) => x.textContent.replace(/\\s+/g, ' ').trim());
          return { enc: enc ? enc.textContent.replace(/\\s+/g, ' ') : '', cols: enc ? enc.querySelectorAll('col').length : 0, val: txt('.pp-val td'), subs: txt('.pp-sub').map((t) => t.replace(/\\s*💬$/, '')),
            thEq: txt('.pp-grid:not(.pp-ins):not(.pp-esp):not(.pp-firma) .pp-th th'), thIns: txt('.pp-ins .pp-th th'), insFilas: document.querySelectorAll('.pp-ins tr:not(.pp-th):not(.pp-ver)').length,
            verificados: document.querySelectorAll('.pp-ver').length, notaConf: txt('.pp-etq-cab .pp-nota-der'), caja: !!document.querySelector('tr[data-id="P10"] .pp-caja'), conformeCheck: document.querySelectorAll('tr[data-id="P11"] .pp-check').length,
            realizado: txt('tr[data-id="P21"] .pp-mini th'), check: !!document.querySelector('tr[data-id="P20"] .pp-c-chk .pp-check'), pmCaja: !!document.querySelector('tr[data-id="M1"] .pp-caja'),
            esp: txt('.pp-esp .pp-th th'), grupos: txt('.pp-esp .pp-grupo td:first-child'), firmas: document.querySelectorAll('.pp-firma').length }; }""")
        e.close()
        d = pg.evaluate("""() => { const D = window.__rmdStats.plantilla.destino, v = (c, ver, est, f) => ({ codigo: c, version: ver, estadoIdRmd_iMaestraId: est, fechaRegistro: f });
          const a = v('A', 3, 465, '2026-01-01'), b = v('B', 4, 467, '2026-02-01'), c = v('C', 4, 466, '2026-02-02'), x = v('X', 2, 467, '2025-01-01'), s = v('S', 5, 468, '2026-03-01');
          return { ingresado: (D([a, b, c], b) || {}).codigo || null, autorizadoConIngresada: (D([x, a, b, c], a) || {}).codigo || null, autorizadoSinIngresada: D([x, a, c], a), suspendido: D([s], s) }; }""")
        etiquetas = ["REGISTRO DE MANUFACTURA", "Etapa", "Emitido:", "Página:", "Orden N°:", "Lote:", "Expira:", "Teórico:", "Código", "Version Fab./Alt.", "Edi. Reg. Manuf.", "Estado / Fecha / Por", "Fecha de FABRICACION", "Inicio:", "Fin:", "Autorizado/ 2026-09-24 /NCUELLARL", "PRODUCTO DE PRUEBA 10 mg"]
        ok = (r["cols"] == 8 and all(t in r["enc"] for t in etiquetas) and r["val"][0] == "- PROCESO VALIDADO REPORTE DE VALIDACIÓN N° RVP-19-13-00" and r["val"][-1] == "R: Realizado por, S: Supervisado por"
              and r["subs"] == ["PRECAUCIONES", "1.-EQUIPOS / INSTRUMENTOS / MATERIALES", "2.-PROCEDIMIENTO", "3.-INSUMOS", "4.-ESPECIFICACIONES DE PRODUCTO EN PROCESO: GRANEL", "5.-VERIFICACION DE FIRMAS"]
              and r["thEq"][:3] == ["Descripción", "Código", "Código de referencia"] and r["thIns"][:7] == ["Descripción", "Código", "Cantidad", "UM", "Cant. Recib.", "UM (CP)", "Bulto"] and r["insFilas"] == 2
              and r["verificados"] == 5 and r["notaConf"] == ["(Colocar check en caso de conformidad)"] and r["caja"] and r["conformeCheck"] == 1 and r["realizado"] == ["Realizado Por"] and r["check"] and r["pmCaja"]
              and r["esp"] == ["ENSAYO", "ESPECIFICACIONES", "RESULTADOS"] and r["grupos"] == ["PRUEBAS ESPECIFICAS", "CARACTERISTICAS FISICAS"] and r["firmas"] == 2
              and d == {"ingresado": "B", "autorizadoConIngresada": "B", "autorizadoSinIngresada": None, "suspendido": None})
        return ok, json.dumps({"hoja": r, "destino": d}, ensure_ascii=False)[:1800]
    @prueba("LN31 Borrador de Producción · el archivo (v1.44): los pasos mayores no piden valor inicial / final / margen, se elige si llevan «Realizado por» y / o «Visto bueno» (y queda como cambio «Casillas»), el área solo ofrece las de SAP, «Realizado Por» y «VB» miden lo mismo y al guardar se explica cómo enviar el archivo")
    def _():
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { estadoFechaPor: 'Autorizado/ 2026-09-24 /NCUELLARL', areas: ['SOLIDOS', 'LIQUIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", pg.evaluate("(" + PP_DATOS_JS + ")()"))
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200])); e.on("dialog", lambda dlg: dlg.accept())
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        pid = e.evaluate("() => { const f = window.__pp.estado().W.estructuras.flatMap((x) => (x.etiquetas || []).filter((t) => !t.conforme).flatMap((t) => t.pasos)).find((q) => !q.edit && !q.rpor && !q.vb); return f.id; }")
        e.evaluate("(id) => window.__pp.editar({ id })", pid); e.wait_for_selector("#m-texto")
        rango = e.evaluate("() => !document.querySelector('#m-rango').hidden"); cas = e.evaluate("() => [...document.querySelectorAll('.pp-cas input')].map((i) => i.id)")
        e.check("#m-rpor"); e.check("#m-vb"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(300)
        cambios = e.evaluate("() => window.__pp.estado().CMB.filter((c) => c.accion === 'casillas').map((c) => c.campos.map((x) => x.campo + ':' + x.despues).join(','))")
        anchos = e.evaluate("(id) => { const t = document.querySelector('tr[data-id=' + JSON.stringify(id) + '] .pp-mini'); return t ? [...t.querySelectorAll('th')].map((x) => Math.round(x.getBoundingClientRect().width)) : null; }", pid)
        e.click("[data-a=guardar]"); e.wait_for_selector(".pp-modal [data-k=area]")
        area = e.evaluate("() => ({ tag: document.querySelector('.pp-modal [data-k=area]').tagName, ops: [...document.querySelectorAll('.pp-modal [data-k=area] option')].map((o) => o.textContent) })")
        e.fill("[data-k=nombre]", "Ana Prueba"); e.select_option("[data-k=area]", label="LIQUIDOS"); e.fill("[data-k=motivo]", "Ajuste")
        with e.expect_download() as dl: e.click(".pp-modal [data-a=aceptar]")
        e.wait_for_selector(".pp-envio"); envio = e.evaluate("() => ({ nombre: document.querySelector('.pp-envio code').textContent, correo: document.querySelector('.pp-btn-enlace').href.startsWith('mailto:?subject=') })"); e.close()
        ok = (not errs and not rango and cas == ["m-rpor", "m-vb"] and cambios == ["Realizado por:Sí,Visto bueno:Sí"] and anchos and anchos[0] == anchos[1] and area["tag"] == "SELECT" and area["ops"][1:] == ["SOLIDOS", "LIQUIDOS"]
              and envio["nombre"].startswith("Borrador RMD 2202600001 v3 ") and envio["correo"])
        return ok, json.dumps({ "rango": rango, "cas": cas, "cambios": cambios, "anchos": anchos, "area": area, "envio": envio, "errores": errs[:3] }, ensure_ascii=False)
    @prueba("LN49 Borrador de Producción (v1.99): en el diálogo del paso, Aceptar / Cancelar y «Realizado por» / «Visto bueno» quedan siempre a la vista aunque la lista de pasos parecidos sea larga; el archivo, el título (nombre del PDF) y el Excel llevan la etapa y el producto; en la revisión del portal un paso «★ crear» se corrige con el buscador por uno que ya existe y deja la nota de lo que escribió Producción")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { estadoFechaPor: 'Autorizado/ 2026-09-24 /NCUELLARL', areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 420}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        titulo = e.title()
        e.evaluate("() => window.__pp.editar({ id: 'P11' })"); e.wait_for_selector("#m-texto"); e.fill("#m-texto", "verificar"); e.wait_for_timeout(500)
        vista = e.evaluate("""() => { const m = document.querySelector('.pp-modal'), r = m.getBoundingClientRect(), dentro = (s) => { const b = document.querySelector(s).getBoundingClientRect(), x = b.left + b.width / 2, y = b.top + b.height / 2, h = document.elementFromPoint(x, y); return b.top >= r.top && b.bottom <= r.bottom + 1 && !!h && (h === document.querySelector(s) || document.querySelector(s).contains(h)); };
          const reg = () => { const l = document.querySelector('#m-reg-l'); return !!l && !l.closest('[hidden]'); }, arribaDeSug = (s) => { const o = document.querySelector(s), g = document.querySelector('#m-sug'); return !!o && !!g && !!o.offsetParent && o.getBoundingClientRect().bottom <= g.getBoundingClientRect().top + 1; };
          return { desborda: m.scrollHeight > m.clientHeight + 20, aceptar: dentro('.pp-modal [data-a=aceptar]'), cancelar: dentro('.pp-modal [data-a=cancelar]'), rpor: reg() ? arribaDeSug('.pp-reg-op[data-reg=rpor]') : dentro('#m-rpor'), vb: reg() ? arribaDeSug('.pp-reg-op[data-reg=vb]') : dentro('#m-vb') }; }""")
        e.evaluate("() => { document.querySelector('.pp-modal').scrollTop = 0; }"); e.wait_for_timeout(100)
        arriba = e.evaluate("() => { const b = document.querySelector('.pp-modal [data-a=aceptar]').getBoundingClientRect(), h = document.elementFromPoint(b.left + 5, b.top + 5); return h && h.dataset.a === 'aceptar'; }")
        e.click(".pp-modal [data-a=cancelar]"); e.close()
        nombres = pg.evaluate("(d) => { const N = window.__rmdStats.plantilla.nucleo, f = new Date(2026, 9, 28); return [N.nombreArchivo('Borrador', { codigo: '2202609243', version: 10, etapa: 'FABRICACION', descripcion: 'ANDREWS TRIPLE ACCION PVO GRANULADO - SALA 2' }, f, 'html'), N.nombreArchivo('Plantilla', { codigo: '1', version: 1, etapa: '', descripcion: 'A/B: C*' }, f, 'html')]; }", d0)
        # revisión en el portal: P12 cambiado a un texto que no existe (★ crear) -> se corrige por el 2010 con el buscador
        r = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, N = P.nucleo, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA'), W = JSON.parse(JSON.stringify(d.arbol));
          Object.assign(W.estructuras[2].etiquetas[0].pasos[2], { texto: 'AGITAR 15 MIN.', codigo: null, pasoId: null, nuevo: true, etqCat: null });
          const an = (dt, pr) => { const c = N.cambios(dt.arbol, pr.trabajo); return { destino: { mdId: 'MD1', codigo: '2202600001', version: 3, estado: 'Ingresado' }, base: { estado: 'Ingresado' }, lin: { versiones: [] }, cambios: c, avisos: N.avisos(pr.trabajo, {}), enSap: [], conflictos: [], nuevos: c.filter((x) => x.nuevo).map((x) => ({ c: x, texto: x.despues })) }; };
          const prop = { solicitud: { nombre: 'Ana' }, guardado: new Date().toISOString(), trabajo: W }, v = P.revisar(paq, prop, an(paq, prop), async (dt, pr) => an(dt, pr));
          const fila = () => v.cuerpo.querySelector('[data-celda="P12"]').textContent;
          const antes = fila(); v.cuerpo.querySelector('[data-ed="P12"]').click();
          const ing = [...v.pie.querySelectorAll('button')].find((b) => /Ingresar/.test(b.textContent)), bloqueado = ing.disabled;
          const ta = v.cuerpo.querySelector('.rmd-pp-ed-tx'); ta.value = 'agitar 15'; ta.dispatchEvent(new Event('input')); await new Promise((ok) => setTimeout(ok, 400));
          const sug = [...v.cuerpo.querySelectorAll('.rmd-pp-sug-it')].map((b) => b.dataset.codigo); v.cuerpo.querySelector('.rmd-pp-sug-it[data-codigo="2010"]').click();
          const estado = v.cuerpo.querySelector('.rmd-pp-ed-est').textContent; v.cuerpo.querySelector('.rmd-pp-ed [data-x=aplicar]').click(); await new Promise((ok) => setTimeout(ok, 300));
          const despues = fila(), item = W.estructuras[2].etiquetas[0].pasos[2], ing2 = [...v.pie.querySelectorAll('button')].find((b) => /Ingresar/.test(b.textContent));
          v.cuerpo.querySelector('[data-ed="P12"]').click(); document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); const sigue = document.body.contains(v.fondo) && !v.cuerpo.querySelector('.rmd-pp-ed');
          v.cerrar(); return { antes, bloqueado, sug, estado, despues, item: { codigo: item.codigo, nuevo: item.nuevo, texto: item.texto, ed: item.editadoRmd }, ingresar: !ing2.disabled, sigue }; }""", d0)
        ok = (not errs and vista["desborda"] and vista["aceptar"] and vista["cancelar"] and vista["rpor"] and vista["vb"] and arriba
              and titulo == "Borrador RMD 2202600001 v3 - FABRICACION - PRODUCTO DE PRUEBA 10 mg"
              and nombres == ["Borrador RMD 2202609243 v10 - FABRICACION - ANDREWS TRIPLE ACCION PVO GRANULADO - SALA 2 2026-10-28.html", "Plantilla RMD 1 v1 - A-B- C- 2026-10-28.html"]
              and "★ crear" in r["antes"] and r["bloqueado"] and "2010" in r["sug"] and "2010" in r["estado"] and "(2010)" in r["despues"] and "★ crear" not in r["despues"] and "AGITAR 15 MIN." in r["despues"]
              and r["item"] == {"codigo": "2010", "nuevo": False, "texto": "AGITAR DURANTE 15 MINUTOS.", "ed": {"antes": "AGITAR 15 MIN."}} and r["ingresar"] and r["sigue"])
        return ok, json.dumps({"vista": vista, "arriba": arriba, "titulo": titulo, "nombres": nombres, "rev": r, "errores": errs[:3]}, ensure_ascii=False)[:1800]
    @prueba("LN62 Plantilla para Producción y Edición rápida · especificaciones y equipos (v1.139.0, pedido de Carlos): las especificaciones se editan (Descripción y Especificaciones) y se mueven dentro de su grupo; equipos y utensilios salen en el orden de SAP y se mueven (Subir, Bajar, Mover a…); el ingreso escribe MD_ES_ESPECIFICACION (ensayoHijo / especificacion y orden) y renumera equipos y utensilios; el rehacer sobre SAP conserva textos y orden; botones solo con texto")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        E2 = d0["arbol"]["estructuras"][1]; E5 = d0["arbol"]["estructuras"][4]
        E2["equipos"] = [{"id": "Q1", "equipoId": "EQ1", "codigo": "10000675", "ref": "PL1-SEL-E013", "desc": "REACTOR DE 400 L", "orden": 1}, {"id": "Q2", "equipoId": "EQ2", "codigo": "40100796", "ref": "SEL-BAL-08", "desc": "BALANZA-OHAUS-R31P30", "orden": 3}]
        E2["utensilios"] = [{"id": "U1", "utensilioId": "U1", "agrupadorId": None, "codigo": "SEL-U005", "desc": "BALDE DE ACERO INOXIDABLE DE 10 L", "orden": 2}]
        E5["espec"] = [{"id": "S1", "ensayo": "pH (25 °C):", "grupoId": 1, "grupo": "PRUEBAS ESPECIFICAS", "especificacion": "3.80 - 4.20", "orden": 1, "padre": ""},
                       {"id": "S3", "ensayo": "DENSIDAD:", "grupoId": 1, "grupo": "PRUEBAS ESPECIFICAS", "especificacion": "1.00 - 1.10 g/mL", "orden": 2, "padre": ""},
                       {"id": "S2", "ensayo": "DESCRIPCION (Aspecto):", "grupoId": 2, "grupo": "CARACTERISTICAS FISICAS", "especificacion": "Solucion transparente.", "orden": 3, "padre": ""}]
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        filasEq = lambda: e.evaluate("() => [...document.querySelectorAll('section[data-id=\"E2\"] tr[data-id]')].map((t) => t.dataset.id)")
        filasEsp = lambda: e.evaluate("() => [...document.querySelectorAll('section[data-id=\"E5\"] tr[data-id]')].map((t) => t.dataset.id)")
        eq0 = filasEq(); esp0 = filasEsp()
        btn = e.evaluate("() => ({ q: [...document.querySelectorAll('tr[data-id=\"Q1\"] .pp-acc [data-a]')].map((b) => b.textContent), s1: [...document.querySelectorAll('tr[data-id=\"S1\"] .pp-acc [data-a]')].map((b) => b.dataset.a), s2: [...document.querySelectorAll('tr[data-id=\"S2\"] .pp-acc [data-a]')].map((b) => b.dataset.a) })")
        clic = lambda id, a: e.evaluate("([id, a]) => document.querySelector(`tr[data-id=\"${id}\"] [data-a=${a}]`).click()", [id, a])
        clic("Q1", "bajar"); e.wait_for_timeout(120); eq1 = filasEq()
        clic("Q2", "mover-a"); e.wait_for_selector("#m-pos"); e.select_option("#m-pos", ""); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(150); eq2 = filasEq()
        clic("S3", "editar-esp"); e.wait_for_selector("#m-ens"); e.fill("#m-ens", ""); e.click(".pp-modal [data-a=aceptar]"); vacia = e.evaluate("() => !!document.querySelector('#m-ens') && !document.querySelector('#m-err').hidden")
        e.fill("#m-ens", "DENSIDAD (20 C):"); e.fill("#m-esp", "1.02 - 1.08 g/mL"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(150)
        clic("S3", "subir"); e.wait_for_timeout(150); esp1 = filasEsp()
        st = e.evaluate("""() => { const s = window.__pp.estado(); return { cmb: s.CMB.filter((c) => ['equipo', 'utensilio', 'especificacion'].includes(c.clase)).map((c) => [c.clase, c.accion, c.id, c.accion === 'cambiar' ? c.campos.map((x) => x.campo + ':' + x.despues).join('|') : '']),
          tags: [...document.querySelectorAll('tr[data-id="S3"] .pp-tag')].map((x) => x.textContent), antes: [...document.querySelectorAll('tr[data-id="S3"] .pp-antes')].length, W: s.W }; }""")
        e.close()
        r = pg.evaluate("""async ([d, W]) => { const antes = window.sap; try {
          function F(a, b, c) { if (a && typeof a === 'object') { this.filters = a.filters; this.and = a.and; } else { this.path = a; this.op = b; this.value = c; } }
          const modelo = { read: (ruta, o) => setTimeout(() => o.success({ results: ruta.includes('ETIQUETA') ? [] : [] }), 1) };
          window.sap = { ui: { require: (n) => (n === 'sap/ui/model/Filter' ? F : n === 'sap/ui/model/FilterOperator' ? { EQ: 'EQ' } : null), getCore: () => ({ byId: () => null }) } };
          const P = window.__rmdStats.plantilla, N = P.nucleo, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA'), datos = { ...paq, rmd: { ...paq.rmd, mdId: 'MD1' }, tipos: {} };
          const an = { destino: { mdId: 'MD1', codigo: '2202600001', version: 3, estadoIdRmd_iMaestraId: 467, nivelTxt: 'FABRICACION' }, enSap: [], avisos: new Map(), cambios: N.cambios(datos.arbol, W), actual: JSON.parse(JSON.stringify(datos.arbol)), mapa: null };
          const plan = await P.plan(datos, { trabajo: W, guardado: 'x' }, an, modelo, 'PRUEBA');
          const ops = plan.ops.map((o) => [o.accion, o.clase, o.ruta, JSON.stringify(Object.fromEntries(Object.entries(o.datos).filter(([k]) => !/Actualiza$/.test(k))))]);
          // verificación: SAP quedó como se pidió
          const nuevo = JSON.parse(JSON.stringify(datos.arbol)), ne2 = nuevo.estructuras[1], ne5 = nuevo.estructuras[4];
          ne2.equipos.find((x) => x.id === 'Q2').orden = 1; ne2.utensilios[0].orden = 2; ne2.equipos.find((x) => x.id === 'Q1').orden = 3;
          Object.assign(ne5.espec.find((x) => x.id === 'S3'), { ensayo: 'DENSIDAD (20 C):', especificacion: '1.02 - 1.08 g/mL' });
          // rehacer sobre SAP: en SAP cambió el texto de S1 y se agregó un equipo
          const actual = JSON.parse(JSON.stringify(datos.arbol)); actual.estructuras[4].espec[0].especificacion = '3.90 - 4.10'; actual.estructuras[1].equipos.push({ id: 'Q9', equipoId: 'EQ9', codigo: '999', desc: 'OTRO', orden: 4 });
          const rb = N.rebase(datos.arbol, W, actual, null), re2 = rb.trabajo.estructuras[1], re5 = rb.trabajo.estructuras[4];
          return { ops, bloqueos: plan.bloqueos, avisos: plan.avisos, rbEq: N.eqSecuencia(re2).map((y) => y.x.id), rbEsp: re5.espec.map((x) => x.id + ':' + x.ensayo + ':' + x.especificacion), rbConf: rb.conflictos,
            reorden: N.cambios(datos.arbol, W).filter((c) => c.accion === 'mover').map((c) => c.id) };
        } catch (e) { return { error: String(e && e.stack || e).slice(0, 600) }; } finally { window.sap = antes; } }""", [d0, st["W"]])
        if r.get("error"): return False, r["error"]
        ops = r["ops"]
        okUi = (not errs and eq0 == ["Q1", "U1", "Q2"] and esp0 == ["S1", "S3", "S2"] and eq1 == ["U1", "Q1", "Q2"] and eq2 == ["Q2", "U1", "Q1"] and esp1 == ["S3", "S1", "S2"] and vacia
                and btn["q"][:3] == ["Mover a…", "Subir", "Bajar"] and "subir" in btn["s1"] and "editar-esp" in btn["s1"] and "subir" not in btn["s2"] and "editar-esp" in btn["s2"]
                and ["especificacion", "cambiar", "S3", "Descripción:DENSIDAD (20 C):|Especificaciones:1.02 - 1.08 g/mL"] in st["cmb"] and any(c[0] == "especificacion" and c[1] == "mover" for c in st["cmb"])
                and any(c[0] in ("equipo", "utensilio") and c[1] == "mover" for c in st["cmb"]) and "Cambiado" in st["tags"] and "Movido" in st["tags"] and st["antes"] == 2)
        okPlan = (not r["bloqueos"]
                  and ["Cambiar", "especificacion", "/MD_ES_ESPECIFICACION('S3')", json.dumps({"ensayoHijo": "DENSIDAD (20 C):", "especificacion": "1.02 - 1.08 g/mL", "orden": 1}, ensure_ascii=False, separators=(",", ":"))] in ops
                  and sum(1 for o in ops if o[2] == "/MD_ES_ESPECIFICACION('S3')") == 1 and ["Orden", "especificacion", "/MD_ES_ESPECIFICACION('S1')", '{"orden":2}'] in ops
                  and ["Orden", "equipo", "/MD_ES_EQUIPO('Q2')", '{"orden":1}'] in ops and ["Orden", "equipo", "/MD_ES_EQUIPO('Q1')", '{"orden":3}'] in ops and not any(o[2] == "/MD_ES_UTENSILIO('U1')" for o in ops))
        okRb = r["rbEq"] == ["Q2", "U1", "Q1", "Q9"] and r["rbEsp"][:2] == ["S3:DENSIDAD (20 C)::1.02 - 1.08 g/mL", "S1:pH (25 °C)::3.90 - 4.10"] and not r["rbConf"]
        return okUi and okPlan and okRb, json.dumps({"ui": okUi, "plan": okPlan, "rb": okRb, "eq": [eq0, eq1, eq2], "esp": [esp0, esp1], "btn": btn, "vacia": vacia, "st": {k: v for k, v in st.items() if k != "W"}, "r": r, "errores": errs[:3]}, ensure_ascii=False)[:3000]
    @prueba("LN65 Ingreso del borrador · paso que solo usa este RMD (v1.147.0, pedido de Carlos): si se corrige el texto de un paso que tiene una sola fila en todo SAP y es de este RMD Ingresado, se corrige su texto en el catálogo (MERGE /PASO con descripcion) en vez de crear un paso nuevo; si lo usa otro RMD, otra fila de este RMD o el RMD no está Ingresado, se crea un paso nuevo como antes. Además, el cuadro «Marca aquí para poder ingresar» usa los colores del tema (modo claro) y los pasos del catálogo se releen de SAP al abrir")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        r = pg.evaluate("""async (d) => { const antes = window.sap; try {
          function F(a, b, c) { if (a && typeof a === 'object') { this.filters = a.filters; this.and = a.and; } else { this.path = a; this.op = b; this.value = c; } }
          const val = (fs, path) => { let v = null; (fs || []).forEach((f) => { if (f.path === path) v = f.value; (f.filters || []).forEach((g) => { if (g.path === path) v = v == null ? [g.value] : [].concat(v, g.value); }); }); return v; };
          const PASOS = [{ pasoId: 'X2011', codigo: 2011, descripcion: 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.', estructuraId_estructuraId: 'S-PROC', etiquetaId_etiquetaId: 'G-FAB', tipoDatoId_iMaestraId: 446, activo: true, estadoId_iMaestraId: 2 },
            { pasoId: 'X2005', codigo: 2005, descripcion: 'CONDICIONES AMBIENTALES:', estructuraId_estructuraId: 'S-PROC', etiquetaId_etiquetaId: 'G-FAB', tipoDatoId_iMaestraId: 446, activo: true, estadoId_iMaestraId: 2 }];
          let FILAS = {};
          const modelo = { getServiceMetadata: () => ({ dataServices: { schema: [{ entityType: [{ name: 'PASO', property: ['pasoId', 'descripcion', 'usuarioActualiza', 'fechaActualiza'].map((name) => ({ name })) }] }] } }),
            read: (ruta, o) => { const e = ruta.replace(/^\\//, ''); let res = [];
              if (e === 'ETIQUETA') res = [{ etiquetaId: 'G-DOC', descripcion: 'DOCUMENTACION' }, { etiquetaId: 'G-FAB', descripcion: 'FABRICACION' }];
              else if (e === 'PASO') { const c = val(o.filters, 'codigo'), es = val(o.filters, 'estructuraId_estructuraId'), tx = val(o.filters, 'tolower(descripcion)');
                res = tx != null ? [] : c != null ? PASOS.filter((p) => [].concat(c).map(String).includes(String(p.codigo))) : PASOS.filter((p) => p.estructuraId_estructuraId === es).map((p) => ({ ...p, numeracion: true })); }
              else if (e === 'MD_ES_PASO') res = (FILAS[val(o.filters, 'pasoId_pasoId')] || []);
              setTimeout(() => o.success({ results: res }), 2); } };
          window.sap = { ui: { require: (n) => (n === 'sap/ui/model/Filter' ? F : n === 'sap/ui/model/FilterOperator' ? { EQ: 'EQ' } : null), getCore: () => ({ byId: () => null }) } };
          const P = window.__rmdStats.plantilla, N = P.nucleo, arbol = d.arbol;
          arbol.estructuras[2].etiquetas[1].pasos.push({ id: 'P22', pasoId: 'X2011', codigo: '2011', texto: 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.', orden: 3, tipo: 446, vi: null, vf: null, margen: null, depende: null, rpor: false, vb: false, etqCat: 'G-FAB', pm: [] });
          const paq = P.paquete(d.md, arbol, d.cat, 'PRUEBA'), datos = { ...paq, rmd: { ...paq.rmd, mdId: 'MD1' }, tipos: { 446: 'Sin tipo de dato' } };
          const plan = async (W, estado = 467) => { const an = { destino: { mdId: 'MD1', codigo: '2202600001', version: 3, estadoIdRmd_iMaestraId: estado, nivelTxt: 'FABRICACION' }, enSap: [], avisos: new Map(), cambios: N.cambios(datos.arbol, W), actual: JSON.parse(JSON.stringify(datos.arbol)), mapa: null };
            return P.plan(datos, { trabajo: W, guardado: 'x' }, an, modelo, 'PRUEBA'); };
          const editar = (W, id, texto) => { const x = W.estructuras[2].etiquetas[1].pasos.find((y) => y.id === id); Object.assign(x, { texto, codigo: null, pasoId: null, nuevo: true }); };
          const resumen = (r) => ({ bloqueos: r.bloqueos, crear: r.ops.filter((o) => o.accion === 'Crear').length, cambiar: r.ops.filter((o) => o.accion === 'Cambiar').length,
            editar: r.ops.filter((o) => o.accion === 'Editar').map((o) => ({ ruta: o.ruta, datos: Object.keys(o.datos).sort(), desc: o.datos.descripcion, inv: o.inv.datos.descripcion, marca: o.marca })) });
          FILAS = { X2011: [{ mdEstructuraPasoId: 'P22', mdId_mdId: 'MD1', activo: true }] };
          const W1 = JSON.parse(JSON.stringify(datos.arbol)); editar(W1, 'P22', 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS Y UTENSILIOS.'); const a = resumen(await plan(W1));
          FILAS = { X2011: [{ mdEstructuraPasoId: 'P22', mdId_mdId: 'MD1', activo: true }, { mdEstructuraPasoId: 'Z9', mdId_mdId: 'MD9', activo: false }] };
          const W2 = JSON.parse(JSON.stringify(datos.arbol)); editar(W2, 'P22', 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS Y UTENSILIOS.'); const b = resumen(await plan(W2));
          FILAS = { X2011: [{ mdEstructuraPasoId: 'P22', mdId_mdId: 'MD1', activo: true }] };
          const W3 = JSON.parse(JSON.stringify(datos.arbol)); editar(W3, 'P22', 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS Y UTENSILIOS.'); const c = resumen(await plan(W3, 465));
          FILAS = { X2005: [{ mdEstructuraPasoId: 'P20', mdId_mdId: 'MD1', activo: true }, { mdEstructuraPasoId: 'P21', mdId_mdId: 'MD1', activo: true }] };
          const W4 = JSON.parse(JSON.stringify(datos.arbol)); editar(W4, 'P21', 'CONDICIONES AMBIENTALES DE LA SALA:'); const e4 = resumen(await plan(W4));
          return { a, b, c, e4 };
        } catch (e) { return { error: String(e && e.stack || e).slice(0, 600) }; } finally { window.sap = antes; } }""", d0)
        if r.get("error"): return False, r["error"]
        a, b, c, e4 = r["a"], r["b"], r["c"], r["e4"]
        css = pg.evaluate("""() => { const st = [...document.querySelectorAll('style')].map((x) => x.textContent).join('\\n'); const m = /\\.rmd-ing-conf \\{[^}]*\\}/.exec(st); return m ? m[0] : ''; }""")
        js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rmd-ui-mejoras.user.js"), encoding="utf-8").read()
        ok = (not a["bloqueos"] and a["crear"] == 0 and a["cambiar"] == 0 and len(a["editar"]) == 1
              and a["editar"][0]["ruta"] == "/PASO('X2011')" and a["editar"][0]["datos"] == ["descripcion", "fechaActualiza", "usuarioActualiza"]
              and a["editar"][0]["desc"] == "VERIFICAR LA LIMPIEZA DE LOS EQUIPOS Y UTENSILIOS." and a["editar"][0]["inv"] == "VERIFICAR LA LIMPIEZA DE LOS EQUIPOS." and a["editar"][0]["marca"]["id"] == "P22"
              and not b["bloqueos"] and b["crear"] == 1 and not b["editar"] and not c["editar"] and any("no está Ingresado" in x for x in c["bloqueos"]) and not e4["bloqueos"] and e4["crear"] == 1 and not e4["editar"]
              and "var(--rmd-superficie)" in css and "var(--rmd-texto)" in css and "#1d2733" not in css
              and "PP_TTL_PASOS" in js and "ppCatalogoAlDia(datos" in js)
        return ok, json.dumps({"r": r, "css": css}, ensure_ascii=False)[:2500]
    @prueba("LN61 Ingreso del borrador · insumos en los pasos (v1.136.0, regla de Carlos): el cambio de cantidad de un insumo dentro de un paso se graba (cantidadInsumo de su fila); el insumo agregado (en un paso existente o en uno nuevo) se graba como «Agregar Insumo» del portal (aPasoInsumoPaso con el insumo de la receta del RMD, tipo de dato de los insumos, 3 decimales) y la receta recalcula cantidadRm; un insumo que no está en la receta bloquea")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        r = pg.evaluate("""async (d) => { const antes = window.sap; try {
          function F(a, b, c) { if (a && typeof a === 'object') { this.filters = a.filters; this.and = a.and; } else { this.path = a; this.op = b; this.value = c; } }
          const val = (fs, path) => { let v = null; (fs || []).forEach((f) => { if (f.path === path) v = f.value; (f.filters || []).forEach((g) => { if (g.path === path) v = v == null ? [g.value] : [].concat(v, g.value); }); }); return v; };
          const RE = [{ estructuraRecetaInsumoId: 'RI1', mdId_mdId: 'MD1', mdRecetaId_mdRecetaId: 71, Component: '1000000846', Matnr: '1000000846', Maktx: 'BROMURO DE ROCURONIO APIROGENO', CompQty: '0.300', CompUnit: 'KGP', cantidadRm: null, activo: true },
            { estructuraRecetaInsumoId: 'RI2', mdId_mdId: 'MD1', mdRecetaId_mdRecetaId: 71, Component: '2500000010', Matnr: '2500000010', Maktx: 'AGUA PARA INYECCION CSP', CompQty: '30', CompUnit: 'L', cantidadRm: '10.000', activo: true }];
          const PASOS = [{ pasoId: 'X2011', codigo: 2011, descripcion: 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.', estructuraId_estructuraId: 'S-PROC', etiquetaId_etiquetaId: 'G-FAB', tipoDatoId_iMaestraId: 446, activo: true, estadoId_iMaestraId: 2 }];
          const leidas = [];
          const modelo = { read: (ruta, o) => { const e = ruta.replace(/^\\//, ''); leidas.push(e); let res = [];
            if (e === 'MD_ES_RE_INSUMO') res = RE; else if (e === 'ETIQUETA') res = [{ etiquetaId: 'G-DOC', descripcion: 'DOCUMENTACION' }, { etiquetaId: 'G-FAB', descripcion: 'FABRICACION' }];
            else if (e === 'PASO') { const c = val(o.filters, 'codigo'); res = PASOS.filter((p) => c != null && [].concat(c).map(String).includes(String(p.codigo))); }
            setTimeout(() => o.success({ results: res }), 2); } };
          window.sap = { ui: { require: (n) => (n === 'sap/ui/model/Filter' ? F : n === 'sap/ui/model/FilterOperator' ? { EQ: 'EQ' } : null), getCore: () => ({ byId: () => null }) } };
          const P = window.__rmdStats.plantilla, N = P.nucleo, arbol = d.arbol;
          arbol.estructuras[2].etiquetas[1].pasos[1].pm = [{ id: 'MI1', pasoId: null, codigo: null, texto: 'AGUA PARA INYECCION CSP', orden: 1, tipo: 438, insumo: true, comp: '2500000010', mat: 'AGUA PARA INYECCION CSP', cant: '10', um: 'L', insId: 'RI2' }];
          const paq = P.paquete(d.md, arbol, d.cat, 'PRUEBA'), datos = { ...paq, rmd: { ...paq.rmd, mdId: 'MD1' }, tipos: { 438: 'Número' } };
          const plan = async (W) => { const an = { destino: { mdId: 'MD1', codigo: '2202600001', version: 3, estadoIdRmd_iMaestraId: 467, nivelTxt: 'FABRICACION' }, enSap: [], avisos: new Map(), cambios: N.cambios(datos.arbol, W), actual: JSON.parse(JSON.stringify(datos.arbol)), mapa: null };
            return P.plan(datos, { trabajo: W, guardado: 'x' }, an, modelo, 'PRUEBA'); };
          const W = JSON.parse(JSON.stringify(datos.arbol)), L = W.estructuras[2].etiquetas[1].pasos;
          L[1].pm[0].cant = '12.5';
          L[1].pm.push({ id: 'n:1', insumo: true, comp: '2500000010', mat: 'AGUA PARA INYECCION CSP', texto: 'AGUA PARA INYECCION CSP', cant: 20, um: 'L', insId: 'RI2', codigo: null, pasoId: null, nuevo: false, tipo: null });
          L.push({ id: 'n:2', texto: 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.', codigo: '2011', pasoId: 'X2011', nuevo: false, tipo: 446, etqCat: 'G-FAB', pm: [{ id: 'n:3', insumo: true, comp: '1000000846', mat: 'BROMURO DE ROCURONIO APIROGENO', texto: 'BROMURO DE ROCURONIO APIROGENO', cant: '0.1', um: 'KGP', insId: 'RI1', codigo: null, pasoId: null }] });
          const r1 = await plan(W);
          const ops = r1.ops.map((o) => ({ accion: o.accion, clase: o.clase, ruta: o.ruta, fase: o.fase, d: o.datos.aPasoInsumoPaso ? (({ cantidadInsumo, Component, Matnr, CompUnit, tipoDatoId_iMaestraId, decimales, orden, estructuraRecetaInsumoId_estructuraRecetaInsumoId: ins, pasoId_mdEstructuraPasoId: padre, mdId_mdId }) => ({ cantidadInsumo, Component, Matnr, CompUnit, tipoDatoId_iMaestraId, decimales, orden, ins, padreNuevo: String(padre) !== 'P21', mdId_mdId }))(o.datos.aPasoInsumoPaso[0]) : o.datos.cantidadInsumo !== undefined ? { cantidadInsumo: o.datos.cantidadInsumo } : o.datos.cantidadRm !== undefined ? { cantidadRm: o.datos.cantidadRm, inv: o.inv.datos.cantidadRm } : null }));
          const W2 = JSON.parse(JSON.stringify(datos.arbol)); W2.estructuras[2].etiquetas[1].pasos[1].pm.push({ id: 'n:9', insumo: true, comp: '7777777', mat: 'OTRO', texto: 'OTRO', cant: 1, um: 'KG', insId: null, codigo: null, pasoId: null });
          const r2 = await plan(W2);
          return { bloqueos: r1.bloqueos, manual: r1.manual, avisos: r1.avisos, ops, crear: r1.ops.filter((o) => o.accion === 'Crear').length, bloq2: r2.bloqueos, leidas: [...new Set(leidas)] };
        } catch (e) { return { error: String(e && e.stack || e).slice(0, 600) }; } finally { window.sap = antes; } }""", d0)
        if r.get("error"): return False, r["error"]
        ops = r["ops"]; ins = [o for o in ops if o["d"] and "Component" in o["d"]]; cant = [o for o in ops if o["d"] and list(o["d"].keys()) == ["cantidadInsumo"]]; rm = {o["ruta"]: o["d"] for o in ops if o["d"] and "cantidadRm" in o["d"]}
        ok = (not r["bloqueos"] and not r["manual"] and r["crear"] == 0
              and cant == [{"accion": "Cantidad", "clase": "pm", "ruta": "/MD_ES_PASO_INSUMO_PASO('MI1')", "fase": 2, "d": {"cantidadInsumo": "12.500"}}]
              and len(ins) == 2 and next(o for o in ins if o["d"]["ins"] == "RI2")["d"] == {"cantidadInsumo": 20, "Component": "2500000010", "Matnr": "2500000010", "CompUnit": "L", "tipoDatoId_iMaestraId": 438, "decimales": 3, "orden": 2, "ins": "RI2", "padreNuevo": False, "mdId_mdId": "MD1"}
              and [(o["d"]["cantidadInsumo"], o["d"]["padreNuevo"], o["d"]["orden"]) for o in ins if o["d"]["ins"] == "RI1"] == [(0.1, True, 1)]
              and rm == {"/MD_ES_RE_INSUMO('RI2')": {"cantidadRm": 32.5, "inv": 10}, "/MD_ES_RE_INSUMO('RI1')": {"cantidadRm": 0.1, "inv": None}}
              and any("7777777" in b and "receta" in b for b in r["bloq2"]))
        return ok, json.dumps(r, ensure_ascii=False)[:2500]
    @prueba("LN60 Plantilla para Producción · v1.135.0: un paso que ya existe en SAP y se agrega aquí también se configura (Check de conformidad → «Configuración» tipo 432 sin tocar lo demás); la vista previa usa los decimales elegidos; los botones no llevan íconos")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        e.evaluate("() => document.querySelector('tr[data-id=\"P10\"] [data-a=agregar]').click()"); e.wait_for_selector("#m-texto")
        e.fill("#m-texto", "AGITAR DURANTE 15 MINUTOS."); e.wait_for_timeout(500)
        visible = e.evaluate("() => { const l = document.querySelector('#m-reg-l'); return !!l && !l.hidden && !!l.offsetParent; }")
        nota = e.inner_text("#m-reg-nota"); iconos = e.evaluate("() => document.querySelectorAll('.pp-reg-op i').length")
        e.click(".pp-reg-op[data-reg=check]"); e.wait_for_timeout(100)
        e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(300)
        r = e.evaluate("""() => { const s = window.__pp.estado(), l = s.W.estructuras[2].etiquetas[0].pasos, it = l.find((y) => y.id.startsWith('n:')); return { it: it && { codigo: it.codigo, nuevo: it.nuevo, registro: it.registro, tipo: it.tipo, dt: it.dt }, tags: [...document.querySelectorAll('tr[data-id="' + it.id + '"] .pp-tag')].map((t) => t.textContent.trim()), errores: s.contar.errores }; }""")
        # número con 2 decimales: la casilla de ejemplo los muestra
        e.evaluate("() => document.querySelector('tr[data-id=\"P10\"] [data-a=agregar]').click()"); e.wait_for_selector("#m-texto"); e.fill("#m-texto", "PESO DEL GRANEL (KG):"); e.wait_for_timeout(500)
        e.click(".pp-reg-op[data-reg=numero]"); e.wait_for_timeout(100); p0 = e.inner_text("#m-reg-prev"); e.select_option("#m-dec", "2"); e.wait_for_timeout(100); p2 = e.inner_text("#m-reg-prev")
        e.click(".pp-reg-op[data-reg=rango]"); e.wait_for_timeout(100); e.fill("#m-vi", "20"); e.fill("#m-vf", "25.5"); e.select_option("#m-dec", "1"); e.wait_for_timeout(100); pr = e.inner_text("#m-reg-prev")
        e.close()
        w = pg.evaluate("() => { const f = window.__rmdStats.plantilla.dtEscritura; return f({ tipo: 432, edit: false, solo: ['tipo', 'edit'] }, ['tipo', 'edit'], false); }")
        ok = (not errs and visible and "ya existe en SAP" in nota and iconos == 0 and r["it"] and r["it"]["codigo"] and not r["it"]["nuevo"] and r["it"]["registro"] == "check" and r["it"]["dt"] == {"tipo": 432, "edit": False, "solo": ["tipo", "edit"]}
              and any("Anota: Un check" in t for t in r["tags"]) and r["errores"] == 0 and p0 == "0" and p2 == "0.00" and pr == "20.0 – 25.5"
              and w.get("tipoDatoId_iMaestraId") == 432 and w.get("edit") is False and "decimales" not in w and "estadoCC" not in w and "clvModelo" not in w and "automatico" not in w)
        return ok, json.dumps({"visible": visible, "nota": nota, "iconos": iconos, "r": r, "prev": [p0, p2, pr], "w": w, "errores": errs[:3]}, ensure_ascii=False)[:1500]
    @prueba("LN59 Importar borrador · por partes (v1.134.0): con más de 4 cambios la revisión del portal muestra los filtros (Todos, Pasos nuevos, Con avisos, Comentarios…) que dejan ver solo esas filas, y en el paso nuevo lo que Producción indicó que se anota («Producción anota: … → tipo · rango»)")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        r = pg.evaluate("""async (d) => { try { const P = window.__rmdStats.plantilla, N = P.nucleo, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA'), W = JSON.parse(JSON.stringify(d.arbol)), T = W.estructuras[2].etiquetas;
          Object.assign(T[0].pasos[2], { texto: 'TEMPERATURA DEL GRANEL AL FINALIZAR (C):', codigo: null, pasoId: null, nuevo: true, etqCat: null, registro: 'rango', tipo: 443, vi: '20', vf: '25', decN: '1' });
          T[0].pasos[0].quitado = true; T[0].pasos[1].quitado = true; T[1].comentario = 'Revisar con el jefe.'; T[1].pasos.push({ id: 'n:50', texto: 'PESO DEL GRANEL (KG):', codigo: null, nuevo: true, registro: 'numero', tipo: 438, decN: '2', pm: [] });
          const an = (dt, pr) => { const c = N.cambios(dt.arbol, pr.trabajo); return { destino: { mdId: 'MD1', codigo: '2202600001', version: 3, estado: 'Ingresado' }, base: { estado: 'Ingresado' }, lin: { versiones: [] }, cambios: c, avisos: N.avisos(pr.trabajo, {}), enSap: [], conflictos: [], nuevos: c.filter((x) => x.nuevo).map((x) => ({ c: x, texto: x.despues })) }; };
          const prop = { solicitud: { nombre: 'Ana' }, guardado: new Date().toISOString(), trabajo: W }, v = P.revisar(paq, prop, an(paq, prop), async (dt, pr) => an(dt, pr));
          await new Promise((ok) => setTimeout(ok, 200));
          const visibles = () => [...v.cuerpo.querySelectorAll('.rmd-pp-tc tbody tr')].filter((tr) => getComputedStyle(tr).display !== 'none').length;
          const bots = [...v.cuerpo.querySelectorAll('.rmd-pp-filtros [data-pf]')].map((b) => b.dataset.pf + ':' + b.textContent.trim() + (b.disabled ? ':off' : ''));
          const todos = visibles(); v.cuerpo.querySelector('[data-pf="nuevo"]').click(); const nuevos = visibles(); v.cuerpo.querySelector('[data-pf="com"]').click(); const coms = visibles(); v.cuerpo.querySelector('[data-pf=""]').click(); const otraVez = visibles();
          const anota = [...v.cuerpo.querySelectorAll('.rmd-pp-anota')].map((x) => x.textContent); v.cerrar();
          return { bots, todos, nuevos, coms, otraVez, anota }; } catch (e) { return { error: String(e) }; } }""", d0)
        ok = (not r.get("error") and len(r["bots"]) == 7 and r["todos"] >= 5 and r["nuevos"] == 2 and r["coms"] == 1 and r["otraVez"] == r["todos"]
              and any("Rango" in a and "20 a 25" in a for a in r["anota"]) and any("2 dec." in a for a in r["anota"]))
        return ok, json.dumps(r, ensure_ascii=False)[:1500]
    @prueba("LN50 Borrador de Producción · insumos (v1.102): «＋ Insumo» en un paso de fabricación lista los insumos de la receta, propone lo que falta repartir y queda como «Agregar (insumo)»; «✎ Cantidad» ajusta un insumo ya puesto (cambio «Cantidad»; desde la v1.136.0 sin el aviso de la Lista de Materiales: en un paso se graba), una cantidad inválida es error y pasarse de la receta avisa; ppSinInsumosNuevos (ya sin uso en el ingreso, ver LN61) sigue sacando el insumo nuevo")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        d0["arbol"]["estructuras"][2]["etiquetas"][1]["pasos"][1]["pm"] = [{"id": "MI1", "pasoId": None, "codigo": None, "texto": "AGUA PARA INYECCION CSP", "orden": 1, "tipo": 433, "insumo": True, "comp": "2500000010", "mat": "AGUA PARA INYECCION CSP", "cant": "10", "um": "L", "insId": "RI2"}]
        for i, x in enumerate(d0["arbol"]["estructuras"][3]["insumos"]): x["id"] = "RI" + str(i + 1)
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        botones = e.evaluate("() => ({ paso: !!document.querySelector('tr[data-id=\"P20\"] [data-a=agregar-ins]'), cuadro: !!document.querySelector('tr[data-id=\"P1\"] [data-a=agregar-ins]'), ins: [...document.querySelectorAll('tr[data-id=\"MI1\"] .pp-acc [data-a]')].map((b) => b.dataset.a) })")
        e.evaluate("() => document.querySelector('tr[data-id=\"P20\"] [data-a=agregar-ins]').click()"); e.wait_for_selector("#m-q")
        todos = e.evaluate("() => [...document.querySelectorAll('#m-res [data-comp]')].map((b) => b.dataset.comp)")
        e.fill("#m-q", "agua inyec"); e.wait_for_timeout(100); filtro = e.evaluate("() => [...document.querySelectorAll('#m-res [data-comp]')].map((b) => b.dataset.comp)")
        e.click("#m-res [data-comp='2500000010']"); propuesta = e.input_value("#m-cant")
        e.fill("#m-cant", "25"); e.wait_for_timeout(50); pasa = e.inner_text("#m-ins-av")
        e.fill("#m-cant", "20"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(300)
        e.evaluate("() => document.querySelector('tr[data-id=\"MI1\"] [data-a=editar-ins]').click()"); e.wait_for_selector("#m-cant"); lm = "Lista de Materiales" in e.inner_text(".pp-modal"); e.fill("#m-cant", "abc"); e.click(".pp-modal [data-a=aceptar]"); sigue = e.evaluate("() => !!document.querySelector('#m-cant')")
        e.fill("#m-cant", "12,5"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(300)
        st = e.evaluate("""() => { const s = window.__pp.estado(); return { cmb: s.CMB.filter((c) => c.insumo).map((c) => [c.accion, c.despues || (c.campos || []).map((x) => x.antes + '>' + x.despues).join()]), av: s.AV.filter(([id]) => id === 'MI1' || String(id).startsWith('n:')).map(([, l]) => l.map((a) => a.nivel).join()), lmAv: (s.AV.find(([id]) => id === 'MI1') || [, []])[1].some((a) => a.nivel === 'aviso' && a.texto.includes('Lista de Materiales')), tags: [...document.querySelectorAll('tr[data-id=\"MI1\"] .pp-tag')].map((x) => x.textContent), W: s.W }; }""")
        e.close()
        r = pg.evaluate("""(W) => { const P = window.__rmdStats.plantilla, man = [], t = P.sinInsumosNuevos(W, man), p = t.estructuras[2].etiquetas[1].pasos; return { pm: p.map((x) => (x.pm || []).map((m) => m.id)), man }; }""", st["W"])
        ok = (not errs and botones == {"paso": True, "cuadro": False, "ins": ["editar-ins", "agregar", "agregar-ins", "subir", "bajar", "quitar", "comentar"]} and todos == ["1000000846", "2500000010", "9999999"] and filtro == ["2500000010"]
              and propuesta == "20" and "suman 35" in pasa and sigue
              and st["cmb"] == [["agregar", "AGUA PARA INYECCION CSP (2500000010) 20 L"], ["cantidad", "10 L>12.5 L"]] and "Cantidad" in st["tags"] and not lm and not st["lmAv"]   # v1.136.0: la cantidad en un paso sí se cambia en el RMD (sin aviso de Lista de Materiales)
              and r["pm"] == [[], ["MI1"]] and len(r["man"]) == 1 and "2500000010" in r["man"][0])
        return ok, json.dumps({"botones": botones, "todos": todos, "filtro": filtro, "propuesta": propuesta, "pasa": pasa, "sigue": sigue, "lm": lm, "st": {k: v for k, v in st.items() if k != "W"}, "plan": r, "errores": errs[:3]}, ensure_ascii=False)[:1800]
    @prueba("LN52 Borrador de Producción · cantidad de insumos visible (v1.104.2): junto a cada cantidad (tabla de Insumos y el insumo dentro de un paso) hay un ✎ siempre visible; en la tabla de Insumos cambia la cantidad de la receta con el aviso de la Lista de Materiales (cambio «Cantidad (insumo)», fila marcada, antes tachado), «Dejar la de SAP» lo deshace y el rehacer sobre SAP conserva la cantidad")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        d0["arbol"]["estructuras"][2]["etiquetas"][1]["pasos"][1]["pm"] = [{"id": "MI1", "pasoId": None, "codigo": None, "texto": "AGUA PARA INYECCION CSP", "orden": 1, "tipo": 433, "insumo": True, "comp": "2500000010", "mat": "AGUA PARA INYECCION CSP", "cant": "10", "um": "L", "insId": "RI2"}]
        for i, x in enumerate(d0["arbol"]["estructuras"][3]["insumos"]): x["id"] = "RI" + str(i + 1)
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        vis = e.evaluate("""() => { const v = (s) => { const b = document.querySelector(s); return !!b && getComputedStyle(b).display !== 'none' && getComputedStyle(b).opacity !== '0' && b.getBoundingClientRect().width > 0; };
          return { receta: v('tr[data-id="ins:RI2"] .pp-cant-ed'), paso: v('tr[data-id="MI1"] .pp-cant-ed'), filas: document.querySelectorAll('.pp-ins tr[data-id^="ins:"]').length }; }""")
        e.click('tr[data-id="ins:RI2"] .pp-cant-ed'); e.wait_for_selector("#m-cant"); dlg = e.inner_text(".pp-modal"); propuesta = e.input_value("#m-cant")
        e.fill("#m-cant", "0"); e.click(".pp-modal [data-a=aceptar]"); sigue = e.evaluate("() => !!document.querySelector('#m-cant')")
        e.fill("#m-cant", "32,5"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(250)
        st = e.evaluate("""() => { const s = window.__pp.estado(), tr = document.querySelector('tr[data-id="ins:RI2"]');
          return { cmb: s.CMB.filter((c) => c.receta).map((c) => [c.accion, c.clase, c.campos.map((x) => x.antes + '>' + x.despues).join()]), av: (s.AV.find(([id]) => id === 'ins:RI2') || [, []])[1].map((a) => a.nivel + ':' + a.texto.slice(0, 40)),
            cam: tr.classList.contains('cam'), antes: (tr.querySelector('.pp-cant-antes') || {}).textContent, nueva: (tr.querySelector('.pp-cant-nueva') || {}).textContent, panel: [...document.querySelectorAll('.pp-cmb.cantidad b')].map((x) => x.textContent), W: s.W }; }""")
        rb = pg.evaluate("""([b, W]) => { const N = window.__rmdStats.plantilla.nucleo, r = N.rebase(b, W, JSON.parse(JSON.stringify(b))); return { cant: r.trabajo.estructuras[3].insumos[1].cantNueva, apl: r.aplicados }; }""", [d0["arbol"], st["W"]])
        e.click('tr[data-id="ins:RI2"] .pp-cant-ed'); e.wait_for_selector("#m-cant"); e.click(".pp-modal [data-a=sap]"); e.wait_for_timeout(200)
        fin = e.evaluate("() => window.__pp.estado().CMB.filter((c) => c.receta).length")
        e.close()
        ok = (not errs and vis == {"receta": True, "paso": True, "filas": 2} and "Lista de Materiales" in dlg and propuesta == "30" and sigue
              and st["cmb"] == [["cantidad", "insumo", "30 L>32.5 L"]] and any(a.startswith("aviso:El cambio en la cantidad") for a in st["av"]) and st["cam"] and st["antes"] == "30.000" and st["nueva"] == "32.500"
              and st["panel"] == ["Cantidad (insumo)"] and rb == {"cant": "32.5", "apl": 1} and fin == 0)
        return ok, json.dumps({"vis": vis, "dlg": dlg[:200], "propuesta": propuesta, "sigue": sigue, "st": {k: v for k, v in st.items() if k != "W"}, "rb": rb, "fin": fin, "errores": errs[:3]}, ensure_ascii=False)[:1800]
    @prueba("LN55 Motivo CARACTERIZACION en versiones nuevas (v1.107.0): «Nueva Versión» pulsado a mano en la ventana del RMD y aceptado → el script busca la versión nueva (por linaje y por mdIdVersionAnt, con el Motivo) y, si quedó con CARACTERIZACION, muestra el aviso con código, versión, etapa, planta y de qué versión se copió; con «Cancelar» no busca ni avisa. UI5 y el modelo OData simulados (solo lectura)")
    def _():
        pg.evaluate("""() => {
          window.__car = { antes: window.sap, creada: false, lecturas: [] };
          function F(a, b, c) { if (a && typeof a === 'object') { this.filters = a.filters; this.and = a.and; } else { this.path = a; this.op = b; this.value = c; } }
          const md = (mdId, codigo, version, motivo, extra) => Object.assign({ mdId, codigo, version, codigoversionprincipal: '2202504506', motivoId: { descripcion: motivo } }, extra || {});
          const modelo = { read: (ruta, o) => {
            window.__car.lecturas.push({ ruta, filtros: (o.filters || []).map((f) => (f.filters || [f]).map((x) => [x.path, x.op, x.value])), expand: (o.urlParameters || {}).$expand });
            const l = [md(501, '2202504506', 1, 'CONTROL DE CAMBIO'), md(502, '2202609344', 3, 'CARACTERIZACION')];
            if (window.__car.creada) l.push(md(777, '2202609999', 4, 'Caracterización', { mdIdVersionAnt: 502, descripcion: 'MENTHOLATUM NF UNG (L)', nivelTxt: 'Fabricación', sucursalId: { contenido: 'PLANTA LIMA' } }));
            setTimeout(() => o.success({ results: l }), 30); } };
          const vista = { getModel: (n) => (n === 'mainModelv2' ? modelo : n === 'asociarDatos' ? { getData: () => ({ mdId: 502, codigo: '2202609344', version: 3, codigoversionprincipal: '2202504506', descripcion: 'MENTHOLATUM NF UNG (L)' }) } : null) };
          const reg = { btnExpCar: { mEventRegistry: { press: [{ oListener: { getView: () => vista } }] } } };
          window.sap = { ui: { getCore: () => ({ byId: (id) => reg[id] }), require: (n) => (n === 'sap/ui/model/Filter' ? F : null) } };
          document.getElementById('app').insertAdjacentHTML('afterbegin', '<button id="btnExpCar" title="Exportar">E</button>');
        }""")
        abrir(pg, PRECAUCIONES, titulo="2202609344 - MENTHOLATUM NF UNG (L)")
        pg.evaluate("""() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop();
          d.querySelector('.sapMListHdr').insertAdjacentHTML('beforeend', '<button id="btnNuevaVersion" title="Nueva Versión">NV</button>');
          d.querySelector('#btnNuevaVersion').addEventListener('click', () => {           // el «portal»: confirma y, si se acepta, crea la versión
            const m = document.createElement('div'); m.className = 'sapMDialog sapMMessageDialog'; m.setAttribute('role', 'alertdialog');
            m.innerHTML = '<header><h2 class="sapMTitle">Confirmación</h2></header><section>¿Desea generar una nueva versión del RMD?</section><footer><button>Aceptar</button><button>Cancelar</button></footer>';
            m.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => { m.remove(); if (b.textContent === 'Aceptar') setTimeout(() => { window.__car.creada = true; }, 300); }));
            document.body.appendChild(m); }); }""")
        r = {}
        pg.locator("#btnNuevaVersion").click(); pg.wait_for_timeout(600)
        pg.locator(".sapMMessageDialog button", has_text="Aceptar").click()
        pg.wait_for_selector(".rmd-caract", timeout=15000)
        r["aviso"] = pg.evaluate("() => { const v = document.querySelector('.rmd-caract'); return { titulo: v.querySelector('h3').textContent, texto: v.querySelector('.rmd-modal-cuerpo').textContent.replace(/\\s+/g, ' ').trim(), botones: [...v.querySelectorAll('.rmd-modal-pie button')].map((b) => b.textContent) }; }")
        r["lectura"] = pg.evaluate("() => window.__car.lecturas[window.__car.lecturas.length - 1]")
        pg.locator(".rmd-caract .rmd-modal-pie button", has_text="Entendido").click(); pg.wait_for_timeout(300)
        r["cerrado"] = pg.evaluate("!document.querySelector('.rmd-caract')")
        # con «Cancelar»: ni busca la versión nueva ni avisa
        pg.evaluate("() => { window.__car.creada = false; window.__car.lecturas = []; }")
        pg.locator("#btnNuevaVersion").click(); pg.wait_for_timeout(600)
        pg.locator(".sapMMessageDialog button", has_text="Cancelar").click(); pg.wait_for_timeout(6500)
        r["cancelar"] = pg.evaluate("() => ({ aviso: !!document.querySelector('.rmd-caract'), lecturas: window.__car.lecturas.length })")
        pg.evaluate("() => { window.sap = window.__car.antes; document.getElementById('btnExpCar').remove(); }")
        cerrar_todo(pg)
        t = r["aviso"]["texto"]
        filtros = [x for g in r["lectura"]["filtros"] for x in g]
        ok = (r["aviso"]["titulo"] == "Motivo CARACTERIZACION en la versión nueva" and all(x in t for x in ("Caracterización", "2202609999", "v4", "MENTHOLATUM NF UNG (L)", "Fabricación", "PLANTA LIMA", "copiado de la v3", "«Editar RM»"))
              and r["aviso"]["botones"] == ["Entendido"] and r["cerrado"] and ["mdIdVersionAnt", "EQ", 502] in filtros and ["codigoversionprincipal", "EQ", "2202504506"] in filtros
              and "motivoId" in r["lectura"]["expand"] and not r["cancelar"]["aviso"] and r["cancelar"]["lecturas"] <= 1)
        return ok, json.dumps(r, ensure_ascii=False)[:1800]
    @prueba("LN54 Borrador de Producción · pasos nuevos idénticos (v1.106.0): dos procesos menores nuevos con el mismo texto en la misma lista se crean una sola vez: el primero dice «Se creará en SAP · 2 lugares», el otro «Usa el mismo paso nuevo» con su aviso, y «A crear» cuenta 1; en otra sección es otro paso")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        r = e.evaluate("""() => { const s = window.__pp.estado(), p = s.W.estructuras[2].etiquetas[0].pasos[1];
          p.pm = [{ id: 'n:900', pasoId: null, codigo: null, texto: 'VELOCIDAD  INICIAL (NIVEL 40 - 80):', orden: 1, tipo: 443, registro: 'rango', vi: '40', vf: '80', margen: '10', nuevo: true }];
          window.__pp.duplicar([p.id]); const s2 = window.__pp.estado(), l = s2.W.estructuras[2].etiquetas[0].pasos, c = l.find((y) => y.copiaDe === p.id), m2 = c.pm[0];
          const tag = (id) => [...document.querySelectorAll(`tr[data-id="${id}"] .pp-tag.crea`)].map((x) => x.textContent).join('|');
          const av = (id) => (s2.AV.find(([k]) => k === id) || [, []])[1].map((a) => a.texto).join('|');
          return { t1: tag('n:900'), t2: tag(m2.id), a1: av('n:900'), a2: av(m2.id), nuevos: s2.contar.nuevos, mismo: m2.texto }; }""")
        N = pg.evaluate("""() => { const N = window.__rmdStats.plantilla.nucleo; return [N.claveNueva('E1', null, ' Velocidad  inicial:'), N.claveNueva('E1', null, 'VELOCIDAD INICIAL:'), N.claveNueva('E2', null, 'VELOCIDAD INICIAL:')]; }""")
        e.close()
        ok = (not errs and "· 2 lugares" in r["t1"] and r["t2"] == "★ Usa el mismo paso nuevo" and not r["a1"] and not r["a2"] and r["nuevos"] == 1
              and N[0] == N[1] and N[1] != N[2])
        return ok, json.dumps({"r": r, "N": N, "errores": errs[:3]}, ensure_ascii=False)[:1500]
    @prueba("LN53 Borrador de Producción · insumo como proceso menor (v1.105.0): cada proceso menor e insumo de un paso tiene «＋ Insumo debajo»; el diálogo elige la posición dentro del paso (por defecto debajo de esa fila), la lista sale de la sección INSUMOS con la cantidad cambiada allí (✎) y propone lo que falta repartir; el insumo nuevo queda justo debajo")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        d0["arbol"]["estructuras"][2]["etiquetas"][1]["pasos"][1]["pm"] = [{"id": "MP1", "pasoId": "PM9", "codigo": "9001", "texto": "MEZCLAR 5 MINUTOS", "orden": 1, "tipo": 446},
            {"id": "MI1", "pasoId": None, "codigo": None, "texto": "AGUA PARA INYECCION CSP", "orden": 2, "tipo": 433, "insumo": True, "comp": "2500000010", "mat": "AGUA PARA INYECCION CSP", "cant": "10", "um": "L", "insId": "RI2"}]
        for i, x in enumerate(d0["arbol"]["estructuras"][3]["insumos"]): x["id"] = "RI" + str(i + 1)
        comp = d0["arbol"]["estructuras"][3]["insumos"][1]["comp"]
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        bots = e.evaluate("""() => ['MP1', 'MI1'].map((id) => [...document.querySelectorAll(`tr[data-id="${id}"] .pp-acc [data-a]`)].map((b) => b.dataset.a))""")
        e.click('tr[data-id="ins:RI2"] .pp-cant-ed'); e.wait_for_selector("#m-cant"); e.fill("#m-cant", "32,5"); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(200)
        e.evaluate("() => document.querySelector('tr[data-id=\"MP1\"] [data-a=\"agregar-ins\"]').click()"); e.wait_for_selector("#m-pos")
        pos = e.evaluate("() => { const s = document.querySelector('#m-pos'); return [s.value, s.options.length]; }")
        e.click(f'#m-res [data-comp="{comp}"]'); e.wait_for_timeout(100); propuesta = e.input_value("#m-cant"); lista = e.inner_text(f'#m-res [data-comp="{comp}"]')
        e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(250)
        orden = e.evaluate("() => window.__pp.estado().W.estructuras[2].etiquetas[1].pasos[1].pm.map((m) => m.id.startsWith('n:') ? 'nuevo:' + m.comp + ':' + m.cant : m.id)")
        e.close()
        ok = (not errs and all("agregar-ins" in b for b in bots) and pos == ["MP1", 3] and propuesta == "22.5" and "receta 32.5" in lista.replace(",", ".")
              and orden == ["MP1", f"nuevo:{comp}:22.5", "MI1"])
        return ok, json.dumps({"bots": bots, "pos": pos, "propuesta": propuesta, "lista": lista, "orden": orden, "errores": errs[:3]}, ensure_ascii=False)[:1500]
    @prueba("LN51 Borrador de Producción · varios pasos (v1.104): «⧉ Duplicar» copia el paso con sus procesos menores (ids nuevos, mismo código, el repetido es solo info); Ctrl+clic y Shift+clic marcan pasos; la barra los baja y sube juntos, los copia y «Pegar aquí al final» los pega en otra lista; arrastrar un paso de SAP a otra lista lo deja «Quitado» y agrega su copia; «Mover a…» lleva los marcados a otra lista; quitar en conjunto borra los nuevos")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        html = pg.evaluate("async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); return P.html(await P.empacar(paq), null, 'Prueba'); }", d0)
        e = PP_CTX.new_page(); e.set_viewport_size({"width": 1400, "height": 900}); errs = []; e.on("pageerror", lambda x: errs.append(str(x)[:200]))
        e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000)
        LISTAS = "() => { const s = window.__pp.estado(), t = s.W.estructuras[2].etiquetas; return { t1: t[0].pasos.map((p) => p.id + (p.quitado ? '(q)' : '')), t2: t[1].pasos.map((p) => p.id + (p.quitado ? '(q)' : '')), marc: s.marcados, porta: s.porta ? s.porta.length : 0 }; }"
        clic = lambda sel, **k: e.click(sel, position={"x": 60, "y": 6}, **k)
        e.evaluate("() => document.querySelector('tr[data-id=\"P11\"] [data-a=duplicar]').click()"); e.wait_for_timeout(150)
        dup = e.evaluate("""() => { const s = window.__pp.estado(), l = s.W.estructuras[2].etiquetas[0].pasos, c = l[2]; return { ids: l.map((p) => p.id), copia: { codigo: c.codigo, copiaDe: c.copiaDe, pm: c.pm.map((m) => [m.id.startsWith('n:'), m.codigo, m.texto]) }, marc: s.marcados,
          av: (s.AV.find(([id]) => id === c.id) || [, []])[1].map((a) => a.nivel + ':' + a.texto), cmb: s.CMB.filter((x) => x.id === c.id).map((x) => [x.accion, (x.pm || []).map((m) => m.codigo)]), barra: !!document.querySelector('.pp-multi') }; }""")
        e.keyboard.press("Escape"); e.wait_for_timeout(80); trasEsc = e.evaluate(LISTAS)["marc"]
        clic("tr[data-id='P10']", modifiers=["Control"]); clic("tr[data-id='P12']", modifiers=["Shift"]); marc = e.evaluate(LISTAS)
        cajas = e.evaluate("() => document.querySelectorAll('.pp-doc.multi tr.marc').length")
        e.click(".pp-multi [data-a=m-bajar]"); bajado = e.evaluate(LISTAS)["t1"]
        e.click(".pp-multi [data-a=m-subir]"); subido = e.evaluate(LISTAS)["t1"]
        e.click(".pp-multi [data-a=m-copiar]"); e.wait_for_timeout(50); porta = e.evaluate(LISTAS)["porta"]
        e.click(".pp-pegar[data-lista='etq:T2']"); e.wait_for_timeout(100); pegado = e.evaluate(LISTAS)
        e.keyboard.press("Escape"); e.wait_for_timeout(50)
        # arrastre con eventos del DOM (el drag_and_drop de Playwright deja colgado el Chrome sin pantalla)
        e.evaluate("""([a, b]) => { const src = document.querySelector(a), dst = document.querySelector(b), dt = new DataTransfer(), r = dst.getBoundingClientRect(), o = { bubbles: true, cancelable: true, dataTransfer: dt, clientX: r.left + 60, clientY: r.top + 3 };
          src.dispatchEvent(new DragEvent('dragstart', o)); dst.dispatchEvent(new DragEvent('dragover', o)); dst.dispatchEvent(new DragEvent('drop', o)); document.querySelector('#app').dispatchEvent(new DragEvent('dragend', o)); }""", ["tr[data-id='P20']", "tr[data-id='P10']"])
        e.wait_for_timeout(150); arrastre = e.evaluate(LISTAS)
        e.click(".pp-multi [data-a=m-limpiar]"); clic("tr[data-id='P12']", modifiers=["Control"])
        e.click(".pp-multi [data-a=m-mover]"); e.wait_for_selector("#m-lista")
        opciones = e.evaluate("() => [...document.querySelectorAll('#m-lista option')].map((o) => o.textContent)")
        e.select_option("#m-lista", index=[i for i, t in enumerate(opciones) if "FABRICACION" in t][0]); e.click(".pp-modal [data-a=aceptar]"); e.wait_for_timeout(150); movido = e.evaluate(LISTAS)
        e.click(".pp-multi [data-a=m-quitar]"); e.wait_for_timeout(100); quitado = e.evaluate(LISTAS)
        e.keyboard.press("Control+z"); e.wait_for_timeout(100); deshecho = e.evaluate(LISTAS)
        e.close()
        n = lambda l: [x for x in l if not x.startswith("n:")]
        c = dup["ids"][2] if len(dup["ids"]) > 2 else ""
        ok = (not errs and dup["ids"][:2] == ["P10", "P11"] and c.startswith("n:") and dup["ids"][3:] == ["P12", "P13"] and dup["copia"]["codigo"] == "2002" and dup["copia"]["copiaDe"] == "P11"
              and dup["copia"]["pm"] == [[True, "3001", "N° DE REPORTE:"]] and dup["marc"] == [c] and dup["barra"] and not any(a.startswith("info:") for a in dup["av"]) and dup["cmb"] == [["agregar", ["3001"]]]
              and trasEsc == [] and marc["marc"] == ["P10", "P11", c, "P12"] and cajas == 4
              and bajado == ["P13", "P10", "P11", c, "P12"] and subido == ["P10", "P11", c, "P12", "P13"] and porta == 4
              and pegado["t2"][:2] == ["P20", "P21"] and len(pegado["t2"]) == 6 and all(x.startswith("n:") for x in pegado["t2"][2:]) and len(pegado["marc"]) == 4
              and arrastre["t1"][0].startswith("n:") and arrastre["t1"][1:] == ["P10", "P11", c, "P12", "P13"] and arrastre["t2"][:2] == ["P20(q)", "P21"] and arrastre["marc"] == [arrastre["t1"][0]]
              and any("FABRICACION" in t for t in opciones) and "P12(q)" in movido["t1"] and movido["t2"][-1].startswith("n:") and movido["marc"] == [movido["t2"][-1]]
              and quitado["t2"] == movido["t2"][:-1] and quitado["marc"] == [] and deshecho["t2"] == movido["t2"])
        return ok, json.dumps({"dup": dup, "esc": trasEsc, "marc": marc, "cajas": cajas, "bajado": bajado, "subido": subido, "porta": porta, "pegado": pegado, "arrastre": arrastre, "opciones": opciones, "movido": movido, "quitado": quitado, "deshecho": deshecho, "errores": errs[:3]}, ensure_ascii=False)[:2400]
    @prueba("LN32 Importar el borrador a prueba de errores (v1.45): se reconoce por su contenido (da igual el nombre o la extensión del archivo), aguanta BOM, saltos de línea y atributos distintos, y cada daño (cortado, dañado, sin borrador, de otra plantilla, no es un borrador) se explica con su mensaje")
    def _():
        if not PP_GUARDADO: return False, "LN28 no dejó archivo"
        r = pg.evaluate("""async ([h, d0]) => { const P = window.__rmdStats.plantilla, ok = async (t) => { try { const x = await P.leer(t); return x.prop.solicitud.nombre; } catch (e) { return 'ERR ' + e.message; } }, out = {};
          const gt = (t, id) => t.indexOf('>', t.indexOf('id="' + id + '"')) + 1, fin = (t, desde) => t.indexOf('</script>', desde);
          out.original = await ok(h); out.bomcrlf = await ok(String.fromCharCode(65279) + h.split(String.fromCharCode(10)).join(String.fromCharCode(13, 10)));
          out.atributos = await ok(h.replace('<script id="rmd-datos"', "<script type='application/octet-stream' id='rmd-datos'").replace('<script id="rmd-borrador" type="application/json">', '<script   type="application/json"   id=rmd-borrador >'));
          out.cortado = await ok(h.slice(0, h.indexOf('<script id="rmd-datos"') + 120));
          const g1 = gt(h, 'rmd-datos'); out.base64 = await ok(h.slice(0, g1) + 'AAAA'.repeat(100) + h.slice(g1 + 400));
          out.sinBorrador = await ok(P.html(await P.empacar(P.paquete(d0.md, d0.arbol, d0.cat, 'X')), null, 'x'));
          const k = h.indexOf('"huella":"', h.indexOf('id="rmd-borrador"')) + 10; out.otra = await ok(h.slice(0, k) + 'zzzzzz' + h.slice(k + 6));
          const g2 = gt(h, 'rmd-borrador'); out.json = await ok(h.slice(0, g2) + '{"tipo": nope' + h.slice(fin(h, g2)));
          out.noEs = await ok('hola mundo, esto no es un borrador');
          const f1 = new File([h], 'Documento sin titulo (3)', { type: '' }), f2 = new File([h], 'foto.png.txt', { type: 'text/plain' }), f3 = new File(['x'.repeat(2000)], 'borrador.html'), f4 = new File(['x'], 'borrador.html');
          out.archivos = [!!(await P.archivo(f1)).texto, !!(await P.archivo(f2)).texto, (await P.archivo(f3)).error, (await P.archivo(f4)).error];
          return out; }""", [PP_GUARDADO[0], pg.evaluate("(" + PP_DATOS_JS + ")()")])
        ok = (r["original"] == "Ana Prueba" and r["bomcrlf"] == "Ana Prueba" and r["atributos"] == "Ana Prueba" and "incompleto" in r["cortado"] and "dañados" in r["base64"] and "todavía no tiene un borrador" in r["sinBorrador"]
              and "no corresponde" in r["otra"] and "dañada" in r["json"] and "no es un borrador" in r["noEs"] and r["archivos"][:2] == [True, True] and "no es un borrador" in r["archivos"][2] and "vacío" in r["archivos"][3])
        return ok, json.dumps(r, ensure_ascii=False)[:1800]
    @prueba("LN33 Rehacer el borrador sobre el RMD actual (v1.46, datos de mentira): lo de Producción se vuelve a aplicar sobre lo que hay hoy en SAP (quitar, cambiar, agregar tras su paso anterior, mover, equipos, comentarios), lo que SAP cambió se conserva y lo que tocaron los dos se avisa sin pisar")
    def _():
        r = pg.evaluate("((d) => { const N = window.__rmdStats.plantilla.nucleo, base = d.arbol, W = JSON.parse(JSON.stringify(base)), A = JSON.parse(JSON.stringify(base));" + """
          const T1 = W.estructuras[2].etiquetas[0], T2 = W.estructuras[2].etiquetas[1], a1 = A.estructuras[2].etiquetas[0], a2 = A.estructuras[2].etiquetas[1];
          // Producción: cambia P11 a otro paso, quita P12, agrega uno nuevo tras P10, sube P13, quita un equipo, agrega otro, comenta T2
          Object.assign(T1.pasos[1], { texto: 'VERIFICAR LA LIMPIEZA DE LOS EQUIPOS.', codigo: '2012', pasoId: null, nuevo: false });
          T1.pasos[2].quitado = true; T1.pasos.splice(1, 0, { id: 'n:1', texto: 'ENJUAGAR CON AGUA PURIFICADA.', codigo: null, nuevo: true, pm: [] });
          const p13 = T1.pasos.splice(4, 1)[0]; T1.pasos.splice(2, 0, p13);
          W.estructuras[1].equipos[0].quitado = true; W.estructuras[1].equipos.push({ id: 'n:6', equipoId: 'EQ2', codigo: '40100796', ref: 'SEL-BAL-08', desc: 'BALANZA-OHAUS-R31P30' }); T2.comentario = 'Revisar con el jefe.';
          // SAP: cambió el texto de P11 (choca), quitó P21, agregó S1 al final de T1 y cambió el texto de P20
          a1.pasos[1].texto = 'OTRO TEXTO QUE PUSO SAP.'; a1.pasos.push({ id: 'S1', texto: 'NUEVO EN SAP', codigo: '9001', pm: [] }); a2.pasos = a2.pasos.filter((x) => x.id !== 'P21'); a2.pasos[0].texto = 'P20 CAMBIADO EN SAP';
          const rb = N.rebase(base, W, A), R = rb.trabajo, t1 = R.estructuras[2].etiquetas[0].pasos, t2 = R.estructuras[2].etiquetas[1].pasos;
          const c = N.cambios(A, R).map((x) => x.clase + '|' + x.accion + '|' + x.id + '|' + (x.nuevo ? 'nuevo' : ''));
          return { orden: t1.map((x) => x.id + (x.quitado ? '(q)' : '')), p11: t1.find((x) => x.id === 'P11').texto, s1: t1.some((x) => x.id === 'S1'), t2: t2.map((x) => x.id + ':' + x.texto.slice(0, 9)), com: R.estructuras[2].etiquetas[1].comentario, aplicados: rb.aplicados, conflictos: rb.conflictos.map((x) => x.slice(0, 220)), cambios: c, eq: R.estructuras[1].equipos.map((x) => x.id + (x.quitado ? '(q)' : '')) }; })""" + "((" + PP_DATOS_JS + ")())")
        ok = (r["orden"][0] == "P10" and r["orden"][1] == "n:1" and "P12(q)" in r["orden"] and r["orden"].index("P13") < r["orden"].index("P11") and r["s1"] and r["p11"] == "OTRO TEXTO QUE PUSO SAP."
              and len(r["conflictos"]) == 1 and "P11" not in r["conflictos"][0] and "cambió en SAP y en el borrador" in r["conflictos"][0] and r["t2"] == ["P20:P20 CAMBI"] and r["com"] == "Revisar con el jefe."
              and r["eq"][0] == "Q1(q)" and r["eq"][-1] == "n:6" and any(x.startswith("paso|agregar|n:1|") for x in r["cambios"]) and any(x.startswith("paso|quitar|P12") for x in r["cambios"]))
        return ok, json.dumps(r, ensure_ascii=False)[:1700]
    @prueba("LN34 Elementos de baja (v1.47): solo MONT y AEQS (accesorio) no son baja; PTBO, NOAC y similares sí; sin estado no se marca")
    def _():
        r = pg.evaluate("() => { const f = window.__rmdStats.bajas.equipoDeBaja; return ['MONT-Montado', 'AEQS-Asignado al equipo superior', 'PTBO-Petición de borrado', 'NOAC-Objeto no activo', '', undefined].map((x) => f(x)); }")
        return r == [False, False, True, True, False, False], json.dumps(r)
    @prueba("LN35 Animaciones (v1.53, v1.167): el indicador de espera (tres puntos de Fiori, sin brillo del borde desde la v1.167) solo acompaña «Ver todas las OP» y las esperas de los Excel de reporte (ventanas marcadas como reporte); en cualquier otra ventana del script el mensaje de espera queda en texto, los tres puntos de SAP y su capa de espera se dejan como los dibuja el portal (sin capa propia ni esfera), y copiar no anima el icono")
    def _():
        r = pg.evaluate("""async () => {
          const O = window.__rmdStats.orbes, esperar = (ms) => new Promise((ok) => setTimeout(ok, ms));
          const pinta = ['searching', 'composing'].every((e) => { const c = O.orbe(e, 64); document.body.appendChild(c); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 0 ? 1 : 0; c.remove(); return n > 10; });
          const ventana = (reporte, texto) => { const f = document.createElement('div'); f.className = 'rmd-modal-fondo'; f.innerHTML = '<div class="rmd-modal' + (reporte ? ' rmd-v-reporte' : '') + '"><h3>Prueba</h3><div class="rmd-modal-cuerpo"><p class="rmd-progreso rmd-espera">' + texto + '</p></div><div class="rmd-modal-pie"></div></div>'; document.body.appendChild(f); return f; };
          const normal = ventana(false, 'Leyendo los pasos…'), rep = ventana(true, 'Armando el Excel con 10 master…');
          await esperar(1700);
          const a = { normal: normal.querySelectorAll('canvas.rmd-orbe').length, brilloNormal: !!normal.querySelector('.rmd-beam'), reporte: !!rep.querySelector('canvas.rmd-orbe-64'), brilloReporte: !!rep.querySelector('.rmd-modal > .rmd-beam') };
          normal.remove(); rep.remove();
          const bi = document.createElement('div'); bi.className = 'sapUiLocalBusyIndicator sapUiLocalBusyIndicatorSizeBig'; bi.style.cssText = 'position: fixed; left: 100px; top: 100px; width: 300px; height: 200px'; bi.innerHTML = '<div class="sapUiLocalBusyIndicatorAnimation"><div></div><div></div><div></div></div>';
          document.body.appendChild(bi);
          const capa = document.createElement('div'); capa.id = 'sapUiBusyIndicator'; capa.style.cssText = 'position: fixed; inset: 0; display: block'; capa.innerHTML = '<div class="sapUiLocalBusyIndicator"><div class="sapUiLocalBusyIndicatorAnimation"></div></div>'; document.body.appendChild(capa);
          await esperar(900);
          const b = { orbeEnPuntos: !!bi.querySelector('canvas.rmd-orbe'), puntos: getComputedStyle(bi.querySelector('.sapUiLocalBusyIndicatorAnimation')).display, capaPropia: !!document.querySelector('.rmd-eg'), puntosCapa: getComputedStyle(capa.querySelector('.sapUiLocalBusyIndicatorAnimation')).opacity };
          bi.remove(); capa.remove();
          const btn = document.createElement('button'); btn.innerHTML = '<svg viewBox="0 0 16 16"></svg>'; document.body.appendChild(btn); O.confirmarCopia(btn); await esperar(50);
          const c = { swap: !!btn.querySelector('.rmd-ico-swap'), clase: btn.className }; btn.remove();
          await esperar(300);
          return { pinta, a, b, c, esperaGlobal: 'esperaGlobal' in O, vivos: O.vivos() };
        }""")
        ok = (r["pinta"] and r["a"] == {"normal": 0, "brilloNormal": False, "reporte": True, "brilloReporte": False} and not r["b"]["orbeEnPuntos"] and r["b"]["puntos"] != "none" and not r["b"]["capaPropia"]
              and r["b"]["puntosCapa"] == "1" and not r["c"]["swap"] and "rmd-copiado" not in r["c"]["clase"] and not r["esperaGlobal"])
        return ok, json.dumps(r, ensure_ascii=False)[:1500]

    # ── Vista móvil (v1.51): se prueba con el tamaño de pantalla (390 px) sobre la maqueta ──
    def movil_estado():
        return pg.evaluate("() => { const b = document.getElementById('rmd-ui-buscar'); return { clase: document.documentElement.classList.contains('rmd-movil'), buscar: document.documentElement.classList.contains('rmd-movil') && !(b && b.isConnected && !b.hidden), activo: window.__rmdStats.movil.activo() }; }")

    def tamano(w, h=844): pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(600)

    @prueba("LN38 Vista móvil (v1.51): con 390 y 700 px la página pasa sola a la vista móvil (clase rmd-movil, sin botón de búsqueda desde la v1.57) y con 760 o 1415 px no; el panel NO tiene control de vista móvil; un modo guardado «si» / «no» se respeta y «auto» vuelve a decidir por el ancho; «Restablecer» lo devuelve a automático; apagar las mejoras la retira por completo")
    def _():
        r = {"escritorio": movil_estado()}
        tamano(760); r["760"] = movil_estado()
        tamano(700); r["700"] = movil_estado()
        tamano(390); r["telefono"] = movil_estado()
        r["controles"] = pg.evaluate("document.querySelectorAll('#rmd-ui-panel .rmd-movil-sel, #rmd-ui-panel [data-vm]').length")
        pg.evaluate("window.__rmdStats.movil.modo('no')"); pg.wait_for_timeout(500); r["nunca"] = movil_estado()
        tamano(1415); pg.evaluate("window.__rmdStats.movil.modo('si')"); pg.wait_for_timeout(500); r["siempre"] = {**movil_estado(), "guardado": pg.evaluate("JSON.parse(localStorage.getItem('rmdUiMejoras')).vistaMovil")}
        pg.evaluate("window.__rmdStats.movil.modo('auto')"); pg.wait_for_timeout(500); r["auto"] = {**movil_estado(), "guardado": pg.evaluate("JSON.parse(localStorage.getItem('rmdUiMejoras')).vistaMovil || null")}
        pg.evaluate("window.__rmdStats.movil.modo('si')"); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('rmd-ui-panel').open = true"); pg.wait_for_timeout(150); pg.locator("#rmd-ui-panel .rmd-restablecer").click(); pg.wait_for_timeout(500)
        r["restablecido"] = {**movil_estado(), "guardado": pg.evaluate("JSON.parse(localStorage.getItem('rmdUiMejoras')).vistaMovil || null")}
        tamano(390); pg.locator("#rmd-ui-panel input[data-k=activo]").click(); pg.wait_for_timeout(600); r["apagado"] = movil_estado()
        pg.locator("#rmd-ui-panel input[data-k=activo]").click(); pg.wait_for_timeout(600); r["encendido"] = movil_estado()
        pg.evaluate("document.getElementById('rmd-ui-panel').open = false"); tamano(1415, 886)
        ok = (r["escritorio"] == {"clase": False, "buscar": False, "activo": False} and r["760"]["clase"] is False and r["700"] == {"clase": True, "buscar": True, "activo": True}
              and r["telefono"] == {"clase": True, "buscar": True, "activo": True} and r["controles"] == 0
              and r["nunca"] == {"clase": False, "buscar": False, "activo": False} and r["siempre"] == {"clase": True, "buscar": True, "activo": True, "guardado": "si"}
              and r["auto"] == {"clase": False, "buscar": False, "activo": False, "guardado": None} and r["restablecido"] == {"clase": False, "buscar": False, "activo": False, "guardado": None}
              and r["apagado"]["clase"] is False and not r["apagado"]["buscar"] and r["encendido"]["clase"] is True and r["encendido"]["buscar"])
        return ok, json.dumps(r, ensure_ascii=False)[:1500]

    @prueba("LN39 Vista móvil, tablas como tarjetas: en 390 px la ventana de pasos ocupa toda la pantalla, su tabla se reconoce (pasos, con selección), cada celda lleva su nombre y las filas son tarjetas (sin cabecera ni desborde); un campo vacío y deshabilitado no ocupa sitio y uno editable sí; al volver a escritorio se quitan todas las marcas")
    def _():
        tamano(390); abrir(pg, PRECAUCIONES); pg.wait_for_timeout(600)
        pg.evaluate("() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(); const tr = d.querySelector('tbody tr'); const i = tr.querySelectorAll('input')[1]; i.id = 'dep-prueba'; i.disabled = true; }"); pg.wait_for_timeout(700)
        medir = """() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), t = d.querySelector('table.sapMListTbl'), tr = t.querySelector('tbody tr.sapMListTblRow'), r = d.getBoundingClientRect();
          const td = (c) => tr.querySelector('td[data-rmd-col=' + c + ']'), lab = (c) => td(c) ? getComputedStyle(td(c), '::before').content : null, de = document.documentElement;
          return { tipo: t.dataset.rmdMov, sel: t.dataset.rmdSel, dlg: [Math.round(r.width), Math.round(r.height)], thead: getComputedStyle(t.querySelector('thead')).display, fila: getComputedStyle(tr).display, tabla: getComputedStyle(t).display, anchoTabla: Math.round(t.getBoundingClientRect().width),
            etq: td('descripcion') && td('descripcion').dataset.rmdEtq, labOrden: lab('orden'), labDesc: lab('descripcion'), vacio: td('depende') && td('depende').dataset.rmdVacio, vacioVisible: td('depende') && getComputedStyle(td('depende')).display, tipoVisible: td('tipo-dato') && getComputedStyle(td('tipo-dato')).display,
            desborde: de.scrollWidth - innerWidth, marcas: document.querySelectorAll('[data-rmd-mov], td[data-rmd-col], td[data-rmd-etq], td[data-rmd-vacio]').length }; }"""
        a = pg.evaluate(medir)
        pg.evaluate("document.getElementById('dep-prueba').disabled = false"); pg.wait_for_timeout(700)
        b = pg.evaluate("() => { const td = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop().querySelector('tbody tr td[data-rmd-col=depende]'); return { vacio: td.dataset.rmdVacio || null, display: getComputedStyle(td).display }; }")
        tamano(1415, 886); pg.wait_for_timeout(300)
        c = pg.evaluate("() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), t = d.querySelector('table.sapMListTbl'), r = d.getBoundingClientRect(); return { dlg: Math.round(r.width), thead: getComputedStyle(t.querySelector('thead')).display, tabla: getComputedStyle(t).display, marcas: document.querySelectorAll('[data-rmd-mov], td[data-rmd-col], td[data-rmd-etq], td[data-rmd-vacio]').length }; }")
        cerrar_todo(pg)
        ok = (a["tipo"] == "pasos" and a["sel"] == "1" and a["dlg"] == [390, 844] and a["thead"] == "none" and a["fila"] == "flex" and a["tabla"] == "block" and a["anchoTabla"] <= 390 and a["etq"] == "Descripción" and a["labOrden"] == '"Orden"' and a["labDesc"] == "none"
              and a["vacio"] == "1" and a["vacioVisible"] == "none" and a["tipoVisible"] != "none" and a["desborde"] <= 0 and a["marcas"] > 10
              and b == {"vacio": None, "display": "block"} and c["dlg"] > 1000 and c["thead"] != "none" and c["tabla"] != "block" and c["marcas"] == 0)
        return ok, json.dumps({"movil": a, "habilitado": b, "escritorio": c}, ensure_ascii=False)[:1500]

    @prueba("LN40 Vista móvil, filtros plegables: en 390 px la barra de filtros deja a la vista los dos primeros campos y el último, esconde los del medio tras «Más filtros» (que cuenta los que están en uso), el botón no cuelga del layout de SAP (su reflow() escribe en el último hijo) y «Menos filtros» los vuelve a mostrar; en escritorio no hay nada")
    def _():
        tamano(1415, 886)
        pg.evaluate("""() => { const l = document.createElement('div'); l.className = 'sapUiAFLayout'; l.id = '__layoutPrueba'; l.style.cssText = 'position:relative;display:flex;flex-wrap:wrap';
          l.innerHTML = [1, 2, 3, 4, 5, 6].map((i) => '<div class="sapUiAFLayoutItem" style="flex:1 1 160px"><input placeholder="campo ' + i + '"></div>').join('') + '<div class="sapUiAFLayoutEnd" style="position:absolute;right:0;bottom:0"><button id="prueba--btnGo">Ir</button></div><div class="sapUiAFLayoutItem sapUiAFLayoutSpacer"></div>';
          const c = document.createElement('div'); c.id = 'celda-filtros'; c.appendChild(l); document.body.appendChild(c); }"""); pg.wait_for_timeout(500)
        est = """() => { const l = document.getElementById('__layoutPrueba'), it = [...l.querySelectorAll(':scope > .sapUiAFLayoutItem:not(.sapUiAFLayoutSpacer)')], b = l.nextElementSibling;
          return { estado: l.dataset.rmdFiltros || null, visibles: it.map((x) => getComputedStyle(x).display !== 'none'), extra: it.map((x) => x.dataset.rmdExtra === '1'), boton: b && b.classList.contains('rmd-filtros-mas') ? b.textContent : null, hijoDelLayout: !!l.querySelector(':scope > .rmd-filtros-mas'), expandido: b && b.getAttribute('aria-expanded') }; }"""
        r = {"escritorio": pg.evaluate(est)}
        tamano(390); r["plegado"] = pg.evaluate(est)
        pg.evaluate("document.querySelectorAll('#__layoutPrueba input')[3].value = 'ING'"); pg.evaluate("window.__rmdStats.movil.gestionar()"); pg.wait_for_timeout(200); r["enUso"] = pg.evaluate(est)
        pg.evaluate("document.querySelector('.rmd-filtros-mas').click()"); pg.wait_for_timeout(300); r["abierto"] = pg.evaluate(est)
        pg.evaluate("document.querySelector('.rmd-filtros-mas').click()"); pg.wait_for_timeout(300); r["plegado2"] = pg.evaluate(est)
        tamano(1415, 886); pg.wait_for_timeout(300); r["vuelta"] = pg.evaluate(est)
        pg.evaluate("document.getElementById('celda-filtros').remove()")
        ok = (r["escritorio"]["estado"] is None and r["escritorio"]["boton"] is None and all(r["escritorio"]["visibles"])
              and r["plegado"]["estado"] == "plegado" and r["plegado"]["visibles"] == [True, True, False, False, False, True] and r["plegado"]["boton"] == "Más filtros" and not r["plegado"]["hijoDelLayout"] and r["plegado"]["expandido"] == "false"
              and r["enUso"]["boton"] == "Más filtros · 1 en uso" and r["abierto"]["estado"] == "abierto" and all(r["abierto"]["visibles"]) and r["abierto"]["boton"] == "Menos filtros" and r["abierto"]["expandido"] == "true"
              and r["plegado2"]["visibles"] == [True, True, False, False, False, True] and r["vuelta"]["estado"] is None and r["vuelta"]["boton"] is None and not any(r["vuelta"]["extra"]) and all(r["vuelta"]["visibles"]))
        return ok, json.dumps(r, ensure_ascii=False)[:1600]

    @prueba("LN41 Vista móvil, lo del script: en 390 px no hay botón de búsqueda (la paleta se retiró en la v1.57); el panel de ajustes es una hoja inferior; las ventanas del script (Reglas) ocupan la pantalla sin desbordar y los avisos pequeños siguen centrados; en escritorio la paleta no tiene «×» y la ventana no es de pantalla completa")
    def _():
        tamano(390); r = {}
        r["sinBuscar"] = pg.evaluate("!document.getElementById('rmd-ui-buscar') || document.getElementById('rmd-ui-buscar').hidden")
        pg.evaluate("document.getElementById('rmd-ui-panel').open = true"); pg.wait_for_timeout(300)
        r["panel"] = pg.evaluate("() => { const c = document.querySelector('#rmd-ui-panel .rmd-panel-cuerpo'), b = c.getBoundingClientRect(); return { pos: getComputedStyle(c).position, ancho: Math.round(b.width), dentro: b.left >= 0 && b.right <= innerWidth, tam: getComputedStyle(document.querySelector('#rmd-ui-panel summary')).width }; }")
        pg.locator("#rmd-ui-panel .rmd-abrir-reglas").click(); pg.wait_for_timeout(700)
        r["ventana"] = pg.evaluate("() => { const m = document.querySelector('.rmd-modal'), b = m.getBoundingClientRect(), c = m.querySelector('.rmd-modal-cuerpo'); return { tam: [Math.round(b.width), Math.round(b.height)], desbordeCuerpo: c.scrollWidth - c.clientWidth, pagina: document.documentElement.scrollWidth - innerWidth }; }")
        pg.evaluate("document.querySelectorAll('.rmd-modal-fondo').forEach((x) => x.remove())")
        pg.evaluate("window.__maq.mensaje('Aviso', 'Prueba de mensaje del portal')"); pg.wait_for_timeout(300); pg.evaluate("document.querySelectorAll('.sapMMessageDialog').forEach((x) => x.remove())")
        pg.evaluate("() => { const f = document.createElement('div'); f.className = 'rmd-modal-fondo'; f.innerHTML = '<div class=\"rmd-modal rmd-modal-aviso\"><div class=\"rmd-aviso-cab\"><h3>Aviso</h3></div><div class=\"rmd-modal-cuerpo\"><p>Texto de prueba</p></div><div class=\"rmd-modal-pie\"><button class=\"rmd-btn\">Entendido</button></div></div>'; document.body.appendChild(f); }"); pg.wait_for_timeout(300)
        r["aviso"] = pg.evaluate("() => { const b = document.querySelector('.rmd-modal-aviso').getBoundingClientRect(); return { ancho: Math.round(b.width), alto: Math.round(b.height), cx: Math.round(b.left + b.width / 2), cy: Math.round(b.top + b.height / 2) }; }")
        pg.evaluate("document.querySelectorAll('.rmd-modal-fondo').forEach((x) => x.remove())"); pg.evaluate("document.getElementById('rmd-ui-panel').open = false")
        tamano(1415, 886)
        pg.evaluate("document.getElementById('rmd-ui-panel').open = true"); pg.locator("#rmd-ui-panel .rmd-abrir-reglas").click(); pg.wait_for_timeout(500)
        r["ventanaEscritorio"] = pg.evaluate("() => { const b = document.querySelector('.rmd-modal').getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; }")
        pg.evaluate("document.querySelectorAll('.rmd-modal-fondo').forEach((x) => x.remove())")
        ok = (r["sinBuscar"]
              and r["panel"]["pos"] == "fixed" and r["panel"]["dentro"] and r["panel"]["ancho"] >= 370 and r["panel"]["tam"] == "44px"
              and r["ventana"]["tam"] == [390, 844] and r["ventana"]["desbordeCuerpo"] <= 0 and r["ventana"]["pagina"] <= 0
              and r["aviso"]["ancho"] <= 366 and abs(r["aviso"]["cx"] - 195) <= 2 and 150 < r["aviso"]["cy"] < 700
              and r["ventanaEscritorio"][0] < 1300 and r["ventanaEscritorio"][1] < 886)
        return ok, json.dumps(r, ensure_ascii=False)[:1500]

    @prueba("LN42 Pasadas del script (v1.52): marcar o desmarcar la casilla de una fila de la lista de pasos lanza UNA sola pasada (antes tres: la del observador, la del clic y, 600 ms después, la de la firma de las tablas, que contaba la selección); un clic fuera de la selección y escribir en un campo siguen provocando su pasada; buscar el botón «Exportar» no mide el diseño de cada botón de la página")
    def _():
        tamano(1415, 886); abrir(pg, PRECAUCIONES); pg.wait_for_timeout(1500)
        def pasadas(accion, espera=1700):
            n0 = pg.evaluate("window.__rmdStats.ajustes"); accion(); pg.wait_for_timeout(espera); return pg.evaluate("window.__rmdStats.ajustes") - n0
        fila = pg.locator(".sapMDialog:not(.sapMMessageDialog) tbody tr").nth(3)
        r = {"marcar": pasadas(lambda: fila.locator("td.sapMListTblSelCol [role=checkbox]").click())}
        r["marcada"] = pg.evaluate("[...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog) tbody tr')][3].querySelector('td.sapMListTblSelCol [role=checkbox]').getAttribute('aria-checked')")
        r["desmarcar"] = pasadas(lambda: fila.locator("td.sapMListTblSelCol [role=checkbox]").click())
        r["clic_fuera"] = pasadas(lambda: pg.locator(".sapMDialog:not(.sapMMessageDialog) h2").first.click())
        r["escribir"] = pasadas(lambda: (pg.locator(".sapMDialog:not(.sapMMessageDialog) tbody tr").nth(2).locator("input").first.click(), pg.keyboard.type("x"), pg.keyboard.press("Tab")))
        # botón «Exportar»: con 600 botones en la página, buscarlo no debe medir el diseño de cada uno
        r["botones_medidos"] = pg.evaluate("""() => { document.body.insertAdjacentHTML('beforeend', '<div id="relleno-botones">' + '<button title="otro">x</button>'.repeat(600) + '</div>'); let n = 0; const orig = Element.prototype.getClientRects;
          Element.prototype.getClientRects = function () { if (this.tagName === 'BUTTON') n++; return orig.apply(this, arguments); };
          const t0 = performance.now(); window.__rmdStats.ajustes; document.dispatchEvent(new Event('change', { bubbles: true, cancelable: true })); return new Promise((res) => setTimeout(() => { Element.prototype.getClientRects = orig; document.getElementById('relleno-botones').remove(); res(n); }, 400)); }""")
        cerrar_todo(pg)
        ok = r["marcada"] == "true" and r["marcar"] == 1 and r["desmarcar"] == 1 and r["clic_fuera"] >= 1 and r["escribir"] >= 1 and r["botones_medidos"] < 200
        return ok, json.dumps(r, ensure_ascii=False)

    @prueba("LN43 Descripción con saltos de línea (v1.52): el texto que el portal marca para respetar espacios y saltos (sapMTextRenderWhitespaceWrap) se dibuja con white-space pre-wrap en las ventanas del script, en escritorio y en el teléfono — la fracción del cálculo de Rendimiento queda en sus líneas, con el numerador y el denominador a cada lado de la barra —, y el resto de los textos de las celdas siguen ajustándose (normal)")
    def _():
        formula = "CALCULO DE RENDIMIENTO (%):\n\n" + " " * 37 + "CANT. OBTENIDA \nRENDIMIENTO (%) =  " + "-" * 30 + " x 100\n" + " " * 38 + "CANT. TEORICA"
        geometria = """() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), trs = d.querySelectorAll('tbody tr'), normal = trs[0].querySelector('.sapMText'), sp = trs[1].querySelector('.sapMText');
          const nodo = sp.firstChild, palabras = []; const re = /\\S+/g; let m; while ((m = re.exec(nodo.nodeValue))) { const r = document.createRange(); r.setStart(nodo, m.index); r.setEnd(nodo, m.index + m[0].length); const b = r.getBoundingClientRect(); palabras.push([m[0], Math.round(b.left), Math.round(b.top), Math.round(b.right)]); }
          const por = (t) => palabras.filter((p) => p[0] === t); const barra = palabras.find((p) => /^-{10,}$/.test(p[0])), cants = por('CANT.');
          return { normal: getComputedStyle(normal).whiteSpace, formula: getComputedStyle(sp).whiteSpace, lineas: [...new Set(palabras.map((p) => p[2]))].length,
                   orden: !!barra && cants.length === 2 && palabras[0][2] < cants[0][2] && cants[0][2] < barra[2] && barra[2] < cants[1][2],
                   numeradorSobreBarra: !!barra && cants.length === 2 && cants[0][1] >= barra[1] - 20 && cants[0][1] < barra[3], denominadorBajoBarra: !!barra && cants.length === 2 && cants[1][1] >= barra[1] - 20 && cants[1][1] < barra[3] }; }"""
        r = {}
        for nombre, ancho in (("escritorio", 1415), ("telefono", 390)):
            tamano(ancho, 886 if ancho > 700 else 844)
            abrir(pg, [{"desc": "CANTIDAD OBTENIDA (kg):", "tipo": "Fórmula"}, {"desc": "x", "tipo": "Fórmula"}])
            pg.evaluate("""(f) => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), sp = d.querySelectorAll('tbody tr')[1].querySelector('.sapMText'); sp.classList.add('sapMTextRenderWhitespaceWrap'); sp.textContent = f; }""", formula)
            pg.wait_for_timeout(900); r[nombre] = pg.evaluate(geometria)
            cerrar_todo(pg)
        tamano(1415, 886)
        ok = all(v["normal"] == "normal" and v["formula"] == "pre-wrap" and v["orden"] for v in r.values()) and r["escritorio"]["lineas"] == 4 and r["escritorio"]["numeradorSobreBarra"] and r["escritorio"]["denominadorBajoBarra"]
        return ok, json.dumps(r, ensure_ascii=False)

    @prueba("LN44 Fracción dibujada con guiones (v1.52): la columna Descripción de una lista con un paso así (cálculo de Rendimiento) no cede por debajo de su línea más larga aunque la ventana sea estrecha (aparece desplazamiento horizontal en vez de partir la barra), y la tabla lleva su marca; sin ese paso se reparte como siempre y no hay marca")
    def _():
        formula = "CALCULO DE RENDIMIENTO (%):\n\n" + " " * 37 + "CANT. OBTENIDA \nRENDIMIENTO (%) =  " + "-" * 30 + " x 100\n" + " " * 38 + "CANT. TEORICA"
        medir = """() => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), t = d.querySelector('table.sapMListTbl'), cont = t.closest('.sapMDialogScrollCont'), th = [...t.querySelectorAll('thead th')].find((x) => /^Descrip/.test(x.textContent.trim()));
          const sp = [...t.querySelectorAll('tbody .sapMText')].find((e) => e.textContent.includes('CALCULO')) || t.querySelector('tbody .sapMText'), lienzo = document.createElement('canvas').getContext('2d'), cs = getComputedStyle(sp);
          lienzo.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
          const mayor = Math.max(...sp.textContent.split('\\n').map((l) => lienzo.measureText(l.replace(/\\u00a0/g, ' ').replace(/\\s+$/, '')).width));
          return { marca: t.dataset.rmdFormula || null, th: Math.round(th.getBoundingClientRect().width), mayor: Math.round(mayor), desborda: cont.scrollWidth > cont.clientWidth + 1 }; }"""
        r = {}
        tamano(900, 700)
        abrir(pg, [{"desc": "CANTIDAD OBTENIDA (kg):", "tipo": "Fórmula"}, {"desc": "CANTIDAD TEORICA (kg):", "tipo": "Fórmula"}]); pg.wait_for_timeout(500)
        r["sin"] = pg.evaluate(medir); cerrar_todo(pg)
        abrir(pg, [{"desc": "CANTIDAD OBTENIDA (kg):", "tipo": "Fórmula"}, {"desc": "x", "tipo": "Fórmula"}])
        pg.evaluate("""(f) => { const d = [...document.querySelectorAll('.sapMDialog:not(.sapMMessageDialog)')].pop(), sp = d.querySelectorAll('tbody tr')[1].querySelector('.sapMText'); sp.classList.add('sapMTextRenderWhitespaceWrap'); sp.textContent = f; }""", formula)
        pg.wait_for_timeout(1200); r["con"] = pg.evaluate(medir)
        tamano(1415, 886); pg.wait_for_timeout(800); r["ancha"] = pg.evaluate(medir); cerrar_todo(pg)
        ok = (r["sin"]["marca"] is None and r["con"]["marca"] is not None and r["con"]["th"] >= r["con"]["mayor"] + 8 and r["con"]["desborda"] and r["con"]["th"] >= r["sin"]["th"]   # v1.58: la ventana conserva su ancho original
              and r["ancha"]["marca"] is not None and r["ancha"]["th"] >= r["ancha"]["mayor"] + 8)
        return ok, json.dumps(r, ensure_ascii=False)

    @prueba("LN-AUT v1.115.0 RMD Autorizado: en «Editar Paso» (paso mayor o proceso menor) el texto queda de solo lectura con aviso, no se puede escribir y el Grabar no graba un texto cambiado; en un RMD Ingresado todo sigue igual")
    def _():
        pg.evaluate("""() => {
          window.__aut = { antes: window.sap, estado: 465, portal: 0, store: {} };
          const lm = { getProperty: (r) => r.split('/').filter(Boolean).reduce((o, k) => (o == null ? o : o[k]), window.__aut.store),
            setProperty: (r, v) => { const ks = r.split('/').filter(Boolean), u = ks.pop(); ks.reduce((o, k) => o[k], window.__aut.store)[u] = v; } };
          const modelo = { read: (ruta, o) => setTimeout(() => o.success({ results: [] }), 10) };
          const vista = { getModel: (n) => (n === 'localModel' ? lm : n === 'mainModelv2' ? modelo : n === 'asociarDatos' ? { getData: () => ({ mdId: 900, codigo: '2202609013', estadoIdRmd_iMaestraId: window.__aut.estado, aEstructura: { results: [] } }) } : null) };
          const M = { onGrabarPasoPadre() { window.__aut.portal++; } };
          const grabar = { getText: () => 'Grabar', data: (k) => (k === 'component' ? 'pasoHijo' : null), mEventRegistry: { press: [{ oListener: M, fFunction: M.onGrabarPasoPadre }] } };
          const reg = { btnExpAut: { mEventRegistry: { press: [{ oListener: { getView: () => vista } }] } }, btnGrabarAut: grabar };
          window.__aut.grabar = grabar;
          window.sap = { ui: { getCore: () => ({ byId: (id) => reg[id] }), require: () => null, core: { BusyIndicator: { show() {}, hide() {} } } } };
          document.getElementById('app').insertAdjacentHTML('afterbegin', '<button id="btnExpAut" title="Exportar">E</button>');
          const d = document.createElement('div'); d.className = 'sapMDialog sapMDialogOpen'; d.setAttribute('role', 'dialog'); d.id = '__dialogAut';
          d.innerHTML = `<header><div class="sapMBar"><div class="sapMBarMiddle"><h2 class="sapMTitle">Editar Paso</h2></div></div></header><section class="sapMDialogSection"><div class="sapMDialogScrollCont">
            <label for="taAut">Descripción Paso:</label><div class="sapMInputBase"><textarea id="taAut" rows="3" style="width:600px">AGREGAR EL ALCOHOL LENTAMENTE.</textarea></div></div></section><footer><button id="btnGrabarAut"><span id="btnGrabarAut-inner">Grabar</span></button><button>Cancelar</button></footer>`;
          document.getElementById('app').appendChild(d); }""")
        pg.wait_for_timeout(1500)
        r = {}
        r["aut"] = pg.evaluate("() => { const ta = document.getElementById('taAut'), d = document.getElementById('__dialogAut'); return { ro: ta.readOnly, aviso: (d.querySelector('.rmd-ep-autorizado') || {}).textContent || '', envuelto: !!window.__aut.grabar.mEventRegistry.press[0].fFunction.__rmdGrabar, global: window.__rmdStats.rmdAbiertoAutorizado() }; }")
        pg.locator("#taAut").click(); pg.keyboard.type("XX"); pg.wait_for_timeout(200)
        r["escrito"] = pg.evaluate("document.getElementById('taAut').value")
        # el modelo trae un texto cambiado (p. ej. por otra vía): el Grabar no llama al portal y devuelve el texto guardado
        r["grabar_aut"] = pg.evaluate("""async () => { const a = window.__aut; a.store.pasoHijoSeleccionado = { pasoId: 'p1', codigo: '5001', descripcion: 'AGREGAR EL ALCOHOL RAPIDO.' }; a.store.pasoHijoSeleccionadoBackUp = { pasoId: 'p1', codigo: '5001', descripcion: 'AGREGAR EL ALCOHOL LENTAMENTE.' };
          const reg = a.grabar.mEventRegistry.press[0]; await reg.fFunction.call(reg.oListener, { getSource: () => a.grabar }); await new Promise((r) => setTimeout(r, 100));
          return { portal: a.portal, texto: a.store.pasoHijoSeleccionado.descripcion, toast: [...document.querySelectorAll('.rmd-toast')].map((t) => t.textContent).join(' ') }; }""")
        # el mismo diálogo en un RMD Ingresado: se libera y Grabar llega al portal
        pg.evaluate("() => { window.__aut.estado = 467; document.getElementById('__dialogAut').querySelector('.sapMDialogSection').appendChild(document.createElement('i')); }")
        pg.wait_for_timeout(1200)
        r["ing"] = pg.evaluate("() => { const d = document.getElementById('__dialogAut'); return { ro: document.getElementById('taAut').readOnly, aviso: !!d.querySelector('.rmd-ep-autorizado') }; }")
        r["grabar_ing"] = pg.evaluate("""async () => { const a = window.__aut; a.store.pasoHijoSeleccionado = { pasoId: 'p1', codigo: '5001', descripcion: 'AGREGAR EL ALCOHOL RAPIDO.' };
          const reg = a.grabar.mEventRegistry.press[0]; await reg.fFunction.call(reg.oListener, { getSource: () => a.grabar }); await new Promise((r) => setTimeout(r, 300)); return a.portal; }""")
        pg.evaluate("() => { document.getElementById('__dialogAut').remove(); document.getElementById('btnExpAut').remove(); window.sap = window.__aut.antes; }")
        ok = (r["aut"]["ro"] and "RMD Autorizado" in r["aut"]["aviso"] and r["aut"]["envuelto"] and r["aut"]["global"] and r["escrito"] == "AGREGAR EL ALCOHOL LENTAMENTE."
              and r["grabar_aut"]["portal"] == 0 and r["grabar_aut"]["texto"] == "AGREGAR EL ALCOHOL LENTAMENTE." and "Autorizado" in r["grabar_aut"]["toast"]
              and not r["ing"]["ro"] and not r["ing"]["aviso"] and r["grabar_ing"] == 1)
        return ok, json.dumps(r, ensure_ascii=False)[:900]

    @prueba("LN56 Plantilla para Producción con varias recetas (v1.118.0): pregunta con cuál se emite (receta, versión de fabricación, estado, hoja de ruta, puesto) y solo lleva los insumos de esa; con una receta no pregunta; Cancelar no genera")
    def _():
        pg.evaluate("""() => {
          window.__rec = { antes: window.sap, n: 2 };
          function F(a, b, c) { if (a && typeof a === 'object') { this.filters = a.filters; this.and = a.and; } else { this.path = a; this.op = b; this.value = c; } }
          const rc = (id, matnr, verid, texto, mksp, plnnr, puesto) => ({ mdRecetaId: id, mdId_mdId: 900, activo: true, recetaId: { Matnr: matnr, Verid: verid, Text1: texto, Mksp: mksp, Plnnr: plnnr, Alnal: '1', Mdv01: puesto, Werks: '1000' } });
          const ins = (id, rec, comp) => ({ estructuraRecetaInsumoId: id, mdEstructuraId_mdEstructuraId: 1, mdRecetaId_mdRecetaId: rec, Component: comp, Maktx: 'INSUMO ' + comp, CompQty: '1', CompUnit: 'KG', ItemNo: id, activo: true });
          const datos = () => ({ MD: [{ mdId: 900, codigo: 2202609013, version: 5, descripcion: 'PRODUCTO X', nivelTxt: 'FABRICACION', codDefectoReceta: '6000000002', estadoIdRmd_iMaestraId: 467, estadoIdRmd: { contenido: 'Ingresado' }, sucursalId: { contenido: 'PLANTA LIMA' } }],
            MD_ESTRUCTURA: [{ mdEstructuraId: 1, estructuraId_estructuraId: 10, estructuraId: { descripcion: 'INSUMOS' }, orden: 1, activo: true }],
            MD_RECETA: [rc(71, '6000000001', '0001', 'PRODUCTO X 100 ML', '', '50001234', 'FMENFA01'), rc(72, '6000000002', '0002', 'PRODUCTO X 200 ML', '1', '50005678', 'FMENFA02')].slice(0, window.__rec.n),
            MD_ES_RE_INSUMO: [ins(1, 71, '1000001'), ins(2, 71, '1000002'), ins(3, 72, '1000001'), ins(4, 72, '1000003')] });
          const modelo = { read: (ruta, o) => { const e = ruta.replace(/^\\//, '').replace(/\\/\\$count$/, ''); setTimeout(() => (/\\$count$/.test(ruta) ? o.success('0') : o.success({ results: datos()[e] || [] })), 5); } };
          const vista = { getModel: (n) => (n === 'mainModelv2' ? modelo : null) };
          const reg = { btnExpRec: { mEventRegistry: { press: [{ oListener: { getView: () => vista } }] } } };
          const req = (n) => (n === 'sap/ui/model/Filter' ? F : null); req.toUrl = () => 'about:blank';
          window.sap = { ui: { getCore: () => ({ byId: (id) => reg[id] }), require: req } };
          document.getElementById('app').insertAdjacentHTML('afterbegin', '<button id="btnExpRec" title="Exportar">E</button>');
          const P = window.__rmdStats.plantilla;
          window.__rec.gen = (forzar) => { window.__rec.r = null; window.__rec.err = null; P.generar('2202609013', { forzar, elegirReceta: (r, md) => { window.__rec.pregunto = true; return P.elegirReceta(r, md); } }).then((r) => { window.__rec.r = r; }, (e) => { window.__rec.err = { msg: e.message, cancelado: !!e.cancelado }; }); };
        }""")
        r = {}
        pg.evaluate("() => window.__rec.gen(true)")
        pg.wait_for_selector(".rmd-pp-rec", timeout=15000)
        r["dialogo"] = pg.evaluate("""() => { const v = document.querySelector('.rmd-pp-rec'); return { titulo: v.querySelector('h3').textContent, cab: [...v.querySelectorAll('thead th')].map((t) => t.textContent),
          filas: [...v.querySelectorAll('tbody tr')].map((t) => t.innerText.replace(/\\s+/g, ' ').trim()), marcada: v.querySelector('input:checked').value }; }""")
        pg.locator(".rmd-pp-rec tbody tr").nth(0).click()
        pg.locator(".rmd-pp-rec .rmd-modal-pie button", has_text="Generar con esta receta").click()
        pg.wait_for_function("() => window.__rec.r || window.__rec.err", timeout=15000)
        r["gen"] = pg.evaluate("() => window.__rec.err || { ins: window.__rec.r.paquete.arbol.estructuras[0].insumos.map((i) => i.comp), receta: window.__rec.r.paquete.rmd.receta, enJson: 'recetas' in JSON.parse(JSON.stringify(window.__rec.r.paquete.arbol)) }")
        # Cancelar: no genera
        pg.evaluate("() => window.__rec.gen(false)")
        pg.wait_for_selector(".rmd-pp-rec", timeout=15000)
        pg.locator(".rmd-pp-rec .rmd-modal-pie button", has_text="Cancelar").click()
        pg.wait_for_function("() => window.__rec.r || window.__rec.err", timeout=15000)
        r["cancelar"] = pg.evaluate("() => window.__rec.err")
        # una sola receta: no pregunta
        pg.evaluate("() => { window.__rec.n = 1; window.__rec.pregunto = false; window.__rec.gen(false); }")
        pg.wait_for_function("() => window.__rec.r || window.__rec.err", timeout=15000)
        r["una"] = pg.evaluate("() => ({ pregunto: window.__rec.pregunto, err: window.__rec.err, ins: window.__rec.r && window.__rec.r.paquete.arbol.estructuras[0].insumos.map((i) => i.comp), dlg: !!document.querySelector('.rmd-pp-rec') })")
        pg.evaluate("() => { document.getElementById('btnExpRec').remove(); window.sap = window.__rec.antes; }")
        d = r["dialogo"]
        ok = (d["titulo"] == "Elegir receta de la plantilla" and d["cab"][1:6] == ["Receta", "Versión de fabricación", "Estado de la receta", "Hoja de ruta", "Puesto de trabajo"]
              and len(d["filas"]) == 2 and "PRODUCTO X 100 ML" in d["filas"][0] and "0001" in d["filas"][0] and "No bloqueado" in d["filas"][0] and "50001234 / 1" in d["filas"][0] and "FMENFA01" in d["filas"][0]
              and "Bloqueado para cada utilización" in d["filas"][1] and d["marcada"] == "72"
              and r["gen"].get("ins") == ["1000001", "1000002"] and r["gen"]["receta"]["verid"] == "0001" and not r["gen"]["enJson"]
              and r["cancelar"] and r["cancelar"]["cancelado"]
              and not r["una"]["pregunto"] and r["una"]["ins"] == ["1000001", "1000002"] and not r["una"]["dlg"])
        return ok, json.dumps(r, ensure_ascii=False)[:1500]

    # ---- v1.123.0: vista simple de ingreso dentro del portal y vista completa de Documentación Técnica ----
    PP_DT_JS = """(d) => { const dt = (tipo, o = {}) => ({ tipo, dec: null, edit: false, cc: false, mov: false, genpp: false, color: null, clv: null, puesto: null, pmop: false, dep: '', depTxt: '', ...o });
      const t1 = d.arbol.estructuras[2].etiquetas[0].pasos; t1[0].dt = dt(436, { edit: true }); t1[1].dt = dt(446); t1[1].pm[0].dt = { tipo: 433, dec: null, edit: true, cc: false, mov: false, genpp: false, tab: false, color: null };
      t1[2].dt = dt(443, { dec: '1', edit: true, dep: 'P10', depTxt: '2001' }); t1[3].dt = dt(436, { edit: true, dep: 'P12', depTxt: '2003' });
      d.arbol.estructuras[2].etiquetas[1].pasos.forEach((p) => { p.dt = dt(+p.tipo); }); d.arbol.estructuras[0].pasos[0].dt = dt(446);
      d.cat.tipos = { 433: 'Texto', 436: 'Fecha y Hora', 438: 'Números', 443: 'Rango', 446: 'Sin tipo de dato', 447: 'Notificación' }; return d; }"""
    @prueba("LN57 Vista simple de ingreso (v1.123.0): se abre DENTRO del portal a pantalla completa con la vista completa de Documentación Técnica (tipo de dato, decimales, Depende, casillas por paso y Conforme / Proceso menor por etiqueta); ⚙ Configuración cambia tipo, decimales, Clave Modelo, Puesto, color y Depende con sus reglas en vivo; «Copiar resumen» resume cambios y errores; «Guardar en SAP» entrega el borrador al portal; las escrituras siguen el Guardar de la tabla de Pasos del portal (Clave Modelo / Puesto solo en Notificación, color en formato + colorHex + colorRgb); Cerrar quita la vista sin tocar las ventanas del portal")
    def _():
        d0 = pg.evaluate("(" + PP_DT_JS + ")((" + PP_DATOS_JS + ")())")
        r = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, N = P.nucleo, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] });
          const W = JSON.parse(JSON.stringify(d.arbol)), p12 = W.estructuras[2].etiquetas[0].pasos[2]; p12.dt.dec = '2'; p12.dt.cc = true; p12.dt.color = '#152cc1'; W.estructuras[2].etiquetas[0].conforme = false;
          const cm = N.cambios(d.arbol, W, { tipos: d.cat.tipos }).filter((c) => c.accion === 'config').map((c) => [c.clase, c.campos.map((x) => `${x.campo}:${x.antes}>${x.despues}`).join('|')]);
          const W2 = JSON.parse(JSON.stringify(d.arbol)), q = W2.estructuras[2].etiquetas[0].pasos; q[2].dt.dec = null; q[2].vi = null; q[3].dt.tipo = 447; q[3].dt.dep = 'P13'; q[1].dt.pmop = true;
          const av = [...N.avisos(W2, { base: d.arbol.estructuras, dt: true }).entries()].map(([id, l]) => [id, l.map((a) => a.nivel + ':' + a.texto.slice(0, 40))]);
          const avSin = [...N.avisos(W2, { base: d.arbol.estructuras }).values()].flat().filter((a) => /decimales|Clave Modelo|sí mismo/.test(a.texto)).length;
          const esc1 = P.dtEscritura({ tipo: 447, clv: 'SETPRE', puesto: 'FMENFA01', color: '#152CC1', edit: true, dec: '0' }, ['tipo', 'clv', 'color', 'edit', 'dec'], false);
          const esc2 = P.dtEscritura({ tipo: 438, clv: 'SETPRE', puesto: 'X', color: null, tab: true }, ['tipo', 'color', 'tab'], false);
          const esc3 = P.dtEscritura({ tipo: 433, tab: true, pmop: true }, ['tab', 'pmop'], true);
          const ventanas = [...document.querySelectorAll('.sapMDialog')].map((x) => x.getBoundingClientRect().width);
          window.__vistaGuardada = null; const V = await P.montarVista(paq, null, { claves: [['SETPRE', 'Setup Pre Proceso'], ['PROCESO', 'Proceso']], puestos: ['FMENFA01'] }); V.emb.guardar = (p) => { window.__vistaGuardada = p; };
          return { cm, av, avSin, esc1, esc2, esc3, ventanas, fondo: (() => { const b = V.fondo.getBoundingClientRect(); return [b.width === innerWidth, b.height === innerHeight, getComputedStyle(V.fondo).position]; })() }; }""", d0)
        fr = None
        for _ in range(60):
            fr = next((f for f in pg.frames if f != pg.main_frame), None)
            try:
                if fr and fr.evaluate("() => !!document.querySelector('.pp-doc')"): break
            except Exception: pass                                           # el marco todavía navega a su srcdoc
            pg.wait_for_timeout(250)
        v = fr.evaluate("""() => ({ titulo: document.querySelector('.pp-titulo b').textContent, dt: document.querySelector('#pp-vista-dt').checked, chips: [...document.querySelectorAll('.pp-dt')].length,
          etq: [...document.querySelectorAll('.pp-dt-etq')].map((x) => x.textContent.trim()), botones: [...document.querySelectorAll('.pp-barra [data-a]')].map((b) => b.dataset.a), aviso: (document.querySelector('.pp-aviso-gen') || {}).textContent || '' })""")
        fila = lambda n: "[...document.querySelectorAll('tr.pp-paso')].find(tr => (tr.querySelector('.pp-c-num') || {}).textContent === '" + n + ".-')"
        fr.evaluate("() => " + fila("2.1.4") + ".querySelector('[data-a=config]').click()"); fr.wait_for_selector("#c-tipo")
        fr.select_option("#c-tipo", "447"); fr.wait_for_timeout(100); av1 = fr.inner_text("#c-av"); notif = fr.evaluate("() => !document.querySelector('.pp-cfg-notif').classList.contains('apagado')")
        fr.fill("#c-clv", "SETPRE"); fr.fill("#c-puesto", "fmenfa01"); fr.fill("#c-dec", "x"); fr.wait_for_timeout(100); av2 = fr.inner_text("#c-av"); fr.click(".pp-modal [data-a=aceptar]"); sigue = fr.evaluate("() => !!document.querySelector('#c-tipo')")
        fr.fill("#c-dec", ""); fr.evaluate("() => { const s = document.querySelector('#c-dep'); s.value = 'P11'; s.dispatchEvent(new Event('input', { bubbles: true })); }")
        fr.evaluate("() => { const c = document.querySelector('#c-color'); c.value = '#152cc1'; c.dispatchEvent(new Event('input', { bubbles: true })); }"); fr.click(".pp-modal [data-a=aceptar]"); fr.wait_for_timeout(250)
        fr.evaluate("() => [...document.querySelectorAll('.pp-etq-tit [data-a=config-etq]')][0].click()"); fr.wait_for_selector("#c-conf"); fr.uncheck("#c-conf"); fr.click(".pp-modal [data-a=aceptar]"); fr.wait_for_timeout(250)
        st = fr.evaluate("""() => { const s = window.__pp.estado(), p = window.__pp.encontrar('P13').item; return { dt: p.dt, edit: p.edit, contar: s.contar, tags: [...document.querySelectorAll('tr[data-id=P13] .pp-tag')].map((t) => t.textContent),
          chips: [...document.querySelectorAll('tr[data-id=P13] .pp-dt-c, tr[data-id=P13] .pp-dep-izq')].map((t) => t.textContent + (t.classList.contains('cam') ? '*' : '')), cm: s.CMB.filter((c) => c.accion === 'config').length, resumen: window.__pp.textoResumen() }; }""")
        fr.click("[data-a=sap]"); pg.wait_for_timeout(200)
        g = pg.evaluate("() => window.__vistaGuardada && { vista: window.__vistaGuardada.vista, dtP13: window.__vistaGuardada.trabajo.estructuras[2].etiquetas[0].pasos[3].dt, conf: window.__vistaGuardada.trabajo.estructuras[2].etiquetas[0].conforme }")
        pg.evaluate("() => window.__rmdStats.vista && window.__rmdStats.vista.cerrar()"); pg.wait_for_timeout(150)
        queda = pg.evaluate("() => ({ vista: !!document.querySelector('.rmd-vista-fondo'), emb: !!window.__rmdVistaEmb, ventanas: [...document.querySelectorAll('.sapMDialog')].map((x) => x.getBoundingClientRect().width) })")
        cm = dict((tuple(x) for x in r["cm"]))
        avs = dict((k, " ".join(l)) for k, l in r["av"])
        ok = (cm.get("paso", "").startswith("Decimales:1>2|Estado CC:No>Sí|Color (Formato):—>#152cc1") and cm.get("etiqueta") == "Conforme:Sí>No"
              and "decimales" in avs.get("P12", "") and "error:Tipo «Rango»" in avs.get("P12", "") and "falta la Clave" in avs.get("P13", "") and "sí mismo" in avs.get("P13", "") and "PM OP" in avs.get("P11", "") and r["avSin"] == 0
              and r["esc1"] == {"tipoDatoId_iMaestraId": 447, "tipoDatoIdAnterior_iMaestraId": 447, "decimales": 0, "clvModelo": "SETPRE", "puestoTrabajo": "FMENFA01", "automatico": True, "edit": True, "formato": True, "colorHex": "#152cc1", "colorRgb": "rgb(21,44,193)"}
              and r["esc2"] == {"tipoDatoId_iMaestraId": 438, "tipoDatoIdAnterior_iMaestraId": 438, "clvModelo": None, "puestoTrabajo": None, "automatico": None, "formato": False, "colorHex": None, "colorRgb": None}
              and r["esc3"] == {"tab": True} and r["fondo"] == [True, True, "fixed"] and r["ventanas"] == queda["ventanas"]
              and v["titulo"].startswith("Edición rápida · RMD 2202600001 v3") and v["dt"] and v["chips"] >= 6 and any("Conforme: Sí" in x for x in v["etq"]) and {"sap", "resumen", "cerrar-vista"} <= set(v["botones"]) and "Autorizado" in v["aviso"]
              and "Clave Modelo" in av1 and notif and "Decimales: un número entero" in av2 and sigue
              and st["dt"]["tipo"] == 447 and st["dt"]["clv"] == "SETPRE" and st["dt"]["puesto"] == "FMENFA01" and st["dt"]["dep"] == "P11" and st["dt"]["depFijo"] and st["dt"]["color"] == "#152cc1" and st["edit"]
              and "Configuración" in st["tags"] and any(c.startswith("Notificación") and c.endswith("*") for c in st["chips"]) and any(c[:1] in "↳⚠✕" and c[1:].strip().startswith("2.1.2") and c.endswith("*") for c in st["chips"]) and st["cm"] == 2
              and "CAMBIOS" in st["resumen"] and "Configuración" in st["resumen"] and "Tipo de dato: Fecha y Hora → Notificación" in st["resumen"]
              and g and g["vista"] == "dt" and g["dtP13"]["tipo"] == 447 and g["conf"] is False and not queda["vista"] and not queda["emb"])
        return ok, json.dumps({ "r": {k: r[k] for k in ("avSin", "ventanas", "fondo")}, "resumen": st["resumen"][:900], "av": avs, "v": v, "av1": av1, "av2": av2, "notif": notif, "sigue": sigue, "edit": st["edit"], "st": {k: st[k] for k in ("dt", "tags", "chips", "cm")}, "g": g, "queda": queda }, ensure_ascii=False)[:2400]

    @prueba("LN67 Volver al portal tras el ingreso rápido (v1.152.0, pedido de Carlos): al terminar el ingreso desde la Edición rápida (también la abierta tras importar un borrador) se cierra la vista y las ventanas del ingreso y queda el portal como estaba (sin volver a cargar la Edición rápida); se borra la copia del borrador del navegador; el botón dice «Volver al portal»")
    def _():
        d0 = pg.evaluate("(" + PP_DT_JS + ")((" + PP_DATOS_JS + ")())")
        antes = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] });
          localStorage.setItem('rmdPlantilla:2202600001:x', '{}'); localStorage.setItem('rmdPlantilla:2202699999:x', '{}');
          const ventanas = [...document.querySelectorAll('.sapMDialog')].map((x) => x.getBoundingClientRect().width), html = document.querySelector('.sapMDialog') ? document.querySelector('.sapMDialog').outerHTML.length : 0;
          await P.montarVista(paq, null, { claves: [], puestos: [] });
          const m = document.createElement('div'); m.className = 'rmd-modal-fondo'; document.body.appendChild(m);   // la ventana del ingreso terminado
          return { ventanas, html, vista: !!document.querySelector('.rmd-vista-fondo') }; }""", d0)
        pg.evaluate("() => window.__rmdStats.volverAlPortal({ codigo: '2202600001', version: 3 })"); pg.wait_for_timeout(1500)
        despues = pg.evaluate("""() => ({ vista: !!document.querySelector('.rmd-vista-fondo'), stats: !!window.__rmdStats.vista && !!window.__rmdStats.vista.fondo.isConnected, emb: !!window.__rmdVistaEmb,
          modales: document.querySelectorAll('.rmd-modal-fondo').length, ventanas: [...document.querySelectorAll('.sapMDialog')].map((x) => x.getBoundingClientRect().width),
          html: document.querySelector('.sapMDialog') ? document.querySelector('.sapMDialog').outerHTML.length : 0,
          ls: [localStorage.getItem('rmdPlantilla:2202600001:x'), localStorage.getItem('rmdPlantilla:2202699999:x')], toast: [...document.querySelectorAll('.rmd-toast, [class*=toast]')].map((t) => t.textContent).join(' | ') })""")
        pg.evaluate("() => localStorage.removeItem('rmdPlantilla:2202699999:x')")
        fuente = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rmd-ui-mejoras.user.js"), encoding="utf-8").read()
        codigo = {"volver": fuente.count("ppVolverAlPortal(an.destino)"), "boton": fuente.count("botonModal('Volver al portal'"), "viejo": fuente.count("Volver a la vista (leída otra vez de SAP)"), "reabre": fuente.count("ppVistaTrasIngreso(an.destino)")}
        ok = (antes["vista"] and not despues["vista"] and not despues["stats"] and not despues["emb"] and despues["modales"] == 0 and despues["ventanas"] == antes["ventanas"] and despues["html"] == antes["html"]
              and despues["ls"] == [None, "{}"] and "Volviste al portal" in despues["toast"] and codigo == {"volver": 2, "boton": 2, "viejo": 0, "reabre": 0})
        return ok, json.dumps({"antes": antes, "despues": despues, "codigo": codigo}, ensure_ascii=False)[:1500]

    @prueba("LN68 Sesión del portal vencida al «Guardar en SAP…» (v1.153.0, pedido de Carlos): el 401 («el servidor no respondió al leer MD (401)») se reconoce como sesión vencida; la sesión se comprueba con $metadata (401 o redirección = vencida; otro error no frena); se renueva sola con un marco oculto o con «Iniciar sesión otra vez» / «Reintentar», y luego se reintenta sin perder los cambios")
    def _():
        estado = {"st": 401}
        def responder(route):
            st = estado["st"]
            if st == 302: route.fulfill(status=302, headers={"Location": "https://login.invalid/"}, body="")
            else: route.fulfill(status=st, content_type="application/xml", body="<edmx/>" if st == 200 else "no")
        pg.route("**/srv-sesion/**", responder)
        U = "https://maqueta.local/srv-sesion/$metadata"
        pg.evaluate("(u) => window.__rmdStats.sesion.url(u)", U)
        viva = {}
        for st in (401, 302, 200, 500, 404):
            estado["st"] = st; viva[st] = pg.evaluate("() => window.__rmdStats.sesion.viva()")
        venc = pg.evaluate("""() => { const S = window.__rmdStats.sesion; return [S.vencida(new Error('el servidor no respondió al leer MD (401)')), S.vencida({ statusCode: 401 }), S.vencida('Se detuvo: SAP respondió (401)'),
          S.vencida(new Error('el servidor no respondió al leer MD (403)')), S.vencida(new Error('el RMD ya no está Ingresado.')), S.vencida(null)]; }""")
        # renovación sola (marco oculto): la sesión vuelve a los 2 s
        estado["st"] = 401
        pg.evaluate("""() => { window.__reint = 0; const c = document.createElement('div'); c.id = 'qa-sesion'; document.body.appendChild(c);
          window.__rmdStats.sesion.pedir(c, () => { window.__reint++; }); }""")
        pg.wait_for_timeout(700); t1 = pg.evaluate("() => ({ txt: document.querySelector('#qa-sesion').textContent, marco: !!document.querySelector('.rmd-sesion-marco') })")
        estado["st"] = 200; pg.wait_for_timeout(3000)
        s1 = pg.evaluate("() => ({ reint: window.__reint, caja: !!document.querySelector('#qa-sesion .rmd-sesion'), marco: !!document.querySelector('.rmd-sesion-marco') })")
        # sin marco oculto (ya se intentó): botones; «Reintentar» con la sesión aún vencida avisa; con la sesión viva reintenta
        estado["st"] = 401
        pg.evaluate("() => window.__rmdStats.sesion.pedir(document.querySelector('#qa-sesion'), () => { window.__reint++; }, { silencio: false })")
        pg.wait_for_timeout(200)
        b = pg.evaluate("() => [...document.querySelectorAll('#qa-sesion .rmd-sesion button')].map((x) => x.textContent)")
        pg.click("#qa-sesion .rmd-sesion button:has-text('Reintentar')"); pg.wait_for_timeout(500)
        t2 = pg.evaluate("() => document.querySelector('#qa-sesion .rmd-sesion').textContent")
        estado["st"] = 200; pg.click("#qa-sesion .rmd-sesion button:has-text('Reintentar')"); pg.wait_for_timeout(600)
        s2 = pg.evaluate("() => ({ reint: window.__reint, caja: !!document.querySelector('#qa-sesion .rmd-sesion') })")
        pg.evaluate("() => { document.querySelector('#qa-sesion').remove(); window.__rmdStats.sesion.url(null); }"); pg.unroute("**/srv-sesion/**")
        fuente = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rmd-ui-mejoras.user.js"), encoding="utf-8").read()
        codigo = {"guardar": fuente.count("if (!(await sesionPortalViva())) throw errorSesion();"), "ingreso": fuente.count("if (!(await sesionPortalViva()) && !(await renovarSesionOculta())) throw errorSesion();"),
                  "token": fuente.count("m.refreshSecurityToken(() => ok(), () => ok(), true)"), "tope": fuente.count("esSesionVencida(e) && intento < 2")}
        ok = (viva == {401: False, 302: False, 200: True, 500: True, 404: True} and venc == [True, True, True, False, False, False]
              and "La sesión del portal venció" in t1["txt"] and "no se perdieron" in t1["txt"] and t1["marco"]
              and s1 == {"reint": 1, "caja": False, "marco": False} and b == ["Iniciar sesión otra vez", "Reintentar"]
              and "sigue vencida" in t2 and s2 == {"reint": 2, "caja": False} and codigo == {"guardar": 1, "ingreso": 1, "token": 1, "tope": 1})
        return ok, json.dumps({"viva": viva, "venc": venc, "t1": t1, "s1": s1, "b": b, "t2": t2, "s2": s2, "codigo": codigo}, ensure_ascii=False)[:1500]

    @prueba("LN58 Edición rápida (v1.124.0): los pasos de RENDIMIENTO / CONDICIONES AMBIENTALES no piden predecesor (y se avisa si lo traen); en un RMD Ingresado la vista muestra las Observaciones en lugar de «Cómo se usa»: avisa la 1.ª línea copiada de la versión anterior y la arma con la fecha de hoy, avisa el CC pendiente de la versión anterior y lo anota como aplicado, y «Guardar en SAP» lleva las Observaciones nuevas")
    def _():
        d0 = pg.evaluate("(" + PP_DT_JS + ")((" + PP_DATOS_JS + ")())")
        r = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, N = P.nucleo;
          const W = JSON.parse(JSON.stringify(d.arbol)), q = W.estructuras[2].etiquetas[0].pasos; q[3].dt.dep = ''; q[3].dt.tipo = 433;
          const falta = (w) => [...N.avisos(w, { base: d.arbol.estructuras, dt: true }).values()].flat().filter((a) => /Falta el predecesor/.test(a.texto)).length;
          const normal = falta(W); const W2 = JSON.parse(JSON.stringify(W)); W2.estructuras[2].etiquetas[0].nombre = 'RENDIMIENTO'; const rend = falta(W2);
          const W3 = JSON.parse(JSON.stringify(W2)); W3.estructuras[2].etiquetas[0].pasos[3].dt.dep = 'P12';
          const conDep = [...N.avisos(W3, { base: d.arbol.estructuras, dt: true }).values()].flat().filter((a) => /no llevan predecesor/.test(a.texto)).length;
          const W4 = JSON.parse(JSON.stringify(W)); W4.estructuras[2].nombre = '4.- CONDICIONES AMBIENTALES'; const amb = falta(W4);
          const paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); paq.rmd.estado = 'Ingresado'; paq.rmd.version = 3;
          const l0 = '20261001CJ-1-C2.0-FI1.0-FA1.0-F2'; paq.rmd.observacion = l0 + '\\n20261001CJ Pendiente aplicar 26-200-CC';
          window.__vistaGuardada = null;
          // v1.155.0: la v2 tenía 99 casillas V.B. (más que esta versión): la fase 3 se permite y se sugiere
          window.__rmdStats.faseVb.cache.set('MD-PREV-LN58', { t: Date.now(), n: 99 });
          const V = await P.montarVista(paq, null, { claves: [], puestos: [], obs: true, previa: { mdId: 'MD-PREV-LN58', version: 2, codigo: '2202600000', estado: 'Autorizado', observacion: paq.rmd.observacion } }); V.emb.guardar = (p) => { window.__vistaGuardada = p; };
          const o = V.emb.obs, l3 = '20261001CJ-1-C2.0-FI1.0-FA1.0-F3';
          const fase = { menos: o.revisar(l3, { vbAct: 5 }), mismos: o.revisar(l3, { vbAct: 99 }), sugerida: o.revisar('', { vbAct: 5 }).sugerida, noSug: o.revisar('', { vbAct: 99 }).sugerida };
          return { normal, rend, conDep, amb, fase: { menosOk: fase.menos.ok, mismosOk: fase.mismos.ok, mismosAviso: fase.mismos.nomenclatura.join(' '), sug: fase.sugerida.fase, sugPermite: fase.sugerida.faseVb.permite, noSug: fase.noSug.fase, noPermite: fase.noSug.faseVb.permite } }; }""", d0)
        fr = None
        for _ in range(60):
            fr = next((f for f in pg.frames if f != pg.main_frame), None)
            try:
                if fr and fr.evaluate("() => !!document.querySelector('.pp-obs')"): break
            except Exception: pass
            pg.wait_for_timeout(250)
        v1 = fr.evaluate("() => ({ ayuda: !!document.querySelector('.pp-ayuda'), rev: document.querySelector('.pp-obs-der').textContent, ta: document.querySelector('#pp-obs-ta').value, gen: !!document.querySelector('.pp-obs-gen'), f3: (() => { const s = document.querySelector('#pp-obs-fase'), o = s && [...s.options].find((x) => x.value === 'F3'); return { valor: s && s.value, bloqueada: !!(o && o.disabled) }; })() })")
        fr.click("[data-a=obs-aplicar]"); fr.wait_for_timeout(150)
        fr.fill("#pp-obs-ini", "CJ"); fr.select_option("#pp-obs-fase", "F3"); fr.click("[data-a=obs-nom]"); fr.wait_for_timeout(150)
        v2 = fr.evaluate("() => ({ ta: document.querySelector('#pp-obs-ta').value, rev: document.querySelector('.pp-obs-der').textContent, total: window.__pp.estado().contar.total, resumen: window.__pp.textoResumen() })")
        fr.click("[data-a=ayuda]"); fr.wait_for_timeout(100); ayuda = fr.evaluate("() => !!document.querySelector('.pp-ayuda')")
        fr.click("[data-a=sap]"); pg.wait_for_timeout(200)
        g = pg.evaluate("() => window.__vistaGuardada && window.__vistaGuardada.trabajo.obs")
        pg.evaluate("() => window.__rmdStats.vista && window.__rmdStats.vista.cerrar()"); pg.wait_for_timeout(150)
        import datetime
        hoy = datetime.date.today().strftime("%Y%m%d")
        ls = v2["ta"].split("\n")
        fz = r["fase"]
        ok_fase = (fz["menosOk"] and not fz["mismosOk"] and "menos V°B°" in fz["mismosAviso"] and fz["sug"] == "F3" and fz["sugPermite"] and fz["noSug"] == "" and not fz["noPermite"]
                   and v1["f3"]["valor"] == "F3" and not v1["f3"]["bloqueada"] and "Sugerida F3" in v1["rev"])
        ok = (ok_fase and r["normal"] >= 1 and r["rend"] == 0 and r["conDep"] >= 1 and r["amb"] == 0
              and not v1["ayuda"] and v1["gen"] and "misma de la v2" in v1["rev"] and "Falta aplicar 26-200-CC" in v1["rev"]
              and ls[0] == hoy + "CJ-1-C2.0-FI1.0-FA1.0-F3" and any(x.startswith("26-200-CC/") for x in ls) and "Falta aplicar 26-200-CC" not in v2["rev"] and "1.ª línea" in v2["rev"]
              and v2["total"] == 1 and "OBSERVACIONES (cambiadas en la vista)" in v2["resumen"] and ayuda and g == v2["ta"])
        return ok, json.dumps({"r": r, "v1": v1, "v2": {k: v2[k] for k in ("ta", "rev", "total")}, "ayuda": ayuda, "g": g}, ensure_ascii=False)[:2400]

    @prueba("LN63 Plantilla para Producción · Convertir PDF en HTML (v1.143.0, pedido de Carlos): en la ventana «Plantilla para Producción», el PDF de «Generar PDF» que devolvió Producción se vuelve a armar como borrador .html (mismo RMD, mismos cambios y Solicitud, catálogo de SAP de hoy) que el portal lee igual; un PDF sin datos del borrador se informa en su línea; botón solo con texto; no escribe en SAP. UI5 y el modelo OData simulados (solo lectura)")
    def _():
        d0 = pg.evaluate("(" + PP_DATOS_JS + ")()")
        pdf = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA'), r = paq.rmd, rmd = { ...r }; delete rmd.logo;
          const W = JSON.parse(JSON.stringify(d.arbol)); Object.assign(W.estructuras[2].etiquetas[0].pasos[2], { texto: 'AGITAR DURANTE 15 MINUTOS.', codigo: '2010', pasoId: null, nuevo: false });
          const datos = { tipo: 'plantilla-rmd', formato: paq.formato, generado: paq.generado, por: paq.por, script: paq.script, rmd, tipos: paq.tipos, arbol: d.arbol, huella: paq.huella };
          const prop = { formato: 1, tipo: 'borrador-rmd', base: { mdId: r.mdId, codigo: r.codigo, version: r.version, huella: paq.huella }, guardado: '2026-11-16T10:00:00.000Z', solicitud: { nombre: 'Ana Prueba', area: 'PRODUCCION', motivo: 'prueba' }, trabajo: W, resumen: { cambios: 1 } };
          const gz = new Uint8Array(await new Response(new Blob([JSON.stringify({ v: 1, datos, prop })]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
          let bin = ''; for (let i = 0; i < gz.length; i += 0x8000) bin += String.fromCharCode.apply(null, gz.subarray(i, i + 0x8000));
          const b64 = btoa(bin).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, ''), T = 3000, n = Math.ceil(b64.length / T);
          let cuerpo = '%PDF-1.6\\n'; for (let i = 0; i < n; i++) cuerpo += `<</A<</S/URI/Type/Action/URI(https://borrador-rmd.invalid/#RMDPDF1.${i}.${n}.${b64.slice(i * T, (i + 1) * T)})>>/Subtype/Link/Type/Annot>>\\n`;
          return { cuerpo: cuerpo + '%%EOF\\n', n }; }""", d0)
        pg.evaluate("""() => {
          window.__pdfh = { antes: window.sap, escrituras: 0 };
          function F(a, b, c) { this.path = a; this.op = b; this.value = c; }
          const filas = { PASO: [{ pasoId: 'X2010', codigo: '2010', descripcion: 'AGITAR DURANTE 15 MINUTOS.', estructuraId_estructuraId: 'S-PROC', etiquetaId_etiquetaId: 'G-DOC', estadoId_iMaestraId: 2, tipoDatoId_iMaestraId: 443, activo: true }],
            ESTRUCTURA: [{ estructuraId: 'S-PROC', descripcion: 'PROCEDIMIENTO' }], ETIQUETA: [{ etiquetaId: 'G-DOC', descripcion: 'DOCUMENTACION' }], EQUIPO: [], UTENSILIO: [], UTENSILIO_CLASIFICACION: [], MAESTRA: [{ iMaestraId: 443, contenido: 'Rango' }] };
          const modelo = { read: (ruta, o) => { const m = /^\\/([A-Z_]+)(\\/\\$count)?/.exec(ruta), l = filas[m[1]] || []; setTimeout(() => o.success(m[2] ? String(l.length) : { results: (o.urlParameters || {}).$skip > 0 ? [] : l }), 10); },
            create: () => { window.__pdfh.escrituras++; }, update: () => { window.__pdfh.escrituras++; }, remove: () => { window.__pdfh.escrituras++; }, getServiceMetadata: () => ({}), metadataLoaded: () => Promise.resolve() };
          const vista = { getModel: (n) => (n === 'mainModelv2' ? modelo : null) };
          const reg = { btnExpPdf: { mEventRegistry: { press: [{ oListener: { getView: () => vista } }] } } };
          window.sap = { ui: { getCore: () => ({ byId: (id) => reg[id] }), require: (n) => (n === 'sap/ui/model/Filter' ? F : null) } };
          document.getElementById('app').insertAdjacentHTML('afterbegin', '<button id="btnExpPdf" title="Exportar">E</button>');
        }""")
        ui = pg.evaluate("""() => { window.__rmdStats.plantilla.abrir('2202600001'); const z = document.querySelector('.rmd-pp-pdfhtml'), b = z && z.querySelector('.rmd-pp-pdfhtml-elegir');
          return { zona: !!z, titulo: z ? z.querySelector('b').textContent : '', boton: b ? b.textContent : '', html: b ? b.innerHTML : '', pie: [...document.querySelectorAll('.rmd-modal-pie button')].map((x) => x.textContent) }; }""")
        with pg.expect_download(timeout=20000) as dl:
            pg.evaluate("""(c) => { const u8 = Uint8Array.from(c, (x) => x.charCodeAt(0)), malo = '%PDF-1.4\\n' + 'x'.repeat(3000) + '\\n%%EOF';
              window.__pdfh.p = window.__rmdStats.pdfAHtml.convertir([new File([malo], 'escaneado.pdf'), new File([u8], 'Borrador RMD 2202600001 v3.pdf')]); }""", pdf["cuerpo"])
        pg.wait_for_function("() => [...document.querySelectorAll('.rmd-pp-pdfhtml-res p')].length === 2 && !/convirtiendo|Leyendo/.test(document.querySelector('.rmd-pp-pdfhtml-res').textContent)", timeout=20000)
        html = open(dl.value.path(), encoding="utf-8").read(); nombre = dl.value.suggested_filename
        r = pg.evaluate("""async (h) => { const P = window.__rmdStats.plantilla, { datos, prop } = await P.leer(h), lineas = [...document.querySelectorAll('.rmd-pp-pdfhtml-res p')].map((p) => [p.textContent, p.classList.contains('error')]);
          const t = prop.trabajo.estructuras[2].etiquetas[0].pasos[2]; return { lineas, texto: t.texto, codigo: t.codigo, sol: prop.solicitud.nombre, catalogo: !!(datos.catalogo && datos.catalogo.etq), desdePdf: !!datos.desdePdf, cambios: P.nucleo.cambios(datos.arbol, prop.trabajo).length, escrituras: window.__pdfh.escrituras,
            libre: !document.querySelector('.rmd-pp-pdfhtml-elegir').disabled }; }""", html)
        pg.evaluate("() => { document.querySelectorAll('.rmd-modal-fondo').forEach((x) => x.remove()); document.getElementById('btnExpPdf').remove(); window.sap = window.__pdfh.antes; }")
        e = PP_CTX.new_page(); e.set_content(html); e.wait_for_selector(".pp-doc", timeout=15000); abre = e.evaluate("() => ({ total: window.__pp.estado().contar.total, sol: window.__pp.estado().SOL.nombre })"); e.close()
        ok = (ui["zona"] and ui["titulo"] == "Convertir PDF en HTML" and ui["boton"] == "Elegir PDF…" and "<" not in ui["html"] and ui["pie"] == ["Cerrar", "Importar un borrador…", "Generar plantilla"]
              and nombre.startswith("Borrador RMD 2202600001 v3 ") and nombre.endswith(".html") and '<script id="rmd-borrador"' in html
              and r["texto"] == "AGITAR DURANTE 15 MINUTOS." and r["codigo"] == "2010" and r["sol"] == "Ana Prueba" and r["catalogo"] and not r["desdePdf"] and r["cambios"] >= 1 and r["escrituras"] == 0 and r["libre"] and abre == {"total": 1, "sol": "Ana Prueba"}
              and r["lineas"][0][1] and "escaneado.pdf" in r["lineas"][0][0] and "no trae los datos del borrador" in r["lineas"][0][0]
              and not r["lineas"][1][1] and "listo" in r["lineas"][1][0] and "RMD 2202600001 v3" in r["lineas"][1][0])
        return ok, json.dumps({"ui": ui, "nombre": nombre, "partes": pdf["n"], "r": r, "abre": abre}, ensure_ascii=False)[:1800]

    @prueba("LN69 Editar en «Comparar dos RMD» (v1.165.0, pedido de Carlos: no solo sirve para homologar): el editor oculto da «Agregar…» (lista de todas las listas, pasos al final y equipos) y «Observaciones…» en ventanas que se pasan a la comparación; lo escrito en Observaciones cuenta como cambio; la edición se puede abrir en la Edición rápida completa (sin pasar ventanas) y volver; al cerrar la vista se avisa a la comparación")
    def _():
        d0 = pg.evaluate("(" + PP_DT_JS + ")((" + PP_DATOS_JS + ")())")
        r = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] });
          paq.rmd.estado = 'Ingresado';
          const host = document.createElement('div'); host.id = 'qa-cmp-host'; const sr = host.attachShadow({ mode: 'open' }); document.body.appendChild(host);
          const modales = [], cerrada = { n: 0 }; let api = null;
          await P.montarVista(paq, null, { claves: [], puestos: [], obs: true, previa: null, oculto: true, referencia: { nombre: '2202600001 v2', corto: 'v2', arbol: { estructuras: JSON.parse(JSON.stringify(d.arbol.estructuras)) } },
            homol: (a) => { api = a; }, alModal: (f, c) => { f.__cerrar = c; modales.push(f); sr.appendChild(document.adoptNode(f)); }, alCerrar: () => { cerrada.n++; } });
          for (let i = 0; i < 100 && !api; i++) await new Promise((ok) => setTimeout(ok, 100));
          const V = window.__rmdStats.vista, oculta0 = V.fondo.hidden && V.fondo.style.display === 'none';
          const fuera = (n) => !!n && n.getRootNode() === sr;
          // Agregar…
          const okAgr = api.agregar(), mA = modales[modales.length - 1], fueraA = fuera(mA), listas = mA ? [...mA.querySelectorAll('.pp-agr-lista button')].map((b) => b.textContent) : [];
          const q = mA.querySelector('.pp-agr-q'); q.value = 'documentac'; q.dispatchEvent(new Event('input', { bubbles: true }));
          const visibles = [...mA.querySelectorAll('.pp-agr-lista button')].filter((b) => !b.hidden).map((b) => b.textContent);
          const i = [...mA.querySelectorAll('.pp-agr-lista button')].findIndex((b) => !b.hidden && /final/.test(b.textContent)); const n0 = modales.length;
          mA.querySelectorAll('.pp-agr-lista button')[i].click(); await new Promise((ok) => setTimeout(ok, 200));
          const mEd = modales.length > n0 ? modales[modales.length - 1] : null, edita = !!(mEd && fuera(mEd) && mEd.querySelector('textarea'));
          if (mEd && mEd.__cerrar) mEd.__cerrar();
          // Observaciones…
          const hayObs = api.hayObs(), c0 = api.cambios(); api.obs(); const mO = modales[modales.length - 1], ta = mO && mO.querySelector('#pp-obs-ta');
          ta.value = (ta.value ? ta.value + '\\n' : '') + '20261128CJ NOTA DE PRUEBA'; ta.dispatchEvent(new Event('input', { bubbles: true }));
          await new Promise((ok) => setTimeout(ok, 500));
          const obsOk = api.obsCambiada(), c1 = api.cambios(), revision = !!(mO.querySelector('.pp-obs-der')), fueraO = fuera(mO);
          mO.querySelector('button[data-x]').click();
          // Abrir en la Edición rápida y volver
          V.mostrar(true); const visible = !V.fondo.hidden && V.fondo.style.display === '' && !window.__rmdVistaEmb.alModal;
          const n1 = modales.length; api.agregar(); const sinPasar = modales.length === n1;
          const mVista = V.marco.contentDocument.querySelector('.pp-modal-fondo'); if (mVista) mVista.remove();
          V.mostrar(false); const otraVez = V.fondo.hidden && typeof window.__rmdVistaEmb.alModal === 'function';
          V.cerrar(); host.remove();
          return { oculta0, okAgr, listas, visibles, edita, hayObs, c0, c1, obsOk, revision, fueraA, fueraO, visible, sinPasar, mVista: !!mVista, otraVez, cerrada: cerrada.n }; }""", d0)
        ok = (r["oculta0"] and r["okAgr"] and any("PROCEDIMIENTO" in t or "DOCUMENTACION" in t for t in r["listas"]) and any("equipo" in t.lower() for t in r["listas"])
              and r["visibles"] and all("DOCUMENTAC" in t.upper() for t in r["visibles"]) and r["edita"] and r["fueraA"]
              and r["hayObs"] and r["fueraO"] and r["obsOk"] and r["c1"] == r["c0"] + 1 and r["revision"]
              and r["visible"] and r["sinPasar"] and r["mVista"] and r["otraVez"] and r["cerrada"] == 1)
        return ok, json.dumps(r, ensure_ascii=False)[:1500]

    @prueba("LN70 «Todo en minúsculas» (v1.165.0, pedido de Carlos: todo el RMD con un clic, no solo un paso): respeta comas y signos, pone tildes, conserva unidades y códigos; en la Edición rápida de un Ingresado pasa todos los pasos y procesos menores en MAYÚSCULAS como un solo cambio que se deshace, cada texto queda como paso nuevo (o el de SAP con el mismo texto exacto) y en un Autorizado no se ofrece")
    def _():
        m = pg.evaluate("""() => { const f = window.__rmdStats.minusculasRmd; return [
          f('VERIFICAR LA LIMPIEZA DE LA MAQUINA, SEGUN EL PROCEDIMIENTO PDOC-207 VIGENTE. REGISTRAR EL PH A 25 °C Y 10 ML.'),
          f('PESO'), f('Ya en minúsculas, no se toca.'), f('NOTA: LA SOLUCION DEBE ESTAR LISTA; ¿CONFORME?'), f('SI PRESENTA SINTOMAS, USAR GUANTES TERMICOS Y LA ESPATULA DE LA MARMITA MOVIL.')]; }""")
        t0, t1, t2, t3, t4 = m
        okTxt = (t0.startswith('Verificar la limpieza de la máquina, según el procedimiento PDOC-207 vigente. Registrar el pH a 25 °C y 10 mL.')
                 and t1 == 'Peso' and t2 == 'Ya en minúsculas, no se toca.' and ',' not in t3 and ';' in t3 and '¿' in t3 and 'solución' in t3 and t4 == 'Si presenta síntomas, usar guantes térmicos y la espátula de la marmita móvil.')
        d0 = pg.evaluate("(" + PP_DT_JS + ")((" + PP_DATOS_JS + ")())")
        r = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, salida = {};
          for (const estado of ['Ingresado', 'Autorizado']) {
            const paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); paq.rmd.estado = estado; let api = null;
            await P.montarVista(paq, null, { claves: [], puestos: [], obs: false, previa: null, oculto: true, referencia: { nombre: 'X v1', corto: 'v1', arbol: { estructuras: JSON.parse(JSON.stringify(d.arbol.estructuras)) } },
              homol: (a) => { api = a; }, alModal: () => {}, alCerrar: () => {} });
            for (let i = 0; i < 100 && !api; i++) await new Promise((ok) => setTimeout(ok, 100));
            const V = window.__rmdStats.vista, doc = V.marco.contentDocument;
            const may = api.mayusculas(), boton = !!doc.querySelector('[data-a="minusculas-todo"]'), c0 = api.cambios();
            const n = api.minusculas(); await new Promise((ok) => setTimeout(ok, 300));
            const c1 = api.cambios(), txts = [...doc.querySelectorAll('.pp-doc tr[data-id] .pp-tx')].map((x) => x.textContent.trim()).filter(Boolean);
            const cmb = api.cambiados(), botonDespues = !!doc.querySelector('[data-a="minusculas-todo"]');
            api.deshacer(); await new Promise((ok) => setTimeout(ok, 300)); const c2 = api.cambios();
            salida[estado] = { may, boton, n, c0, c1, c2, minus: txts.filter((x) => /[a-zñáéíóú]/.test(x)).length, total: txts.length, cambiar: cmb.filter((c) => c.accion === 'cambiar').length, botonDespues, ej: txts.slice(0, 4) };
            V.cerrar();
          }
          return salida; }""", d0)
        I, A = r["Ingresado"], r["Autorizado"]
        ok = (okTxt and I["may"] > 0 and I["boton"] and I["n"] == I["may"] and I["c1"] >= I["c0"] + I["n"] and I["cambiar"] >= I["n"] and not I["botonDespues"]
              and I["c2"] == I["c0"] and A["may"] == 0 and not A["boton"] and A["n"] == 0)
        return ok, json.dumps({"m": m, "r": r}, ensure_ascii=False)[:1800]

    @prueba("LN71 Comparar sin límites (v1.166.0, pedido de Carlos: editar tal cual en la Edición rápida): el editor oculto da los botones de su barra («Más opciones…»: Vista completa (DOC), Copiar resumen…) y los aplica; las acciones de cada fila incluyen copiar y marcar; los avisos informativos ya no se recortan al tener otro RMD de referencia")
    def _():
        d0 = pg.evaluate("(" + PP_DT_JS + ")((" + PP_DATOS_JS + ")())")
        r = pg.evaluate("""async (d) => { const P = window.__rmdStats.plantilla, paq = P.paquete(d.md, d.arbol, d.cat, 'PRUEBA', { areas: ['SOLIDOS'] }); paq.rmd.estado = 'Ingresado'; let api = null;
          await P.montarVista(paq, null, { claves: [], puestos: [], obs: true, previa: null, oculto: true, referencia: { nombre: 'X v1', corto: 'v1', arbol: { estructuras: JSON.parse(JSON.stringify(d.arbol.estructuras)) } },
            homol: (a) => { api = a; }, alModal: () => {}, alCerrar: () => {} });
          for (let i = 0; i < 100 && !api; i++) await new Promise((ok) => setTimeout(ok, 100));
          const V = window.__rmdStats.vista, doc = V.marco.contentDocument;
          const ops = api.barra(), dt0 = !!doc.getElementById('pp-vista-dt').checked;
          const okDt = api.barraAccion('vista-dt'); await new Promise((ok) => setTimeout(ok, 300)); const dt1 = !!doc.getElementById('pp-vista-dt').checked;
          api.barraAccion('vista-dt'); await new Promise((ok) => setTimeout(ok, 300));
          const filas = api.filas(), acc = new Set(); filas.forEach((f) => f.acciones.forEach((a) => acc.add(a.a)));
          const info = doc.querySelectorAll('.pp-av.info, .pp-aviso.info, [data-nivel="info"]').length;
          const malo = api.barraAccion('no-existe');
          V.cerrar();
          return { ops: ops.map((o) => o.a), dt0, dt1, okDt, acc: [...acc], malo, info }; }""", d0)
        ok = ("vista-dt" in r["ops"] and "resumen" in r["ops"] and "sap" not in r["ops"] and "cerrar-vista" not in r["ops"] and r["okDt"] and r["dt1"] != r["dt0"]
              and "copiar" in r["acc"] and not r["malo"])
        return ok, json.dumps(r, ensure_ascii=False)[:1500]

    @prueba("LN72 Modo Navidad (v1.182.0): temporada del 1/12 al 6/1 (hora de Lima); la nieve es un lienzo fijo que no recibe clics, cae y se retira sola")
    def _():
        r = pg.evaluate("""async () => { const N = window.__rmdStats.nieve, f = (s) => N.enTemporada({ fecha: new Date(s) });
          const temp = [f('2026-12-01T12:00:00Z'), f('2026-12-25T12:00:00Z'), f('2027-01-06T12:00:00Z'), f('2027-01-07T12:00:00Z'), f('2026-11-30T12:00:00Z')];
          const a = N.caer(600), c = document.querySelector('canvas.rmd-nieve'), st = c && getComputedStyle(c);
          const datos = { temp, hay: !!c, pe: st && st.pointerEvents, pos: st && st.position, dos: N.caer(600) === a, n: document.querySelectorAll('canvas.rmd-nieve').length };
          for (let i = 0; i < 80 && document.querySelector('canvas.rmd-nieve'); i++) await new Promise((ok) => setTimeout(ok, 250));
          datos.retirada = !document.querySelector('canvas.rmd-nieve'); return datos; }""")
        ok = (r["temp"] == [True, True, True, False, False] and r["hay"] and r["pe"] == "none" and r["pos"] == "fixed" and r["dos"] and r["n"] == 1 and r["retirada"])
        return ok, json.dumps(r)

    PP_CTX.close()
    # (deja el navegador de la maqueta como estaba: reglas predeterminadas y sin listas)
    pg.evaluate("async () => { const R = window.__rmdStats.reglas; await R.fijar(R.motor.predeterminadas()); await R.ponerVigentes(null); await R.ponerCalificados(null); }")

    print("\n══ RESUMEN ══")
    fallas = [r for r in RES if not r[1]]
    print(f"{len(RES) - len(fallas)}/{len(RES)} pruebas pasan")
    for n, ok, d in fallas: print("  FALLA:", n, "—", d)
    print("errores de script:", errores[:5])
    br.close()
    sys.exit(1 if fallas or errores else 0)
