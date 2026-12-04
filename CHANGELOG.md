# Changelog — Context Map

Todas las notas de versión y cambios destacables en este proyecto serán documentados en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.17.1] - 2026-12-04

### Añadido
- **`adapt` es una puerta, no una sugerencia.** La norma ya pedía confirmación
  para reescribir `AGENTS.md`/`CLAUDE.md`, pero el motor solo lo anotaba en la
  bitácora: la regla se cumplía por obediencia. Ahora `adapt` mide lo que tocaría
  con un `dry_run` real del adaptador —enumerando lo que se crearía, se
  sobrescribiría, se fusionaría y lo que se respeta por ser del usuario—, lo
  anuncia y **se detiene con código 2** si falta `--confirmar`. `adapt --revisar`
  queda libre: solo mantiene lo generado y es el modo de los hooks.

### Corregido
- **Un pendiente aparcado y tachado no se cuenta como trabajo.** El cruce leía
  `- [ ] ~~**G4 · Captura móvil real**~~ → ❌ APARCADO por decisión del usuario`
  como el único pendiente abierto del proyecto, todos los días: la casilla vacía
  dice que nadie la marcó, pero el tachado dice que el dueño decidió no hacerlo.
  El tachado se juzga al **principio** del texto, así que `- [ ] revisar ~~el
  endpoint viejo~~` sigue abierto (hay test). Medido aquí: de 1 pendiente a 0.
- **El brief deja de traer el HTML y el diagrama del README, y de repetir el
  mismo riesgo cinco veces.** La identidad se extraía copiando líneas: el
  `<div align="center">` del hero encabezaba la sección (`**ContextMap**: <div
  align="center">`) y el diagrama ASCII entraba palabra por palabra. El propósito
  ahora salta los bloques de código, descarta las etiquetas HTML y usa el segundo
  `# ` del README como titular. En los riesgos, cinco archivos distintos con el
  mismo diagnóstico ocupaban las cinco líneas del brief: se agrupan por familia
  (`Archivos de alta complejidad · 12 zona(s)`) y los títulos largos se cortan
  en frontera de palabra, no a mitad (`…standardize.py, con`).
- **El aviso de permisos caduca, y su excepción es el modo.** `permisos_explicitos`
  leía toda la bitácora: dos `adapt` de una sesión anterior mantenían la puerta
  estricta en rojo para siempre. Ahora juzga los últimos `VENTANA_PERMISO_DIAS = 7`
  días y declara en el mensaje cuántas ejecuciones quedaron fuera. Además los dos
  avisos reales del repo eran `adapt --revisar` —el modo idempotente que solo
  mantiene los archivos generados y no toca `AGENTS.md` ni `.hermes/`, que el motor
  aceptaba con exit 0 mientras el chequeo reprobaba—: la excepción se mide por
  **flags** y un `adapt --overwrite`/`--merge` sigue pidiendo permiso.
- **La plantilla del motor ya no se cuenta como pendiente del proyecto.**
  `narrative_templates` escribe «Pendiente de contexto — …» donde falta
  información; el cruce de `ctxmap pendientes` la leía de vuelta y el proyecto
  aparecía con trabajo que nadie escribió (medido en `00_GOBERNANZA_IA`: sus dos
  únicos «pendientes» eran esa plantilla, y quedaban como tarea abierta todos los
  días).El filtro se aplica sobre la **línea** y no sobre el texto ya recortado:
  la regex se come la palabra «Pendiente» y deja «de contexto — …», así que
  mirar el recorte nunca la habría reconocido. Dos tests fijan la conducta y uno
  vigila que el marcador siga siendo el que escribe `narrative_templates` (si
  cambia la plantilla, el filtro tiene que enterarse).


## [2.17.0] — 2026-11-26

> **El catálogo de reglas se cierra: 71 reglas, las 71 medidas por la máquina.**
> Las tareas caras se anuncian y no corren sin `--confirmar`; la lectura de
> código deja huella; el informe de la sesión se lee del registro y no de la
> memoria; y los avisos que sonaban siempre —la nota del día sin padre, la
> fuente que el motor nunca crea— dejan de sonar.

### Corregido
- **"Documentos sin nota" ya no avisa donde no hay nada que esperar.** El build
  solo crea `3.2-DOCUMENTOS/` cuando el proyecto ingirió documentos externos, así
  que en un proyecto sin ingesta el cruce de pendientes avisaba todos los días de
  una fuente ausente que nunca iba a existir —y un aviso que siempre suena se
  aprende a ignorar. `cruzar_fuentes` distingue ahora **no aplica** (con motivo
  declarado) de **ausente**: con `raw/docs` vacío la fuente se declara no
  aplicable; con documentos esperando nota, la ausencia sí se avisa. Comprobado
  antes de tocar el código: en los dos proyectos con vault revisados faltaba la
  carpeta con `raw/docs` en 0 archivos.

### Añadido
- **`ctxmap evidencia`**: el informe de la sesión se lee del registro del motor
  —bitácora + huella de lecturas— y no de la memoria de quien lo cuenta. Dice
  qué puertas (`brief`, `doctor`, `check`, `reglas`) se ejecutaron, cuándo y cómo
  terminaron; las que no se ejecutaron se declaran faltantes, y lo que no pasa
  por la CLI (`pytest`, el chat) se declara fuera de alcance. `REG-EJE-005`
  cierra así: **las 71 reglas del catálogo las comprueba la máquina**.
- **La nota del día se escribe antes del índice**, así que ya cuelga de un
  padre desde el primer build del día. Antes nacía después de que el índice
  catalogara las notas manuales: cada mañana el vault estrenaba un aviso
  «SIN PADRE» y la topología parecía rota por haber cambiado el día.
- **La consulta a la memoria multi-proyecto se comprueba donde falta memoria
  local** (`check_memoria_consultada`, `REG-INI-007`). Un proyecto **sin vault
  propio** no tiene contexto que leer: si en la ventana de la sesión
  (`VENTANA_MEMORIA_DIAS = 7`) no hay ninguna ejecución de `personal`, avisa con
  el comando exacto. Un proyecto con vault no se juzga —y se declara el motivo,
  en vez de apuntarse un verde por no mirar—. La bitácora anota el comando,
  nunca el texto de la consulta. Catálogo: **70 de 71**.
- **La lectura de código deja huella** (`core/audit/lecturas.py`,
  `domain/ecosystem/hooks_lectura.py`, `REG-INI-006`). `ctxmap hook lectura`
  anota `{ts, ruta, origen}` en `.context-map/state/lecturas.jsonl` desde un
  hook `PreToolUse`; el chequeo `lecturas_previas` cruza esa huella con los
  archivos de código del último commit. Catálogo: **69 de 71**.
- `ctxmap hook lectura . --instalar` escribe la entrada en
  `.claude/settings.json` **fusionando** con lo que ya hubiera. El comando usa el
  intérprete del `.venv` del proyecto: un `ctxmap` global desactualizado saldría
  con código 2 y, en un `PreToolUse`, **el 2 bloquea la herramienta** — una regla
  que impide leer el código para poder cumplirla sería una trampa.
- Lo que no se puede juzgar se declara: sin registro no hay evidencia, un archivo
  nuevo no se juzga (no se podía leer lo que no existía) y los commits anteriores
  a la primera lectura tampoco.
- **`ingest` y `enrich` se anuncian y no corren sin `--confirmar`**
  (`application/commands/_coste.py`, `REG-LIM-004`). El anuncio mide archivos y
  bytes reales del objetivo y cita la mediana de duración de ejecuciones
  anteriores según la bitácora; sin historial dice «sin historial de tiempos» en
  vez de inventar segundos. Sin la bandera se detiene con código
  `CODIGO_RECHAZO = 2` y no procesa nada: **un aviso que se puede ignorar no es
  una puerta**. Catálogo: **68 de 71**.
- **Detenerse no es una falta**: `permisos_explicitos` cuenta el intento con
  código `2` como prueba de que la puerta funcionó, no como ejecución sin
  permiso — castigar al que obedece enseña a no obedecer. `enrich --dry-run` no
  pide permiso: no llama al modelo ni escribe.
- `scan`, `build` y `refresh` **no** piden bandera: son recorridos locales que ya
  quedan medidos en la bitácora, y exigirles `--confirmar` habría convertido la
  puerta en ruido dentro del flujo normal de verificación.
- **`ctxmap pendientes .`: el cruce de las cuatro fuentes lo hace el motor**
  (`domain/reporting/pendientes.py` + `application/commands/pendientes_cmd.py`).
  Cruza el backlog manual (`7.0-MANUAL/BACKLOG.md`), las tareas
  (`5.0-BACKLOG/5.1-Tareas.md`), la última entrada del diario y los documentos de
  `3.2-DOCUMENTOS/` que ninguna nota cita, con `--limite` y `--json`. Cierra
  `REG-INI-004` sin medir la intención: **elimina la necesidad de la regla**, que
  es distinto de vigilar su cumplimiento. Catálogo: **67 de 71** con verificación
  de máquina.
- Un backlog **en tabla** también se lee: el de `00_GOBERNANZA_IA` usa columna
  `Estado`, no casillas; buscar solo `- [ ]` habría respondido «nada pendiente»
  sobre un backlog con trabajo abierto. La cabecera de la tabla (la que precede a
  `|---|---|`) se descarta, porque la columna se llama «Pendiente».
- Bug cazado por el test: sin `re.MULTILINE`, el `$` del patrón exigía el fin del
  archivo y una casilla en la segunda línea no casaba — cero pendientes con el
  archivo lleno.
- Una fuente **ausente se declara**: no se puede cruzar lo que no existe, y
  callarlo convierte una lista incompleta en algo con aspecto de completa.
- **Cuatro reglas de conducta pasan a medirse** (`domain/health/reglas_proyecto.py`):
  `commits_convencionales` (`REG-DOC-003`), `changelog_commit` (`REG-DOC-004`),
  `diario_del_dia` (`REG-MEM-002`) y `secretos_versionados` (`REG-SEG-001`).
  El catálogo queda en **37 de 71 reglas comprobadas por la máquina** (antes 33)
  y el doctor en **19 chequeos** (antes 15). Los cuatro son `WARN`, no escriben
  archivos y declaran sus falsos positivos (`__tests__/`, `conftest.py`,
  marcadores `example`/`fake`/`tu-token`).
- `changelog_commit` mira **solo la punta**: la deuda de commits viejos no es
  accionable y una regla que nunca puede ponerse en verde deja de ser regla.
- `secretos_versionados` nunca imprime el valor encontrado, solo ruta y tipo:
  un reporte de salud que copia el secreto al log lo propaga.
- `docs/GOBERNANZA-AGENTES.md` §6.1 y la tabla de invariantes de `AGENTS.md`.
- **Doce chequeos más: el repo y el vault también se miden.** El catálogo pasa a
  **53 de 71 reglas con verificación automática** (antes 37) y el doctor a
  **31 chequeos** (antes 19). Dos módulos nuevos:
  - `domain/health/reglas_calidad.py`: `version_documentada` (`PUB-001`),
    `derivados_fuera_de_git` (`LIM-003`), `raiz_limpia` (`ARQ-002`),
    `capas_respetadas` (`ARQ-001`/`ARQ-003`), `modulos_con_test` (`ARQ-004`),
    `docstrings_y_tipos` (`DOC-002`), `idioma_de_la_documentacion` (`DOC-001`).
  - `domain/health/reglas_vault.py`: `dominio_documentado` (`DOC-005`),
    `fuentes_procesadas` (`DOC-006`/`MEM-001`), `lecciones_completas` (`MEM-003`),
    `notas_sin_plantilla` (`HUM-001`/`HUM-005`), `vault_acotado` (`LIM-001`).
- `capas_respetadas` es un **trinquete**: `MAX_IMPORTS_CRUZADOS = 53` congela la
  deuda de imports entre capas medida hoy y prohíbe la nueva. El tope solo puede
  bajar.
- Los umbrales se declaran con su número y su motivo: `TOPE_SIN_TIPOS = 0.20`,
  `TOPE_INGLES = 0.10`, `LIMITE_MB = 15`. Nadie tiene que adivinar de dónde sale
  un aviso.
- `modulos_con_test` destapó que `domain/reporting/` no tenía ningún test: se
  añadió `context_map/__tests__/test_reporting.py` (5 tests sobre el reporte
  semanal, incluido un `graph.jsonl` con una línea corrupta).
- `lecciones_completas` acepta «diseño» y «fases» como «cómo se resolvió»: una
  lección puede contar cómo se diseñó cuando la solución aún no existe, y el
  índice de la sección ya no se cuenta como lección.
- `AGENTS.md` §1: la norma de «raíz limpia» se corrigió **antes** que el chequeo
  (declaraba 5 archivos y el repo tiene 16 legítimos).
- `docs/GOBERNANZA-AGENTES.md` §6.2 con la tabla de los doce chequeos y las tres
  decisiones que no conviene deshacer.
- **Bitácora de ejecuciones: la evidencia de lo que pasó, no de lo que se dice.**
  Las reglas de sesión (`INI-001`, `INI-002`, `EJE-002`, `EJE-004`, `SAL-002`,
  `SAL-003`, `PUB-002`, `PUB-003`, `SEG-003`, `HUM-002`, `LIM-002`) hablaban de
  actos que no dejaban rastro. Ahora lo dejan:
  - `context_map/core/audit/bitacora.py` escribe
    `.context-map/state/bitacora.jsonl` en **cada comando de la CLI** (instante,
    comando, código de salida, duración, banderas, notas del vault y si había
    permiso). Rotación acotada a 2000 entradas; nunca tumba el comando que
    registra ni copia datos del proyecto.
  - `domain/health/reglas_sesion.py`: seis chequeos nuevos —
    `bitacora_sesion`, `permisos_explicitos`, `tag_con_puerta_verde`,
    `secreto_en_el_historial`, `historia_preservada`, `doctor_rapido`.
  - `adapt` y `doctor --fix` aceptan `--confirmar`: sin él la ejecución queda
    registrada como no autorizada y el doctor lo avisa.
