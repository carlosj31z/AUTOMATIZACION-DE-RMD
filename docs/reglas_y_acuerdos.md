# Reglas y acuerdos del proyecto RMD

Este documento junta en un solo lugar **todas las reglas y acuerdos que dio Carlos**
(Documentación Técnica) para modificar el sistema: el userscript del portal
(`tampermonkey/rmd-ui-mejoras.user.js`), el CLI `rmd-automation` y la página
`status-rmd.vercel.app` (repo `REGISTRO-DE-MANUFACTURA-DIGITAL`).

Está pensado para un **colaborador nuevo** (persona o Claude desde otra cuenta).
Léelo antes de tocar código o un RMD. El detalle de cada mejora sigue en
`CLAUDE.md` (historial por versión) y en `tampermonkey/README.md` (manual por
mejora); aquí van solo las reglas, con un enlace al documento que tiene el detalle.

Si una regla de aquí y otra de un documento más antiguo se contradicen, **manda la
más reciente** (cada regla lleva su fecha). Si algo no está claro, se pregunta a
Carlos antes de escribir en SAP.

---

## 1. Reglas obligatorias de trabajo

### 1.1 Probar SIEMPRE en el portal, en Chrome (regla obligatoria, 2026-11-29)

**Todo cambio del userscript o de lo que toca el portal se prueba abriendo el
portal en Chrome y corriendo ahí la versión nueva, antes de fusionar o publicar.**
Las pruebas locales (`qa_local.py`, `qa_*.mjs`) son necesarias pero **no bastan**.

1. Abrir el **Chrome de pruebas** (perfil propio, depuración remota en el puerto 9222),
   desde la carpeta del repo:
   `chrome.exe --remote-debugging-port=9222 --user-data-dir=data/perfil_chromium`.
   También sirve el navegador integrado de la app de Claude en la PC de Carlos.
2. **Carlos (o el dueño de la sesión) inicia sesión él mismo.** Nunca pedir, escribir
   ni guardar contraseñas.
3. El Chrome de pruebas no tiene Tampermonkey: **inyectar el `.js` nuevo** en la app
   (iframe de la app del portal, `w.eval(<script>)`).
4. Probar **primero en solo lectura**, con el cortafuegos que aborta escrituras
   (también dentro del marco `rmd-vista-marco` de la Edición rápida). RMD de pruebas:
   **2202609013** (Fabricación).
5. Solo con el OK escrito de Carlos se prueba algo que escribe en SAP.
6. Al terminar, recargar la pestaña para quitar el script y el cortafuegos. Usar una
   **pestaña propia**: otros trabajos usan el mismo Chrome 9222, no cerrar las ajenas.
7. Anotar en el PR y en `CLAUDE.md` con qué RMD se probó en el portal. Si no se pudo
   probar en el portal, decirlo claramente en el PR y **no publicar**.

Detalle: `CLAUDE.md` › «Cómo se prueba», `tampermonkey/pruebas/README.md`.

### 1.2 Escribir en SAP, SharePoint o status-rmd

- **Nunca se escribe en SAP sin el OK escrito de Carlos** (o del dueño de la sesión SAP)
  en el mismo hilo o conversación. Un supuesto nunca se escribe en SAP.
- **Analizar e inferir con evidencia; lo que no quede claro se deja como CONSULTA**
  (pregunta · a quién · qué se hará) y se sigue con lo demás (2026-11-06).
- Cada persona usa **su propia cuenta de Claude y su propio usuario SAP**. Las cuentas no se
  comparten. Lo compartido es este repo y la hoja de seguimiento.
- El portal cierra la sesión a los ~35–40 min aunque haya actividad: las lecturas o
  escrituras largas deben poder retomarse.
- Evidencias de CC: solo en SharePoint `.../04.-RMD/4.- EVIDENCIA CC Y NC MASIVOS/<CC>/Acción <n>/`
  con el nombre `<RMD>-<etapa>-v<versión>-<archivo>`, sin sobrescribir.

### 1.3 Versiones y publicación del userscript

- La versión va en `// @version` y en `const VERSION` (iguales, formato `x.y.z`), con la
  línea `// INCLUYE:` debajo. Subir versión con `rmd-automation interfaz nueva-version`.
