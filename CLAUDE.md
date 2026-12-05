# CLAUDE.md — Nota de traspaso del proyecto RMD

Contexto y reglas para quien continúe las mejoras (persona o Claude desde otra
cuenta). Escribir y responder siempre en **español**.

## Qué es esto

- Objetivo: automatizar el ingreso, la revisión y la autorización de **RMD**
  (Registros de Manufactura Digital) del portal SAP Fiori «Configuración RMD»
  de Medifarma. Ver `README.md` para la arquitectura (UI5 en BTP, OData, IAS).
- Dos piezas en este repo:
  - `src/rmd_automation/`: CLI en Python (Playwright) `rmd-automation`
    (ingreso por lotes, extracción, contingencia, publicación del userscript).
  - `tampermonkey/`: el **userscript de mejoras de interfaz**
    `rmd-ui-mejoras.user.js` (la mayor parte del trabajo actual) y su
    **cargador** `rmd-ui-mejoras-cargador.user.js`. El manual de cada mejora
    está en `tampermonkey/README.md`; las pruebas en `tampermonkey/pruebas/`.
- Rama por defecto: `claude/rmd-automation-ingreso-vh53j1`. Todo PR va contra ella.
- Página relacionada: `status-rmd.vercel.app` = repo
  `carlosj31z/REGISTRO-DE-MANUFACTURA-DIGITAL` (un solo `index.html`; Planta 1 =
  ATE, Planta 2 = LIMA). Acuerdos y otros datos compartidos viven ahí en una
  tabla clave-valor de Supabase.

## Empieza aquí (si llegas nuevo, sobre todo desde otra cuenta)

- **Todas las reglas y acuerdos de Carlos están en `docs/reglas_y_acuerdos.md`.** Léelo antes de
  modificar el sistema o tocar un RMD.
- **REGLA OBLIGATORIA: todo cambio del userscript o de lo que toca el portal se prueba SIEMPRE
  abriendo el portal en Chrome** (Chrome de pruebas en el puerto 9222 o el navegador de la app de
  Claude, con la sesión iniciada por Carlos) **e inyectando ahí la versión nueva, primero en solo
  lectura**, antes de fusionar o publicar. Las pruebas locales no bastan. Si no se pudo probar en el
  portal, se dice en el PR y no se publica. Pasos en «Cómo se prueba» y en
  `docs/reglas_y_acuerdos.md` › 1.1.
- **Trabajo en equipo de hoy: reducir los RMD pendientes.** Plan completo en
  `docs/plan_reduccion_pendientes.md` (glosario, criterio, cifras, qué es
  «actualizar», reparto, Chrome de pruebas, plantilla de reporte). Léelo entero
  antes de tocar un RMD.
- **Suspendidos → INACTIVO: todo en `docs/suspendidos_inactivo.md`.** Decisión
  final del equipo (2026-11-07, Excel «ANALISIS DE SUSPENDIDOS - decision del
  equipo 2026-11-07.xlsx», columna CONCLUSION, que manda): de **1 806**
  suspendidos (última versión de cada master), **1 328 pasan a INACTIVO** (ATE
  892, LIMA 436) y **478 siguen SUSPENDIDOS** (ATE 324, LIMA 154). INACTIVO es un
  status nuevo que hará TI; falta definir cómo se carga y aclarar dudas abiertas.
- Cifras viejas (no usar para decidir): la propuesta v2 del 2026-11-05 tenía base
  2 441, 1 349 a INACTIVO, 687 excluidos, 222 pendientes reales y 183 por
  revisar; el plan de pendientes y el piloto partieron de esas cifras.
- «Actualizar» = versión nueva Ingresada con la receta vigente, los CC
  pendientes y del listado aplicados, términos homologados en los pasos (sin
  tildes), 1.ª línea de Observaciones con la nomenclatura del usuario SAP que la
  hace y notas con los CC aplicados y lo que quede pendiente.
- Cada persona usa **su cuenta de Claude y su sesión de SAP**; la memoria de
  Claude no se comparte entre cuentas: lo compartido es este repo y la hoja de
  seguimiento (un reclamo por RMD, para no pisarse).
- **Homologación de pasos: `docs/homologacion_rmd.md`** (2026-11-09, de comparar 136 autorizados de fase 2 de ATE y
  LIMA con sus versiones anteriores y los 411 F2 de Envase y Acondicionado). La homologación se hace **cambiando el
  paso por el código vigente del maestro**, no editando el texto: tabla `src/rmd_automation/datos/homologacion_pasos.csv`
  y reglas de texto en `rmd_automation.homologacion` (`homologar`, `reemplazo_de_paso`). Ej.: 161493/1655 (PDSG-202) →
  182341 (PDOC-207); 31840 («hagan») → 62221 en ATE, 166452 en LIMA.
  **Regla permanente (CINTIA): todo ingreso automatizado, borrador o Edición rápida aplica estas reglas** (desde v1.132.0
  el userscript las avisa siempre). Al crear o editar un paso, primero el código vigente; nunca un paso viejo de la tabla.
- **Analizar e inferir con evidencia; lo que no quede claro se deja como
  CONSULTA** (columna Consultas de la hoja y sección del reporte) y se sigue con
  lo demás. Nunca se escribe en SAP un supuesto ni sin el OK escrito de la
  persona dueña de la sesión.

## Versiones y publicación del userscript

- La versión va en `// @version` y en `const VERSION` (deben ser iguales),
  formato `x.y.z`.
- El cargador descarga el `.js` de **versión más alta** de la carpeta de
  SharePoint **MEJORAS DE INTERFAZ**. Subir un archivo ahí llega a **todos los
  usuarios**: es un paso que no se deshace con un clic.
- **Desde la nube, sin la PC (cargador 1.3.0, 2026-11-19, decisión de Carlos)**: el cargador también lee la rama
  **`publicado`** de GitHub (`tampermonkey/rmd-ui-mejoras.user.js` en raw.githubusercontent.com) y usa la versión más alta
  entre GitHub y SharePoint (a igual versión, SharePoint). Publicar desde la nube = fusionar el PR y luego
  `git push origin <commit fusionado>:publicado` (avance rápido; nunca forzar). Llega a todos como subir a SharePoint, con
  el mismo cuidado: QA antes y la versión debe ser mayor que la publicada. Para volver atrás, mover `publicado` a un commit
  anterior solo funciona si SharePoint no tiene una versión mayor. Si una fuente no responde, el cargador nunca baja de
  versión. Solo llega a las PCs que ya tengan el cargador 1.3.0 (Tampermonkey lo actualiza solo desde SharePoint).
- **Cargador 1.4.1 (2026-12-02)**: si la versión más alta ofrecida no se pudo bajar (llegó cortada o GitHub entregó otra versión que la de su
  cabecera), se queda la guardada; antes pasaba a la siguiente de SharePoint aunque fuera menor (la 1.175.0 de GitHub falló y bajó a la 1.166.0).
  Se publica sobrescribiendo `rmd-ui-mejoras-cargador.user.js` en MEJORAS DE INTERFAZ (su @updateURL es fijo).
- Al publicar: el archivo se llama `<versión>.js` (p. ej. `1.106.0.js`).
  **Nunca sobrescribir ni borrar** archivos existentes; siempre una versión nueva.
  `rmd-automation interfaz publicar` sin `--subir` solo simula; con `--subir` sube.
- Regla de Carlos: **al terminar una versión, SIEMPRE subir el último script a
  SharePoint**. (Igual hace falta su sesión iniciada en el Chrome de pruebas.)
- Cada versión nueva debe **incluir todo lo de las versiones menores
  pendientes**; si no, las tapa (el cargador solo toma la más alta).
- Con varios trabajos en paralelo, ponerse de acuerdo en cuál es la versión más
  alta en curso y construir encima de esa.
- El conector de Microsoft 365 no sirve para subir el script (límite 1 MB; el
  `.js` pesa ~1,8 MB). Se sube con la API de SharePoint desde el Chrome de
  pruebas con la sesión de Carlos.

## Reglas de interfaz (de Carlos)

- **No modificar las dimensiones de las ventanas** del portal. Única
  excepción: «Contingencia a SharePoint» puede ocupar toda la pantalla.
- **Nomenclatura / fase**: la fase de la versión nueva **no** se copia de la
  anterior; solo se muestra la fase anterior como referencia y el usuario
  elige. Excepción: «Cambio de material» sí copia la fase anterior.
- **«Vigente» = última versión Autorizada.**
- Estados de master: 465 Autorizado, 467 Ingresado, 468 Suspendido.
- **Observaciones (Asociar fórmulas)**:
  - Formato de CC aplicado: `26-379-CC/L.Fernandez/2026-10-22;Descripción;proceso;moderado`
    (a veces `//`, espacios o `proceso,moderado`).
  - Un CC cuenta como **aplicado** solo si la línea **empieza** con el CC. Si va
    «pendiente» antes, es pendiente. «No aplica» no cuenta como aplicado.
  - Pendientes reales: «PENDIENTE CC», «SE SUSPENDE POR <n>-CC», «CC LOTIZADO
    PEND». «SE SUSPENDE POR NUEVA VERSION / MIGRACION / AUDITORIA / NC» son
    motivos, no pendientes.
  - Los pendientes se heredan **solo de la versión inmediatamente anterior**.
  - «+ CC» ofrece elegir del listado de CC de la planta del RMD (Excel
    `1.-CC-NC-DES`, cargado en Reglas de revisión) o «Escribir otro».
  - El cuadro de Observaciones no debe pasar el alto de las otras columnas ni
    dejar espacios de sobra.
- **Insumos**: la cantidad de la **receta** (sección INSUMOS) **no se edita en el
  RMD** (se hace en la Lista de Materiales): la plantilla/borrador la permite con
  el aviso «se debe realizar en la Lista de Materiales» y no escribe en SAP.
  **Regla de Carlos (2026-11-11): la cantidad de un insumo dentro de un paso del
  PROCEDIMIENTO sí se cambia en el RMD** (`cantidadInsumo`), y los insumos
  agregados a un paso se graban como «Agregar Insumo» del portal (v1.136.0).
- **Cambio de material**: Carlos no quiere versión nueva; el selector arranca
  en «Misma versión».
- **Contingencia** (SharePoint `.../04.-RMD/3.-CONTINGENCIA`): un PDF por RMD
  (master + receta si hay una fórmula; solo master si hay varias); al subir, el
  anterior pasa a la subcarpeta `OBSOLETO`. Separada por planta: Planta 1 = ATE
  («1.- PLANTA 1»), Planta 2 = LIMA («2.- PLANTA 2»).
- **Evidencias de CC**: solo subir a `.../04.-RMD/4.- EVIDENCIA CC Y NC MASIVOS/<CC>/Acción <n>/`
  con nombre `<RMD>-<etapa>-v<versión>-<archivo>`, sin sobrescribir.

## Cómo se prueba

- **Obligatorio antes de fusionar o publicar: probar en el portal real en Chrome** (ver abajo),
  primero en solo lectura con el cortafuegos, y anotar en el PR con qué RMD se probó.
- **Local (sin portal)**: `tampermonkey/pruebas/qa_local.py` y las pruebas
  `qa_*.mjs` / `qa_*.py`. En una sandbox: `pip install playwright` y usar el
  Chromium ya instalado (`executable_path`). Algunas pruebas usan OpenUI5 1.120
  de npm (en 1.120 el título del Dialog es `h1`; el portal usa `h2`).
- **Portal real**: un Chrome de pruebas con depuración remota en el puerto
  **9222** y perfil propio:
  `chrome.exe --remote-debugging-port=9222 --user-data-dir=data/perfil_chromium`
  (desde la carpeta del repo). **Carlos inicia sesión él mismo**; nunca pedir ni
  guardar contraseñas. Si abre el portal en su Chrome normal, pedirle que use la
  ventana de pruebas.
- El Chrome de pruebas **no tiene Tampermonkey**: el `.js` se inyecta a mano.
- `qa_estricto.py` trabaja contra el portal real; casi todos los bloques son de
  solo lectura con un cortafuegos que aborta escrituras. Ver
  `tampermonkey/pruebas/README.md`.
- El portal cierra la sesión a los ~35–40 min aunque haya actividad: las
  lecturas largas deben poder retomarse. La sesión de SharePoint también vence.
- RMD de pruebas indicado por Carlos: **2202609013** (Fabricación). Otros usados:
  2202609209 / 2202609224 (escenarios de ingreso), 2202608733 (borrador v6).
- **Escribir en el portal o en SharePoint** solo con autorización escrita de
  Carlos.

## Plantilla para Producción sin portal (2026-11-04)

- Pedido de Carlos para sustentar las plantillas a gerencia **sin mostrar las mejoras de interfaz**: página única
  `plantilla-autonoma/Generador de plantillas RMD.html` (PDF del master + Excel de Pasos de SAP → plantilla .html con el
  mismo editor). Se construye con `node construir.mjs` (copia `ppEditorApp`/`ppNucleo`/`PP_EDITOR_CSS` del userscript);
  al cambiar el editor del userscript hay que reconstruirla. No toca el userscript ni se sube a SharePoint.