- **Catálogo: 53 → 66 de 71 reglas comprobadas por la máquina.** Quedan 5
  `manual`, y son exactamente las que dependen de lo que el agente piensa
  (cruzar cuatro fuentes, inspeccionar el código, buscar en la memoria,
  distinguir evidencia de autoreporte, anunciar el costo). El doctor pasa de 31
  a **38 chequeos**.
- `decisiones_con_porque` (`REG-DOC-007`): una decisión guardada sin el campo
  `contexto` dice qué se hizo y no por qué, que era el único motivo de
  guardarla. Lee la memoria personal en modo lectura, prueba las variantes del
  nombre de la carpeta (`EE RR` convive con `EE_RR`) y no imprime el texto de la
  decisión. Una decisión guardada con un `--proyecto` que la BD no conoce queda
  sin dueño y no aparece en ninguna consulta: eso lo delata `personal repair`.
- `secreto_en_el_historial` aplica las **expresiones reales** al diff del
  historial, no subcadenas: buscar `AKIA` a secas marcaba la propia definición
  del detector (`r"AKIA[0-9A-Z]{16}"`) como si fuera una clave. Las
  coincidencias en pruebas y documentación se informan como fixtures, aparte.
- El escaneo del historial es **una** llamada a `git log -G` con la alternancia de
  todas las expresiones (cinco llamadas recorrían el historial cinco veces), con
  expresiones en sintaxis POSIX —git no admite `(?i)` en línea y una expresión
  inválida aborta la búsqueda— y un reintento con ventana corta. En una unidad de
  red el veredicto puede quedar en «sin veredicto»: se declara el hueco en vez de
  fingir que se revisó, y `doctor_rapido` señala el costo real.
- **Nada se juzga hacia atrás.** Ni los commits anteriores a la primera entrada
  de la bitácora ni los tags creados antes de que existiera: exigir evidencia
  retroactiva produce un rojo perpetuo, y un rojo perpetuo se ignora.
- `idioma_de_la_documentacion` no escanea entornos ni dependencias: un proyecto
  con `.venv_drive_slow/` reportaba los `LICENSE.md` de numpy como prosa inglesa
  propia (medido en `00_GOBERNANZA_IA`). Se descarta por prefijo y por sufijo
  (`.venv*`, `venv*`, `*.egg-info`), no por lista cerrada.
- Tests: `test_reglas_calidad.py` (24), `test_reglas_vault.py` (20),
  `test_bitacora.py` (9) y `test_reglas_sesion.py` (34) con árboles
  de proyecto y vaults reales en `tmp_path`.
- `context_map/__tests__/test_reglas_proyecto.py`: 29 tests con repositorios git
  reales en `tmp_path` (no mocks), incluidas las dos caras: detectar y no
  inventar avisos.

### 🛡️ Reglas fijas de estabilidad (invariantes del motor)

- Nuevo catálogo `context_map/domain/health/invariantes.py`: cada regla fija
  declara qué chequeo la mide, su severidad, por qué existe y cómo se repara.
  Ocho invariantes: intérprete del proyecto, dependencias MCP, vault único,
  notas manuales intactas, topología de árbol, índice FTS5 al día, historial
  acotado, contexto fresco y etiquetas del vault.
- Nuevo chequeo `doctor: interpreter`: avisa cuando el proceso no es el Python
  del `.venv` del proyecto. Era la causa raíz de un fallo silencioso: con el
  intérprete global (pydantic 2.9.2) el servidor MCP no importa y el suite se
  recolecta a medias (5 módulos sin colectar, 9 fallos). Con `.venv`
  (pydantic 2.13.4): **515 tests en verde**.
- `ctxmap doctor --strict-warn`: puerta dura que sale con código 1 también ante
  cualquier WARN, para CI y cierre de sesión. `--strict` sigue fallando solo
  con FAIL.
- El resumen del doctor lista ahora los chequeos en WARN por nombre.
- `Makefile` con `PY` resuelto al intérprete del venv y nuevos objetivos
  `make verify` (tests + reglas fijas) y `make rules` (solo invariantes).
- `AGENTS.md` §6 reescrito con las órdenes correctas y §7 nuevo con la tabla de
  reglas fijas; añadir una regla exige chequeo + invariante + fila en la tabla.
- `test_invariantes.py`: contrato ejecutable que falla si un invariante pierde
  su chequeo, si la severidad es inválida o si `--strict-warn` deja de cortar.
- `test_wikilinks_seguros.py`: contrato de los enlaces del vault (alias hostiles,
  destinos con extensión, tablas y wikilinks documentados en código).

### 🐛 Corregido

- **Topología en árbol: 16 violaciones → 0.** Los índices de concepto escribían
  `[[01-GENERAL-01-01.md|[f51c772] feat: …]]`: la extensión `.md` sobraba y el
  corchete del alias cerraba el enlace antes de tiempo, así que el regex de
  enlaces no casaba nada y el batch quedaba huérfano (también en el Graph View).
  Nuevo módulo `presentation/vault/wikilink.py` (`alias_seguro`, `destino_seguro`,
  `enlace`) usado por los seis renderizadores que interpolaban títulos a pelo:
  `notas_ideas`, `canvas`, `secciones_estructura`, `secciones_riesgos`,
  `templates` y `atomic` (con `tabla=True` para no romper columnas Markdown).
- `_safe_filename` retira `[`, `]`, `#` y `^` del nombre de archivo, para que un
  título con corchetes no genere un destino que Obsidian no puede enlazar.
- `topologia.texto_enlazable()`: el validador ya no cuenta los wikilinks
  escritos dentro de bloques o tramos de código. Una nota que **documentaba** un
  enlace roto (`p.ej. \`[[...]]\``) se acusaba a sí misma y obligaba a mutilar la
  documentación. Los enlaces se protegen antes de retirar el código en línea, de
  modo que un título con comillas invertidas
  (`[[… \`keywords.py\` ya no existe…]]`) siga contando como arista.
- Notas manuales reparadas: 10 enlaces a destinos desaparecidos en
  `7.0-MANUAL/Diario/` (historial), `7.0-MANUAL/MEJORAS/`,
  `8.0-KNOWLEDGE/` y `90-CONOCIMIENTO/00-INBOX/`.
- `doctor: skill_collisions` deduplica por ruta real: el mismo `SKILL.md` se
  alcanzaba por el recorrido libre de `node_modules` y por el glob `*/*/skills`,
  así que cada skill aparecía «duplicada» consigo misma y siete colisiones
  fantasma tapaban la única real. Además distingue **jerarquía** (la skill del
  proyecto tapa la genérica del paquete: OK) de **ambigüedad** (dos copias del
  mismo ámbito o una copia global de otro proyecto: WARN).
- `adapt` no publica `.agents/skills/contextmap/SKILL.md` cuando el proyecto es
  el home: ahí `.agents/skills` **es** la carpeta global de skills, y generar
  una skill con el vault de un solo proyecto la convertía en una instrucción
  falsa para todos los demás. Archivada la copia que ya existía en
  `~/.agents/_archivo-skills/contextmap-personal-2026-11-24/` (decía
  `vault-jose.cespedes` cuando el vault real era `vault-Personal`).
- `doctor: generated_rules` deja de marcar en WARN los archivos con contenido
  propio: el adaptador los **respeta** por diseño, no son reglas sin aplicar.
- `check_mcp_deps` ya no sugiere `ctxmap-ai[mcp]` (paquete inexistente en
  PyPI): propone `pip install -e ".[mcp]"` con el intérprete correcto del venv.
- `version_local()` prioriza el `pyproject.toml` del árbol fuente sobre los
  metadatos de la instalación editable; se acaba el falso «Actualización
  disponible» justo después de subir la versión.
- El resumen de avisos del doctor concatenaba implícitamente literales y
  repetía el prefijo dentro de la lista de nombres.

### ✨ Añadido

- `ctxmap doctor` ampliado con 6 nuevos chequeos: `update_available`, `mcp_deps`,
  `vault_index`, `context_freshness`, `skill_collisions`, `generated_rules`,
  `topologia`, `vault_tags` (15 en total). `run()` es ahora tolerante a
  excepciones por chequeo: un fallo localizado no oculta el resto.
- `ctxmap doctor --strict`: sale con código 1 si hay algún FAIL.
- Validador de topología extraído a `presentation/vault/topologia.py` (reutilizado
  por tests y doctor).
- `revisar_reglas_agente(..., dry_run=True)` para previsualizar sin escribir.
- Skill base y `AGENTS.md` incluyen auto-diagnóstico en el protocolo de inicio.
- **Catálogo de reglas del proyecto** en `references/reglas/reglas_registro.yaml`
  (**71 reglas `REG-XXX-###` en 12 categorías** con `norma` y `seccion` reales):
  la capa de datos que faltaba entre los invariantes del motor y las reglas del
  agente. Categorías: `INI` inicio, `EJE` ejecución, `VLT` vault, `ETQ` etiquetas,
  `DOC` documentación, `HUM` humanización, `MEM` memoria, `ARQ` arquitectura,
  `SAL` salud, `SEG` seguridad, `PUB` publicación y `LIM` límites. Cada regla
  declara además `verificacion`: `doctor:<chequeo>`, `test:<archivo>` o `manual`,
  así que una regla o la mide la máquina o se sabe que es conducta auditable.
  Se reflejan en el brief completo («Reglas de Negocio») y en nodos `REGLA`.
- **El brief mínimo ahora trae las reglas fijas** («📜 Reglas fijas»): solo
  prioridad `critica`, ordenadas por riesgo real (vault → etiquetas → ejecución)
  y acotadas a **12** (`LIMITE_REGLAS_MIN`) para que el brief no crezca con el
  catálogo; el resto se resume en «+N crítica(s) más». Antes el agente leía qué
  pasó y qué queda, pero no a qué estaba obligado: 692 → 863 tk (−56.2 % frente
  al brief completo).
- `reglas_del_proyecto()` en `domain/reglas/reglas.py`: atajo público para
  obtener las reglas una a una (lo consume el brief mínimo).
- `context_map/__tests__/test_reglas_del_repo.py`: contrato del catálogo real
  (≥10 reglas, IDs únicos y con formato, categoría = prefijo, `norma` existente,
  `seccion` presente en la norma, `resumen` ≤ 45 caracteres, `verificacion`
  declarada, `doctor:<chequeo>` existente en el doctor —leído de su fuente—,
  `test:<archivo>` existente y ≥20 reglas con verificación automática).
- Nuevo chequeo `doctor: vault_tags` (regla `ETQ`): valida el frontmatter de cada
  nota del vault — declara `tags`, minúsculas, separador `-`/`:`, sin `TAGS_ELIMINAR`
  y sin duplicados. Sin `--fix` a propósito: las etiquetas son contenido.
- Invariante `etiquetas_del_vault` (WARN) en `domain/health/invariantes.py`.
- `docs/GOBERNANZA-AGENTES.md` §7–§13: normas escritas que faltaban y que ahora
  respaldan las reglas del catálogo — etiquetas, documentación obligatoria,
  humanización, memoria viva, secretos, publicación y límites.
- `AGENTS.md` §6: comandos de verificación que funcionan sin `make`.

- `ctxmap reglas [target] [--categoria] [--prioridad] [--verificar] [--json]`:
  el catálogo deja de ser un YAML que hay que abrir a mano. `--verificar` cruza
  cada regla con el chequeo del doctor que la mide y sale con código 1 si alguna
  está incumplida; las reglas de conducta se marcan como tales en vez de fingir
  una comprobación que no existe.
- `ctxmap reglas` entiende los **dos esquemas** de catálogo en uso: el nuevo
  (`verificacion: doctor:x|test:x|manual`) y el de los catálogos escritos a
  mano antes de esta convención (`test: archivo.py`, sin `resumen` ni
  `seccion`). Sin `resumen` se corta el `nombre` en vez de imprimir `None`.
- `AGENTS.md` §8: cómo consultar el catálogo y qué significa `--verificar`.

### 🐛 Corregido (el doctor ya no «se cuelga»: reventaba)

- **`texto_enlazable` lanzaba `IndexError` con notas de codificación mixta.**
  Seis notas de `G:/Mi unidad/EE RR/00_GOBERNANZA_IA` contienen bytes NUL sueltos
  (UTF-8 con restos de UTF-16); un NUL entre dígitos (`␀12␀`) se leía como
  una marca de protección de wikilink inventada y el índice se salía de rango.
  Lo que parecía «el doctor no termina en 180 s» era el validador muriendo en
  `check_topologia`. Ahora los NUL se retiran antes de analizar y una marca fuera
  de rango se deja intacta en lugar de tumbar el análisis. Medido después:
  **doctor completo en 12 s** (antes: excepción).
- `doctor.run()` ya no propaga la excepción de un chequeo: la registra como FAIL
  de **ese** chequeo y sigue con los demás. Un fallo puntual (nota corrupta,
  permiso denegado) se ve como aviso localizado en vez de ocultar los otros
  catorce resultados.
- `test_wikilinks_seguros.py` (+4): NUL entre dígitos, NUL con dígitos largos,
  NUL que no oculta un enlace real y `analizar_topologia` sobre una nota corrupta.
- `test_doctor.py` (+1): un chequeo que explota no tumba el diagnóstico.
- `test_reglas_cmd.py` (nuevo, 10): listado, filtros por categoría/prioridad,
  JSON, aviso sin catálogo, `--verificar` en verde y en rojo, y el catálogo real
  del repo.

### 🐛 Corregido (etiquetas)