- **Cada versión nueva es mayor que la más alta publicada o en curso** y **incluye todo
  lo de las versiones menores pendientes** (el cargador solo toma la más alta). Si dos
  trabajos usan el mismo número, se unifican en una versión mayor.
- Publicar = llega a **todos los usuarios**. Dos vías: rama **`publicado`** de GitHub
  (`git push origin <commit fusionado>:publicado`, avance rápido, nunca forzar) o
  SharePoint «MEJORAS DE INTERFAZ» (archivo `<versión>.js`, **nunca sobrescribir ni borrar**).
- Regla de Carlos: **al terminar una versión, siempre publicar el último script**, pero
  solo después de la prueba en el portal (1.1).
- **OK escrito de Carlos por cada PR y por cada versión publicada**, en el mismo hilo.
  Los hilos fusionan sus propios PR al terminar (regla del 2026-11-02), siempre que exista ese OK.
- Carlos prefiere **un PR general** cuando hay varios trabajos en paralelo. Cada PR dice qué
  versión trae y qué incluye de versiones anteriores.
- Rama por defecto: `claude/rmd-automation-ingreso-vh53j1`. Varios trabajos comparten la
  carpeta local en las PC: usar **worktrees** aparte.
- Mantener `CLAUDE.md` al día (estado y «la siguiente versión debe ser > x.y.z») al fusionar o publicar.

Detalle: `CLAUDE.md` › «Versiones y publicación del userscript».

### 1.4 No sabotaje (regla firme)

No se construye ni se publica nada pensado para **inutilizar, degradar o apagar a
distancia** la herramienta (interruptores remotos, versiones rotas a propósito, fechas
de caducidad). El script lo usan otras personas del equipo; romperlo daña su trabajo.
Esto vale aunque el pedido se reformule.

### 1.5 Datos que no van en el repo

Nada de contraseñas, tokens, cookies ni sesiones (el repo es **público**). Las
credenciales del CLI van en un `.env` local. Los Excel de trabajo se cargan a mano en
la interfaz (IndexedDB del navegador). No crear workflows que ejecuten scripts
arbitrarios en SAP.

---

## 2. Reglas de interfaz

- **No cambiar las dimensiones de las ventanas del portal.** Única excepción:
  «Contingencia a SharePoint» puede ocupar toda la pantalla.
- **Botones solo con texto**, sin íconos genéricos ni emoji (no debe parecer hecho por IA).
- Aspecto coherente con SAP Fiori 3 y con status-rmd (1.167.0): colores fijos (rojo bloquea,
  ámbar revisar, gris informa).
- La Edición rápida está en el menú de cada fila, debajo de «Configurar el RMD». Al terminar un
  ingreso, «Volver al portal» deja el portal como estaba (no recarga la Edición rápida).
- «Comparar dos RMD» edita igual que la Edición rápida (no solo homologar).
- El cuadro de Observaciones no debe pasar el alto de las otras columnas.
- Karla Vanessa Moreno se muestra como **Vanessa (VM)**, nunca Karla (solo al mostrar; en SAP sigue su usuario).

---

## 3. Reglas de contenido del RMD

### 3.1 Textos de los pasos

- **Ninguna palabra de los pasos lleva tilde** (la Ñ sí) (2026-11-03). La detección de tildes
  está **apagada por defecto** (1.119.0); no encenderla por defecto.
  Excepción pedida por Carlos: el botón «Todo en minúsculas» (1.165.0) usa tildes del diccionario.