## PCs de Carlos

- `MIFPCWLIMAGG20` (trabajo): carpeta `Downloads\AUTOMATIZACION-DE-RMD-claude-rmd-automation-ingreso-vh53j1`.
  **No tiene Python, Node ni el CLI** `rmd-automation`: usar PowerShell y el
  Chrome de pruebas.
- `DESKTOP-KJ339H3`: carpeta `C:\Users\CARLOS\Downloads\AUTOMATIZACION RMD`.
- Quiere poder alternar entre las dos. Varios trabajos comparten la carpeta
  local: usar **worktrees** aparte por rama.

## PRs

- Carlos prefiere **un PR general** que junte varias mejoras cuando hay varios
  trabajos en paralelo.
- Cada PR describe la versión del script que trae y qué incluye de versiones
  anteriores.

## Borradores de Producción (.html)

- Un borrador `.html` = `<script id="rmd-datos">` (paquete gzip+base64 del RMD)
  + `<script id="rmd-borrador">` (JSON de cambios) + el editor. El editor viaja
  dentro del archivo: solo las plantillas nuevas traen las mejoras nuevas.
- Para pasar un borrador viejo a la versión actual se copian los dos primeros
  bloques y se reinyecta el editor y su CSS de la versión nueva (como hace
  `ppHtml` en el userscript).

## Estado al 2026-11-03

- Publicada en SharePoint: **1.114.0** (2026-11-03, 1 899 828 bytes). En la
  rama por defecto: 1.117.0. **La siguiente versión debe ser > 1.117.0**
  y construirse encima de la rama por defecto.
- En `DESKTOP-KJ339H3` el CLI instalado no trae `interfaz`: se corre desde la
  carpeta con `$env:PYTHONPATH="src"; python -m rmd_automation.cli interfaz
  publicar --archivo <archivo> [--subir]`. El control de permisos de Claude Code
  de esa PC lo frena como «despliegue a producción» salvo que Carlos lo
  autorice en el hilo o agregue la regla de permitir.