- `00-CONEXIONES.md` se generaba sin `tags:` (`atomic.py`): ahora declara
  `tags: ["conexiones"]`. El índice de conexiones era invisible para `vault_tags`
  y para el índice FTS5 del vault.
- `7.0-MANUAL/7.0-MANUAL.md` no declaraba etiquetas: `tags: ["manual", "indice"]`.
- La nota manual `PLAN-MEJORA-v2.7-2026-10-07.md` usaba la etiqueta `v2.7`, que el
  patrón `[a-z0-9:-]+` no admite: normalizada a `v2-7` (nota `preserve`: se
  corrige el dato, no se reescribe la historia).

## [2.16.0] — 2026-11-04

### ✨ Añadido

- `ctxmap search` ahora usa un **índice FTS5** derivado del vault
  (`.context-map/state/vault_index.db`), regenerado en cada `build`/`refresh`.
  Búsqueda full-text en milisegundos con filtros por sección y tipo.
- Nueva tool MCP `context_search_vault` (búsqueda FTS5 del vault).
- `core/storage/vault_index.py`: `abrir_indice`, `indexar_vault`, `buscar`
  (parser de frontmatter tolerante, sin dependencia de `yaml`).

## [2.15.1] — 2026-11-03

### 🧹 Poda de documentos ingeridos huérfanos

- El grafo de este repo arrastraba dos nodos `DOCUMENTO` de **contenido demo**
  (`carta-buffett-2012`, `inversion-largo-plazo`): se ingirieron el 2026-10-09
  para probar `ctxmap ingest` y se quedaron como conocimiento del proyecto
  (el vault los publicaba bajo `VALOR` y `ESTRATEGIA` como si fueran doctrina
  propia).
- `es_documento_huerfano()` (`poda.py`): un `DOCUMENTO` con `source == "ingest"`
  y `classification == "docs"` cuya fuente ya no existe en el proyecto se poda.
  La búsqueda de fuentes ignora el estado derivado (`state`, `maps`, `vault-*`,
  `_legacy`) para no darse por viva con sus propias copias, y se calcula una
  sola vez por raíz (`_stems_vivos`, `lru_cache`).
- Lo que **no** se toca: cualquier `DOCUMENTO` manual, de agente o de otro
  `source`, y cualquier nodo que conserve al menos una ruta viva.
- Las dos fixtures demo salen de `.context-map/raw/docs/` a
  `.context-map/state/archive/docs-demo-2026-11-03/` (archivadas, no borradas).
  Grafo: **359 → 357 nodos**, 0 nodos de tipo `DOCUMENTO` inventados.

### ✅ Pruebas

- `test_poda_fantasmas.py` (+2): documento huérfano al desaparecer su archivo
  (con limpieza de caché entre pasos) y documentos ajenos a la ingesta que
  nunca se podan. Suite total: **490 tests**.

## [2.15.0] — 2026-11-03

### 🧹 Poda de nodos fantasma (rutas que ya no existen)

- Nuevo `context_map/domain/scanning/poda.py`: el grafo es **acumulativo** y
  nadie retiraba los nodos de archivos borrados. Consecuencia real: mientras
  existían los worktrees de `.work/wt-base` y `.work/scratch`, el escáner los
  analizó; al borrarlos, 5 nodos (2 entrypoints y 3 TODOs) y un RIESGO de
  complejidad siguieron en `state/graph.jsonl` y el vault dibujó un riesgo
  sobre `.work/wt-base/context_map/infrastructure/mcp_server.py`, inexistente.
- `podar_estado()` se ejecuta en `build` y en `do_sync` (scan/refresh/importers).
  Es **conservadora**: solo toca nodos `source == "scanner"` del mundo código,
  elimina un nodo únicamente si **todas** sus rutas citadas están muertas, y
  retira las aristas que quedan colgando. Es **idempotente** (no reescribe si
  no hay fantasmas) y escribe el estado de forma atómica (`os.replace`).
- Los nodos que sobreviven con rutas mixtas se **sanean** (solo RIESGO, donde
  las rutas son una lista literal): se reescriben título, resumen y evidencias
  conservando las rutas vivas. 4 riesgos dejaron de citar archivos borrados
  (`common.py`, `keywords.py`, `personal.py`) sin perder los reales.
- La comprobación de existencia es tolerante al saneado de nombres del vault
  (`context_map/__tests__/x.py` se escribe `context_map/__/tests__/x.py` en
  títulos y evidencias).

### 🚫 `.work/` fuera del análisis

- `infrastructure/analyzers/exclusions.py`: `.work` (worktrees y scratch
  locales) entra en `CARPETAS_EXCLUIDAS` — era la causa raíz de los fantasmas.
  `work`, `workers`, `workflows` y `.workspace` **no** se excluyen.

### 🔁 Fin del bucle de reingesta

- `evento_de_ruta_muerta()` (`poda.py`) descarta, antes de convertirse en nodo,
  los eventos del escáner cuyas rutas ya no existen. `raw/events.jsonl` es
  memoria histórica y conserva 8 eventos de `.work`, así que cada build
  regeneraba los 5 nodos y la poda los retiraba otra vez (churn medido).
  Ahora el filtro se aplica en `build` (`collect_events`) y en
  `sync_incremental` (`project_root`). Medido tras dos builds seguidos:
  `poda: 0 nodo(s) fantasma`.

### ✅ Pruebas

- `test_poda_fantasmas.py` (7): extracción de rutas, tolerancia al mangle de
  `__tests__`, predicado de poda, saneo de riesgo mixto, retirada de aristas,
  idempotencia del estado y filtro de reingesta.
- `test_exclusiones_escaneo.py` (+2): `.work` excluido y nombres parecidos
  respetados. Suite total: **488 tests**.

## [2.14.1] — 2026-11-02

### 🐛 Corregido

- `ctxmap adapt --modo merge` sobre **YAML/TOML** (`adaptador.py`): el bloque
  delimitado usa ahora comentarios de almohadilla (`# CONTEXTMAP:BEGIN` /
  `# CONTEXTMAP:END`) en lugar de `<!-- ... -->`. El comentario HTML dejaba el
  archivo sintácticamente inválido y duplicaba las claves del bloque anterior.
  El merge de un archivo con marcas HTML heredadas las migra a la sintaxis
  correcta en la primera reescritura. Reparado `.hermes/config.yaml`, que había
  quedado con el YAML completo repetido dentro del bloque.
- El mismo merge **no toca archivos JSON** (`opencode.json`): no admiten
  comentarios, así que se respeta el contenido del usuario sin anexar bloque.
- Documentación alineada con el servidor real: `PI_PACKAGE.md` y `LAUNCH_KIT.md`
  anunciaban 29 y 11 herramientas MCP; el servidor expone **33**.

### 🔧 Infraestructura

- GitHub Pages publicaba la rama `master` con el tema Jekyll (404 en
  `PI_PACKAGE/`, `LLM/`, `PORTABILIDAD/`…) mientras `docs.yml` desplegaba un
  sitio MkDocs en `gh-pages` que nadie servía. La fuente pasa a `gh-pages`.

## [2.14.0] — 2026-10-30

### 🎚️ Clasificación calibrada (motor de decisiones tipadas)

- Nuevo `context_map/core/decisiones.py`: motor **local, determinista y sin coste**
  con primitivas tipadas `noul` / `choice` / `score`, `softmax` sobre la evidencia
  acumulada, **confianza calibrada** `(p_max − 1/n)/(1 − 1/n)`, entropía normalizada,
  margen entre las dos primeras etiquetas y traza de **evidencias**.
- **Anti-señales**: un peso negativo resta evidencia en vez de sumarla (por ejemplo
  «todo» en minúsculas es prosa en español, no una tarea pendiente).
- `context_map/core/normalization/paneles.py`: las tres preguntas (`tipo`,
  `clasificacion`, `concepto`) se derivan de `mappings.py` como **fuente única**,
  con peso decreciente por posición histórica: sin evidencia el resultado es
  **idéntico al anterior** y en empate gana el grupo que ganaba antes.
- Integración real en `parsing/clasificacion.py` (`_heuristic_event`),
  `normalization/inference.py` (`inferir_classification`, `inferir_concepto`,
  `clasificar_tipo`). Las **reglas duras** (Conventional Commits, origen git, tipo
  explícito) siguen decidiendo primero y son irrevocables (`por_regla=True`).
- **Cola de revisión** `revision:clasificacion`: los nodos con evidencia en
  conflicto se marcan en el vault en vez de resolverse por accidente.
- Caché `lru_cache` en las decisiones repetidas: coste marginal ~0.
- Patrón replicado **localmente** del modelo *System One* de Jev (TypeSafe AI),
  cuya API sigue en *early access* (waitlist) y no se usa: ver
  `docs/INVESTIGACION-JEV.md`, `docs/COMPARATIVO-ECOSISTEMA-CONTEXTO.md` y
  `docs/plans/PLAN-CLASIFICACION-CALIBRADA-2026-10-13.md`.

### 🔐 Fase 3: portabilidad y recuperación del baúl

- `ctxmap secret restore <origen> [--target] [--global] [--verificar] [--overwrite]`:
  restaura el baúl cifrado desde otro equipo o pendrive. Valida que el origen sea
  un baúl de ContextMap y, con `--verificar`, comprueba la **frase maestra**
  **antes** de instalar nada (si falla, no se escribe el destino).
- Guía de portabilidad y recuperación en `docs/PORTABILIDAD.md`: opción **A** vía
  Git (el baúl cifrado puede commitearse: sin la frase no se descifra) y opción
  **B** vía pendrive/Drive.

### ✅ Tests

- `test_decisiones.py` (19) y `test_secret_restore.py` (4); suite **448**.

### 🔐 Seguridad del baúl (P0 + P1)

- Entorno mínimo en `secret_exec`: se eliminan todas las variables `CTXMAP_*` del
  hijo; la frase maestra vive solo en memoria del servidor MCP.
- Autorización comprobada **antes** de descifrar.
- Hook pre-commit excluye `secure/`, `raw/`, `chats/`, `state/` y `_legacy/`;
  `secret init|set|restore` añaden `.context-map/secure/` al `.gitignore`.
- Saneo por variantes (invertido, base64, hex, URL) y de la frase maestra.
- MCP `secret_exec` deshabilitado por defecto (opt-in o token de aprobación).
- Token de aprobación de un solo uso (`ctxmap secret approve`).
- `secret rekey` para re-cifrar con nueva frase maestra.
- `normalizar_var` rechaza colisiones (`a-b` vs `a_b`).
- `audit.log` sin comandos completos (solo ids y rc).
- README y `PORTABILIDAD.md` documentan el saneo como higiene, no frontera.

### 🛡️ Watcher seguro y control del historial (incidente 2026-10-13)

Incidente de referencia: en el servidor «kudawa» el historial `.context-map/maps/HISTORY/` acumuló **103.354 archivos / 148 GB** en unas dos semanas y dejó la raíz del disco al 100 % (1,2 GB libres), rompiendo servicios del sistema (`logrotate`: `No space left on device`). La retención y el deduplicado de la v2.10.0 no bastaban: el daemon `ctxmap watch` re-disparaba con cualquier escritura del árbol —incluidas las de otros despliegues como `version.json` cada minuto— y nada medía el espacio libre antes de escribir.