- **En un RMD Autorizado no se edita ninguna palabra** de sus pasos ni procesos menores (1.115.0).
- **Un paso no lleva saltos de línea**, solo espacios.
- Homologación: se cambia el paso por el **código vigente del maestro**, no se edita el texto
  (`docs/homologacion_rmd.md`, `src/rmd_automation/datos/homologacion_pasos.csv`). Todo ingreso
  automatizado, borrador o Edición rápida aplica estas reglas.
  - «HAGAN» → «REALICEN» (31840 → 62221 en ATE, 166452 en LIMA).
  - «POE» → «PROCEDIMIENTO»; después de un documento «VIGENTE», de varios «VIGENTES»; varios del
    mismo tipo → «INSTRUCTIVOS» / «PROCEDIMIENTOS».
  - Control de Calidad → Calidad en Operaciones; contramuestra / MUESTRA PARA CONTROL DE CALIDAD en
    rendimiento → CANTIDAD MUESTREADA (ambas plantas); PDSG-202 → PDOC-207 (paso 182341).
  - Nota de V°B° homologada = **186337** («… SEGUN EL PROCEDIMIENTO PDOC-207 VIGENTE.»).
  - Sugerir solo pasos de la **misma etiqueta/etapa**, con texto **exactamente igual** (nunca
    «parecidos»: 30 vs 60 min), en la misma caja (MAYÚSCULAS con MAYÚSCULAS); se recomienda **un**
    paso, el más usado (Autorizados + Ingresados).
  - **Nada redundante (2026-12-04, v1.182.0):** nunca sugerir reemplazar un paso por sí mismo ni un texto por otro que solo cambia
    en mayúsculas/minúsculas, tildes o espacios (avisos, botones «Usar el paso…», «Cambiar paso» del portal).
  - «Cantidad de control de calidad» → **«cantidad muestreada»**, nunca «cantidad de calidad en operaciones» (2026-12-04).
  - **No homologar fecha y hora.** «FECHA DE ELABORACION» 35156 → 181115 no es homologación (CC
    puntual de productos de Ecuador).
  - Al homologar, **equipos y parámetros (velocidades, líneas) salen solo del borrador de ese RMD**
    o de lo que el RMD ya tenía; si la referencia trae equipos distintos, preguntar (2026-11-25).

### 3.2 Reglas de revisión (avisos / incoherencias)

- **Reglas separadas por planta** (1.164.0, de 263 autorizados desde el 15/10):
  - ATE: CALCULO DE RENDIMIENTO sin Edit; la nota específica del jefe vale como cierre del 441;
    el 1.er «FECHA / HORA INICIO» sin predecesor; homologación de términos y nota 186337 **solo
    informativas**.
  - LIMA: el 1.er paso con tipo de dato de cada lista lleva predecesor.
- **Repetidos**: paso igual al anterior (o con el mismo código) solo si sus procesos menores e
  insumos son los mismos, en orden (2026-11-28); proceso menor repetido = igual al inmediatamente
  anterior; palabra duplicada seguida.
- Paso «Realizado por y Visto bueno» (441) con R. Por y V.B.: su **último proceso menor** es la nota
  «NOTA: EL JEFE O SUPERVISOR DE LA SECCION DEBE VERIFICAR PRESENCIALMENTE LA ACTIVIDAD U OPERACION REALIZADA.»
- «El jefe o supervisor de la sección» es de **Producción**: ese proceso menor no lleva Estado CC
  aunque esté en un paso de Calidad en Operaciones.
- Procesos menores de un paso que llena Calidad en Operaciones con tipo de dato: Estado CC y Edit.
  «TOMAR LA MUESTRA DESDE…» = sin tipo de dato. Patrón: muestreo 182861 → resultados 180901 → V°B° 180902.
- Pasos de **RENDIMIENTO y CONDICIONES AMBIENTALES no llevan predecesor.**
- **El paso «SOLICITAR AL JEFE O SUPERVISOR DE TURNO, ASIGNE LOS NOMBRES DE LAS PERSONAS QUE LLEVARAN A CABO EL PROCESO.»
  NO va en los RMD: si está, se quita** (Carlos, 2026-12-02, v1.173.0). Suele estar al final de DOCUMENTACION, antes de
  «FECHA / HORA FINAL» (código 109204, p. ej. LOROPHYN NF 2202609513-16). Vale para las dos plantas y todas las etapas, también
  con otra redacción («ASIGNE(N) LOS NOMBRES DE LAS PERSONAS…»). Portal: incoherencia en la Descripción de la tabla de Pasos.
  Edición rápida, borrador y plantilla de Producción: aviso «Por retirar» con el botón «Quitar».
- **Ingresados del día (Seguimiento): el RMD que ya se autorizó NO cuenta ni se lista como ingresado**, porque ya pasó a
  Autorizados (Carlos, 2026-12-02, v1.174.0). Se ve solo en Autorizados, en su día de autorización.