- 2026-11-02, v1.110.0 (PR #61): listado
  de caracterización identificado en el portal embebido en el script
  (`CARACT_LISTADO`, una línea por fila; se regenera desde la identificación con
  `generar_listado_js.js` de `/mnt/project-files/caracterizacion/`). «Enviar a
  Status RMD» lo manda (`caracterizacion`) a la pestaña CARACTERIZACIÓN de
  status-rmd (sin Excel). «Nueva Versión» de un producto del listado sin versión
  caracterizada → Motivo CARACTERIZACION puesto como «Editar RM» → Confirmar
  (`MERGE /MD('<mdId>')` con usuarioActualiza = `USUARIO.usuario` por correo).
  **Solo Planta 2** (`CARACT_MOTIVO_PLANTAS = ['P2']`): Carlos dejó P1 pendiente
  (2026-11-02); en SAP se marcaron solo las 78 versiones de LIMA (Motivo anterior
  guardado en `caracterizacion\marcar_resultado_*_LIMA.xlsx` de DESKTOP-KJ339H3).
  El Motivo CARACTERIZACION del catálogo: código 24,
  `6c7e87b8-b17f-493e-969b-7e09b574abce`.
- 2026-11-02, v1.111.0: tip para usuarios (aviso del Motivo CARACTERIZACION y
  «Observación masiva»): en vez de una versión nueva, escribir en Observaciones de
  la vigente «PENDIENTE BORRADOR CARACTERIZACION» (status-rmd la cuenta como
  caracterización pendiente: pestaña CARACTERIZACIÓN y Ruta 2) o «PENDIENTE MASIVO»
  (cuenta en el Backlog de INDICADORES desde nov-2026 hasta que haya otra versión;
  status-rmd PR #36). Los usuarios lo escriben; el script no lo graba solo.
- 2026-11-03, v1.112.0: el ingreso del borrador de Producción bloqueaba pasos y
  procesos menores de otra etiqueta que su lista; el editor del borrador elegía los
  procesos menores por texto de cualquier etiqueta. Ahora el editor se queda en la
  etiqueta de la lista y el ingreso pasa los de otra etiqueta a un paso del mismo
  texto de la etiqueta de la lista (existente o nuevo), con aviso.
- 2026-11-03, v1.113.0: Exportar → «V°B° última vs. penúltima» (el `vb-mes` en el
  portal); casilla «Distinguir tildes» en el borrador (`trabajo.tildes`, núcleo
  `PPN.tildes/igualTexto`); cuadro «Etiqueta distinta a su lista» en Ingresar en SAP
  (`plan.otraEtiqueta`); «Abrir como HTML» en la revisión del borrador (PDF → .html).
- 2026-11-03, v1.114.0: **regla de Carlos: en los textos de los pasos ninguna palabra
  lleva tilde** (la Ñ sí). El borrador marca en rojo cada palabra con tilde, avisa por
  paso y trae «Quitar tildes» (en la ventana del paso y en la barra para todo el
  borrador; activa «Distinguir tildes» para que el cambio llegue a SAP). En el portal,
  `reglasDeFila` marca la Descripción con tilde (también sale en la revisión del ingreso).
- 2026-11-03, v1.115.0: **regla de Carlos: en un RMD Autorizado no se edita ninguna
  palabra de sus pasos ni de sus procesos menores.** «Editar Paso» (también desde
  «Procesos Menores para el Paso…») deja la Descripción de solo lectura con aviso
  (`bloquearTextoPasoAutorizado`), el Grabar envuelto no graba un texto cambiado
  (aunque «Editar paso con aviso» esté apagado) y «En minúsculas» se bloquea.
- 2026-11-04, v1.116.0: **regla de CINTIA: Karla Vanessa Moreno se muestra como Vanessa (VM), nunca Karla**
  (`usuarioVisible`, solo al mostrar; en SAP sigue KMORENOM). Igual en status-rmd (`AUTORIZADORES_SAP`).
- 2026-11-04, v1.117.0: **«Mis movimientos»** (Exportar y Ctrl+K, opción `mismov`): pedido de Carlos, los RMD en los que el usuario
  del portal hizo algo entre dos fechas (hoy por defecto) con su status de hoy y Excel. Lee MD (registro/actualización/autorización),
  MD_TRAZABILIDAD (usuarioRegistro + estado) y las filas de la estructura (`MISMOV_TABLAS`) filtradas por usuario y fecha en el servidor.
  Lógica en el bloque `==MISMOV==` (`pruebas/qa_mismov.mjs`); ventana en `pruebas/qa_mismov_ventana.py`.
- 2026-11-04, v1.118.0 (PR #72): «Generar plantilla» con más de una receta asociada pregunta con cuál se emite.
- 2026-11-04, v1.119.0: **pedido de Carlos: la detección de tildes queda APAGADA por defecto** (se usa poco y daba
  avisos incoherentes). Opción `detectartildes` del panel («Detectar tildes en los pasos», en `APAGADAS_POR_DEFECTO`):
  apagada, el portal no marca la Descripción con tilde (`reglasDeFila`) ni la revisión del borrador avisa tildes, y la
  casilla «Distinguir tildes» se oculta (salvo que el borrador la traiga activada). Núcleo: `PPN.detectarTildes(v)`
  (falso por defecto: `palabrasConTilde`/`tildesEn` no marcan nada). En el editor del borrador hay una casilla
  «Detectar tildes» (apagada; se recuerda en el navegador con `rmdPlantillaDetectarTildes`). La regla de pasos sin
  tilde sigue: quien quiera la ayuda la enciende.
- 2026-11-05, v1.120.0: **pedido de CINTIA (reporte diario de actividades)**: «Mis movimientos» muestra **Autorizado en SAP**
  (MD.fechaAutorizacion + usuarioAutorizacion, `misMovAutSap`; fecha 00:00 UTC = solo el día) en la tabla y el Excel, y el botón
  **Copiar para el reporte** (filas TSV sin títulos, `misMovTextoReporte`).
- 2026-11-05, v1.121.0 (encima de la 1.120.0): **regla de CINTIA: KARLA VANESSA MORENO MORALES es «Vanessa», nunca Karla**, también en el
  saludo, las iniciales (VM) y «V.Moreno» de las líneas de CC (`personaPortal`, `esVanessa`, `sinKarla`). **Sin revisión de la hoja de ruta**
  (`REVISAR_HOJA_RUTA = false`; lo guardado con tipo `ruta` se ignora con `rsSinRuta`). Menú Exportar por secciones y «Mis movimientos»
  en el panel (Ctrl+K sigue retirado desde la v1.57).
- 2026-11-05, v1.122.0 (encima de la 1.121.0, mismo PR #76): **pedido de CINTIA: bandera ⚑ en cada CC de «Controles de Cambios»** y pestaña
  **«Seguimiento CC»** (entre CC y Acuerdos) para asociar a mano los RMD impactados y ver si ya ejecutaron el CC (automático = versión de hoy
  Autorizada con el CC aplicado en Observaciones; o a mano). Asociar desde Observaciones, «Mis movimientos» o buscando; «Copiar para el cuadro»
  y Excel (`SeguimientoCC.COLS`). Se guarda en Supabase de status-rmd, fila `ccseguimiento:<carpeta del CC>` (relee antes de guardar,
  `segCambiar`); no escribe en SAP. Opción `seguimientocc`. Lógica en el bloque `==SEGCC==` (`pruebas/qa_seguimiento_cc.mjs`); prueba en el
  portal real sin escrituras: `pruebas/qa_seguimiento_portal.py` (cortafuegos + status-rmd simulado).
- 2026-11-06, v1.123.0: **pedido de Carlos: «Vista simple de ingreso»** (opción `vistasimple`, Exportar → Herramientas): el editor del borrador
  dentro del portal (capa a pantalla completa con iframe `srcdoc`, `montarVista`/`window.__rmdVistaEmb`), leído de SAP, con **vista completa de DT**
  por defecto (campo `dt` por paso/proceso menor: tipo, decimales, Depende, Clave Modelo, Puesto, casillas, color; núcleo `DT_CAMPOS`/`avisosDt`,
  `accion:'config'`). «Guardar en SAP…» reusa revisión/ingreso del borrador; ops nuevas «Configuración» (`ppDtEscritura`, reglas del Grabar del portal:
  color `formato`+`colorHex` minúsculas+`colorRgb`; `clvModelo`/`puestoTrabajo`/`automatico` solo con tipo 447; `tipoDatoIdAnterior` = `tipoDatoId`) y
  «Predecesor» (fase 5). `PPN.huella` no incluye `dt` (las plantillas viejas siguen valiendo). Prueba `qa_local.py` LN57.
- 2026-11-06, v1.124.0: pedido de Carlos: la vista se llama **«Edición rápida»** y está en el **menú de cada fila, debajo de «Configurar el RMD»**
  (`menuVistaEnFilas`, `sap.m.MenuItem` con `__rmdVista`; ya no en Exportar). **Observaciones en la vista** en lugar de «Cómo se usa» (`ppObsEmb`
  en el portal: nomenclatura, listado de CC, pendientes heredados; `W.obs` en el editor); se guardan con `ppGuardarObs` = `modificarUno(..., { reemplazar })`
  (Guardar de «Asociar fórmulas») al final del ingreso. **Regla de Carlos: los pasos de RENDIMIENTO y CONDICIONES AMBIENTALES no llevan predecesor**
  (`PPN.listaSinPredecesor`: aviso, «Paso anterior» y cadena automática del plan). Prueba `qa_local.py` LN58.
- 2026-11-07, v1.125.0: pedido de Carlos: en **«Última versión de cada master»** la fecha de los Suspendidos sale de la **última
  «Suspendido» de `MD_TRAZABILIDAD`** (`ultimaSuspensionDeTraz`, `fechaSuspUV`; antes `fechaActualiza`), columna «Última suspensión
  (trazabilidad)», y hoja nueva **«Solicitados»** (Solicitado + Solicitud Aprobada, `ESTADOS_SOLIC_UV`, `ultimasVersiones(...).solicitados`)
  con la última versión de su master. Prueba `qa_local.py` LN25g.
- 2026-11-07, v1.126.0 (incluye la 1.125.0): pedido de Carlos (criterio del equipo): hoja **«Solicitados del mes»** en «Última versión de
  cada master» (`solicitadosDelMes(linajes, susp, anio, mes)`, `ultimasVersiones(...).linajes`): entra lo **registrado en el mes**
  (`fechaRegistro`, sin Cancelado ni Solicitud Rechazada), se **quita** si alguna versión del linaje se suspendió el **mes anterior**
  (trazabilidad) y se **suma** el master con última versión Suspendida en el mes aunque no tenga versión nueva (una vez por master).
  Columna «Solicitado de <mes>» en Pendientes y Solicitados. Prueba `qa_local.py` LN25h.
- 2026-11-07, v1.127.0 (incluye la 1.126.0): **pedido de CINTIA: INACTIVO solo a la vista.** Los 1 313 `md_id` «listo = SÍ» de
  `docs/rmd_a_inactivo_2026-11-07.csv` van embebidos (bloque `==INACTIVOS==`, `INACTIVO_IDS_HEX`, sin nombres; se regenera con
  `analisis/suspendidos_inactivo/generar_inactivos_js.mjs`). Si siguen Suspendidos se ven INACTIVO en la lista principal
  (`inactivoEnLista`, solo el texto del DOM) y la cabecera, y salen INACTIVO en Exportado original (copia de las filas en
  `Spreadsheet.build`), Última versión (`marcarInactivosUV`: solo la última versión; fuera de Pendientes) y Mis movimientos. Nada se
  escribe en SAP ni en el modelo; «Enviar a Status RMD» no cambia. Opción `inactivovista`. Pruebas `qa_inactivos.mjs` y `qa_local.py` LN25i.
  1.127.0 publicada en SharePoint el 2026-11-07 (2 122 247 bytes; la subió CINTIA).
- 2026-11-07, v1.127.1: **la etiqueta del Estado en la cabecera también en RMD con código corto** (1–5 dígitos, `CODIGO_CORTO`, solo en
  `decorarCabeceras`; los demás ajustes siguen en `GESTIONADAS`). Prueba `qa_local.py` LN25j.
- 2026-11-07, v1.128.0 (incluye la 1.127.1): **pedido de CINTIA: «Cambiar paso» sugiere pasos similares** (solo de la misma etiqueta,
  regla de CINTIA) con uso en masters Autorizados/Ingresados (`usoDePasos`), fecha y creador (`nombresCreadores`) y orden «Sugerido»
  (`puntuarSugerencias`: parecido 55 %, uso 30 %, mismo tipo de dato, sin tildes). Encaje de ventanas: `encajarEnPantalla` (clase
  `rmd-encajada` en `.rmd-modal` que no cabe; menús flotantes se corren). Prueba `pruebas/qa_pasos_similares.py`.
- 2026-11-09, v1.129.0 (incluye la 1.128.1): **pedido de CINTIA: Edición rápida más limpia**, probada en el portal (RMD 2202609013):
  «Guardar en SAP…» directo a «Ingresar en SAP» (`vistaGuardar`; revisión solo si hay algo que decidir), errores heredados de SAP no
  frenan (`erroresIniciales`/`erroresPropios` en el editor, `ppErroresDeCambios` en el portal), aviso de éxito del portal aceptado solo
  (`responderMensajesPortal`), Deshacer con Observaciones, vista releída al cerrar el ingreso, fuera «Guardar borrador»/«Comentar» y
  duplicados de ⚙ Configuración en la vista; `[hidden]` respetado en el CSS del editor.
  Uso de cada paso sugerido (Aut./Ing.) con `usoDePasosPorCodigo` (`emb.uso`); casilla «Vista completa (DOC)» (pedido de CINTIA).
  **Regla de CINTIA: «VM» solo en Observaciones; en la Edición rápida y las plantillas («Estado / Fecha / Por», `ppEstadoFechaPor`) va KMORENOM.**
  Configuración rápida del tipo de dato (clic en su etiqueta) y «Depende» visible a la izquierda con selector (pedidos de CINTIA).
  1.129.0 publicada en SharePoint el 2026-11-09 (2 192 463 bytes). PR #88 (también lleva 1.129.1 y 1.130.0).
- 2026-11-09, v1.129.1: configuración del paso seleccionado fija en el panel de la Edición rápida (`htmlSelCfg`/`cambioSel`), pedido de CINTIA.
- 2026-11-09, v1.130.0 (incluye 1.129.x): atajos de teclado en la Edición rápida, sin chip «Depende» repetido, caché de Claves Modelo y borrador importado abierto en la Edición rápida (sin «Abrir como HTML»), pedidos de CINTIA.
  1.130.0 publicada en SharePoint el 2026-11-09 (2 182 892 bytes).
- 2026-11-09, v1.131.0: flechas y resaltado de Depende en la Edición rápida (pedido de CINTIA).
  1.131.0 publicada en SharePoint el 2026-11-09. v1.131.1: sin flechas ni resaltado (CINTIA los vio innecesarios); queda la etiqueta «↳» con ✕/⚠ y título.
- 2026-11-09, v1.131.2: «Importar borrador» lee PDFs vueltos a guardar (flujo comprimido con salto de línea antes de `endstream` y
  direcciones `RMDPDF1` partidas con «\» + salto de línea). Caso: SINCOL NF 2202505045 v5. PR #91.
- 2026-11-09, v1.132.0 (incluye 1.131.1): **pedido de CINTIA: las reglas de homologación se tienen en cuenta siempre.** La revisión del
  borrador y de la Edición rápida (`PPN.avisos`, con `ctx.planta`) avisa «Por homologar» si el paso está en la tabla (`homologacionPaso`) y
  «Términos por homologar» si el texto trae términos viejos (`homologarTexto`). Bloque `==HOMOLOG==` de `ppNucleo`, generado con
  `analisis/homologacion/generar_homologacion_js.py`: **al cambiar la tabla o las reglas de Python, regenerarlo**. Prueba `qa_homologacion.mjs`.
  1.132.0 publicada en SharePoint el 2026-11-09 (2 230 682 bytes). PR #90.
- 2026-11-09, v1.132.1 (1.132.0 + 1.131.2): la 1.131.2 no se pudo publicar porque en SharePoint ya estaba la 1.132.0; esta las junta.
- 2026-11-10, v1.133.0 (PR #94): importar un borrador cuando SAP regeneró los ids del mismo RMD.
- 2026-11-11, v1.134.0 (incluye 1.133.0): **pedido de Carlos: plantilla para Producción más simple.** En la plantilla (`PROD = !EMB` en
  `ppEditorApp`) `PPN.avisos` va con `ctx.modo = 'produccion'`: solo errores y avisos de `AVISOS_PRODUCCION` (existe, dup, ceo, doc,
  registro, cant, rango); sin homologación salvo Calidad en Operaciones (`pasosCeo`, botón «Usar paso homologado»), sin info ni tildes.
  **Paso nuevo: Producción elige qué anota** (`REGISTROS`/`registroDe`/`registroDeTipo`; campo `registro` + `tipo`/`decN`/rango): obligatorio
  en la plantilla, el ingreso crea el paso con ese tipo. **Documentos vencidos** (`mapaDocs`/`docVencido`): la lista de Reglas de revisión
  viaja en el paquete (`paq.docs`). Importación: filtros por partes y «Producción anota». Prueba `qa_plantilla_produccion.mjs`.
  1.134.0 publicada en SharePoint el 2026-11-10 (2 238 783 bytes).
- 2026-11-11, v1.135.0 (encima de la 1.134.0): **pedidos de Carlos para la plantilla de Producción**: un paso que ya existe en SAP y se agrega al RMD
  también se configura («¿Qué anota?»; el ingreso escribe solo una operación «Configuración» de esa fila con `x.dt.solo`, ver `dtNuevo`);
  sin íconos en los botones de tipo de dato; la vista previa «Así se verá» usa los decimales elegidos (`previaRegistro(k, dec, vi, vf)`). Prueba `qa_local.py` LN60.
- 2026-11-11, v1.135.1 (probada en el portal en solo lectura con 2202609013): la importación también muestra «Producción anota» en el paso existente
  configurado; la operación «Configuración» de un paso agregado dice «agregado» y con `x.dt.solo` no toca Clave Modelo/Puesto/Automático salvo tipo 447.
- 2026-11-11, v1.135.2 (encima de la 1.135.1): **INACTIVO a la vista con los 1 336 de la decisión final** (ATE 900 / LIMA 436, hoja «3 Suspendidos vs
  INACTIVOS» del Excel de backlog de noviembre). Antes eran 1 313 (CSV del 07/11). Nuevo listado `docs/rmd_a_inactivo_2026-11-09.csv`; los 10 sin
  `md_id` salieron de la lectura del portal del 09/11 (`mes_de_pendientes_v2.csv`); MEJORAL MIGRAÑA 2202505691 v2 tiene dos MD en el portal: va el Suspendido.
- 2026-11-11, v1.135.3: **pedido de Carlos: INACTIVO = los 1 328 del análisis de suspendidos (ATE 892 / LIMA 436)**; del análisis solo valen los
  INACTIVO (los suspendidos son los de hoy en SAP). Se quitan de la 1.135.2 los 8 de ATE que REVISAR 8 había sumado (15013, 17154, 17196, 17470,
  18195, 18396, 19238, 19290). Listado `docs/rmd_a_inactivo_2026-11-11.csv`. status-rmd usa la misma lista (PR #61).
- 2026-11-11, v1.135.4: «Enviar a Status RMD» manda en la columna linaje el master como lo arma «Última versión de cada master»
  (`M:<código>`, `ultimasVersiones`; SELECT_MD con `mdIdVersionAnt` y `sucursalId_iMaestraId`), para que el Resumen del Excel de status-rmd
  cuadre exacto con ese exportado (status-rmd PR #63).
- 2026-11-11, v1.136.0 (encima de la 1.135.4): **pedido de Carlos (ACNOMEL CRM 2202609431): el ingreso del borrador graba los insumos de los pasos.**
  El cambio de cantidad de un insumo en un paso escribe `cantidadInsumo` de su fila (antes quedaba a mano con el aviso de Lista de Materiales);
  el insumo agregado (en un paso existente o nuevo) se graba como `onAsignInsumoToPaso` del portal: MERGE a `MD_ESTRUCTURA('<id>')` con
  `aPasoInsumoPaso` (insumo de la receta del RMD destino de `MD_ES_RE_INSUMO` por id o componente, `Component/Matnr/Maktx/CompUnit`, tipo de dato
  de los insumos del RMD o 438, 3 decimales) y luego, como `onSaveCantidadRm`, `MD_ES_RE_INSUMO.cantidadRm` = suma de lo usado en los pasos.
  Un insumo que no está en la receta bloquea. `ppSinInsumosNuevos` ya no se usa en el ingreso. Prueba `qa_local.py` LN61.
  **La siguiente versión debe ser > 1.136.0.**
- 2026-11-13, v1.137.0 (encima de la 1.136.0): **pedido de Carlos: no debe haber error en las fórmulas (RENDIMIENTO 4.5.1 en adelante) al importar
  un borrador.** `ppPlanEscritura` lee `MD_ES_FORMULA_PASO` de los pasos «Fórmula» (445) del destino: un «Cambiar» de una fila que es término agrega
  op «Fórmula» que actualiza `valor` al código nuevo (`valorItem` si el paso se crea en el mismo ingreso); términos con `valor` viejo se corrigen;
  filas término con tipo no numérico pasan a 438 (3 decimales) y la fórmula se queda en 445 (`fxTipo`); quitar un término bloquea; insumo agregado
  del mismo material que suma una fórmula va a tareas manuales.
  Prueba `tampermonkey/pruebas/qa_formulas_ingreso.mjs`. **La siguiente versión debe ser > 1.137.0.**
- 2026-11-14, v1.138.0 (encima de la 1.137.0): **pedido de Carlos: campanita con bandeja de solicitudes y un ícono aparte para buscar por lote.**
  Módulo `crearBandeja(D)` entre `// ==BANDEJA-INICIO==` y `// ==BANDEJA-FIN==`. Usa el modelo `mainModelv2` de Configuración (es el mismo backend que la app Solicitud).
  Lista paginada de 40 (`$orderby fechaRegistro desc`, búsqueda con Contains). «Por aprobar» filtra con `puedoAtender`: solo los Solicitado (464) donde eres destinatario y aprobador de RolAppAcciones. Carlos pidió que solo los Solicitado se aprueben o rechacen, sin «te toca», sin nada genérico y con los destinatarios resumidos.
  Aprobar y rechazar son un port de `onAprobarSolicitud`/`onRechazar`, incluido `registrarEstructurasNuevaVersion` cuando la versión es distinta de 1. La tarea del workflow se completa con `bpmworkflowruntime` del approuter.
  Buscar por lote: `NECESIDADESRMD_SRV/OrdenSet`, luego RMD por productoId + ordenSAP, solo lectura.
  Prueba `tampermonkey/pruebas/qa_bandeja.py` (SAP simulado, 37 pruebas). El hilo de especificaciones y equipos usa la 1.139.0. **La siguiente versión debe ser > 1.138.0** (o > 1.139.0 si ya se fusionó).
- 2026-11-14, v1.138.1 (encima de la 1.138.0): **pedidos de Carlos.** La bandeja es solo de solicitudes: sin flujo de revisión ni en la interfaz ni en el código. Quitar lo que parezca hecho con IA: estilo de lista Fiori, sin tarjetas, píldoras, animaciones ni barras de carga.
  Buscar por lote trae los documentos del reporte original: OPP (`pdfDeOrden`: IMPRESIONORD con `modeloErp.getHeaders()`), RMO y Descargar RMO (`generarRmo`: carga `table.onGeneratePdf` de Registro con `sap.ui.loader.config`; `datosRmo` es el port de `onGetPdfViewerRmo`; 'BASE64' para abrir en una pestaña).
  Mecanismos probados en el portal real en solo lectura (RMD 2202608488 v8, órdenes 2100033070 y 2100033188). **La siguiente versión debe ser > 1.138.1** (o > 1.139.x si ya se fusionó).
- 2026-11-14, v1.139.0 (encima de la 1.138.1): **pedido de Carlos: en la plantilla para Producción y en la Edición rápida se editan y mueven las especificaciones
  y se mueve el listado de equipos.** Especificaciones: «Editar» (Descripción = `ensayoHijo`, máx. 150; Especificaciones = `especificacion`, máx. 500; la
  Descripción no queda vacía) y «Subir / Bajar / Mover a…» **dentro de su grupo**; las que vienen de SAP (`ensayoPadreSAP`) no se reordenan (como la mejora 6c del
  portal). Equipos y utensilios salen en el **orden de SAP** (una sola numeración `orden`, `PPN.eqSecuencia`) y se mueven con «Subir / Bajar / Mover a…».
  Núcleo: `cambios` da «Mover» (equipo/utensilio/especificación) y «Cambiar» (especificación con `campos`); `rebase` conserva textos y orden; `ppMapear` empareja
  especificaciones por grupo + ensayo. Ingreso (`ppPlanEscritura`): MERGE `MD_ES_ESPECIFICACION` con `ensayoHijo`/`especificacion` y `orden` (los valores de orden
  que ya tenía la estructura, repartidos en el orden del borrador); equipos y utensilios renumerados 1..n en el orden del borrador (`updateOrderEquipment`).
  `ppVerificarIngreso` comprueba orden de equipos y textos. Botones nuevos solo con texto. Insumos dentro de los pasos del PROCEDIMIENTO (v1.136.0): revalidados
  (LN50/LN61). Prueba `qa_local.py` LN62. **La siguiente versión debe ser > 1.139.0.**
- 2026-11-14, v1.140.0 (encima de la 1.139.0): el proyecto Supabase de status-rmd `mlmsympewmxfcqoyowxs` se borró por
  error; el script apunta al nuevo `govkmqahpvnlmllboqsh` (status-rmd PR #66 hace lo mismo en la página y agrega
  «Restaurar la copia de este equipo»). **La siguiente versión debe ser > 1.140.0.**
- 2026-11-14, v1.141.0 + **cargador 1.2.0**: «Enviar a Status RMD» lleva además el Excel «CARACTERIZACIÓN LISTADO.xlsx»
  (SharePoint `04.-RMD/10.- RMD DE CARACTERIZACION`) como `caracterizacionExcel: { nombre, modificado, bytes }`, y el botón
  «Traer Excel de caracterización» de status-rmd lo pide con `STATUS_RMD_PEDIR_CARACT` → `RMD_CARACT_EXCEL` (status-rmd PR #67:
  Ruta 2 y PPT con el formato de STATUS_RMD_2026-11-13_final.pptx). El cargador 1.2.0 permite solo LEER esa carpeta y devuelve
  los bytes con `binario: true`; sin él, el envío sigue y avisa que hay que actualizar el cargador. **La siguiente versión debe ser > 1.141.0.**
- 2026-11-15, v1.142.0 (encima de la 1.141.0): **pedidos de Carlos al importar borradores de Producción.** El borrador manda (`PPN.imponer` en
  `ppRehacer`: el destino queda igual al borrador aunque haya cambiado en SAP); «Importar en otro RMD…» en cualquier RMD Ingresado de la misma etapa
  (`ppBuscarOtroDestino`, `ppAnalizar(datos, prop, { destino })`); pasos sin saltos de línea (`PPN.sinSaltos`, `corregirTrabajo`, y Enter bloqueado en
  la plantilla); «HAGAN» → «REALICEN» por defecto (31840 → 62221 ATE / 166452 LIMA); sin homologación de fecha y hora (regla «fecha-hora» y filas
  FECHA / HORA fuera: `homologacion.es_fecha_hora`, bloque HOMOLOG regenerado); fórmulas acomodadas en `ppPlanEscritura` (fila reutilizada si el paso de
  una fórmula se reemplaza en el mismo lugar, citas «(4.5.2 + 4.5.3)» renumeradas y términos que siguen a la cita nueva). Prueba
  `tampermonkey/pruebas/qa_importar_manda.mjs`. **La siguiente versión debe ser > 1.142.0.**
- 2026-11-16, v1.143.0 (encima de la 1.142.0): **pedido de Carlos: sección «Convertir PDF en HTML» en la ventana «Plantilla para Producción»** del portal.
  El PDF de «Generar PDF» que devolvió Producción se vuelve a armar como borrador .html (`ppPdfAHtml` = `ppLeerPdf` + `ppHtml`, catálogo de SAP de hoy),
  varios a la vez, sin importar ni escribir en SAP. Prueba `qa_local.py` LN63. **La siguiente versión debe ser > 1.143.0.**
- 2026-11-16, v1.144.0 (encima de la 1.143.0, PR #109): **pedido de Carlos: PPT «Seguimiento de V°B° en RMD» en INDICADORES de status-rmd, con los V°B°
  contados en el portal.** «V°B° última vs. penúltima» (Exportar) cuenta además la **casilla «V.B.»** (`MD_ES_PASO.vb`, pasos activos de
  PROCEDIMIENTO de cualquier tipo de dato; `casVb` en `vbConteos`, columnas «Últ./Penúlt. casilla V.B.» al final del Excel): es la cuenta que
  cuadra con su PPT de octubre (Gaseovet CB 500mg 9 → 2, Ulceran 40 9 → 2…), no la de tipo 441. Botón nuevo **«Enviar a Status RMD»** en esa
  ventana: `vbLeerMes` + `vbParaStatusRmd` → postMessage `RMD_VB_SEGUIMIENTO` (mes, por RMD última y penúltima versión con estado, fecha de
  autorización y cuentas) a status-rmd, que arma el registro del PPT (status-rmd PR del mismo día). **La siguiente versión debe ser > 1.144.0.**
- 2026-11-16, v1.145.0 (encima de la 1.144.0): **pedido de Carlos: el PPT de V°B° mide desde el 12/10/2026 y todo sale del portal.** «Enviar a Status RMD»
  de «V°B° última vs. penúltima» manda el seguimiento (`vbLeerSeguimiento`, `RMD_VB_SEGUIMIENTO` v2 `alcance: 'seguimiento'`): actualizado = versión
  Autorizada más alta desde esa fecha con menos casillas V.B. que la anterior; por actualizar = última Ingresada con menos V.B.; lotes = registros `RMD`
  de la versión actualizada con su estado (478 Cerrado → status de lote «Conforme» en status-rmd). 1.145.0 publicada en SharePoint el 2026-11-16 (2 435 403 bytes).
- 2026-11-16, v1.145.1: **pedido de Carlos: todo octubre** («Seguimiento desde» = 01/10/2026 por defecto; la línea de tiempo de status-rmd sigue en 12/10) y
  cuentan también versiones autorizadas en el periodo que luego quedaron Suspendidas por otra más nueva (fecha real de autorización de `MD_TRAZABILIDAD`;
  por RMD vale la versión más alta que redujo).
- 2026-11-18, v1.146.0 (encima de la 1.145.1): **pedidos de Carlos: repetidos = incoherencia** (paso igual al anterior, proceso menor repetido en el
  mismo paso aunque ya esté en SAP, palabra duplicada seguida; `palabrasRepetidas`, `claveRepetido`, `pasoPadreDePM`, `estado.todos` de `revisarPMsDeLista`;
  en el núcleo `PPN.avisos` con k `dup`, que también ve Producción). **Reglas de Carlos**: nota del supervisor solo con «Realizado por y Visto bueno» (441) y V.B.
  (`RX_NOTA_SUPERVISOR`, k `notavb`); procesos menores de un paso de Calidad en Operaciones (`RX_PASO_CEO`) con tipo de dato llevan Estado CC y Edit; «TOMAR LA
  MUESTRA DESDE…» va «Sin tipo de dato» (`RX_PUNTO_MUESTREO`). **Homologación**: nota de V°B° vigente = 186337 «(V°B°) … SEGUN EL PROCEDIMIENTO PDOC-207
  VIGENTE.» (antes 182341 «POE»); regla nueva `procedimiento-pdoc` y `(VB)` → `(V°B°)` (el ° ya no se pierde al normalizar). **Documentos en la plantilla**:
  si está en la lista, está vigente (`docVencido` ya no mira validez ni estado). Pruebas `qa_repetidos.mjs` y `qa_local.py` LN64.
- 2026-11-18, v1.146.1: probada la 1.146.0 en el portal real (solo lectura): un grupo de procesos menores que se repite por equipo (SELLADORA
  N° 5 / N° 06: VELOCIDAD, VACIO, SELLADO) salía como repetido. Ahora el proceso menor repetido es solo el **igual al inmediatamente anterior**
  (como los pasos). 1.146.1 publicada en SharePoint el 2026-11-18 (2 427 559 bytes).
- 2026-11-19, v1.146.2: **Carlos: «FECHA DE ELABORACION» en la codificadora (35156 → 181115) no es homologación** (CC puntual de los productos
  de Ecuador): fila marcada `especifico` y bloque HOMOLOG regenerado. **La siguiente versión debe ser > 1.146.2.**
- 2026-11-19, v1.147.0 (encima de la 1.146.2): **pedidos de Carlos.** Pasos del catálogo releídos de SAP al abrir plantilla, Edición rápida o borrador
  (`ppCatalogo` con `PP_TTL_PASOS` 2 min; `ppCatalogoAlDia` en el .html importado). Ingreso: paso o proceso menor cuyo texto se corrige y que solo tiene
  **una fila en todo SAP, de este RMD Ingresado** → op «Editar» = MERGE `/PASO('<id>')` `descripcion` (+ usuario/fecha si el metadato los tiene), no un paso
  nuevo (`editarEnSitio` en `ppPlanEscritura`; verificado en `ppVerificarIngreso`). Cuadro «Marca aquí para poder ingresar» con colores del tema. Campanita:
  adjuntos con Ver / Descargar / «Revisar como borrador». **Solicitud más rápida** (bloque `==SOLICITUD-RAPIDA==`, opción `solicitudrapida`): SOLICITUD
  elegido + Ir solo, `/MD` en paralelo y RECETA sin esperar (la app tardaba ~30 s: 6 páginas en serie de 2,5 MB). Pruebas `qa_local.py` LN65,
  `qa_bandeja.py`, `qa_solicitud_rapida.mjs`. Campanita: chip «Aprobada» ordenado por **fecha de aprobación** (fila `tipo = 'SOLICITUD'` de
  `MD_ESTATUSPROCESO`, una por MD; cuentan las ya Ingresadas/Autorizadas, sin Rechazadas; muestra quién aprobó; con búsqueda, primero los MD y luego
  sus filas), búsqueda `tolower(descripcion)` con el valor **entre comillas** (UI5 no las pone) y búsqueda nueva aunque siga otra carga.
  Solicitud rápida elige SOLICITUD cuando `/MAESTRA` tiene datos. Probado en el portal en solo lectura (DESKTOP-KJ339H3).
- 2026-11-19, v1.147.1: **Carlos: el jefe o supervisor de la sección es de Producción, no de Control de Calidad.** Un proceso menor de un paso de
  Calidad en Operaciones cuyo texto nombra al JEFE / SUPERVISOR / OPERARIO / OPERADOR / PERSONAL DE PRODUCCION ya no pide «Estado CC» aunque hable de
  muestreo o calidad (caso 180904 en el paso 182861; `RX_RESP_PRODUCCION` en `reglasDeFila`, `RX_RESP_PROD` en `ppNucleo`). Prueba `qa_repetidos.mjs`.
  **Regla de Carlos (misma versión): un paso «Realizado por y Visto bueno» (441) con R. Por y V.B. marcados lleva obligatoriamente como ÚLTIMO proceso
  menor «NOTA: EL JEFE O SUPERVISOR DE LA SECCION DEBE VERIFICAR PRESENCIALMENTE LA ACTIVIDAD U OPERACION REALIZADA.»**: incoherencia si falta (celda Proc. Men.
  de la tabla de Pasos y último proceso menor en su ventana) o si no es la última; en la Edición rápida y el borrador avisos k `notafalta` (botón «Agregar la
  nota al final», con el código del catálogo de la misma sección) y `notafin` (botón «Mover al final»). `notaSupervisorObligatoria`, `NOTA_SUPERVISOR_TXT`.
  1.147.1 publicada en SharePoint el 2026-11-19 (2 452 793 bytes), PR #126.
- 2026-11-19, v1.148.0 (encima de la 1.147.1): **acuerdo con Carlos sobre la homologación de términos**: «POE» se reemplaza por «PROCEDIMIENTO»
  (reglas `procedimiento`, `poe`, `poe-plural`); después de un documento va «VIGENTE» y después de varios seguidos (separados por «, », « Y », « E »,
  « O », «/», con o sin su tipo en medio) «VIGENTES» una sola vez al final (`vigentes-sin-repetir`, `vigentes`, `vigente`, `vigente-singular`; el grupo
  se marca con \u0002 y la regla `marca` la quita sin contar como cambio, en `homologar` y en `homologarTexto`). **Si ya existe en el catálogo un paso
  con el texto sugerido** (misma sección), el aviso «Términos por homologar» trae el botón «Usar el paso X»; el aviso «Por homologar» de la tabla también
  (si el código vigente está en el catálogo). **Pedido de Carlos: si hay más de un paso parecido** (exactos + `parecidos` ≥ 0,85 de la misma sección,
  campo `opciones` del aviso), el editor los lista con «Usar el paso X», **ordenados por masters Autorizados + Ingresados** (`EMB.uso`, `htmlOpciones`,
  «el más usado»); solo se ofrecen pasos **ya homologados** (sin términos pendientes) que citan **los mismos documentos**, y «ya existe» exige el texto
  exacto con puntuación. Varios documentos del mismo tipo: «INSTRUCTIVOS» / «PROCEDIMIENTOS» (`tipo-plural`). Probado en el portal (solo lectura,
  ULCERAN 40 2202609489); ojo: en esas pruebas el cortafuegos también va en el marco `rmd-vista-marco` de la Edición rápida. Bloque HOMOLOG regenerado. Pruebas `tests/test_homologacion.py` y `qa_homologacion.mjs`.
  1.148.0 publicada en SharePoint el 2026-11-19 (2 458 005 bytes), PR #127.
- 2026-11-19, v1.148.1: **Carlos: la nota obligatoria del supervisor vale también sin punto final** (y con el tipeo «VERIFCAR»: `VERIFI?CAR` en
  `RX_NOTA_SUPERVISOR`/`RX_NOTA_SUP`); «Agregar la nota al final» busca en el catálogo con y sin punto. Prueba `qa_repetidos.mjs`.
- 2026-11-20, v1.148.2 (incluye la 1.148.1, que no llegó a subirse): **pedido de Carlos: sugerencias de homologación claras.** Solo se ofrecen pasos de la
  misma etapa (`mismaEtapa`: misma etiqueta) con el texto EXACTAMENTE igual al homologado (`exactos` en el aviso), nunca parecidos; si hay varios,
  el editor recomienda uno, el más usado (Aut. + Ing.), con los demás plegados (`<details class="pp-mas">`). La lista «Pasos que ya existen en SAP» (editor y portal)
  y los homologados de Calidad en Operaciones también solo de la misma etapa (`buscar`/`parecidos` con `soloEtq`). «Exactamente igual» distingue mayúsculas y tildes
  (`crudo`), y con el texto en MAYÚSCULAS no se sugieren pasos con minúsculas (`mismaCaja`, opción `caja` de `buscar`). Prueba `qa_homologacion.mjs`.
  1.148.2 publicada en SharePoint el 2026-11-20 (2 459 982 bytes, commit 0aa16b6 de la rama del PR #130).
- 2026-11-20, v1.148.3: «Por homologar» (tabla) y Calidad en Operaciones: si el código vigente es de otra etapa se ofrece el del mismo texto de
  esta etapa (`enCatalogo(cod, estr, etq)`; p. ej. 109294 → 184004 FAB se ofrece 184008 ENV en Envase). Prueba `qa_homologacion.mjs`.
  1.148.3 probada en el portal (solo lectura: ULCERAN 2202609489 y BEN GAY 2202608918) y publicada en SharePoint el 2026-11-20 (2 460 555 bytes, commit ee4237c).
  **La siguiente versión debe ser > 1.148.3.**
- 2026-11-20, v1.149.0 (encima de la 1.148.3): **pedido de Carlos, CC preliminar «MODIFICACION RMD ACO PLANTA 2 - RETIRO DEL PASO: REGISTRAR EN LA
  SOLAPA CORRESPONDIENTE»**: en RMD de Acondicionado de LIMA se retira « Y REGISTRAR EN LA SOLAPA CORRESPONDIENTE» (o el proceso menor que es solo esa frase).
  Reglas de homologación **acotadas** (`Regla.etapas` / `Regla.plantas`; en JS 5.º elemento `{ e, p }` de HOMOLOG_REGLAS; `homologarTexto(t, { etapa, planta, solo })`):
  sin etapa y planta conocidas no se aplican. Edición rápida/borrador: aviso «Términos por homologar» con el paso idéntico o botón «Usar el texto sugerido»
  (`sugerido`, `usarTextoSugerido`); texto vacío → aviso k `retirar` con «Quitar». Tabla de Pasos: `reglasDeFila` con `etapa`/`planta` de `asociarDatos`.
  Pruebas `qa_homologacion.mjs`, `qa_local.py` LN66, `tests/test_homologacion.py`. Probada en el portal (solo lectura, 2202608752 v8: paso idéntico 186432).
  1.149.0 publicada en SharePoint el 2026-11-20 06:43 (Lima) (2 464 442 bytes), PR #131.
- 2026-11-20, v1.150.0 (encima de la 1.149.0): **pedido de Carlos: el Excel de «V°B° última vs. penúltima» sale desde una fecha concreta**, no solo
  de un mes. «Excel desde» / «hasta» (por defecto del 1 del mes a hoy) en lugar de «Mes del Excel»; `vbArmarFilas(maestro, 'AAAA-MM-DD', 'AAAA-MM-DD')`
  (`vbRango`, las dos fechas incluidas; con número de año y mes sigue por mes), hoja «RMD del periodo» y nombre «RMD trabajados <desde> a <hasta> - VB.xlsx».
  «Enviar a Status RMD» no cambia. Prueba `tampermonkey/pruebas/qa_vb_rango.mjs`. 1.150.0 publicada en SharePoint el 2026-11-20 11:29 (Lima) (2 465 969 bytes), PR #134.
  **La siguiente versión debe ser > 1.150.0.**
- 2026-11-23, v1.151.0 (encima de la 1.150.0): **pedido de Carlos: la barra de progreso de «Ingresar en SAP» («Escribiendo N de M… faltan ~X s») se ve siempre**,
  fija al pie del cuerpo de la ventana (`.rmd-ing-avance`, `position: sticky; bottom: 0`) sin desplazarse hasta el final; no cambia el tamaño de la ventana.
  **La siguiente versión debe ser > 1.151.0.**
- 2026-11-24, v1.152.0 (encima de la 1.151.0): **pedido de Carlos: al terminar el ingreso desde la Edición rápida** (también la abierta con
  «Abrir en Edición rápida» tras importar un borrador) **se vuelve al portal como estaba antes de abrirla**: al cerrar la ventana del ingreso
  terminado (botón «Volver al portal» o cualquier otro) `ppVolverAlPortal` quita la vista y las ventanas del userscript y borra la copia local del
  borrador; ya no se vuelve a cargar la Edición rápida (`ppVistaTrasIngreso` queda sin uso). Igual en el guardado solo de Observaciones.
  Prueba `qa_local.py` LN67. PR #136. 1.152.0 publicada el 2026-11-23 20:27 (Lima) en la rama `publicado` (2 467 326 bytes).
  **La siguiente versión debe ser > 1.152.0.**
- 2026-11-24, v1.153.0 (encima de la 1.152.0): **pedido de Carlos: «Guardar en SAP…» de la Edición rápida fallaba con «No se pudo revisar: el servidor
  no respondió al leer MD (401)»** (ENVASE IBUMEJORAL MUJER 200mg 2202609504 v3, plantilla importada + 59 cambios): la sesión del portal venció mientras
  editaba. Ahora `vistaGuardar` y el ingreso (`correr`, antes de escribir) comprueban la sesión con `$metadata` del servicio (`sesionPortalViva`: solo 401 o
  redirección = vencida; otro error no frena); si venció se renueva sola con un marco oculto (`renovarSesionOculta`) o con el cuadro «La sesión del portal
  venció» (`pedirSesionPortal`: «Iniciar sesión otra vez» abre una ventana pequeña del portal, «Reintentar»), se pide otro token CSRF
  (`renovarTokensPortal`) y se reintenta sin perder los cambios (tope de 2 reintentos). Prueba `qa_local.py` LN68.
- 2026-11-24, v1.153.1 (probada en el portal, solo lectura, desde el navegador de la app de Claude de MIFLPWATEDTC04): **la API del portal
  (`…/dest-apigateway/…`) exige la cabecera `token`** (JWT de 24 h que la app pide al abrir a `…/dest-apiseguridad/useridp`,
  `oDataResponse.sToken`); sin ella todo responde 401. La comprobación de sesión manda las cabeceras del portal (`cabecerasPortal`), y si el token
  venció o falla se pide otro a `useridp` y se pone en todos los modelos del portal (`renovarTokenApi`, `modelosPortal`). Probado: con un token
  inválido una lectura da 401; «Guardar en SAP…» de la Edición rápida (2202609013) renovó el token y llegó a la revisión sin escribir nada.
  **La siguiente versión debe ser > 1.153.1.**
- 2026-11-24, v1.154.0 (encima de la 1.153.1) + **cargador 1.4.0**: **pedido de Carlos: la contingencia no detectaba lo ya cargado** (NISTAZINC NF UNG TUB 15g
  2202608853 v7 «Por cargar» con su PDF ya en la carpeta). Causa: los PDF se ubican con el buscador de SharePoint (`spBuscar`), que va atrasado tras subir o mover a
  OBSOLETO; el cargador 1.3.0 no tenía la culpa (su puente es igual al 1.2.0). Ahora las carpetas que da el buscador se leen en el momento (`contVerificar`,
  `spListar`, `Contingencia.combinar`; cargador 1.4.0 permite GET de `Files`/`Folders` dentro de 3.-CONTINGENCIA). Subir/archivar lo ya hecho no es error. Familia
  sin reacondicionados (`esReac`) y sin PDF de otra etapa (`etapaOk`). Productos nuevos: `sugerirCarpetas` + «Subir aquí» (`spCrearCarpeta`). Simulado con SAP y
  SharePoint reales (solo lectura, 20, 23 y 24/11, Planta 2). **El cargador 1.4.0 se publica SOBRESCRIBIENDO `rmd-ui-mejoras-cargador.user.js` en MEJORAS DE
  INTERFAZ** (su @updateURL es fijo). **La siguiente versión debe ser > 1.154.0.**
- 2026-11-25, v1.155.0 (encima de la 1.154.0): **regla de Carlos: la fase 3 es para las versiones con MENOS V°B° que la anterior.** Se cuentan las
  casillas «V.B.» de PROCEDIMIENTO (`casillasVbDe` = `vbConteos(...).casVb`, recordadas 2 min). En Asociar fórmulas (`faseVbAsociar`, `generadorNomenclatura`) y en
  las Observaciones de la Edición rápida (`ppObsEmb(rmd, previa, vbAnt)`, `revisar(texto, { vbAct })`; el editor cuenta la vista con `vbEnTrabajo`) F3 o superior
  solo se elige si tiene menos que la versión anterior, y F3 se sugiere si y solo si los tiene (`reglaFaseVb`, `FASE_MENOS_VB`). Sin anterior o sin poder contar: bloqueada.
  **Columna «Fase» en los exportados** (`faseCorta` = `Reglas.faseDeObservacion(obs).corto`, vacía si no se reconoce), siempre al final de cada hoja. Prueba
  `qa_fase_vb.mjs`. **La siguiente versión debe ser > 1.155.0.**
- 2026-11-26, v1.156.0 (encima de la 1.155.0): **pedidos de Carlos.** Fase 3: versión anterior por `mdIdVersionAnt` o misma cadena + etapa
  (`nivelTxt`) + planta, sin Canceladas (`ESTADOS_VERSION`, `versionAnteriorDe`, `filaPrincipal`); con menos V°B° se sugiere F3 en la nomenclatura
  (`sugerirF3`). Clic en la celda Código de la lista = copiar (`codigoCopiable`, opción `copiarcodigo`). «Comparar dos RMD» → «Editar <RMD> para
  homologar» (`abrirHomologar`: Edición rápida con `emb.ref`, panel `htmlRef`/`refDiferencias`/`refAccion`, sin Observaciones) y «Ocultar lista de
  cambios» (`rmdCmpSinLista`). Probado en el portal en solo lectura (2202608976 v3 vs 2202504740 v2). **La siguiente versión debe ser > 1.156.0.**
  1.156.0 publicada en `publicado` el 2026-11-26.
- 2026-11-26, v1.157.0 (encima de la 1.156.0): **pedido de Carlos: F3 sin menos V°B° no se bloquea**, solo se avisa que la nomenclatura no corresponde
  (`reglaFaseVb` ya no habla de bloqueo; opciones de fase nunca `disabled`; «Usar»/«obs-nom» ponen la línea con aviso). **Filtro «Fase» en lugar de
  «Agrupador»** en la barra de filtros (`filtroFase`, `gestionarFiltroFase`: oculta el FilterGroupItem `D` y agrega `RMDFASE`; con fase elegida `onGetMd`
  lee todo `/MD` con los filtros del portal + `observacion` contiene la fase y deja solo esa fase, `leerListaConFase`). Probado en el portal en solo
  lectura (Fase 3: 77 RMD; 2202609513 en F3 con 4 vs 3 V°B° avisa sin bloquear). **Solo existen F1 a F3R** (`FASES_NOM`, `FASE_MAX_VIGENTE`; F4+ = aviso «no está vigente»). **La siguiente versión debe ser > 1.157.0.**
- 2026-11-26, v1.158.0 (encima de la 1.157.0): **pedidos de Carlos.** **Solo para CJESUSZ (`CEO_CA_USUARIOS`): los pasos de Calidad en Operaciones con tipo de dato del PROCEDIMIENTO pasan solos a depender del primer
  paso «CONDICIONES AMBIENTALES»** (paso de cualquier etiqueta, p. ej. 4.4.1; `PPN.ceoSinCondiciones`, `PPN.pasoCondicionesDe`, `PPN.esPasoCeo`): al abrir «Configurar el RMD»
  de un RMD Ingresado (`menuConfigurarCeo` → `ceoDependerCa`: MERGE `MD_ES_PASO` `depende`/`dependeMdEstructuraPasoId`, una vez por RMD en la sesión) y al terminar un
  ingreso de la Edición rápida o del borrador. Sin aviso para nadie (Carlos lo pidió así). Probado en lectura con 2202609513: 182861 y 180901 → 81236. **Clave Modelo sin nombres de personas** (opción `clavesmodelo`): el modelo `localModel>/dataClaveModelo` del componente
  (ERP ClaveModeloSet, 47 filas con personas y empresas) se deja en Setup Pre Proceso / Proceso / Setup Post Proceso (`filtrarClavesModelo`,
  `esClaveValida`), también en `ppClavesModelo`. **Interfaz más legible**: letra más grande en avisos y notas, fuente «72» en la Edición rápida
  (`fuente72Css`), colores fijos (rojo bloquea, ámbar revisar, gris informa), más contraste en tema oscuro, avisos de fase sin repetir.
  **Observaciones de la Edición rápida se minimizan** («Minimizar»/«Mostrar», `obsPlegar`, recordado en `rmdObsPlegada`; plegada muestra la 1.ª línea y
  los avisos). Probado en el portal en solo lectura (2202609513, 2202609528). Prueba `qa_ceo_condiciones.mjs`. **La siguiente versión debe ser > 1.158.0.**
- 2026-11-26, v1.159.0 (encima de la 1.158.0): **pedido de Carlos: editar el Ingresado dentro de «Comparar dos RMD»**, sin ir a la Edición rápida. «Editar <RMD> aquí»
  (`empezarEd`) monta la Edición rápida oculta (`abrirHomologar(md, ref, { oculto, homol, alPintar, alIngresar })`) y la página de la comparación pinta sobre cada
  diferencia los botones del editor (`EMB.homol`: «Usar el de X», «Agregar a Y», «Quitar», «Ordenar como X»; `pintarEd`, `ubicarItems`) con la barra Deshacer /
  Guardar en SAP… / Terminar sin guardar. Las diferencias de equipos y utensilios también salen (falta, sobra, otro orden; `refEqClave`, `ref-ordenar`). «Guardar en
  SAP…» abre el «Ingresar en SAP» de siempre dentro de la pestaña de la comparación (solo las ventanas nuevas, `previos`/`movidos`). Probado en el portal en solo
  lectura (2202608976 v3 vs 2202608950 v3: 1 paso cambiado + 8 filas reordenadas, nada escrito). 1.159.0 publicada en `publicado` el 2026-11-26 (PR #144).
- 2026-11-26, v1.160.0 (encima de la 1.159.0): **pedido de Carlos: en la edición dentro de «Comparar dos RMD» todas las opciones de la Edición rápida.** Clic en una
  línea del RMD que se edita (`lineaDeClic`, `abrirMenuEd`; filas del editor ↔ líneas de la comparación por texto con `mapaFilas`) abre las acciones de esa fila
  en la Edición rápida (`EMB.homol.filas()` / `fila(id, a)`: Editar, Configuración, Paso debajo, Proceso menor, Insumo, Mover a…, Subir, Bajar, Duplicar,
  Quitar…). Las ventanas del editor oculto (`modal()` llama a `EMB.alModal`) se pasan a la pestaña de la comparación dentro de un Shadow DOM con `PP_EDITOR_CSS`
  (`mostrarModalEd`); los avisos del editor salen en la barra (`EMB.alAviso`). Lo cambiado se marca en su línea (`cambiados()`). Probado en el portal en solo
  lectura (2202608976 v3: Configuración y Bajar; el error de predecesor frenó el guardado; tras Deshacer, la revisión mostró 1 configuración; nada escrito).
  **La siguiente versión debe ser > 1.160.0.**
- 2026-11-27, v1.161.0 (encima de la 1.160.0): **pedido de Carlos: 193 códigos de RMD más «deben considerarse como INACTIVOS»** (status-rmd PR #159:
  ATE 1 068 / LIMA 453). «INACTIVO (solo a la vista)» los marca por código de RMD exacto (`INACTIVO_CODIGOS`, además de los md_id de los 1 328) mientras
  sigan Suspendidos; los 2 Ingresados de la lista (SUEROVIT 2202507417/2202507423) se ven Ingresados. Prueba `qa_inactivos.mjs` I9-I10.
  **La siguiente versión debe ser > 1.161.0.**
- 2026-11-27, v1.162.0 (encima de la 1.161.0): **2.ª lista de Carlos: 15 códigos más a INACTIVO, todos de ATE** (13033, 18154, 18335, 18155, 13714,
  16857, 16375, 18798, 15578, 2202300291, 2202401624, 2202401738, 2202300034, 2202300447 y 2202608376, este Ingresado). `INACTIVO_CODIGOS` = 208.
  status-rmd: ATE 1 083 / LIMA 453. Prueba `qa_inactivos.mjs` I11. **La siguiente versión debe ser > 1.162.0.**
- 2026-11-28, v1.164.0 (encima de la 1.162.0; si la 1.163.0 del PR #148 se fusiona antes, se rehace encima): **pedido de Carlos: reglas de revisión
  separadas por planta** según los 263 autorizados desde el 15/10 (`REGLAS_PLANTA`, pestaña «Por planta» de Reglas de revisión; `plantaDe`,
  `plantaAbierta`, `esNotaCierre`). ATE: CALCULO DE RENDIMIENTO sin Edit, nota del jefe específica vale como cierre del 441, 1.er FECHA / HORA INICIO
  sin predecesor, homologación de términos y nota 186337 solo informativas (decisión de Carlos en tarjeta; `TERMINOS_AVISO_ATE`, `RX_DOC_VIEJO` siguen
  como aviso). LIMA: el 1.er paso con tipo de dato de cada lista lleva predecesor. Las dos: CONTRAMUESTRA / MUESTRA PARA CONTROL DE CALIDAD en
  rendimiento → CANTIDAD MUESTREADA. Propuesta y evidencia en `/mnt/project-files/reglas-por-planta/`. Prueba `qa_reglas_planta.mjs`.
- 2026-11-28, v1.165.0 (antes 1.163.0 del PR #148, rehecha encima de la 1.164.0): **pedidos de Carlos.** «Comparar dos RMD»: **receta de cada lado** (selector por RMD con sus
  recetas de `MD_RECETA` o «Sin receta»; `contDoc(modelo, mdId, mdRecetaId)` acepta el id de la receta; `abrirHomologar` la pasa a `ppGenerar` como `op.receta`).
  **Edición no solo para homologar**: en la barra «Agregar…» (`EMB.homol.agregar` → `agregarEnLista`), «Observaciones…» (`obsModal`, con `obs: true` y la
  versión anterior en la edición oculta; `obsAccion` busca los campos en la raíz de la ventana), «Ocultar botones de diferencias» (`rmdCmpSinHomol`) y «Abrir en la
  Edición rápida» (`VISTA.mostrar(si)`, sin pasar ventanas; `extra.alCerrar` avisa a la comparación al cerrar la vista). **Repetidos**: paso igual al anterior o con el
  mismo código solo si sus procesos menores e insumos son los mismos (`mismoContenido` en `PPN.avisos`; en el portal `clavePmPortal`/`contenidoPasoIgual` con
  `tabla.__rmdPM.todos`, sin marcar mientras no se leyeron). **Velocidad**: catálogo de pasos incremental (`ppPasosAlDia`: `fechaRegistro`/`fechaActualiza` ≥ marca − 5 min +
  `$count`; todo si no cuadra, sin fechas en el metadato o a los 30 min; `PP.catP` evita lecturas dobles), `ppGenerar` lee catálogo/logo/árbol junto al MD, `ppVistaDesdeSap`
  lee Claves Modelo, versión anterior y sus V°B° en paralelo, `ppModeloListo` no sondea si respondió hace < 90 s. Pruebas `qa_catalogo_incremental.mjs`, `qa_repetidos.mjs`,
  `qa_local.py` LN64/LN69. **«Todo en minúsculas»** (pedido de Carlos, misma versión): en la Edición rápida de un Ingresado (y en la edición de «Comparar
  dos RMD») un botón pasa todos los pasos y procesos menores en MAYÚSCULAS a minúsculas (`minusculasTodo`/`enMayusculas` del editor con `EMB.minusculas` =
  `redactarEnMinusculas` del portal: comas y signos tal cual, tildes del diccionario, unidades y códigos sin cambiar); cada texto usa el paso de SAP con el
  texto EXACTO (`x.caja`: el ingreso no toma el paso en MAYÚSCULAS como el mismo) o queda como paso nuevo (si solo lo usa este RMD, «Editar» en sitio). Es una
  excepción pedida por Carlos a la regla de pasos sin tilde. Prueba `qa_local.py` LN70. 1.165.0 publicada en `publicado` el 2026-11-28 (commit fba882c),
  probada en el portal en solo lectura (DESKTOP-KJ339H3).
- 2026-11-28, v1.166.0 (encima de la 1.165.0): **pedido de Carlos: «Comparar dos RMD» no se limita a homologar, se edita tal cual en la Edición rápida.**
  Con otro RMD de referencia ya no se recortan los avisos ni las guías; cada línea ofrece también Copiar y Marcar; Observaciones también al homologar desde
  la Edición rápida; botón «Más opciones…» en la barra de la comparación = los botones de la barra de la Edición rápida (`EMB.homol.barra()`/`barraAccion(a)`:
  Vista completa (DOC), Quitar tildes, Copiar resumen, pendientes…; `abrirMenuBarraEd`). Prueba `qa_local.py` LN71. 
- 2026-11-29, v1.167.0 (encima de la 1.166.0): **pedido de CINTIA: aspecto empresarial, coherente con SAP Fiori 3 y con la página Status RMD**
  (misma paleta acordada entre los dos trabajos). Solo estilos y la animación de espera: flujos, atajos y lógica sin cambios. Panel de mejoras sólido
  (sin vidrio ni `backdrop-filter`), ventanas y tablas con líneas de Fiori, `--rmd-teal` para Solicitado y lo creado (antes morado), orbes
  (thinking-orbs) y brillo del borde (border-beam) reemplazados por los tres puntos de SAP en el mismo canvas `rmd-orbe` (`pintarOrbe`), sin emoji en
  botones. Correcciones: `.rmd-pp-obs` ilegible en tema oscuro, Solicitado de poco contraste en tema claro, `.rmd-ep-op em` verde oscuro en tema oscuro.
  Prueba `qa_local.py` LN35 actualizada (sin brillo del borde). **La siguiente versión debe ser > 1.167.0.**
- 2026-11-30, v1.168.0 (encima de la 1.167.0, PR #153): **pedido de Carlos (CC 26-468): la regla 1.158.0 de CONDICIONES AMBIENTALES no se aplica a los
  oftálmicos** (`PPN.esOftalmico`: sección SOLUCIONES OFTALMICAS o SOF/OFT en la descripción): ni al abrir «Configurar el RMD», ni tras el ingreso, ni como
  predecesor sugerido en la Edición rápida. En los oftálmicos el muestreo de Calidad en Operaciones depende del ENRASE MEDIANTE METODO POR PESO. Probado en el
  portal en solo lectura (`__rmdStats.ceoCa`: 2202609552 oftálmico 0 cambios; 2202609551 LIQUIDOS sigue). Prueba `qa_ceo_condiciones.mjs`. Publicada en
  `publicado` el 2026-11-30 (commit 45faf2a, incluye la 1.167.0). **La siguiente versión debe ser > 1.168.0.**
- 2026-12-02, v1.169.0 (encima de la 1.168.0, pedido de CINTIA): **«Mis movimientos» pasa a «Seguimiento»** (menú Exportar y paleta): eliges el día y
  muestra los dos frentes que ella reporta: (1) Excel «Seguimiento diario Doc. Técnica», filas 5 a 10 (ingresados = Fecha de registro del día; autorizados =
  Estado Autorizado y Fecha de autorización del día; revisados a mano; P1 = ATE, P2 = LIMA) y (2) autorizados del backlog y de solicitudes del mes de ese día,
  leídos de `val_backlog_autorizados` de Status RMD (no se recalculan). «Copiar» copia solo los números; el detalle es informativo. Bloque `==SEGDIA==`,
  prueba `qa_seguimiento_diario.mjs`. Las funciones de «Mis movimientos» siguen (las usa Seguimiento CC). **Carpeta amarilla** (opción `carpetaobs`): en la
  lista principal «A/F» se oculta y va «Obs.» después de Planta, con una carpeta (gris si no hay Observaciones); al pasar el mouse se leen y al hacer clic se
  abre un globo junto al RMD (minimizar, cerrar, Editar → Guardar con `modificarUno` `reemplazar`, el Guardar de «Asociar fórmulas»). Probado en el portal en
  solo lectura con cortafuegos (0 escrituras) y el Guardar en 2202609013 (línea de prueba agregada y retirada; Estado sin cambios).
- 2026-12-02, v1.170.0 (encima de la 1.169.0, pedido de CINTIA): **«Seguimiento» muestra el mes completo**. Arriba «Seguimiento RMD» (Excel Doc. Técnica): ingresados y autorizados por planta y día, sin revisados (los escribe ella en el Excel) y sin Copiar; clic en un número = sus RMD. Abajo «Seguimiento del backlog»: el cuadro «Seguimiento del mes» de Status RMD con todas sus filas, leído de `val_seguimiento_cuadro` (lo publica status-rmd al calcular el backlog, PR #183); «Copiar» = el mismo texto de «Copiar valores». Se actualiza solo (SAP cada 2 min, Status RMD cada 30 s) y «Actualizar con SAP» hace el envío a Status RMD de siempre.
- 2026-12-02, v1.172.0 (encima de la 1.170.0; la 1.171.0 es de otro hilo, PR #159; pedido de Carlos): **«Seguimiento del backlog» con el cuadro nuevo de Carlos** (Excel «SEGUIMIENTO BACKLOG»). Status RMD (PR #184) publica `val_seguimiento_cuadro` con `v: 2`: filas Backlog P1/P2, Total, Meta diaria (8), Diferencia, Solicitudes del mes P1/P2, Total, Meta diaria (1), Diferencia, Acumulado, Cambio masivo (NO COMPLEJO), Cambio complejo (COMPLEJO); solo días hábiles (lun–vie sin feriados de Perú; sábado/domingo/feriado al día hábil más cercano del mes, empate el siguiente); columnas Total mes y % Avance del mes (÷ meta del mes). El userscript pinta `v >= 2` con esas columnas; `v: 1` se sigue viendo como antes.
- 2026-12-02, v1.173.0 (antes 1.171.0 del PR #159, encima de la 1.172.0 e incluyéndola): **regla de Carlos: el paso «SOLICITAR AL JEFE O SUPERVISOR DE TURNO, ASIGNE LOS NOMBRES DE LAS
  PERSONAS QUE LLEVARAN A CABO EL PROCESO.» (109204, al final de DOCUMENTACION) no va en los RMD: si está, se quita.** Tabla de Pasos del portal:
  incoherencia en la Descripción (`RX_ASIGNA_PERSONAL`, `reglasDeFila`); Edición rápida / borrador / plantilla de Producción: aviso k `asignapersonal`
  «Por retirar» con «Quitar» (`RX_ASIGNA_PERSONAL_N` en `PPN.avisos`, también en `AVISOS_PRODUCCION`). Fila en `REGLAS_PLANTA.AMBAS`. Prueba `qa_repetidos.mjs`.
  1.173.0 probada en el portal en solo lectura (CLINDESS 2202608976 v3: aviso y «Quitar» en 4.1.11, nada escrito). **La siguiente versión debe ser > 1.173.0.**
- 2026-12-02, v1.174.0 (encima de la 1.173.0; regla de Carlos): **en «Seguimiento RMD» los Ingresados del día ya no incluyen los que hoy están
  Autorizados** (pasaron a Autorizados y se cuentan solo allí, en su día de autorización). `segArmarMes` (bloque `==SEGDIA==`), prueba `qa_seguimiento_diario.mjs`.
  **La siguiente versión debe ser > 1.174.0.**
- 2026-12-02, v1.175.0 (encima de la 1.174.0 «los ya autorizados no cuentan como ingresados del día»; pedido de Carlos): **matraz de la receta al costado de la
  carpeta amarilla** (opción `matrazreceta`, misma celda «Obs.» = `celdaObs` con un solo elemento raíz `.rmd-obs-celda`). Solo en Ingresados y Autorizados: verde = la receta
  coincide con SAP, rojo (con punto que late) = cambió en SAP, gris = aún sin revisar. El color sale de la revisión de fondo de «Cambios de recetas en SAP» (RS: hallazgos +
  `datos.vistos[mdId]`, nuevo: RMD con todas sus recetas leídas a tiempo) o de la comparación en vivo de los últimos 30 min (`MATRAZ.res`). Clic → ventana «Receta frente a
  SAP» (`matrazVentana`): compara en vivo (`matrazComparar` = `revisarReceta` por receta activa), muestra por receta lo diferente (`detalleRecetaHtml`) y «Sacar y meter la
  receta» = `modificarUno(..., { previo: reasociarRecetas(solo las cambiadas, { conAutorizado }) })`, misma versión, Estado sin cambio; línea de Observaciones opcional
  (`Reglas.lineaActualizacion`, sin marcar por defecto). Prueba `tampermonkey/pruebas/qa_matraz.py`. **La siguiente versión debe ser > 1.175.0.**
- 2026-12-02, v1.176.0 (encima de la 1.175.0; pedido de Carlos): **el matraz va al costado de la carpeta y se revisa solo.** La celda «Obs.» de la lista lleva
  `rmd-obs-fila` (una línea, `nowrap`; la regla `.rmd-obs-celda` de «Asociar fórmulas» la partía en dos) y el reparto de anchos de la lista la mide. Cada matraz
  visible de un Ingresado/Autorizado entra solo en una cola (`MATRAZ_AUTO`, 3 a la vez) que corre `matrazComparar` sin clic: verde o rojo; vigencia 30 min, reintento a
  los 5 min si falla. El clic sigue abriendo el detalle y «Sacar y meter la receta». Probado en el portal en solo lectura (MIFLPWATEDTC02: 50 de 50 revisados en ~20 s,
  2202608112 rojo solo, 0 escrituras). **La siguiente versión debe ser > 1.176.0.**
- 2026-12-03, v1.177.0 (encima de la 1.176.0; pedidos de Carlos): **(1) contador distinto al asociar recetas**: «Agregar» de «Asociar Recetas al RM»
  avisa (no bloquea: «Asociar igual» / «Cancelar») si el contador (`Alnal`) de una receta no es el de las ya asociadas o de las demás que se agregan
  (`contadoresDistintos`, opción `contadorreceta`, mismo envoltorio que «Mismo puesto de trabajo»). No avisa en RMD de ACONDICIONADO cuya descripción
  empieza con «REA» (`rmdSinAvisoContador`). **(2) columnas «H. Ruta» y «Contador» en el buscador de recetas** (`gestionarRutaRecetas`, opción
  `rutareceta`; `Plnnr`/`Alnal` de la misma fila de ProduccionVSet). **(3) INSUMOS siempre en el lugar 4**: el portal ya ordena y graba
  `MD_ESTRUCTURA.orden` al abrir la estructura (`onCheckOrderMdEstructura`, desde `onGetDataEstructuraMD`: «Configurar el RMD» y «Asociar fórmulas»);
  en un Ingresado el envoltorio (`parchearOrdenEstructuras`, `insumosAlCuarto`, opción `insumoscuarto`) le da a INSUMOS un orden intermedio tras la
  3.ª estructura activa y ese mismo guardado del portal la deja 4.ª. Sin escrituras propias. Prueba `pruebas/qa_contador_insumos.mjs`. Probado en el portal
  en solo lectura (MIFLPWATEDTC02, cortafuegos): 2202609603 v1 (INSUMOS en el 7) → el portal iba a grabar INSUMOS 4 y las otras 5, 6, 7 (frenado);
  aviso de contador en 2202609603 con 6000000951 (5 frente a 4); columnas con datos reales. **La siguiente versión debe ser > 1.177.0.**
- 2026-12-03, v1.178.0 (encima de la 1.177.0 de contador/hoja de ruta/INSUMOS e incluyéndola; pedido de Carlos): **«que ya no indique inactivo si no está realmente inactivo».** La lista del equipo
  ya se pasó al estado real Inactivo (996) en SAP (1 530 de 1 532 el 03/12); «INACTIVO solo a la vista» se apaga: `esInactivo` siempre falso, así que un
  Suspendido se ve Suspendido aunque esté en `INACTIVO_IDS`/`INACTIVO_CODIGOS` (quedan como registro). Caso: PALDOLOR 2202301015 y PILOCARP SOF 18529,
  vueltos a Suspendido por Carlos y que «no se consideran inactivos» (status-rmd PR #188). Pruebas `qa_inactivos.mjs` y `qa_local.py` LN25i.
  **La siguiente versión debe ser > 1.178.0.**
- 2026-12-03, v1.179.0 (encima de la 1.178.0; pedido de Carlos): **«Producción Estatus» muestra a quién se redirigió el RMD.** «Cambiar destinatario»
  del portal (`onChangeDest`) desactiva los destinatarios y graba los nuevos **sin `tipo`** (el envío normal, `onConfirmEnviarRMD`, sí pone DJEFPROD/DGERPROD),
  así que la mejora «revisor» dejaba la celda vacía (caso 2202609542 v7, redirigido a RTIPISMANAA). Ahora un destinatario activo sin tipo en las etapas
  457 / 458 / 461 sale como «Jefe / Gerente / Jefatura DT: <nombre> (redirigido)», con quién y cuándo en el título (`esRedirigido`, `ETAPA_REDIRIGIDO`).
  El script no escribe destinatarios. Probado en el portal en solo lectura (MIFLPWATEDTC02, cortafuegos, 0 escrituras). **La siguiente versión debe ser > 1.179.0.**
- 2026-12-03, v1.180.0 (encima de la 1.179.0): **seguían vacíos los RMD enviados a un jefe desactivado** (2202608626/23/19/14/12, enviados en julio a
  MMUNGUIAAT, desactivado el 20/07/2026). La entidad USUARIO no devuelve usuarios inactivos; ahora el nombre sale del usuario ya expandido en la lista
  (`destinatariosMD/usuarioId`) y se marca «(inactivo)» en ámbar con el aviso de usar «Cambiar destinatario» (`nombreDe(...).inactivo`, `rmd-revisor-inactivo`).
  Probado en el portal en solo lectura (MIFLPWATEDTC02, cortafuegos, 0 escrituras). **La siguiente versión debe ser > 1.180.0.**
- 2026-12-03, v1.181.0 (encima de la 1.180.0; Carlos: «que no haya más casos donde esté vacío»): revisados en el portal los 5 568 RMD con estado de
  proceso distinto de 456: con la 1.180.0 quedaban vacíos 9 (6 en 462 «Aprobado por Jefatura DT» sin destinatarios activos y 3 en 459 «Devuelto (Jefe)»
  con un destinatario sin tipo). Ahora, si no hay jefe, gerente ni redirigido, se muestra cualquier destinatario activo con su tipo (Jefatura DT,
  Adicional o «Destinatario»); sin ninguno activo, «Aprobado por Jefatura DT» en 462 o «Sin destinatario activo». Probado en el portal en solo lectura
  (10673, 2202609542, 2202608626; cortafuegos, 0 escrituras). **La siguiente versión debe ser > 1.181.0.**
- 2026-12-04, v1.182.0 (encima de la 1.181.0): **pedidos de Carlos: sin sugerencias redundantes.** (1) «Por homologar» ya no sugiere reemplazar un paso
  por sí mismo (81217 por 81217 «CONDICIONES AMBIENTALES:» en ENVASE de ATE) ni por otro que dice lo mismo cuando el de la tabla es de otra etapa
  (`mismoCodigo`/`mismoTexto`/`redundante` en `PPN.avisos`; `enCatalogo` compara sin mayúsculas, tildes ni espacios extra, prefiriendo el texto exacto).
  (2) **Regla: nunca sugerir reemplazar un texto por otro que solo cambia en mayúsculas/minúsculas, tildes o espacios**: «Términos por homologar»
  se omite si el texto homologado dice lo mismo; el botón del aviso de Calidad no ofrece el mismo paso; «Cambiar paso» del portal nunca recomienda un
  paso que dice lo mismo que el actual (`puntuarSugerencias`, lo baja y lo rotula). Los «Cambiado» ya comparaban así (`PPN.igualTexto`).
  (3) «Cantidad de control de calidad» → **«cantidad muestreada»**, nunca «cantidad de calidad en operaciones» (ya no ofrece el 182705): solo un
  paso con ese texto exacto en la etapa, o «Usar el texto sugerido» (respeta la caja); también en `reglasDeFila`. (4) En el borrador/plantilla de
  Producción y la Edición rápida, un **insumo agregado muestra la casilla de captura** como en el RMD real (`tipoInsRmd`: tipo de los insumos del RMD
  o 438, como `tipoIns` del ingreso) y la etiqueta «Anota: Un número o cantidad · 3 decimales». (5) La cabecera de la Edición rápida se
  **minimiza** con «Minimizar» / «Mostrar barra» (`BARRA_MIN`, se recuerda en `rmdVistaBarraMin`; minimizada deja una línea con el título,
  Deshacer y Guardar en SAP: 275 → 38 px con la ventana a 900 px). Probado en el portal en solo lectura en MIFLPWATEDTC02
  (navegador de la app, 1.181.0 de GitHub + parche, cortafuegos, 0 escrituras) con 2202609439 v1 (ATE ENVASE): sin el aviso 81217→81217, insumo
  agregado con casilla y el texto sugerido «(Cantidad entregada + cantidad muestreada)». **La siguiente versión debe ser > 1.182.0.**
- 2026-12-04, v1.183.0 (encima de la 1.182.0 e incluyéndola; pedido de Carlos: «mostrar los que son rechazados cuando así aparezca en flujo y la fecha
  de envío al jefe así como el nombre del jefe», en el export del backlog de Status RMD): «Enviar a Status RMD» lleva `flujoProd` (bloque `==FLUJO-PROD==`,
  `flujoProdDeMD`, `leerFlujoParaStatusRmd`): de los Ingresados con estado de proceso ≠ 456, jefe y gerente (destinatarios activos DJEFPROD/DGERPROD; sin
  DJEFPROD, el activo sin tipo = jefe redirigido, salvo en 458), fecha de envío al jefe (última fila 457 de `aStatusProceso`; si no, la del destinatario) y,
  si está devuelto (texto RECHAZ/DEVUEL o 459), fecha, quién y motivo (última fila de `aStatusProceso` de ese estado, o `motivoRechazo`). Status RMD lo
  guarda en `val_flujo_produccion` (status-rmd PR #190). Si no se puede leer, el envío sigue. Probado en el portal en solo lectura (MIFLPWATEDTC02,
  cortafuegos, 0 escrituras): 177 Ingresados en el flujo (53 en 457, 1 en 458, 1 en 459, 122 en 461), todos con jefe y fecha; 2202609017 v5 devuelto
  por MGUERRERON el 18/09/2026 con su motivo. **La siguiente versión debe ser > 1.183.0.**
- Fusionados hace poco:
  - PR #54 – v1.106.0: pasos nuevos idénticos (misma sección + etiqueta + texto
    sin mayúsculas/espacios) se crean una sola vez en SAP.
  - PR #57 – v1.107.0 + v1.108.0 (incluye 1.106.0): aviso de Motivo
    CARACTERIZACION al crear una versión nueva, y «Enviar a Status RMD» manda la
    Trazabilidad de SAP (`MD_TRAZABILIDAD`, desde 01/01/2026).
  - PR #59 – v1.109.0: «Enviar a Status RMD» manda también `produccionEstado`.
  - Comando `vb-mes` del CLI (Excel mensual de RMD trabajados con el V°B° de la
    última y penúltima versión; las versiones Canceladas no cuentan).
- Abiertos en este repo: PR #22 (v1.83.1, CC y NC de P1/P2): antiguo; revisar
  si sigue vigente antes de tocarlo.
- status-rmd (`carlosj31z/REGISTRO-DE-MANUFACTURA-DIGITAL`), pestaña
  **INDICADORES** (PR #20–#25 fusionados):
  - Cuadro del mes con detalle por clic, «± Otros», % total y % del área,
    Horas efectivas. RUTA 1: «Programa N» (naranja) y «Backlog <mes> N» (azul),
    % Programa del mes y % Backlog DOC (autorizados del backlog en el mes /
    backlog al cierre del mes anterior; arranca en 0 cada mes).
  - Rango del Programa PLA = lunes de la semana de carga del Programa de
    Producción + 13 días; cuenta solo la última carga.
  - **Backlog = solo RMD Ingresados** (sin suspendidos ni solicitudes
    abiertas) + «Masivos pendientes» escritos a mano por mes y planta
    (`ind_horas_efectivas[mes][pl].ma`); se suman al mostrar, también en meses
    congelados. Acordado con Noelia el 2026-11-01.
  - **Meses cerrados congelados** (`porMes[mes][pl].cong`) con el primer
    cálculo tras el cierre; los cambios posteriores van a «± Otros» del mes
    siguiente. Solo vale si `previo.reglas === REGLAS_CUADRO` (hoy 3): **al
    cambiar reglas, subir `REGLAS_CUADRO`**. Octubre recongelado con reglas 3:
    backlog P1 171, P2 100 (cuadra con Noelia).
  - PR #14 («Por autorizar»): **en pausa**, falta el OK de la jefa de Carlos;
    no fusionar ni avanzar.
  - PR #19 (fases de Acuerdos: Cualquier fase / Fase 1 / Fase 2 incluye 2R):
    abierto, sin conflictos; es el mismo criterio que el portal (v1.103.2+).
- Pendientes conocidos:
  - Usar «Enviar a Status RMD» con datos reales para validar los números (y el
    ~72 de LIMA).
  - Futuro: marcar los masivos en SAP (acuerdo con Vanesa y Ximena) y quitar la
    marca al autorizar.
  - Insumo agregado desde el borrador (v1.136.0): falta la primera prueba real con
    escritura (ACNOMEL CRM 2202609431, alcohol en 4.4.23/24/31/32).
  - Probar la tabla INSUMOS con un RMD de Fabricación.
  - Probar «Actualizar» real de Cambio de material en un Autorizado (DMS).
  - Contingencia «Por código» sin prueba real.
- 2026-11-05/07: **suspendidos → INACTIVO**, decisión del equipo 1 328 a
  INACTIVO / 478 siguen suspendidos (ver `docs/suspendidos_inactivo.md`;
  archivos en la carpeta del proyecto `suspendidos-inactivo/`, scripts en
  `analisis/suspendidos_inactivo/`) y **plan de reducción de pendientes en equipo**
  (`docs/plan_reduccion_pendientes.md`, hoja inicial en `plan-pendientes/`).
  Piloto de 10 RMD de prioridad alta en curso con Carlos: lo que decida (sobre
  todo la lista de términos homologados) manda sobre el plan.
- Mantener esta sección al día al publicar una versión o fusionar un PR.

## Asistente de configuraciones (chatbot) — 2026-11-16

- Pedido de Carlos: bot por WhatsApp para Producción y Calidad en Operaciones (status-rmd, `chatbot/LEEME.md`). Jerga:
  **«habilitar el paso» = cambiar su predecesor (Depende) a un paso anterior no inmediato, o en casos extremos dejarlo sin
  predecesor**; decimales = columna Decimal del paso en el RMD (no «Editar Paso», que edita el maestro).
- **Decisión de Carlos (2026-11-16): el bot entra a SAP con la cuenta del analista y aplica solo**, sin aprobación previa
  (se le advirtió que conviene el OK de TI y ASC). Excepción acotada a la regla de «nunca guardar contraseñas»: la cuenta va
  **solo** en los secretos de GitHub Actions (`RMD_USERNAME`/`RMD_PASSWORD`), nunca en el repo ni en el chat.
- Ejecutor: `rmd-automation solicitudes atender` (`src/rmd_automation/solicitudes.py`), workflow
  `.github/workflows/atender-solicitudes.yml` (repo público: registro con `--silencioso`). Solo `cambiar_predecesor` y
  `configurar_decimal`, en Ingresados o Autorizados; tras Guardar pulsa **«Actualizar RMD en Línea»** (regla de Carlos: así
  llega a la OP en proceso) y vuelve a leer para verificar. Acción nueva `cambiar_predecesor` en `cambios.py`.
- **Decisión de Carlos (2026-11-16): sin IA y gratis**: el bot es **guiado, con opciones cerradas** (status-rmd `api/_chatbot/guiado.js`;
  Claude queda opcional con `CHATBOT_MOTOR=claude`). Identifica el paso solo por lista + número de orden (`orden_paso`,
  `predecesor_orden`, `predecesor_lista`).
- **Regla de Carlos: Producción no da el código del RMD**: con el lote basta (se busca en «Ver OP»); sin lote, material + etapa. `solicitudes.ubicar_rmd`
  (js/ubicar.js, solo lectura): MD por `codDefectoReceta` + `nivelTxt`; con lote, el RMD cuya «Ver OP» (`/RMD`, `lote`) lo tiene;
  sin lote, la última versión Autorizada; si hay dudas (varios masters, lote en otro RMD) pasa a `revisar`.
- **Seguridad (2026-11-17)**: las tablas `chatbot_*` de Supabase no se abren a la clave anon (es pública): solo la
  `SUPABASE_SERVICE_ROLE_KEY` (Vercel y secreto de GitHub). Solo se aplica solo lo que viene del chat web con `CHATBOT_CLAVE`
  o de un número de `CHATBOT_WHATSAPP_PERMITIDOS`; el ejecutor revalida `automatica`/`tipo` y el RMD antes de tocar SAP.
- **Pedidos de solo lectura (2026-11-17, pedido de Carlos)**: el menú del bot también ofrece plantilla para Producción, PDF del
  master y estado del RMD (última versión y vigente). El ejecutor (`solicitudes.atender_lectura`) genera la plantilla con el
  userscript del repo inyectado en la app (`__rmdStats.plantilla.generar`), el PDF con `_JS_PDF_MASTER` de la contingencia, los
  sube al bucket privado `chatbot-archivos` de Supabase (lo crea si falta) y deja un enlace firmado de 7 días. No escribe en SAP.
- **Sin supervisión (2026-11-17, decisión de Carlos en tarjeta, con el riesgo explicado: la página es pública)**: todo lo que el
  ejecutor sabe atender (habilitar paso, decimales, plantilla, PDF, estado) va directo, con o sin lote y sin clave (status-rmd
  PR #94); las consultas libres van al analista y `CHATBOT_MODO=aprobacion` en Vercel vuelve a frenar los cambios. El bot trata
  de usted, sin emojis, y entiende saludos y pedidos escritos por palabras clave. Los enlaces firmados llevan `download=`
  (Supabase sirve el .html como texto plano). Primera plantilla real entregada desde GitHub el 2026-11-17.
- **Aviso de avance (2026-11-17, pedido de Carlos)**: apenas ubica el RMD, el ejecutor deja en `resultado` (estado sigue
  `ejecutando`) «Ubiqué el RMD <código> - <descripción> (v<n> <estado>, …). Estoy preparando…» (`avisar_avance`,
  `texto_avance`) y llama a `notificar(id, avance=True)`; el chat web lo muestra (`mis_solicitudes.avance`, sondeo cada 15 s) y
  por WhatsApp va solo a quien pidió (status-rmd `notificarAvance`). Al registrar, el bot dice que primero confirma el RMD y el tiempo
  aproximado (2 a 4 min documentos, 3 a 5 min cambios; las corridas de Actions duran ~1–1,5 min más la cola).
- **Pasos por su número y Estado CC (2026-11-18, pedido de Carlos)**: el bot manda `numero` («4.4.11»; «4.4.11.1» = proceso
  menor) y siempre la etapa. «Habilitar para PRODUCCION» = **quitar la casilla Estado CC** (`quitar_cc`). El ejecutor
  (`atender_por_numero`) lee la numeración del master con `js/pasos.js` (`__pasosRmd`, como `leerNumeracionFormulas` del
  userscript) y escribe `estadoCC`/`decimales` con MERGE a `MD_ES_PASO` / `MD_ES_PASO_INSUMO_PASO` (`__escribirPaso`, solo esos
  campos, con usuarioActualiza/fechaActualiza), verifica releyendo y pulsa «Actualizar RMD en Línea» en **esa versión**
  (las versiones comparten el código: `configurar_rmd(codigo, version)`, `extraer(..., version=)`). El predecesor por número
  se traduce a lista + orden con el snapshot y va por el editor. El lote también se busca como número de orden (`ordenSAP`).
- Inicio de sesión desde GitHub verificado (run #5, 2026-11-17). Pendiente: la primera escritura real en el RMD de pruebas
  2202609013.

## Datos que no van en el repo

- Nada de contraseñas, tokens, cookies ni sesiones. Las credenciales del CLI
  van en un `.env` local (ver `.env.example`), nunca en git.
- Los Excel de trabajo (listados de CC, vigentes, reportes) se cargan a mano
  en la interfaz y quedan en IndexedDB del navegador; no se suben al repo.