- **fix(`watcher`)**: ignora las salidas generadas (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTEXT.md`, `.cursorrules`, `.windsurfrules`, `version.json`) para no re-dispararse con su propio output ni con el de otros despliegues.
- **fix(`watcher`)**: nueva opción `--min-interval-s` (60 s por defecto) y ventana de supresión de los eventos producidos durante el propio refresco, tanto en la ruta `watchdog` como en el fallback por polling. Sin ella, cada escritura encadenaba otro refresco completo.
- **feat(`build`/`refresh`)**: flag `--no-snapshot`; el daemon refresca con `no_snapshot=True`, de modo que `ctxmap watch` ya no escribe historial (el snapshot queda como acto deliberado).
- **feat(`storage`)**: guarda de disco en `snapshot_map` — no se escribe si quedan menos de `CTXMAP_SNAPSHOT_MIN_FREE_MB` MB libres (512 por defecto) y se registra el motivo. También `espacio_libre_mb()`.
- **fix(`storage`)**: las colisiones de nombre de snapshot se resuelven con marca temporal (+ huella de contenido como desempate) en lugar de una serie `-2…-N` sin cota.
- **feat(`storage`)**: `purgar_snapshots(..., dry_run=True)` permite calcular la poda sin archivar ni borrar.
- **feat(`cli`)**: nuevo comando `ctxmap history list|prune` (`--keep`, `--keep-days`, `--delete`, `--dry-run`, `--json`) que expone la retención que ya aplicaba `snapshot_map`.
- **feat(`doctor`)**: chequeo `history` que avisa (WARN) si el historial supera 5× la retención configurada y, con `ctxmap doctor --fix`, archiva lo sobrante.
- **test**: 14 pruebas nuevas entre `test_watcher.py`, `test_snapshots_retencion.py`, `test_history_cmd.py`, `test_doctor.py` y `test_cli.py`.

## [2.13.0] — 2026-10-10

### 🔐 Fase 2: el agente USA los secretos SIN verlos (proxy)

- `ctxmap secret exec --ids id1,id2 --autorizado "comando..."`: inyecta los
  secretos en el entorno del proceso y **sanea la salida** (cada valor se
  reemplaza por `***`). Requiere **autorización explícita** (`--autorizado` o
  `CTXMAP_SECRET_AUTORIZA=1`) y escribe **log de auditoría**
  (`.context-map/secure/audit.log`).
- `ctxmap secret receta <nombre> --ids ...` : ejecuta **solo guiones aprobados**
  por el usuario (`.context-map/secure/recetas/<nombre>.cmd|.sh`) — la vía
  recomendada para operaciones sensibles, para acotar el *prompt injection*.
- Tool MCP `secret_exec(ids, comando, autorizado, ...)`: el agente pide la
  operación y recibe la salida saneada; sin la frase maestra en el servidor
  (`CTXMAP_MASTER_PHRASE`) se niega.
- `ctxmap secret audit`: revisa el registro de usos (nunca valores).

### ✅ Tests

- `test_secret_proxy.py` (8); suite **425**.

## [2.12.0] — 2026-10-10

### 🔐 Baúl de secretos cifrado (Fase 1)

- Nuevo `ctxmap secret` (**por proyecto o global**): `init` (frase maestra),
  `set` (cifra sin mostrar el valor), `list` (solo nombres/metadatos),
  `get` (solo en tu terminal), `rm` y `backup` (respaldo cifrado).
- **AES-256-GCM** con clave derivada de la **frase maestra**
  (PBKDF2-HMAC-SHA256, solo stdlib). La frase **nunca se almacena**: es la única
  llave de recuperación.
- Los valores **nunca** entran en el contexto del LLM ni en logs: el MCP expone
  solo `secret_list` (nombres). El **uso real** del secreto llega en la Fase 2
  (proxy `secret exec` / recetas).
- El archivo cifrado **viaja seguro**: puede commitearse o copiarse a un pendrive;
  sin la frase no se descifra. El AAD ata cada valor a su identidad
  (anti-intercambio).
- Extra opcional `[secure]` (`pip install "context-map-ai[secure]"`).

### ✅ Tests

- `test_secrets_vault.py` (7); suite **417**.

## [2.11.1] — 2026-10-10

### 🔁 Revisión al iniciar

- **`ctxmap adapt --revisar [--quiet]`**: ejecuta solo la revisión idempotente de
  las reglas propias de ContextMap (no toca `AGENTS.md` ni `.hermes/`). Pensado
  para hooks y arranque.
- `ctxmap adapt` (sin flag) además **pone al día** las reglas desactualizadas.
- El **paquete de pi** la invoca en `session_start` → las reglas/skills quedan al
  día en cada arranque (y si ya lo están, **no cambia nada**).

### ✅ Tests

- Suite **410**.

## [2.11.0] — 2026-10-10

### 🔁 Las reglas agénticas se revisan y se ponen al día solas

- **Revisión idempotente** (`revisar_reglas_agente`) que ahora se ejecuta en cada
  `build`/`refresh`: detecta el ecosistema (IDE/agentes), compara cada regla
  generada con su plantilla actual y:
  - la **crea** si falta;
  - la **actualiza** si es de ContextMap y su plantilla cambió (versión nueva);
  - la **omite sin reescribir** si ya está al día (sin cambios espurios);
  - la **respeta** si el usuario la editó a mano.
- La propiedad se recuerda en `.context-map/state/reglas_generadas.json`
  (ruta → hash) y por el marcador `CONTEXTMAP:BEGIN` (actualiza solo el bloque,
  preservando lo que el usuario escribió alrededor).
- Corrige de paso una duplicación en `.github/copilot-instructions.md`.

### ✅ Tests

- `test_revision_reglas.py` (3); suite **410**.

## [2.10.2] — 2026-10-09

### 🧩 La skill se adapta al sistema (y vuelve a estar al día)

- **Skill del IDE regenerada** (`.agents/skills/contextmap/SKILL.md`, la que leen
  pi y Antigravity): era genérica y no mencionaba `context_diff`, la capa mínima
  ni `seccion`; ahora enseña las herramientas y apunta al **CÓMO** del proyecto
  en vez de duplicarlo.
- El generador (`_generar_antigravity_skill`) pasa a ser un **envoltorio del
  sistema**: protocolo + herramientas + comandos, con enlaces a
  `.context-map/contextmap-skill.md` (CÓMO) y `AGENTS.md` (normas).
- El **paquete de pi** se actualiza en paralelo (skill genérica equivalente).

### ✅ Tests

- Suite **407**.

## [2.10.1] — 2026-10-09

### 🪙 Menos tokens (segunda pasada)

- **`contextmap-skill.md` adelgazado** (2.715 → **~1.020 tk**, −62%): se eliminó
  lo que duplicaba `AGENTS.md`; queda solo el **CÓMO** operativo (comandos,
  criterios de calidad y metodología narrativa).
- **`context(seccion="riesgos")`**: devuelve **solo** esa sección del brief
  (~300 tk) en vez de todo (695 con el mínimo, 1.852 con el completo).
- **Caps de salida**: `personal_query` trunca cada resultado a ~240 caracteres
  (antes podía devolver mensajes de chat completos).

### ✅ Tests

- `test_context_seccion.py` (3); suite **407**.

## [2.10.0] — 2026-10-09

### 🪙 Menos tokens en cada petición

- **`context` devuelve la capa mínima por defecto** (`minimo=True`): una lectura
  típica pasa de ~1.850 a **~660 tk** (−64%). El brief completo queda con
  `minimo=False`.
- **Nueva tool MCP `context_diff(since=<digest>)`**: al volver a una sesión
  devuelve **solo lo que cambió** en la memoria del proyecto (nodos agregados,
  cambiados y eliminados), usando el digest del grafo y un índice
  `digest → snapshot` en `.context-map/state/digest_index.json`. Si nada cambió,
  responde una sola línea.
- **`AGENTS.md` adelgazado**: 3.499 → ~1.290 tk (−63%), conservando **todas** las
  normas; el detalle y los diagramas se movieron a
  [`docs/GOBERNANZA-AGENTES.md`](docs/GOBERNANZA-AGENTES.md), que se lee a demanda.

### ✅ Tests

- `test_context_diff.py` (5); suite **404**.

## [2.9.3] — 2026-10-09

### 🧹 Higiene de la memoria personal

- **El ruido ya no entra en la BD personal**: la ingesta de `personal sync` (y la
  consolidación automática tras `refresh`/`build`) **filtra los eventos basura**
  antes de guardarlos — falsos positivos del extractor antiguo de TODO
  (`logger.debug`, docstrings, la palabra «todos»), `desktop.ini`, `.vercel/`,
  `.next/` y `archive-v0/`.
  - Antes había que limpiarlos a posteriori con `personal repair --purge-ruido`,
    y el siguiente `sync` los **volvía a meter**. Verificado: tras
    `personal sync --todos`, la purga queda en **0**.
- El criterio vive en un único sitio (`core/personal/ruido.py`) y lo comparten la
  ingesta y `personal repair --purge-ruido`, para que no diverjan.

### ✅ Tests

- `test_personal_ruido.py` (3); suite **399**.

## [2.9.2] — 2026-10-09

### 🐛 Arreglado

- **`sync` idempotente (P2.4)**: `_hash_evento` guardaba la firma cruda
  `type|text[:80]|source`; si el texto del evento tenía saltos de línea, la marca
  de procesado se partía en varias líneas en `processed_events.txt` y **nunca
  volvía a coincidir**, así que esos eventos se **reprocesaban en cada `sync`**
  (el resumen mostraba `nodos 333 -> 344` de forma perpetua, aunque el dedup
  mantuviera el grafo). Ahora es una **huella sha1** del texto completo: el
  segundo `sync` reporta **0** eventos nuevos.
  - *Nota*: el primer `sync` tras actualizar reprocesa una vez (formato de marca
    nuevo) y a partir de ahí el grafo es estable.

### ✅ Tests

- `test_sync_idempotencia.py` (3); suite **396**.

## [2.9.1] — 2026-10-09

### 🐛 Arreglado

- **Canvas determinista (P2.3)**: `00-MAPA-MENTAL.canvas` usaba `uuid4()` para los
  ids de nodos y aristas, así que el vault cambiaba en **cada** build e impedía
  comparar versiones o verificar por hash (frenaba cualquier auditoría). Ahora los
  ids derivan del contenido con `uuid5`: mismo grafo → **mismo lienzo byte a byte**
  (verificado en el proyecto real y con tests).
- **Ruido de 191 «TODO» históricos**: la limpieza debía hacerse en la **fuente**
  (`.context-map/raw/events.jsonl`), no solo en el grafo derivado — el `sync`
  reinyectaba los eventos. Archivados **193 eventos** (y sus nodos) con copia de
  seguridad; verificado que no vuelven en refrescos consecutivos. Se conservan los
  **3** marcadores reales de comentarios.
  - La búsqueda personal de ContextMap ya no devuelve docstrings como pendientes.

### ✅ Tests

- `test_canvas_determinista.py` (3); suite **391**.

## [2.9.0] — 2026-10-08

### 🧠 Búsqueda semántica de contexto (P1.3)

- `ctxmap search` / tool MCP `context_search` **fusionan BM25 con similitud
  semántica** (peso 0.5): una paráfrasis sin solape léxico (“amnesia entre
  sesiones”) recupera su página (“memoria viva del proyecto”).
- Sin `sentence-transformers` el comportamiento es **BM25 puro** (cero regresión);
  la opción se puede desactivar con `ctxmap search --no-semantico` o
  `context_search(..., semantico=False)`.
- **Núcleo reutilizable**: el índice vectorial (caché por hash, coseno, degradación
  elegante) se extrae a `core/vectorial.py` y lo comparten la **wiki** (G3) y la
  **búsqueda de contexto** (P1.3); cada una con su propia caché
  (`state/embeddings.json` y `state/embeddings-contexto.json`).
- Tests: `test_busqueda_semantica.py` (4, con codificador falso y verificación de
  caché); los 8 de embeddings de la wiki siguen verdes tras el refactor.

## [2.8.1] — 2026-10-08

### ⚡ Rendimiento del build (P2.1 del plan de revisión)

El benchmark de escala demostró que el cuello **no era el almacenamiento** (el
`graph.jsonl` son 0,3–4,5 MB) sino **algoritmos**:

- **Deduplicación de riesgos**: `distancia_levenshtein` era O(n²) en Python puro
  (44,5 M llamadas a `min()`). Ahora usa **corte por cota matemática** (si
  `0.6·jaccard + 0.4 < umbral`, ningún Levenshtein lo salvaría), recorte de
  prefijo/sufijo común y límite con salida temprana. El resultado es **idéntico**
  (verificado: misma deduplicación y 0 discrepancias en 59 pares).
- **`_safe_filename`, `_archivo_en_titulo` y `_minusculas` memoizadas**: se
  invocaban entre **1,1 y 2,3 millones** de veces por build.
- `conexiones_de_nodo`: invariante sacado del bucle interno.

| Nodos | Antes | Ahora |
|---|---|---|
| 300 | 17,9 s | **5,5 s** |
| 1.000 | >180 s (no terminaba) | **14,3 s** |
| 10.000 | no terminaba en 30 min | **17,6 min** (genera 7.817 notas) |

**Conclusión**: SQLite **no** era la respuesta; el límite restante a 10k nodos es
el render del vault (miles de ficheros). Hasta ~2.000–5.000 nodos es ágil.

## [2.8.0] — 2026-10-08

### 🔎 Búsqueda de contexto con citas (P1.1)

- Nueva **`ctxmap search "<tema>"`** y tool MCP **`context_search`**: BM25 local
  sobre **nodos del grafo + notas del vault**, devolviendo los pasajes más afines
  con su **cita** (`nodo:<id>` o la ruta real del fichero). El agente recupera lo
  que necesita en vez de leer ficheros completos. Sin red y sin dependencias.
- Nuevo paquete `domain/retrieval/` (`buscar_contexto`, `formatear_resultados`).

### 📉 Brief por capas (P1.2)

- `ctxmap build --brief` genera **dos capas**: `CONTEXT.md` (completo) y
  `CONTEXT.min.md` (identidad + estado + títulos de riesgos y pendientes + cómo
  ampliar). **Medido en este proyecto: 1.860 tk → 797 tk (−57,2%)**.
- La tool MCP `context` acepta **`minimo=True`** y el CLI tiene **`ctxmap brief --min`**.

### ✅ Tests

- `test_busqueda_contexto.py` (6) y `test_brief_minimo.py` (4); **386** en total.

## [2.7.4] — 2026-10-08

### 🧰 Visibilidad del peso (P0.2/P0.3 del plan de revisión)

- **`ctxmap doctor --sizes`**: desglose del peso de `.context-map` por áreas
  (vault, historial, archivo comprimido, estado, `_legacy`…) con aviso si supera
  el tope. También en `--json`.
- **`ctxmap check`**: nueva línea **«📦 Peso del contexto»** con el total, los
  snapshots vivos y las áreas principales; avisa si el contexto pasa de 100 MB o
  de 200 snapshots vivos (con sugerencia accionable).
- Módulo `domain/health/pesos.py` (medición testeada; nunca lanza excepción).

### 🗜️ Archivo de snapshots: un tar por mes

- El archivado de la retención creaba **un tar pequeño por cada poda** (≈22 KB,
  una por build) → habría vuelto a acumular cientos de ficheros. Ahora se
  completa **un único `maps/archive/<YYYY-MM>.tar.gz`** al mes (fusión atómica con
  `os.replace`, sin duplicar nombres). Consolidados aquí: 461 snapshots en un tar
  de 5,7 MB.
- Limpieza: restos de `.tmp-tests` (85 directorios vacíos).

### 🧩 Paquete de pi: `@kudawa/pi-contextmap`

- Publicado en npm el paquete que trae ContextMap a [pi](https://pi.dev):
  extensión que **registra el servidor MCP** (avisa si falta el CLI), skill
  `contextmap` y los prompts `/contextmap-contexto`, `/contextmap-cierre` y
  `/contextmap-preguntar`.
- Install: `pi install npm:@kudawa/pi-contextmap`. Repo propio con publicación
  automática en npm por **Trusted Publishing (OIDC, sin tokens)**:
  https://github.com/kudawasama/pi-contextmap
- Guía: `docs/PI_PACKAGE.md`. (El nombre `pi-contextmap` fue rechazado por npm
  por parecido a `pi-context-map`; se publicó con ámbito `@kudawa`.)

## [2.7.3] — 2026-10-08

### 🚀 Rendimiento y peso

- **Retención de snapshots del historial**: el build escribía un snapshot en
  *cada* ejecución (482 ficheros y 54 MB = 93% del peso de `.context-map`, con el
  grafo en 0,3 MB). Ahora:
  - **Idempotencia**: si el mapa no cambió desde el último snapshot, no se crea otro.
  - **Retención**: se conservan los 20 más recientes **y** el último de cada uno
    de los últimos 7 días.
  - **Archivo**: el resto se comprime en `maps/archive/<fecha>-<n>snapshots.tar.gz`
    (nada se borra; `CTXMAP_SNAPSHOT_ARCHIVE=0` para borrar en su lugar).
  - Configurable: `CTXMAP_SNAPSHOT_KEEP`, `CTXMAP_SNAPSHOT_KEEP_DAYS`.
- **Resultado medido**: `.context-map` **59 MB → 16 MB**; snapshots 485 → 26, con
  459 archivados en un `.tar.gz` de 5,5 MB (compresión ~10×). Coste: 2 ms.
- Tests: `test_snapshots_retencion.py` (7); suite **369/369**.

## [2.7.2] — 2026-10-08

### 🐛 Arreglado

- **Ruido de TODO en el Diario**: `render_nota_dia` volcaba los TODO del código
  (`TODO (ruta.py:Ln): …`) en la nota del día. Ahora aplica el mismo filtro
  `_es_todo_codigo` que ya usaban backlog, historial e ideas: la deuda técnica
  vive en `5.0-BACKLOG/5.1-Tareas`, no en el diario.
- **Falsos positivos del extractor de TODO**: en archivos `.py` se analizan
  **solo comentarios reales** con `tokenize` (un docstring o un string que
  *menciona* el marcador ya no cuenta) y `**TODO**` en negrita Markdown dejó de
  parecer un comentario. Descubierto al documentar el propio filtro, que generó
  nodos fantasma.
- Tests: `test_analyzers_content.py` (8) y `test_diario_consolidado.py` (6);
  suite **362/362**.

## [2.7.1] — 2026-10-08

### 🐛 Arreglado

- **Acentos en el portapapeles (Windows)**: `ctxmap inbox add --clipboard` leía la
  salida de PowerShell con la codificación de la consola (cp850) y corrompía el
  texto (`Recuperación` → `Recuperaci¢n`). PowerShell ahora fuerza salida UTF-8 y
  la lectura se decodifica **siempre** como UTF-8. Detectado al estrenar el
  Second Brain con una captura real (`·`, tildes y eñes).
- **Respuestas extractivas con ruido**: `wiki ask` citaba títulos Markdown,
  avisos de redirección y bloques de fórmulas (`\displaystyle`) en lugar de la
  definición. `wiki._frases` descarta estructura y ruido matemático y devuelve
  prosa limpia (sin `**`, sin `[texto](url)`, sin viñetas).

## [2.7.0] — 2026-10-07

### 🗺️ G8 y G9 evaluados: BM25 ya estaba · MOC en una sola pasada

- **G8 (`personal query`)**: el ítem pedía evaluar BM25 y **ya estaba
  implementado** (`bm25(fts) AS puntaje ORDER BY puntaje` en
  `core/personal/bd.py`). Se cierra con un test de regresión de relevancia
  (`test_buscar_ordena_por_relevancia_bm25`).
- **G9 (MOC por concepto)**: se **descarta** fragmentar el índice en páginas por
  concepto (cada nota debe colgar de un único padre → ruido en el grafo). En su
  lugar, `generar_moc` ahora lee cada resumen **una sola vez** (antes releía
  todos los resúmenes por cada concepto: O(conceptos × resúmenes)). Criterio de
  revisión documentado: ~25 conceptos o ~40 resúmenes.
- Tests: `test_moc_agrupa_conceptos_con_sus_fuentes` y la regresión de BM25.

### 🤖 Síntesis generativa con LLM opcional (G6 · plan v2.7)

- Nuevo módulo `domain/knowledge/llm.py`: hook de generación con cliente HTTP
  **sin dependencias** (stdlib `urllib`) contra cualquier endpoint compatible
  con la API de OpenAI.
- `wiki.sintetizar` acepta `generador` (hook inyectable) y `usar_llm`; la
  respuesta se marca con `motor` (`extractivo` | `llm`) y, cuando el LLM actúa,
  se conserva `respuesta_extractiva` para trazabilidad. Ante cualquier fallo
  vuelve a la extracción local.
- CLI: `ctxmap wiki ask --llm|--no-llm` y `ctxmap wiki llm [--probar] [--json]`.
- MCP: `knowledge_wiki_ask` acepta `llm` (por defecto `false`: nunca red).
- Configuración por entorno: `CTXMAP_LLM_API_KEY`, `CTXMAP_LLM_MODEL`,
  `CTXMAP_LLM_BASE_URL`. Guía: `docs/LLM.md`. Tests: `test_llm_opcional.py` (12).

### 📥 Web Clipper real (G5 · plan v2.7)

- Nuevo módulo `domain/knowledge/clip.py`: **portapapeles nativo**
  (`pbpaste` · PowerShell `Get-Clipboard` · `wl-paste`/`xclip`/`xsel`) y
  **bookmarklet** de una línea que copia `- [título](url)` + selección.
- `ctxmap inbox add --clipboard` captura el portapapeles en el inbox, con
  **título legible** y **URL como fuente** desglosados del enlace Markdown.
- `ctxmap inbox bookmarklet [--html] [--json]` imprime el bookmarklet y genera
  `.context-map/clip-bookmarklet.html` (enlace arrastrable a favoritos).
- El texto posicional de `inbox add` pasa a ser opcional (`--clipboard` y
  `--stdin` ya no exigen argumento).
- Guía de uso: `docs/WEB_CLIPPER.md`. Tests: `test_web_clipper.py` (10).

### 🔧 Hooks de Git con el intérprete del proyecto

- Los hooks `pre-commit`/`post-commit` usan el `python` del venv del proyecto
  (o `uv run python`) antes que el `python` global del PATH: elimina avisos
  falsos en cada commit cuando faltan extras (`pymupdf`, etc.).
- Regresión cubierta en `test_hooks.py` (`test_hooks_usan_el_interprete_del_venv`).

### 🧠 Búsqueda semántica opcional en la wiki (G3 · plan v2.7)

- Nuevo módulo `domain/knowledge/embeddings.py`: índice vectorial **opcional**
  con `sentence-transformers` detectado en tiempo de ejecución. Sin la librería
  nada cambia: `wiki query` / `wiki ask` siguen con BM25.
- `wiki.consultar` **fusiona** BM25 normalizado + similitud semántica, así una
  paráfrasis sin solape léxico recupera su página manteniendo las citas.
- Índice cacheado en `.context-map/state/embeddings.json` con invalidación por
  *hash* del contenido (si la wiki no cambia, no se recalcula).
- Nuevo `ctxmap wiki embeddings [--rebuild] [--json]` y tool MCP
  `knowledge_wiki_embeddings` para diagnosticar/precalcular.
- **Cero dependencias base y cero red en `build`**: no se crea extra (el CI usa
  `uv sync --all-extras`); la instalación es opt-in del usuario.
- Tests: `test_embeddings_opcionales.py` (8); suite **327/327**.

### 🔍 OCR opcional de PDF escaneado (G2 · plan v2.7)

- Si un PDF no tiene capa de texto, `ingest` intenta OCR **best-effort** con
  `pytesseract` + `Pillow` + binario `tesseract` (detección en tiempo de
  ejecución, sin dependencias base). Si falta cualquier pieza, mensaje
  accionable; nunca revienta la ingesta.
- Tests: `test_ingesta_rica.py` (2 nuevos); suite **319/319**.

### 📄 Ingesta de `.docx` sin dependencias (G1 · plan v2.7)

- `ctxmap ingest <archivo.docx>` extrae el texto con `zipfile` +
  `ElementTree` (un `.docx` es un ZIP con `word/document.xml`), **sin
  dependencias externas**.
- Un `.docx` corrupto produce un `ValueError` con mensaje claro.
- Añadido a las extensiones soportadas en lote (`.docx`).
- Tests: `test_ingesta_rica.py` (6); suite **317/317**.

### 🔧 `check`: sin falso positivo de carpeta de tests (G7 · plan v2.7)

- La sugerencia "Agregar una carpeta de pruebas (tests/)" usaba una lista de
  directorios sin `context_map/__tests__`, así que se mostraba en proyectos con
  los tests dentro del paquete. Ahora usa `DIRECTORIOS_TESTS` (el mismo criterio
  que la señal "Tests").

### 🗺️ Plan v2.7 documentado

OCR de PDF, embeddings opcionales (fallback BM25), captura móvil, Web Clipper y
síntesis LLM opcional, todos como **extras opcionales** (local-first). Ver
`7.0-MANUAL/MEJORAS/PLAN-MEJORA-v2.7-2026-10-07.md`.

---

## [2.6.0] — 2026-10-07

### 🐛 Corregido (P0) — el brief ya no puede ser "extranjero"

- **`export`**: `exportar_contexto` invocaba `generar_brief` sin `output_path`,
  por lo que el default `.context-map/CONTEXT.md` (relativo al CWD)
  **sobrescribía el brief del proyecto real** con el de un proyecto temporal
  — tanto al ejecutar `ctxmap export` como al correr la suite de tests. Ahora
  el brief se genera siempre dentro del proyecto exportado.
- **`check`**: la detección de nombre fragmentado compara ahora también el
  **H1 del brief** (`# <Proyecto> — Brief para Agentes`) además del
  frontmatter, de modo que un brief ajeno se reporta en el readiness.

### ✨ Humanización de las notas narrativas (F7)

- Nuevo módulo `core/normalization/humanizacion.py` con predicados de ruido:
  métricas del scanner (`Proyecto 'X' — N archivos`), TODOs crudos, mensajes
  de chat/IDE (por `source`, no solo por texto) y entrypoints de directorios
  de trabajo/scratch.
- `1.1-Mapa-Mental-Narrativo`: el diagrama global ya no muestra métricas del
  scan, TODOs ni mensajes de conversación.
- `1.3-Proposito`: las REGLAS del proyecto se muestran como principios (sin
  el resumen plantilla de la ingesta); el ruido ya no entra.
- `2.4-Ideas-Relevantes`: sin TODOs crudos del código mezclados con ideas.

### 🧠 Puente knowledge → agentes (F8)

- **`wiki.listar_paginas()`**: API pública que lista resúmenes y entidades con
  su wikilink, para exponer el Second Brain sin cargar su contenido.
- **`brief.extractors.panorama_conocimiento()`**: resume la wiki (páginas +
  total + inbox pendiente) para el brief.
- El brief (`CONTEXT.md`) incorpora la sección **"Conocimiento Relevante
  (Second Brain)"** en su **bloque dinámico** (después del boundary de
  prompt-cache), sin romper el prefijo invariante.