- Solo para el usuario CJESUSZ (`CEO_CA_USUARIOS`): los pasos de Calidad en Operaciones con tipo de dato
  pasan solos a depender del 1.er paso «CONDICIONES AMBIENTALES» (sin avisos; no es para todos).
  **Excepción (Carlos, 2026-11-30, v1.168.0): no se aplica a los oftálmicos** (sección SOLUCIONES OFTALMICAS o SOF/OFT
  en la descripción): ahí el muestreo de Calidad en Operaciones depende del ENRASE MEDIANTE METODO POR PESO (paso anterior).
- Clave Modelo: solo Setup Pre Proceso / Proceso / Setup Post Proceso (sin nombres de personas).
- **Recetas de un RMD con el mismo contador de hoja de ruta** (Carlos, 2026-12-03, v1.177.0): al asociar una receta con otro
  contador se avisa (no bloquea). Excepción: RMD de ACONDICIONADO cuya descripción empieza con «REA» (reacondicionados).
  El buscador de «Asociar Recetas al RM» muestra la hoja de ruta y el contador de cada receta.
- **INSUMOS va siempre en el lugar 4 de la estructura** (PRECAUCIONES, NOTAS IMPORTANTES, EQUIPOS / INSTRUMENTOS / MATERIALES,
  INSUMOS, CONDICIONES AMBIENTALES, PROCEDIMIENTO, …, VERIFICACION DE FIRMAS) (Carlos, 2026-12-03, v1.177.0). En un Ingresado se
  corrige solo al abrir su estructura, con el mismo guardado del orden que ya hace el portal.
- En la plantilla, un documento que está en la lista de vigentes **es vigente** (no mirar fecha ni estado).

### 3.3 Fases y nomenclatura (1.ª línea de Observaciones)

- **Solo existen las fases F1 a F3R.** F4 en adelante no están vigentes: no ofrecerlas (2026-11-26).
- La fase de la versión nueva **no se copia** de la anterior: se muestra la anterior y el usuario
  elige. Excepción: «Cambio de material» sí copia la fase.
- **Fase 3 = versión con menos V°B° que la anterior** (casillas «V.B.» de pasos activos de
  PROCEDIMIENTO). F3 se sugiere si y solo si tiene menos; si no, **solo se avisa** que no
  corresponde (desde 1.157.0 ya no se bloquea).
- Acuerdos de fase: «Cualquier fase», «Fase 1» (solo F1), «Fase 2» (F2, 2R y siguientes). Los
  despejes desde fase 2 van sin V°B° (184004 fabricación, 184008 envase, 184495/184497 acondicionado).

### 3.4 Observaciones y controles de cambio (CC)

- Formato del CC aplicado: `26-379-CC/L.Fernandez/2026-10-22;Descripción;proceso;moderado`.
- Un CC cuenta como **aplicado** solo si la línea **empieza** con el CC. «Pendiente» antes = pendiente.
  «No aplica» no cuenta.
- Pendientes reales: «PENDIENTE CC», «SE SUSPENDE POR <n>-CC», «CC LOTIZADO PEND». «SE SUSPENDE POR
  NUEVA VERSION / MIGRACION / AUDITORIA / NC» son motivos, no pendientes.
- Los pendientes se heredan **solo de la versión inmediatamente anterior**.
- «+ CC» ofrece elegir del listado de CC de la planta (Excel `1.-CC-NC-DES`) o «Escribir otro».
  **El script no sugiere CC para agregar**: el listado solo valida lo anotado.
- Suspensión por CC (ejemplo 2026-11-27): obs. `<AAAAMMDD><iniciales> Se suspende por <CC> <descripción>`.
- Sin versión nueva, los usuarios pueden escribir en Observaciones de la vigente «PENDIENTE BORRADOR
  CARACTERIZACION» o «PENDIENTE MASIVO» (status-rmd los cuenta).

### 3.5 Insumos, borradores y Cambio de material