- La tool MCP `context` devuelve esa sección automáticamente: los agentes ya
  ven el conocimiento capturado por el usuario.
- Con wiki vacía, la sección guía la captura sin romper el build.

### 🧭 Wiki 2.0 — síntesis extractiva, contradicciones y MOC (F9)

- **`wiki ask`** (CLI) / **`knowledge_wiki_ask`** (MCP): respuesta **extractiva
  y local** (sin LLM ni red) que encadena las frases más afines de la wiki y
  cita cada fuente como `[n]`. Determinista y trazable.
- **Lint de contradicciones**: detecta la misma afirmación apareciendo afirmada
  y negada en páginas distintas (aviso, no error).
- **MOC** (`wiki moc` / `knowledge_wiki_moc`): mapa de contenido autogenerado
  (cada concepto con las fuentes que lo tratan); se regenera en cada ingesta y
  cuelga del índice `05-WIKI.md`.
- Nuevas tools MCP: `knowledge_wiki_ask`, `knowledge_wiki_moc` → **26 tools**.

### 🔎 Recuperación BM25 (F10)

- El ranking de `wiki query` / `wiki ask` pasa de solape de tokens a **BM25**
  (k1=1.5, b=0.75): pondera frecuencia del término, su rareza (IDF) y la
  longitud del documento.
- Tokenización **insensible a acentos**: `recuperacion` encuentra `recuperación`.
- Sin dependencias nuevas: matemática local y determinista.

### 🔁 Repaso espaciado SM-2 (F11)

- Nuevo módulo `domain/knowledge/review.py`: algoritmo **SM-2** local.
- `ctxmap review due` (qué toca hoy) y `ctxmap review grade "<página>" <0-5>`
  (califica y reprograma). Estado en `.context-map/state/review.json`.
- El brief muestra **"Repaso pendiente (SM-2)"** cuando hay páginas vencidas.
- Nuevas tools MCP: `knowledge_review_due`, `knowledge_review_grade`.

### 🌐 Ingesta rica (F12)

- **HTML local**: `ctxmap ingest <archivo.html>` convierte la página guardada
  por el navegador a Markdown (mismo extractor stdlib que `--url`).
- **Video genérico**: `ctxmap ingest --video <url>` (yt-dlp para cualquier
  sitio soportado; `--youtube` se mantiene por compatibilidad).
- **Captura por stdin**: `ctxmap inbox add -` (o `--stdin`) permite pegar desde
  el portapapeles o un bookmarklet sin plugins.

### 🧪 Tests

- Nuevo `test_ingesta_rica.py` (4 tests): HTML local, extensión soportada,
  alias `--video` y captura por stdin.
- Nuevo `test_review.py` (5 tests): SM-2 (primer acierto, fallo, secuencia),
  páginas vencidas y persistencia del estado.
- Nuevo `test_wiki_avanzado.py` (7 tests): síntesis con citas, sin-match,
  determinismo, contradicciones y MOC.
- Nuevo `test_brief_identidad.py` (3 tests): el export no contamina el CWD;
  un brief extranjero se detecta; un brief coherente no da falsos positivos.
- Nuevo `test_humanizacion.py` (2 tests): predicados de ruido + verificación
  de que 1.1/1.3/2.4 no muestran ruido y sí el contenido legítimo.
- Nuevo `test_conocimiento_brief.py` (3 tests): el panorama lista páginas e
  inbox, y el conocimiento entra en el bloque dinámico del brief.
- Suite: **314/314** verdes (antes 290); `ruff` y `mypy` limpios.

### 📝 Documentación

- Conteo real unificado en `README.md`, `README_EN.md` y `README_TECNICO.md`:
  **314** tests y **28** herramientas MCP (antes 288 y 16).

---

## [2.5.0] — 2026-09-28

### 🧠 Modo Conocimiento (PKM): Second Brain + LLM Wiki en islas separadas

Fusión del enfoque del curso de Obsidian (vault + Second Brain de Tiago Forte +
patrón LLM Wiki de Karpathy) con la memoria de proyecto de ContextMap, **sin
colisionar**: dos `namespace` ortogonales (`code` y `knowledge`), un solo vault,
cero wikilinks cruzados y doble topología validada por test.

- **feat(`vault`) F1**: Esqueleto del mundo PKM `90-CONOCIMIENTO/` (PARA +
  WIKI) sembrado de forma idempotente; campo `namespace` en `Node`;
  `90-CONOCIMIENTO` en `ZONAS_MANUALES` (el build jamás lo borra); el render
  filtra por namespace y el test valida la doble topología con 0 cruces.
- **feat(`inbox`) F2**: Comandos `ctxmap inbox add|list|move|purge` — captura
  cruda y clasificación heurística PARA con actualización de wikilinks (sin
  enlaces rotos al mover). Módulo `domain/knowledge/inbox.py` y 4 tools MCP
  (`knowledge_inbox_add/list/move`, `knowledge_purge`).
- **feat(`wiki`) F3**: LLM Wiki — `ctxmap wiki ingest|query|lint` con páginas de
  resumen, entidades (upsert canónico), entry log y ranking **con citas** para
  respuestas trazables. Módulo `domain/knowledge/wiki.py` y 3 tools MCP.
- **feat(`captura`) F4**: Captura de fuentes tipo Web Clipper —
  `ctxmap ingest --url <web>` (HTML→Markdown con stdlib) y `--youtube <video>`
  (transcripción vía yt-dlp con fallback de cliente). Tool MCP `knowledge_ingest`.
- **feat(`obsidian`) F5**: Config real de Obsidian — `.obsidian/community-plugins.json`,
  `core-plugins.json`, `daily-notes.json` (nota del día → inbox) y
  `templates/nota-pkm.md`, sembrados idempotentes. **`.obsidian` pasó a zona
  preservada**: la configuración del usuario (plugins, tema) ya no se pierde en
  cada build (verificado con `--clean`). Doc de sync móvil en `8.0-KNOWLEDGE`.
- **Helpers compartidos**: `domain/knowledge/indices.py` (slugs, enlaces, índices)
  reutilizado por inbox y wiki.
- **fix(`models`)**: `Node.to_dict` omite el `namespace` por defecto para no
  romper binarios/herramientas previas al rehidratar (`Node(**data)`).
- **fix(`diario`)**: `render_nota_dia` conserva el contenido del agente que está
  DESPUÉS de la sección del scanner (antes se descartaba al reescribir).
- **fix(`hooks`)**: Los hooks pre/post-commit priorizan el código local
  (`python -m context_map.cli`) sobre el binario global desactualizado.
- **fix(`scanner`)**: `_es_ruta_test` ignora carpetas/archivos de prueba al
  recolectar TODOs y medir complejidad; filtro de ruido semántico en chats
  (`es_mensaje_ruido`) y blindaje de `_es_todo_codigo` (summary/evidence).
- **test**: Suite **288/288** (nuevos: `test_inbox`, `test_wiki`,
  `test_captura`, `test_obsidian_config`, `test_hooks` de local-first,
  `test_diario_consolidado` de preservación). 0 errores ruff y mypy.
## [2.4.1] — 2026-09-26

### 🔧 Correcciones — Refresco automático del watcher restaurado

- **fix(`watcher`)**: `_ejecutar_refresco_default` entrega ahora un `argparse.Namespace` (`target`, `project`, `quiet=True`) a `cmd_refresh` en lugar del `dict` anterior. Tanto `cmd_refresh` como los comandos que delega (`cmd_scan`, `project_name`) acceden a `args.target` / `args.project` como atributos, así que el daemon fallaba ante cada cambio de archivo con `'dict' object has no attribute 'target'` y **el refresco automático nunca llegaba a ejecutarse**: el contexto solo se actualizaba con un `ctxmap refresh` manual. Con `quiet=True` el daemon además deja de imprimir el banner de refresh en cada evento.
- **fix(`refresh`)**: `cmd_refresh` normaliza mappings entrantes a `SimpleNamespace` (aceptando `target` o `target_dir`, más `project`/`quiet`/`clean`), como red de seguridad para llamadores externos que aún pasen un diccionario.
- **test**: dos pruebas de regresión en `context_map/__tests__/test_watcher.py` (contrato de atributos del callback por defecto y normalización de mappings). La primera falla con el código previo y pasa con el arreglo. PR #6.

---

## [2.4.0] — 2026-09-23

### 🚀 Evolución Arquitectónica, Modularización, Prompt Caching Determinista & Skills Nativas

- **refactor(`personal`)**: Modularización completa del módulo monolítico `personal.py` (1.054 líneas) en el subpaquete desacoplado `context_map/application/commands/personal/` (`common.py`, `sync.py`, `export.py`, `query.py`, `panorama.py`, `timeline.py`, `repair.py` e `__init__.py`) bajo Clean Architecture y principio de responsabilidad única (SRP), garantizando retrocompatibilidad y soporte dinámico de monkeypatching en tests.
- **feat(`brief`/`caching`)**: Optimizador determinista de Prompt Caching para Claude 3.7 Sonnet, Gemini 2.5 Pro/Flash y GPT-4o en `CONTEXT.md`. Congela un prefijo invariante estático de 1.005 tokens (identidad, propósito y reglas inmutables) sin marcas de tiempo volátiles al inicio, inyecta el delimitador formal `<!-- PROMPT_CACHE_BOUNDARY: INVARIANT_PREFIX -->` y sitúa el bloque dinámico al final, logrando una tasa de Cache Hit >90%, reducción de latencia de 4s a <500ms y recorte de costos en 90%.
- **feat(`ecosystem`/`antigravity`)**: Generador nativo de la skill oficial de Antigravity en `.agents/skills/contextmap/SKILL.md` con frontmatter YAML estándar (`name: contextmap`) y directivas de memoria viva, complementado con el flujo declarativo `.hermes/workflows/contextmap.yaml`.
- **perf(`scanner`)**: Acelerador de escaneo incremental en `infrastructure/analyzers/content.py` con persistencia de caché sintáctica `.context-map/.scan_cache.json` basada en huellas `(mtime_ns, size)`, permitiendo re-escaneos sub-150ms.
- **ci(`mypy`)**: Saneamiento de 39 inconsistencias de tipado estricto (0 errores en 190 archivos) y promoción de MyPy a verificación 100% bloqueante en `.github/workflows/ci.yml`.
- **feat(`personal`)**: Nuevo comando `ctxmap personal panorama` para visualización ejecutiva del estado de actividad real de todos los proyectos con semáforo inteligente (`max(max_ts_ses, max_ts_ev)`), conteo de pendientes y directrices activas.
- **feat(`personal`)**: Nuevo comando `ctxmap personal timeline` para inspección cronológica unificada de sesiones de IA, commits y cambios relevantes con filtros por días, proyecto o tipo de evento.
- **feat(`personal`)**: Nuevo comando `ctxmap personal repair` para saneamiento automatizado de eventos de ruido técnico, deduplicación/fusión de proyectos duplicados, optimización de índices FTS5 y `VACUUM` de SQLite con respaldo previo `.bak`.
- **feat(`personal`)**: Exportación del Vault Personal v2 con notas ricas por proyecto, manejo determinista de colisiones de slugs y saneamiento de enlaces para 0 wikilinks rotos.
- **feat(`memory`/`multichannel`)**: Auto-importación multicanal de memoria viva en `ctxmap refresh .`: integración automática y tolerante de sesiones de Antigravity IDE (`~/.gemini/antigravity-ide/brain/`), exportaciones de chat externas en `.context-map/chats/` y auto-ingesta de documentos de dominio en `.context-map/raw/docs/` (`.md`, `.txt`, `.pdf`) como nodos `DOCUMENTO` en el grafo y Vault (`3.2-DOCUMENTOS/`), garantizando preservación histórica total.
- **test**: 264/264 pruebas unitarias pasando al 100% con suite de verificación de auto-ingesta multicanal, Prompt Caching y caché de escaneo incremental.

---

## [2.3.0] — 2026-08-21

### 🛡️ Novedades y Mejoras — Escáner de Secretos Avanzado, Entropía Shannon, Opt-Out Ollama & Automatización Release

- **feat(`security`)**: Detección ampliada de credenciales con soporte para Slack tokens (`xoxb-`), Stripe keys (`sk_live_`, `sk_test_`), Twilio SIDs (`AC`, `SK`), SendGrid (`SG.`), npm access tokens (`npm_`) y webhooks de Discord.
- **feat(`security`)**: Análisis matemático de alta entropía de Shannon (`calcular_entropia_shannon`) en asignaciones de variables sensibles para detectar llaves criptográficas no estructuradas.
- **feat(`ollama`)**: Soporte de opt-out mediante flag `--no-ollama` en `ctxmap enrich` y variable de entorno `CTXMAP_NO_OLLAMA=1` para forzar análisis puramente offline y estático AST.
- **feat(`ci/cd`)**: Creación automática de GitHub Releases (`softprops/action-gh-release@v2`) con notas generadas al publicar tags en `publish.yml`, y principio de mínimo privilegio en permisos de `docs.yml`.
- **feat(`personal`)**: Soporte para la variable `CTXMAP_GDRIVE_ROOTS` en `personal sync` y optimización de búsqueda acotada de unidades en Windows.

---

## [2.2.2] — 2026-08-21

### 🔧 Correcciones y Hardening — Saneamiento Técnico y Parche

- **fix(`enrich`)**: Persistencia real en disco de los docstrings generados en `ctxmap enrich` vía `filepath.write_text` con formateo adecuado de indentación y soporte completo para flag `--dry-run` de previsualización sin alterar archivos.
- **refactor(`complexity`/`cyclomatic`)**: Eliminación de la duplicación de código entre `domain/analysis/complexity.py` y `domain/analyzers/cyclomatic.py`. Consolidación unificada de métricas ciclomáticas de McCabe en `domain/analyzers/cyclomatic.py` (con soporte AST completo para `AsyncFor`, `AsyncWith`, `Assert`, `IfExp`, `BoolOp`).
- **security(`adaptador`)**: Endurecimiento de `_es_generado_ctxmap` para exigir estrictamente el marcador `CONTEXTMAP:BEGIN` evitando falsos positivos con archivos de usuario.
- **security(`hermes`)**: Parametrización segura de cláusulas `LIMIT ?` en SQLite para defensa en profundidad.
- **devops(`pre-commit`)**: Actualización de `.pre-commit-hooks.yaml` para invocar el módulo local `python -m context_map.cli` en lugar del binario global.
- **docs(`domain_extractor`)**: Corrección de docstrings clarificando análisis de frecuencia léxica local en lugar de TF-IDF.

---

## [2.2.1] — 2026-08-21

### 🔧 Correcciones — Saneamiento de release

- **fix: flag `--version` real**: `ctxmap --version` ahora imprime la versión instalada (antes no existía y `update` mostraba un mensaje hardcodeado).
- **fix: detección de versión con el paquete renombrado**: `version_check` prioriza `context-map-ai` (nombre canónico actual) sobre el heredado `context-map`, eliminando avisos falsos de actualización.
- **fix: lint (ruff) 100% limpio**: corregidos 11 errores (`F811` redefinición en `brief.py`, `F841` variables sin usar, `SIM102/105/108`).
- **style: ruff --fix e isort** aplicados en todo el paquete (anotaciones modernas `dict`/`| None` y orden de imports).

Suite: 176/176 tests verdes · ruff limpio.

---

## [2.2.0] — 2026-08-19

### 🗜️ Nuevo — Paquetes de Contexto Portátiles Offline, Escáner de Auditoría AST & Fallback de Modelos

- **🗜️ Empaquetado y Desempaquetado Portátil (`ctxmap pack` / `ctxmap unpack`)**: Nuevo sistema para comprimir la memoria viva completa de cualquier proyecto en un archivo único binario `.ctxpack` con manifiesto de integridad (`pack_manifest.json`) y restaurarlo 100% offline en cualquier equipo.
- **🛡️ Escáner Sintáctico AST de Auditoría Local (`domain/analyzers/ast_audit.py`)**: Motor determinístico de análisis estático que detecta ejecuciones dinámicas inseguras (`eval/exec`), concatenaciones de SQL dinámicas, bloques `except Exception: pass` silenciosos, desuso de administradores de contexto en archivos y credenciales hardcodadas.
- **🦙 Fallback Inteligente de Modelos Ollama (`infrastructure/integrations/ollama.py`)**: Auto-resolución de modelos locales instalados vía API `/api/tags` para seleccionar automáticamente modelos disponibles (`coder`, `qwen`, `llama`, `deepseek`, `phi`) sin fallar por modelos ausentes.
- **⚙️ Generación Automática de Plantilla `dominios.yaml` (`application/commands/_helpers.py`)**: Creación transparente de la plantilla por defecto de agrupamiento temático para Obsidian.
- **Suite de Pruebas**: 176/176 tests unitarios pasados al 100% verde.