- La cantidad de la **receta** (sección INSUMOS) **no se edita en el RMD** (va en la Lista de Materiales).
- La cantidad de un insumo **dentro de un paso del PROCEDIMIENTO sí se cambia** en el RMD (2026-11-11).
- **El borrador de Producción manda** al importar: lo importado queda como versión final y luego se
  homologa. Se puede importar en cualquier RMD Ingresado, aunque sea otro producto; única condición:
  **misma etapa**.
- Las Observaciones no se escriben en el ingreso del borrador.
- **Cambio de material**: sin versión nueva; el selector arranca en «Misma versión».
- Producción (plantilla) solo ve errores y avisos útiles; Documentación Técnica ve todo.

---

## 4. Estados, conteos y status-rmd

- **«Vigente» = última versión Autorizada.** Estados de master: 465 Autorizado, 467 Ingresado,
  468 Suspendido, 464 Solicitado.
- **Planta 1 = ATE, Planta 2 = LIMA.**
- Solo cuenta la **última versión de cada master** (Autorizados, Ingresados, Suspendidos, Inactivos).
- **INACTIVO**: estado nuevo de TI (en QA 996 «Inactivo»). Hasta que esté en producción, el userscript
  lo muestra **solo a la vista** (los 1 328 de la decisión del equipo + `INACTIVO_CODIGOS`). Criterio de
  Carlos: sin motivo obligatorio, sin carga masiva, cualquier versión se puede inactivar; Inactivo debe
  volver solo a Suspendido. Detalle: `docs/suspendidos_inactivo.md`.
- **Mes de un pendiente** (2026-11-09): si la versión anterior se suspendió en un mes anterior al ingreso,
  el ingresado es pendiente de ese mes anterior; si se suspendió el mismo mes, es del mes del ingreso.
  Solicitudes igual con la fecha de solicitud. Suspendido sin versión nueva = pendiente del mes de su suspensión.
- **Autorizados del mes / del backlog**: registro en mes anterior → backlog; registro en el mes pero versión
  anterior suspendida en un mes anterior → backlog; si no → del mes.
- Solo las solicitudes en estado Solicitado se aprueban o rechazan.
- El responsable de INGRESAR es DOC (INGRESAR y POR REVISIÓN → DOC; BORRADOR y FLUJO SAP → PRO).
- INDICADORES: meses cerrados **congelados**; al cambiar reglas de cálculo, subir `REGLAS_CUADRO`.
  Tras fusionar cambios de datos hace falta «Enviar a Status RMD».
- status-rmd no debe decir «lo que dice el PPT»; las láminas 5 y 6 del PPT de V°B° no se tocan.
- Datos compartidos de status-rmd: guardar fusionando con lo último de Supabase (no subir el mapa entero).
- No poner `will-change`/`transform`/`filter` fijos sobre contenido con texto (se ve borroso).

Detalle: `docs/indicadores_rmd.md`, `docs/plan_reduccion_pendientes.md` y el README de status-rmd.

---

## 5. Contingencia y chatbot

- Contingencia (SharePoint `.../04.-RMD/3.-CONTINGENCIA`): un PDF por RMD (master + receta si hay una
  fórmula); al subir, el anterior pasa a `OBSOLETO`; separada por planta.
- Si «Por cargar» sale con un PDF ya cargado, es el índice de búsqueda de SharePoint atrasado.
- Chatbot de configuraciones: guiado con opciones cerradas, sin IA; Producción no da el código del RMD
  (lote, u orden o material, y siempre la etapa); «habilitar el paso» = cambiar su predecesor; tras
  guardar se pulsa «Actualizar RMD en Línea». La cuenta del analista vive solo en los secretos de GitHub
  Actions. Detalle: `CLAUDE.md` › «Asistente de configuraciones».

---

## 6. Glosario corto

- **ASC** = Aseguramiento de la Calidad. **DOC** = Documentación Técnica. **PRO** = Producción.
- **CEO** = Calidad en Operaciones. **CC** = control de cambios. **NC** = no conformidad.
- **«Actualizar» un RMD** = versión nueva Ingresada con la receta vigente, CC aplicados, términos
  homologados (sin tildes) y Observaciones con la nomenclatura y los CC.
- **Edición rápida** = editor del RMD dentro del portal. **Plantilla para Producción** = `.html` que
  Producción llena y DOC importa como borrador.