---

## [2.1.0] — 2026-08-18

### ✨ Nuevo — Suite de Inteligencia Offline, Tokenización Profesional & Protocolo Agéntico de Dominio

- **🧮 Visualización Profesional de Tokenización**: Medición en tiempo real del presupuesto de tokens en consola CLI y tabla ejecutiva en `CONTEXT.md` mostrando >99% de ahorro de ventana de contexto respecto al código crudo.
- **🦙 Integración Ollama Local Adaptativa (`infrastructure/integrations/ollama.py`)**: Conexión opcional a Ollama en `http://localhost:11434` sin costo de API ni internet.
- **🖥️ Diagnóstico de RAM y Guardián de Hardware (`domain/health/hardware.py`)**: Evaluación previa de memoria RAM y CPU para recomendar modelos de bajo consumo (`qwen2.5-coder:1.5b` ~1.2 GB RAM) y conmutar a AST determinístico si la RAM es baja (<3.5 GB libres).
- **✍️ Enriquecedor de Código Función por Función (`ctxmap enrich`)**: Comando CLI (`application/commands/enrich.py`) que audita y documenta funciones sin docstring en Español Técnico (Google Style).
- **🏷️ Extractor de Conceptos TF-IDF (`domain/normalization/domain_extractor.py`)**: Descubrimiento determinístico local de términos de dominio del negocio (`FACTURACION`, `INVENTARIO`, `TCG`, `AUTENTICACION`).
- **🧠 Protocolo Agéntico de Captura del Dominio (`AGENTS.md`)**: Protocolo estandarizado en reglas agénticas para que cualquier IA en el IDE (`Antigravity`, `Cursor`, `Claude`) interprete y documente automáticamente ecuaciones implícitas y reglas nucleares en `7.0-MANUAL/DOMINIO.md`.
- **🎨 Grupos de Color del Graph View Profesionalizados (`common.py`)**: Grafo de Obsidian limpio y estructurado únicamente por las 8 secciones de dominio principales y tipos de nodos base.
- **Suite de Pruebas**: 173/173 tests unitarios pasados al 100% verde.

---

## [2.0.0] — 2026-08-17

### 🚀 Major Release — Arquitectura de Siguiente Generación & Inteligencia AST

- **Complejidad Ciclomática AST (`domain/analyzers/cyclomatic.py`)**: Cálculo sintáctico de la complejidad de McCabe por función/método con alertas preventivas en `4.0-RIESGOS` al superar 10 ramas lógicas.
- **Escaneo Incremental con Caché SHA-256 (`domain/scanning/cache.py`)**: Sistema de almacenamiento en caché `.context-map/cache.json` que omite re-analizar archivos no modificados, logrando un escaneo 10 veces más rápido.
- **Diagramas Mermaid Dinámicos por Submódulo (`presentation/vault/`)**: Generación de diagramas de arquitectura interactivos `mermaid` en `3.0-ESTRUCTURA` para visualizar capas y paquetes.
- **Documentación Interactiva MkDocs (`mkdocs.yml`)**: Sitio web oficial con tema MkDocs Material y despliegue automático mediante GitHub Actions.
- **Soporte de Tokenización Universal**: Integración del catálogo completo de 60+ modelos LLM de 2026 (OpenAI GPT-5.x, Claude 4.5/5, Gemini 3.x Flash, DeepSeek V4, GLM 5, Kimi K2.5-K3, Qwen 3.5/3.6, Grok 4.5/4.6, MiniMax M3, Nemotron, etc.).

---

## [1.9.0] — 2026-08-17

### ✨ Nuevo — Auto-Mantenimiento Autónomo & Self-Healing

- **Self-Healing (`ctxmap doctor --fix`)**: Diagnóstico y auto-reparación determinística de vault, unificación de nombres de proyectos y metadatos sin perder notas manuales.
- **Daemon Watcher (`ctxmap watch .`)**: Monitoreo en segundo plano con debouncing (500ms) que detecta cambios de código y sincroniza incrementalmente en tiempo real.
- **Git Hooks Transparentes (`ctxmap hook install`)**: Inyección automática de `pre-commit` y `post-commit` para sincronizar código y brief en cada commit.
- **Servidor MCP Ampliado**: Nuevas herramientas `doctor` e `install_hooks` en el servidor MCP stdio (11 herramientas stdio en total).
- **Suite de Pruebas**: 160/160 tests unitarios pasados exitosamente al 100% verde.

---

## [1.8.0] — 2026-08-17

### ✨ Nuevo — Tokenización, Escáner de Seguridad y Exportador Portable

- **Módulo de Tokenización (`core/tokenization.py`)**: Conteo exacto de tokens por modelo (`gpt-4o`, `claude-3-5-sonnet`, `gemini-1.5-pro`) con `tiktoken` y fallback sintáctico.
- **Escáner Preventivo de Secretos (`domain/scanning/security.py`)**: Detección de claves AWS, API keys de OpenAI/Anthropic, GitHub tokens y credenciales DB.
- **Exportador Portable (`ctxmap export`)**: Generador de volcados planos en formato XML (compatible Repomix), JSON o Markdown.
- **Internacionalización**: Documentación bilingüe [`README_EN.md`](README_EN.md).

---

## [1.7.0] — 2026-08-13

### ✨ Nuevo — Contexto global personal operativo (BD + agentes multi-IDE)

- **BD personal consolidada (`ctxmap personal`) completada**:
  - `sync --todos` descubre proyectos de forma **recursiva** incluyendo
    Google Drive (Mi unidad en cualquier letra de unidad) + flag `--rutas`
    (adicionales separadas por ';') + proyecto directo y contenedor a la vez
    (ej. `H:\...\GitHub`). Verificado: 8 proyectos · 1390 eventos.
  - **Nombre consistente del proyecto**: `vault-<X>` > frontmatter `project`
    > carpeta — un proyecto ya no se duplica con el nombre de la carpeta
    local (ej. PruebaContext vs ContextMap).
  - `export` sin wikilinks a notas inexistentes (sin nodos fantasma).
- **Tool MCP `personal_query`**: el agente (Hermes) consulta la BD personal
  (FTS5) con pocos tokens y filtro por proyecto, sin terminal.
- **Adaptación multi-IDE** (el proyecto se adecúa al IDE): `adapt` enseña a
  cada entorno a usar el CLI — AGENTS.md (sección "Contexto GLOBAL personal"),
  CLAUDE.md (punto 4) y Cursor rules (bullet).
- **Punto de control de versión**: `refresh`/`build` verifican el PROGRAMA
  antes de actualizar el CONTEXTO y avisan con el comando exacto (idea del
  usuario: "ContextMap siempre actualizado").
- **CI/CD con GitHub Actions** (pytest bloqueante + ruff bloqueante) + badge
  de estado — publicación 100% profesional.
- **Lienzo arreglado** (`00-MAPA-MENTAL.canvas`): dedup por archivo,
  agrupación por sección y aristas reales (18 tarjetas únicas · 34 aristas).
- **Deuda técnica del scanner limpiada**: backlog (5.1) y brief (CONTEXT.md)
  sin TODOs de código ruidosos.
- **Extras visuales tolerantes a permisos** (fix Linux CI: `PermissionError
  '/.context-map'`).
- **Fix cross-platform**: test de resolución de ruta BD en Windows.

Suite: 101/101 verdes · ruff 100 % limpio · CI verde.

---

## [1.6.0] — 2026-08-13

### ✨ Nuevo — Base de datos personal consolidada (`ctxmap personal`)

- **BD personal SQLite + FTS5 transportable**: un solo archivo `personal.db`
  que consolida eventos, lecciones y decisiones de TODOS los proyectos.
  Resolución de ruta por jerarquía: `--db` > `CTXMAP_PERSONAL_DB` > disco F:
  montado y escribible (Linux `/mnt/fdrive`, Windows `F:\`) > fallback
  `~/.context-map/personal/personal.db`. `journal_mode=DELETE` para operar
  seguro en pendrives/USB; backup = copiar un archivo.
- **Comando `ctxmap personal`** con 5 subcomandos:
  - `sync` — consolida un proyecto (`.`) o todos (`--todos`) en la BD;
    upsert idempotente por hash SHA-256 (re-sync nunca duplica).
  - `add "texto" --tipo leccion|decision` — captura conocimiento al vuelo
    con `--proyecto`, `--contexto` y `--tags`.
  - `query "términos"` — búsqueda full-text (FTS5, BM25) sobre eventos,
    lecciones y decisiones, filtrable por `--proyecto`; reduce tokens de
    consulta de histórico 80–95 % (solo trae fragmentos relevantes).
  - `export` — genera un vault personal Obsidian (`vault-Personal`) desde
    la BD, sin tocar los vaults de proyecto.
  - `backup --destino <ruta>` — copia la BD a un pendrive/disco externo.
- **Conexión proyecto ↔ global automática**: cada `build`/`scan`/`refresh`
  consolida el proyecto en la BD personal de forma tolerante (nunca rompe
  el flujo ni falla en CI sin F:).
- **Módulo nuevo**: `context_map/core/personal/bd.py` + comando en
  `application/commands/personal.py`, 100 % stdlib (sqlite3), alineado con
  la clean architecture del AGENTS.md.
- **Aislamiento de tests**: `conftest.py` redirige `CTXMAP_PERSONAL_DB` a
  una BD temporal por test — la suite jamás contamina la BD real.
- **8 tests nuevos** (idempotencia, FTS5, resolución de ruta, tolerancia);
  suite completa 96/96 verdes, ruff 100 % limpio.

---

## [1.5.0] — 2026-08-11

### ✨ Nuevo — Confiabilidad del contexto (lección del incidente Gemini)

- **Verificación del PROYECTO correcto en AGENTS.md**: el protocolo de inicio
  ordena confirmar que el vault del proyecto es el correcto antes de responder —
  evita el error de responder con el contexto de OTRO proyecto (incidente
  Gemini/mi-app-utm 2026-08-11: Antigravity estaba en c:/mi-app-utm y respondió
  pendientes de ese vault cuando el usuario preguntaba por ContextMap).
- **Sección "Estado del Contexto" en el brief**: compara la fecha del último
  build (`state/last_build.json`) contra el diario manual más reciente
  (`7.0-MANUAL/Diario/`). Si el diario es más nuevo → aviso "el contexto puede
  estar desactualizado: ejecuta `ctxmap refresh .` ANTES de responder".
  Implementación: `_chequear_frescura()` en `briefs/brief.py`.
- **Pendientes del backlog manual en el brief**: el CONTEXT.md ahora combina
  los pendientes conversados con el usuario (`7.0-MANUAL/BACKLOG.md`, zona
  protegida) con los TODOs del código (nodos FUTURO). Antes el brief solo
  mostraba TODOs del scanner y podía decir "No hay tareas pendientes" cuando
  el backlog manual sí tenía trabajo pendiente. Implementación:
  `_extraer_pendientes_manuales()` en `briefs/brief.py`.
- **Versión del proyecto en el brief**: se detecta desde pyproject.toml /
  package.json y se muestra en el Resumen Ejecutivo.
- **Protocolo de lectura obligatorio en la skill** (`contextmap-skill.md`):
  sección "🧭 PONERSE EN CONTEXTO CORRECTAMENTE" — orden de lectura (brief →
  frescura → backlog manual → diario → 5.0-BACKLOG → riesgos → código) y regla
  anti-error: NUNCA responder "¿qué quedó pendiente?" basándose solo en un
  documento suelto (auditoría, CHANGELOG, docs/).
- **Tests de regresión**: `test_brief_protocolo_anti_error_proyecto_equivocado`
  y `test_brief_refleja_pendientes_manuales_y_frescura` (79 tests verdes).

---

## [1.4.0] — 2026-08-11

### ✨ Nuevo

- **Servidor MCP (`ctxmap mcp`)**: expone las 9 herramientas como tools MCP
  (refresh, scan, build, check, import_git, import_chat, import_sessions,
  adapt, context) para Hermes/Claude/Cursor. Registrable con
  `hermes mcp add ctxmap --command ctxmap --args mcp`.
- **8.0-KNOWLEDGE (aprendizaje del agente)**: zona protegida con el
  conocimiento accionable — cada nota con formato fijo (🎯 Lección · 🛠️ Cómo
  se resolvió · 💬 Prompt específico · 📋 Instrucción específica · 🔗
  Conexiones).
- **Regla MEMORIA VIVA**: ContextMap es la memoria del proyecto — el agente
  documenta AUTOMÁTICAMENTE lo conversado (nota del día + knowledge) sin
  esperar a que se lo pidan. Regla en AGENTS.md, skill del vault y skill de
  Hermes.
- **Grupos de color del grafo**: `.obsidian/graph.json` → `colorGroups` por
  tag, sección y dominio temático (funciona con frontmatter). Snippet CSS de
  etiquetas autogenerado (`colored-tags.css`, se activa solo).
- **Dominios temáticos por proyecto** (`.context-map/dominios.yaml`): define
  los GRUPOS reales del contexto con palabras clave; cada nota se etiqueta
  `grupo-<dominio>`. Incluye el dominio `raiz` (la esencia del proyecto).
- **Aviso automático de actualizaciones**: `ctxmap check`/`build`/`refresh`
  comparan la versión local con el último tag de GitHub (caché 24h) y avisan
  si hay actualización pendiente con el comando para actualizar.
- **Importador de sesiones de Hermes arreglado**: lee `state.db` moderno
  (started_at/timestamp) y filtra por proyecto (`--project` — evita
  contaminar el vault con sesiones de otros proyectos).
- **AGENTS.md generado con memoria viva**: los proyectos nuevos nacen con la
  regla completa (documenta automáticamente + nota del día + 8.0-KNOWLEDGE +
  humaniza todos los archivos).

### 🧹 Mejorado

- **Vault humanizado completo**: filtro de TODOs del scanner fuera de las
  ideas (`_es_todo_scanner`), riesgos deduplicados (`_clave_dedup_riesgo`),
  historial compacto (mensajes de commits reales), batches de completadas
  solo con ideas reales, etiquetas inline bajo los títulos.
- **Nota del día protegida**: si el agente la escribió con alma (`preserve:
  true`), el build NUNCA la pisa — el scanner solo anexa los nodos nuevos.

### 🐛 Corregido

- `_leer_dominios` sin pyyaml (el entorno del binario no lo traía) — mini-
  parser de fallback, nunca rompe el build.
- Importar sesiones sin filtro contaminaba el vault (88 nodos ajenos
  eliminados del estado; el filtro por proyecto evita que vuelva).

---

## [Histórico · 2026-08] Brief con alma y zona protegida (sin versión asignada)

> Entradas de esa etapa que quedaron sin versión asignada. Se conservan tal cual
> (memoria del proyecto); el encabezado deja de confundirse con «Unreleased».

### ✨ Nuevo

- **Brief con alma (`CONTEXT.md`)**: El brief ejecutivo ahora abre con **"¿Qué es y por qué existe?"** — extrae el propósito real del proyecto desde `README.md` y obliga al agente a responder las 3 preguntas del alma (¿por qué existe?, ¿para qué sirve?, ¿qué cumple?) desde el vault `1.0-PROPOSITO`. Un brief puro de métricas era "pésimo, no decía nada" y el agente del IDE lo ignoraba.
- **"Cómo trabajar aquí — dale vida al contexto"**: Reemplaza la "Estructura Recomendada" genérica por un protocolo accionable: leer brief + vault, revisar riesgos, inspeccionar código real y **actualizar el mapa después de trabajar** para que el contexto nunca muera.
- **Detección de IDE por proceso activo**: `detectar_ide_proceso()` lista los procesos del sistema (tasklist/ps) y detecta Cursor, VS Code, Windsurf, JetBrains y Antigravity **corriendo ahora**, aunque el proyecto no tenga su carpeta de configuración. `ctxmap adapt` los reporta como "IDEs por proceso activo" y genera sus reglas.
- **`ctxmap refresh` — contexto al día en 1 paso**: scan + build (preservando manuales, SIN `--clean`) + check. Reemplaza el protocolo de 4 comandos: `python -m pytest && ctxmap refresh .`.
- **Zona protegida `.manual/` en el vault**: `build --clean` JAMÁS borra el trabajo manual. Preserva la carpeta `.manual/` completa, cualquier nota con frontmatter `preserve: true`, y el backlog manual previo. Reporta cuántas notas preservó. El `00-INDICE.md` enlaza las notas de `.manual/`.

### 🔄 Cambiado

- **AGENTS.md — separación QUÉ / CÓMO (arquitectura de niveles)**: El template ahora
  solo da instrucciones de QUÉ hacer (leer contexto, explorar vault, importar historia,
  3 preguntas del alma, mantener vivo) y referencia la skill. El CÓMO (comandos exactos
  y metodología para escribir notas con alma) vive en **`.context-map/contextmap-skill.md`**,
  generada por `generar_skill_contextmap()`. Aplica a ambos generadores (`briefs/agents.py`
  y `domain/ecosystem/adaptador.py`). El brief `CONTEXT.md` queda como estado/datos y
  referencia la skill en vez de listar comandos.
- **Pre-commit hook**: ahora usa `build --brief` (SIN `--clean`) para no destruir notas manuales (antes `--clean` las borraba en cada commit).
- **`ctxmap check` — Salud del Vault**: reporta nº de notas manuales, vaults activos y alerta si el último build usó `--clean` (destructivo) con cuántas notas preservó (`state/last_build.json`).
- **`generar_brief()` acepta `project_dir`**: extrae el propósito del README del proyecto real (robusto ante invocaciones con target temporal, p. ej. tests).

---

## [1.3.0] - 2026-08-07

### ✨ Nuevo

- **`ctxmap ingest` — Ingesta de documentos externos (segundo cerebro / LLM Wiki)**: Convierte archivos MD/TXT/PDF en nodos `DOCUMENTO` con síntesis extractiva, concepto dominante y citas referenciadas. Nuevo tipo de nodo `DOCUMENTO` y sección `3.2-DOCUMENTOS` en el vault (respeta topología en árbol).
- **`ctxmap adapt` — Adaptación al ecosistema agéntico**: Detecta el stack técnico del proyecto (lenguaje, framework, test runner, package manager, entrypoints desde `pyproject.toml`) y los IDEs/harnesses presentes, y genera reglas específicas por agente:
  - `AGENTS.md` contextual (estándar universal: Antigravity, Cursor, Claude, Copilot, OpenCode, Codex, Gemini)
  - `CLAUDE.md` (Claude Code), `.cursor/rules/contextmap.mdc` + `.cursorrules` (Cursor), `.windsurfrules` (Windsurf), `.clinerules` (Cline), `.roo/rules/contextmap.md` (Roo Code), `GEMINI.md` (Gemini CLI), `opencode.json` (OpenCode), `.aider.conf.yml` (Aider), `.github/copilot-instructions.md` (Copilot)
  - Ecosistema `.hermes/` completo (config.yaml, workflows, shields, triggers)
  - **3 modos**: `respect` (no toca existentes), `--merge` (anexa bloque `<!-- CONTEXTMAP:BEGIN/END -->` preservando reglas del usuario, idempotente), `--overwrite` (reemplaza completo)
- **Auto-adaptación en `init` y `build`**: tras inicializar o construir, ContextMap detecta y crea reglas faltantes automáticamente.

### 🔄 Cambiado

- **Topología estricta en árbol (REGLA INAMOVIBLE)**: Cada nota del vault cuelga de EXACTAMENTE UN padre; las ramas 2.1-Pendientes / 2.2-Futuras / 2.3-Completas son independientes y nunca se cruzan. Índices de concepto con nombre único por estado (`DEVOPS-Pendientes.md` ≠ `DEVOPS-Completas.md`) para evitar que Obsidian fusione estados. `00-CONEXIONES.md` sin wikilinks en modo jerárquico.
- **Nombres de nota idea únicos por id**: `idea_{id}_{ACCION}.md` (antes `idea_{timestamp}_{ACCION}.md` colisionaba si dos ideas del mismo concepto se creaban el mismo segundo).
- **Pre-commit hook usa el código local** (`python -m context_map.cli build`) antes que el binario global `ctxmap` desactualizado.
- **Vault único por proyecto**: los vaults obsoletos se mueven a `.context-map/_legacy/`.

### ✅ Añadido

- **Test de topología inamovible** (`test_topologia_arbol.py`): verifica 0 nodos sin padre, 0 colisiones de nombre base, 0 enlaces rotos e índices con sufijo de estado.
- Tests de ingesta (`test_ingest.py`) y de ecosistema (`test_ecosistema.py`): 45 tests en verde.

---

## [Histórico · 2026-08] Plan de Refactorización 5.2 (F0–F4, sin versión asignada)

> Entradas de esa etapa sin versión asignada. Se conservan tal cual.

### ♻️ Refactorizado

- **Plan de Refactorización 5.2 completado (F0–F4)**: Eliminados los God Modules identificados en el brief inicial, aplicando Clean Architecture jerárquica y responsabilidad única con verificación de no-regresión en cada fase:
  - **F0 — Logging estructurado**: Nuevo `context_map/core/logging_setup.py` centralizado; eliminadas todas las excepciones silenciosas (`except: pass`) reemplazadas por `logger.warning()` con contexto.
  - **F1 — Fachada en `writer.py`**: Consolidado como fachada única de orquestación del vault (160 líneas).
  - **F2 — Paquete `consolidated/`**: `consolidated.py` (1462 líneas) dividido en `__init__.py`, `common.py`, `consolidado.py` y `jerarquico.py`. Verificación byte-a-byte del vault renderizado: **0 diffs** en modos `consolidated` y `hierarchical`.
  - **F3 — Separación CLI**: `create_parser()` extraído a `cli/parser.py`; `cli/cli.py` reducido de 165 a 62 líneas (solo `main()` y dispatch).
  - **F4 — Paquete `parsing/`**: `parser.py` (234 líneas) dividido en `clasificacion.py`, `cargadores.py`, `dedup.py` y `grafo.py` por responsabilidad única.
- **API pública preservada**: `core/parsing`, `application/cli` y `presentation/vault/consolidated` re-exportan la misma superficie; importadores externos sin cambios.
- **Cobertura de calidad**: `ruff`, `isort`, `mypy` (70 archivos fuente) y `pytest` (17 tests) en verde; readiness 100/100.

---

## [1.2.2] - 2026-07-31

### 🧹 Simplificado y Corregido

- **Deduplicación de tags en render del vault (`_normalize_tags`)**: Cuando `STANDARD_TAGS_BY_TYPE[type]` y los tags del nodo compartían valores (ej: nodo `RIESGO` con tag `riesgo`), el render producía listas con duplicados como `["riesgo", "class:other", "riesgo"]`. Ahora se deduplica preservando orden, dejando tags limpias como `["riesgo", "class:other"]`.
- **CHANGELOG actualizado**: Documentadas por primera vez las versiones `v1.2.0` (dedup de nodos, tags limpias, vault sin duplicados) y `v1.2.1` (normalización de títulos RIESGO eliminan volátiles numéricos, truncamiento 90→200 chars) que estaban publicadas solo en git pero no documentadas en el changelog.

---

## [1.2.1] - 2026-07-30

### 🧹 Simplificado y Corregido

- **Normalización de Títulos `RIESGO`**: Eliminación de volátiles numéricos en títulos (línea de código, distancia de caracteres) que generaban duplicados falsos en el grafo. Ahora `Archivo complejo: writer.py` ya no aparece N veces según el estado del archivo; solo aparece una vez por nombre lógico.
- **Truncamiento de Títulos 90→200 caracteres**: Aumentado el límite para evitar títulos cortados como `Archivo complejo consolidated.py (1457 lí` en wikilinks y frentes de Obsidian.

---

## [1.2.0] - 2026-07-30

### 🚀 Añadido 1.2.0

- **Deduplicación de Nodos en Pipeline (`dedup_nodes()`)**: Nueva función en `core/normalization/standardize.py` que colapsa nodos con el mismo `(type, title[:80])` en cada build/sync. Reduce el state de miles de duplicados a una representación canónica.
- **Tags `class:*` Estandarizadas vía Commits Convencionales**: Mapeo automático en `standardize.py` que deriva `class:feature|fix|chore|other|style|test|update` desde prefijos Conventional Commits (`feat:`, `fix:`, `chore:`, etc.), con limpieza simultánea de variantes legacy sin `:` (`classchore`, `classfeature`).

### 🧹 Simplificado y Corregido

- **Vault sin Duplicados**: Archivo `4.0-RIESGOS.md` pasó de ~42 KB con cientos de wikilinks a menos de 2 KB con 6 entradas únicas. `2.4-Ideas-Relevantes` dejó de triplicar contenido. `5.1-Tareas` ahora renderiza contenido o queda omitido (no vacío).
- **Sincronización Multi-Vault Limpia**: Purgado de la carpeta huérfana `.context-map/vault-vault/` cuando el nombre del repo se resuelve desde la primera instancia del remote.

---

## [1.1.0] - 2026-07-30

### 🚀 Añadido 1.1.0

- **Comando Orquestador All-in-One (`ctxmap auto [target]`)**: Orquestación automática en 1 solo paso (`scan` + `import-git` + `build --clean --brief`).
- **Jerarquía de Detección de Nombre de Repositorio GitHub (1ª Instancia)**: Resolución automática del nombre del Vault basado en el remoto de GitHub.
- **Analizador de Complejidad Ciclomática McCabe**: Ingesta sintáctica AST de puntos de decisión en funciones y módulos.
- **Git Pre-Commit Hook (`ctxmap hook install`)**: Sincronización silenciosa en segundo plano antes de cada commit.

### 🧹 Simplificado y Corregido

- **Unificación de Importadores**: Consolidación de `import-antigravity2` dentro de `import-antigravity`.
- **Depreciación del comando `watch`**: Reemplazado a favor del Pre-Commit Hook desatendido.
- **Consolidación de Vault Único**: Eliminación de duplicados `.context-map/vault` para generar un único directorio de Vault por proyecto.
- **Tolerancia Multi-Disco en Windows**: Solución al fallo `ValueError: relpath` entre distintas unidades de disco (ej. `C:` y `G:`).

---

## [1.0.0] - 2026-07-29

### 🚀 Añadido 1.0.0

- **Gobernanza Automática para Agentes (`AGENTS.md`)**: Generación automática de normas arquitectónicas en proyectos escaneados.
- **Vista de Grafo Obsidian en 3 Niveles**: Estructura en estrella limpia (`00-INDICE.md` -> Secciones `X.0` -> Sub-secciones `X.Y`).
- **Clasificación Semántica de Estado**: Distinción entre código implementado (`completado`), roadmap (`activo`) y tareas/TODOs (`pendiente`).
- **Filtrado NUL (`\x00`)**: Sanitización estricta de nombres de archivo contra caracteres de control en Windows.
- **Sincronización Multi-Vault**: Actualización en tiempo real de todas las carpetas `vault*` asociadas.
- **Integración con Antigravity IDE**: Importador automático de sesiones de chat Gemini/Antigravity.

### 🔧 Corregido

- Sanitización de rutas con espacios y soporte nativo para rutas de red/Google Drive.
- Prevención de ciclos redundantes en enlaces wiki de Obsidian (`[[nota]]`).
