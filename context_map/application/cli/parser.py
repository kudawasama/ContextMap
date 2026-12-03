"""Parser principal de argumentos de la CLI.

Define y configura todos los subcomandos disponibles para la interfaz
de línea de comandos de ContextMap.
"""

from __future__ import annotations

import argparse

from context_map.domain.knowledge.inbox import DESTINOS
from context_map.infrastructure.version_check import version_local


def create_parser() -> argparse.ArgumentParser:
    """Construye y configura el parser principal con sus subcomandos.

    Returns:
        argparse.ArgumentParser: Parser configurado.
    """
    p = argparse.ArgumentParser(
        prog="ctxmap",
        description="ContextMap IA — Mapa mental narrativo y memoria permanente para agentes de IA",
    )
    p.add_argument("-v", "--verbose", action="store_true", help="Logs detallados (nivel DEBUG)")
    p.add_argument(
        "--version",
        action="version",
        version=f"ContextMap v{version_local()}",
        help="Muestra la versión instalada y sale",
    )
    sub = p.add_subparsers(dest="cmd", help="Comandos disponibles")

    s_auto = sub.add_parser("auto", help="Automatización completa en 1 paso (scan + git + build)")
    s_auto.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_auto.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_auto.add_argument("--quiet", action="store_true", help="Modo silencioso sin mensajes de salida")

    s_refresh = sub.add_parser(
        "refresh",
        help="Actualiza el contexto en 1 paso: scan + build (preservando manuales) + check",
    )
    s_refresh.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_refresh.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_refresh.add_argument("--quiet", action="store_true", help="Modo silencioso sin mensajes de salida")
    s_refresh.add_argument("--no-snapshot", action="store_true", dest="no_snapshot",
                           help="No crear snapshot en maps/HISTORY (modo daemon/CI)")

    s_wrap = sub.add_parser(
        "wrap",
        help="Cierre de sesión: refresh + resumen de memoria viva registrada vs pendiente",
    )
    s_wrap.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_wrap.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_wrap.add_argument("--quiet", action="store_true", help="Modo silencioso sin mensajes de salida")

    sub.add_parser(
        "mcp",
        help="Arranca el servidor MCP (stdio) que expone las herramientas de ctxmap como tools",
    )

    s_enrich = sub.add_parser("enrich", help="Enriquece el código con docstrings función por función usando Ollama local o AST")
    s_enrich.add_argument("path", nargs="?", default=".", help="Ruta del archivo o directorio a enriquecer")
    s_enrich.add_argument("--model", default=None, help="Modelo de Ollama preferido (ej. qwen2.5-coder:1.5b)")
    s_enrich.add_argument("--dry-run", action="store_true", help="Solo muestra la vista previa sin modificar archivos")
    s_enrich.add_argument("--no-ollama", action="store_true", help="Desactiva Ollama y utiliza exclusivamente inferencia AST offline")
    s_enrich.add_argument(
        "--confirmar",
        action="store_true",
        help="Confirma una tarea cara: sin esta bandera enrich se detiene (REG-LIM-004)",
    )

    sub.add_parser("init", help="Crea estructura .context-map/")

    s_build = sub.add_parser("build", help="Genera vault completo")
    s_build.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_build.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_build.add_argument("--snapshot-name", default="", help="Nombre del snapshot")
    s_build.add_argument("--no-snapshot", action="store_true", dest="no_snapshot",
                         help="No crear snapshot en maps/HISTORY (modo daemon/CI)")
    s_build.add_argument("--brief", action="store_true", help="Generar brief para agentes")
    s_build.add_argument(
        "--mode",
        choices=["consolidated", "raw", "hierarchical"],
        default="hierarchical",
        help="Modo de generación del vault: 'hierarchical' (por defecto), 'consolidated' o 'raw'",
    )
    s_build.add_argument("--raw", action="store_true", help="Alias para --mode raw")
    s_build.add_argument("--clean", action="store_true", help="Eliminar contenido previo antes de reconstruir")
    s_build.add_argument("--import-sessions", action="store_true", dest="import_sessions",
                         help="Importar sesiones recientes de Hermes antes del build (memoria viva)")
    s_build.add_argument("--quiet", action="store_true", help="Modo silencioso sin mensajes de salida")

    s_pend = sub.add_parser(
        "pendientes",
        help="Cruza backlog manual, tareas, diario y documentos antes de responder qué queda",
    )
    s_pend.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_pend.add_argument("--limite", type=int, default=12, help="Máximo de pendientes por fuente (default: 12)")
    s_pend.add_argument("--json", action="store_true", help="Salida JSON estructurada")

    s_evid = sub.add_parser(
        "evidencia",
        help="Muestra la evidencia de la sesión: lo que el motor ejecutó, no lo que se cuenta",
    )
    s_evid.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_evid.add_argument("--dia", default=None, help="Día a revisar (YYYY-MM-DD; por defecto, hoy)")
    s_evid.add_argument("--limite", type=int, default=20, help="Máximo de ejecuciones a listar")
    s_evid.add_argument("--json", action="store_true", help="Salida JSON estructurada")

    s_scan = sub.add_parser("scan", help="Escanea proyecto y genera eventos")
    s_scan.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_scan.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_scan.add_argument("--quiet", action="store_true", help="Modo silencioso sin mensajes de salida")

    s_hook = sub.add_parser("hook", help="Git hooks y receptor de lecturas (REG-INI-006)")
    s_hook.add_argument(
        "action",
        nargs="?",
        choices=["install", "uninstall", "lectura"],
        default="install",
        help="Acción: install, uninstall o lectura (receptor de PreToolUse)",
    )
    s_hook.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_hook.add_argument("--force", action="store_true", help="Sobrescribir hooks existentes")
    s_hook.add_argument(
        "--instalar",
        action="store_true",
        help="Con `lectura`: añade el hook a .claude/settings.json sin pisar lo existente",
    )
    s_hook.add_argument("--ruta", default="", help="Con `lectura`: ruta leída (si no viene por stdin)")
    s_hook.add_argument("--origen", default="hook", help="Con `lectura`: harness que la reporta")
    s_hook.add_argument("--quiet", action="store_true", help="Con `lectura`: no imprime nada")

    s_sync = sub.add_parser("sync", help="Sync incremental (use --migrate para migración)")
    s_sync.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_sync.add_argument("--migrate", action="store_true", help="Migrar a nueva versión")
    s_sync.add_argument(
        "--mode",
        choices=["consolidated", "raw", "hierarchical"],
        default="hierarchical",
        help="Modo de generación del vault",
    )
    s_sync.add_argument("--raw", action="store_true", help="Alias para --mode raw")
    s_sync.add_argument("--clean", action="store_true", help="Eliminar contenido previo de vault/")

    s_check = sub.add_parser("check", help="Verifica readiness (0-100)")
    s_check.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_check.add_argument("--json", action="store_true", help="Salida JSON")

    s_git = sub.add_parser("import-git", help="Importa historial de commits")
    s_git.add_argument("target", nargs="?", default=".", help="Ruta del repositorio")
    s_git.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_git.add_argument("--limit", type=int, default=50, help="Máximo de commits")

    s_ingest = sub.add_parser(
        "ingest",
        help="Ingiere documentos (MD/TXT/PDF) al mapa, o captura fuentes al mundo conocimiento (--url/--youtube)",
    )
    s_ingest.add_argument("target", nargs="?", default=".", help="Archivo o directorio de documentos a ingerir")
    s_ingest.add_argument("--url", default="", help="Captura un artículo web al mundo conocimiento (Web Clipper)")
    s_ingest.add_argument("--youtube", default="", help="Captura la transcripción de un video de YouTube (yt-dlp)")
    s_ingest.add_argument("--video", default="", help="Captura la transcripción de un video (yt-dlp; cualquier sitio soportado)")
    s_ingest.add_argument("--titulo", default="", help="Título de la captura (opcional)")
    s_ingest.add_argument("--destino", choices=["inbox", "wiki"], default="inbox", help="Dónde capturar: inbox (defecto) o wiki")
    s_ingest.add_argument("--entidades", default="", help="Conceptos wiki separados por coma (solo con --destino wiki)")
    s_ingest.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_ingest.add_argument(
        "--mode",
        choices=["consolidated", "raw", "hierarchical"],
        default="hierarchical",
        help="Modo de generación del vault",
    )
    s_ingest.add_argument("--raw", action="store_true", help="Alias para --mode raw")
    s_ingest.add_argument("--brief", action="store_true", help="Regenerar brief tras ingerir")
    s_ingest.add_argument("--quiet", action="store_true", help="Modo silencioso")
    s_ingest.add_argument(
        "--confirmar",
        action="store_true",
        help="Confirma una tarea cara: sin esta bandera ingest se detiene (REG-LIM-004)",
    )

    s_sessions = sub.add_parser("import-sessions", help="Importa sesiones de Hermes")
    s_sessions.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_sessions.add_argument("--db", default=None, help="Ruta a sessions.db")
    s_sessions.add_argument("--limit", type=int, default=5, help="Máximo de sesiones")

    s_chat = sub.add_parser("import-chat", help="Importa chats externos")
    s_chat.add_argument("file", help="Ruta al archivo de chat")
    s_chat.add_argument("--project", default="Repo", help="Nombre del proyecto")

    s_weekly = sub.add_parser("weekly", help="Genera reporte semanal")
    s_weekly.add_argument("--days", type=int, default=7, help="Días a reportar")

    s_brief = sub.add_parser("brief", help="Genera brief para agentes de IA")
    s_brief.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_brief.add_argument(
        "--min", action="store_true",
        help="Generar solo la capa mínima (CONTEXT.min.md, ~600 tk) en vez del completo",
    )

    s_search = sub.add_parser(
        "search", help="Busca pasajes en la memoria del proyecto (nodos + notas) con citas"
    )
    s_search.add_argument("consulta", help="Términos a buscar (ej. \"topologia del vault\")")
    s_search.add_argument("--limite", type=int, default=5, help="Máximo de pasajes (default: 5)")
    s_search.add_argument(
        "--no-semantico", action="store_true",
        help="Forzar solo BM25 (sin embeddings, aunque sentence-transformers esté instalado)",
    )
    s_search.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    s_search.add_argument("--target", default=".", help="Ruta del proyecto")

    s_antigravity = sub.add_parser("import-antigravity", help="Importa chats de Antigravity IDE")
    s_antigravity.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_antigravity.add_argument("--limit", type=int, default=5, help="Máximo de conversaciones")

    sub.add_parser("update", help="Actualiza ContextMap a la última versión")

    s_doctor = sub.add_parser("doctor", help="Diagnóstico y auto-reparación (Self-Healing) del proyecto")
    s_doctor.add_argument("target", nargs="?", default=".", help="Ruta del proyecto a diagnosticar")
    s_doctor.add_argument("--fix", action="store_true", help="Auto-reparar anomalías e inconsistencias encontradas")
    s_doctor.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    s_doctor.add_argument(
        "--strict", action="store_true",
        help="Sale con código 1 si hay algún FAIL (útil en CI/arranque de sesión)",
    )
    s_doctor.add_argument(
        "--strict-warn", action="store_true", dest="strict_warn",
        help="Sale con código 1 también ante cualquier WARN (reglas fijas de estabilidad)",
    )
    s_doctor.add_argument(
        "--confirmar", action="store_true",
        help="El dueño autorizó reparar archivos (necesario junto a --fix; REG-SAL-003)",
    )
    s_doctor.add_argument(
        "--sizes", action="store_true",
        help="Mostrar el desglose de peso de .context-map (y avisar si excede el tope)",
    )

    s_reglas = sub.add_parser(
        "reglas",
        help="Lista el catálogo de reglas fijas del proyecto (y cuáles se incumplen)",
    )
    s_reglas.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_reglas.add_argument(
        "--categoria", default="",
        help="Filtrar por categoría (REG-VLT, VLT, REG-ETQ, ...)",
    )
    s_reglas.add_argument(
        "--prioridad", default="",
        help="Filtrar por prioridad: critica | alta | media",
    )
    s_reglas.add_argument(
        "--verificar", action="store_true",
        help="Cruzar cada regla con el doctor y salir con código 1 si hay incumplidas",
    )
    s_reglas.add_argument("--json", action="store_true", help="Salida JSON estructurada")

    s_watch = sub.add_parser("watch", help="Daemon escuchador en segundo plano para sincronización continua")
    s_watch.add_argument("target", nargs="?", default=".", help="Ruta del proyecto a monitorear")
    s_watch.add_argument("--debounce-ms", type=int, default=500, help="Tiempo en ms a esperar tras modificaciones (default: 500)")
    s_watch.add_argument("--min-interval-s", type=int, default=60, dest="min_interval_s",
                         help="Segundos mínimos entre dos refrescos consecutivos (default: 60)")

    s_hist = sub.add_parser(
        "history", help="Inspecciona y poda el historial de snapshots (maps/HISTORY)"
    )
    s_hist.add_argument("action", nargs="?", choices=["list", "prune"], default="list",
                        help="Acción: list (por defecto) o prune")
    s_hist.add_argument("--target", default=".", help="Ruta del proyecto")
    s_hist.add_argument("--keep", type=int, default=None,
                        help="Snapshots recientes a conservar (default: CTXMAP_SNAPSHOT_KEEP o 20)")
    s_hist.add_argument("--keep-days", type=int, default=None, dest="keep_days",
                        help="Días a conservar, uno por día (default: CTXMAP_SNAPSHOT_KEEP_DAYS o 7)")
    s_hist.add_argument("--delete", action="store_true",
                        help="Borrar los sobrantes en vez de archivarlos en maps/archive/*.tar.gz")
    s_hist.add_argument("--dry-run", action="store_true", dest="dry_run",
                        help="Solo informa de lo que se podaría, sin tocar el disco")
    s_hist.add_argument("--json", action="store_true", help="Salida JSON")

    s_export = sub.add_parser(
        "export",
        help="Exporta el contexto en formato portable (XML/JSON/Markdown) para chats web de LLMs",
    )
    s_export.add_argument("target", nargs="?", default=".", help="Ruta del proyecto")
    s_export.add_argument(
        "--format",
        choices=["xml", "json", "markdown"],
        default="xml",
        help="Formato de salida ('xml', 'json', 'markdown')",
    )
    s_export.add_argument("--output", default=None, help="Ruta del archivo de salida (por defecto: contextmap_export.xml)")
    s_export.add_argument("--brief-only", action="store_true", help="Exportar únicamente el brief ejecutivo")
    s_export.add_argument(
        "--model",
        default="gpt-4o",
        help="Modelo de destino para estimación de tokens (gpt-4o, claude-3-5-sonnet, gemini-1.5-pro)",
    )

    s_adapt = sub.add_parser("adapt", help="Detecta stack/IDE y genera reglas agénticas adaptadas")
    s_adapt.add_argument("target", nargs="?", default=".", help="Ruta del proyecto a analizar")
    s_adapt.add_argument("--project", default="Repo", help="Nombre del proyecto")
    s_adapt.add_argument("--overwrite", action="store_true", help="Sobrescribir reglas existentes")
    s_adapt.add_argument("--merge", action="store_true", help="Fusionar: anexa/actualiza bloque ContextMap preservando reglas del usuario")
    s_adapt.add_argument("--revisar", action="store_true", help="Solo revisar/poner al día las reglas propias de ContextMap (idempotente; no toca AGENTS.md ni .hermes/)")
    s_adapt.add_argument("--quiet", action="store_true", help="Sin salida (para hooks/arranque)")
    s_adapt.add_argument(
        "--confirmar", action="store_true",
        help="El dueño autorizó reescribir AGENTS.md/CLAUDE.md (REG-EJE-004). Sin esto adapt anuncia qué tocaría y se detiene con código 2; `--revisar` no lo necesita",
    )

    s_secret = sub.add_parser(
        "secret",
        help="Baúl de secretos cifrados (AES-256-GCM + frase maestra; por proyecto o global)",
    )
    sp_secret = s_secret.add_subparsers(dest="secret_cmd", help="Acciones del baúl")

    s_secret_init = sp_secret.add_parser("init", help="Crear el baúl (frase maestra)")
    s_secret_init.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_init.add_argument("--global", dest="global_", action="store_true", help="Baúl global (~/.context-map/secure)")

    s_secret_set = sp_secret.add_parser("set", help="Guardar/cifrar un secreto (el valor no se muestra)")
    s_secret_set.add_argument("ident", help="Nombre único del secreto")
    s_secret_set.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_set.add_argument("--global", dest="global_", action="store_true", help="Baúl global")
    s_secret_set.add_argument("--nota", default="", help="Descripción breve (se guarda en claro)")

    s_secret_list = sp_secret.add_parser("list", help="Listar secretos (solo nombres/metadatos)")
    s_secret_list.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_list.add_argument("--global", dest="global_", action="store_true", help="Baúl global")
    s_secret_list.add_argument("--json", action="store_true", help="Salida JSON (nombres/metadatos)")

    s_secret_get = sp_secret.add_parser("get", help="Mostrar un valor EN TU TERMINAL")
    s_secret_get.add_argument("ident", help="Nombre del secreto")
    s_secret_get.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_get.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_secret_rm = sp_secret.add_parser("rm", help="Eliminar un secreto")
    s_secret_rm.add_argument("ident", help="Nombre del secreto")
    s_secret_rm.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_rm.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_secret_backup = sp_secret.add_parser("backup", help="Respaldar el baúl cifrado a otra ruta")
    s_secret_backup.add_argument("destino", help="Archivo destino (pendrive, nube…)")
    s_secret_backup.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_backup.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_secret_where = sp_secret.add_parser("where", help="Mostrar la ruta del baúl")
    s_secret_where.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_where.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_secret_exec = sp_secret.add_parser("exec", help="Ejecutar un comando con secretos inyectados (salida saneada)")
    s_secret_exec.add_argument("comando", help="Comando a ejecutar (shell)")
    s_secret_exec.add_argument("--ids", required=True, help="Ids de secretos separados por coma")
    s_secret_exec.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_exec.add_argument("--global", dest="global_", action="store_true", help="Baúl global")
    s_secret_exec.add_argument("--autorizado", action="store_true", help="Autorizar este uso (o CTXMAP_SECRET_AUTORIZA=1)")
    s_secret_exec.add_argument("--token", default=None, help="Token de aprobación de un solo uso (ctxmap secret approve)")
    s_secret_exec.add_argument("--timeout", type=int, default=60, help="Segundos máximos (default 60)")

    s_secret_receta = sp_secret.add_parser("receta", help="Ejecutar una receta aprobada (.cmd/.sh) con secretos")
    s_secret_receta.add_argument("nombre", help="Nombre de la receta (recetas/<nombre>.cmd|.sh)")
    s_secret_receta.add_argument("--ids", default="", help="Ids de secretos separados por coma")
    s_secret_receta.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_receta.add_argument("--global", dest="global_", action="store_true", help="Baúl global")
    s_secret_receta.add_argument("--autorizado", action="store_true", help="Autorizar este uso (o CTXMAP_SECRET_AUTORIZA=1)")
    s_secret_receta.add_argument("--token", default=None, help="Token de aprobación de un solo uso (ctxmap secret approve)")
    s_secret_receta.add_argument("--timeout", type=int, default=120, help="Segundos máximos (default 120)")
    s_secret_receta.add_argument("rest", nargs="*", help="Argumentos para la receta")

    s_secret_audit = sp_secret.add_parser("audit", help="Ver el registro de auditoría (nunca valores)")
    s_secret_audit.add_argument("--n", type=int, default=20, help="Líneas a mostrar (default 20)")
    s_secret_audit.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_audit.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_secret_restore = sp_secret.add_parser("restore", help="Restaurar el baúl desde un respaldo cifrado (otro PC/pendrive)")
    s_secret_restore.add_argument("origen", help="Archivo respaldado (vault.json o backup)")
    s_secret_restore.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_restore.add_argument("--global", dest="global_", action="store_true", help="Baúl global")
    s_secret_restore.add_argument("--overwrite", action="store_true", help="Reemplazar un baúl existente")
    s_secret_restore.add_argument("--verificar", action="store_true", help="Comprobar la frase maestra antes de instalar")

    s_secret_approve = sp_secret.add_parser("approve", help="Genera un token de aprobación de un solo uso")
    s_secret_approve.add_argument("--ids", required=True, help="Ids de secretos separados por coma")
    s_secret_approve.add_argument("--ttl", type=int, default=300, help="Segundos de validez (default 300)")
    s_secret_approve.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_approve.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_secret_rekey = sp_secret.add_parser("rekey", help="Re-cifra el baúl con una nueva frase maestra")
    s_secret_rekey.add_argument("--target", default=".", help="Proyecto (default: .)")
    s_secret_rekey.add_argument("--global", dest="global_", action="store_true", help="Baúl global")

    s_personal = sub.add_parser(
        "personal",
        help="Base de datos personal consolidada (SQLite + FTS5, transportable en F:/pendrive)",
    )
    sp = s_personal.add_subparsers(dest="personal_cmd", help="Acciones personales")

    sp_sync = sp.add_parser("sync", help="Consolida proyectos en la BD personal")
    sp_sync.add_argument("target", nargs="?", default=".", help="Ruta del proyecto a consolidar")
    sp_sync.add_argument("--todos", action="store_true", help="Consolidar todos los proyectos con .context-map en ~/Proyectos, ~/Documents y ~/Desktop")
    sp_sync.add_argument("--db", default=None, help="Ruta a la BD personal (default: F: o ~/.context-map/personal)")
    sp_sync.add_argument("--rutas", default="", help="Rutas adicionales separadas por ';' para --todos (ej. 'H:\\Mi unidad\\Desarrollo y Proyectos;D:\\proyectos')")

    sp_add = sp.add_parser("add", help="Registra una lección o decisión al vuelo")
    sp_add.add_argument("texto", help="Texto de la lección o decisión")
    sp_add.add_argument("--tipo", choices=["leccion", "decision"], default="leccion", help="Tipo de registro")
    sp_add.add_argument("--proyecto", default=None, help="Proyecto asociado")
    sp_add.add_argument("--contexto", default="", help="Contexto / cómo se resolvió")
    sp_add.add_argument("--tags", default="", help="Etiquetas separadas por coma")
    sp_add.add_argument("--db", default=None, help="Ruta a la BD personal")

    sp_query = sp.add_parser("query", help="Busca con full-text (FTS5) en la BD personal")
    sp_query.add_argument("consulta", help="Términos de búsqueda (sintaxis FTS5)")
    sp_query.add_argument("--proyecto", default=None, help="Filtrar por proyecto")
    sp_query.add_argument("--limite", type=int, default=10, help="Máximo de resultados (default: 10)")
    sp_query.add_argument("--db", default=None, help="Ruta a la BD personal")
    sp_query.add_argument("--json", action="store_true", help="Salida JSON estructurada (para uso programático/agentes)")

    sp_export = sp.add_parser("export", help="Genera un vault personal Obsidian desde la BD")
    sp_export.add_argument("--destino", default=None, help="Carpeta destino del vault personal (default: ~/.context-map/vault-Personal)")
    sp_export.add_argument("--db", default=None, help="Ruta a la BD personal")

    sp_backup = sp.add_parser("backup", help="Copia la BD personal a un pendrive/disco externo")
    sp_backup.add_argument("--destino", required=True, help="Ruta destino (ej. /run/media/usb/personal.db)")
    sp_backup.add_argument("--db", default=None, help="Ruta a la BD personal (default: la activa)")

    sp_panorama = sp.add_parser("panorama", help="Tablero general de actividad multi-proyecto y semáforos")
    sp_panorama.add_argument("--dias", type=int, default=14, help="Días hacia atrás para el análisis (default: 14)")
    sp_panorama.add_argument("--proyecto", default=None, help="Filtrar por nombre de proyecto")
    sp_panorama.add_argument("--solo-sesiones", action="store_true", help="Mostrar únicamente sesiones interactivas")
    sp_panorama.add_argument("--json", action="store_true", help="Salida JSON estructurada para consumo de agentes")
    sp_panorama.add_argument("--db", default=None, help="Ruta a la BD personal")

    sp_timeline = sp.add_parser("timeline", help="Línea temporal agregada de sesiones y eventos con fecha")
    sp_timeline.add_argument("--dias", type=int, default=30, help="Días hacia atrás a incluir (default: 30)")
    sp_timeline.add_argument("--proyecto", default=None, help="Filtrar por nombre de proyecto")
    sp_timeline.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sp_timeline.add_argument("--db", default=None, help="Ruta a la BD personal")

    sp_repair = sp.add_parser("repair", help="Saneamiento, desduplicación e higiene de la BD personal")
    sp_repair.add_argument("--dry-run", action="store_true", help="Simulación sin modificar datos")
    sp_repair.add_argument("--all", action="store_true", help="Ejecutar todas las acciones de saneamiento")
    sp_repair.add_argument("--merge-duplicados", action="store_true", help="Fusionar proyectos duplicados por nombre")
    sp_repair.add_argument("--fill-ruta", action="store_true", help="Autocompletar rutas de proyectos descubiertas en disco")
    sp_repair.add_argument("--drop-vacios", action="store_true", help="Eliminar proyectos sin contenido")
    sp_repair.add_argument("--purge-ruido", action="store_true", help="Eliminar eventos de ruido (TODOs falsos, .vercel, desktop.ini)")
    sp_repair.add_argument("--vacuum", action="store_true", help="Reconstruir índices FTS5 y ejecutar VACUUM")
    sp_repair.add_argument("--rutas", default="", help="Rutas adicionales para búsqueda de proyectos")
    sp_repair.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sp_repair.add_argument("--db", default=None, help="Ruta a la BD personal")

    p_pack = sub.add_parser("pack", help="Empaqueta el contexto en un archivo comprimido .ctxpack portátil")
    p_pack.add_argument("target", nargs="?", default=".", help="Ruta del proyecto (default: .)")
    p_pack.add_argument("--output", "-o", default=None, help="Ruta del archivo de salida .ctxpack")

    p_unpack = sub.add_parser("unpack", help="Desempaqueta un archivo .ctxpack y restaura el contexto")
    p_unpack.add_argument("archive", help="Ruta del archivo .ctxpack")
    p_unpack.add_argument("target", nargs="?", default=".", help="Directorio destino para la restauración (default: .)")

    s_inbox = sub.add_parser(
        "inbox",
        help="Captura PKM (Second Brain) y clasificación en 90-CONOCIMIENTO/00-INBOX",
    )
    si = s_inbox.add_subparsers(dest="inbox_cmd", help="Acciones del inbox")

    si_add = si.add_parser("add", help="Crea una nota cruda en el inbox")
    si_add.add_argument(
        "texto", nargs="?", default="",
        help="Texto de la nota (usa '-' para leer de stdin, o --clipboard)",
    )
    si_add.add_argument("--stdin", action="store_true", help="Leer el texto de la entrada estándar (bookmarklet/pipe)")
    si_add.add_argument(
        "--clipboard", action="store_true",
        help="Leer el texto del portapapeles del sistema (Web Clipper)",
    )
    si_add.add_argument("--title", default=None, help="Título de la nota")
    si_add.add_argument("--tags", default="", help="Etiquetas separadas por coma")
    si_add.add_argument("--source", default="", help="Origen (URL, archivo, conversación)")
    si_add.add_argument("--target", default=".", help="Ruta del proyecto")

    si_list = si.add_parser("list", help="Lista las notas pendientes del inbox")
    si_list.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    si_list.add_argument("--target", default=".", help="Ruta del proyecto")

    si_move = si.add_parser("move", help="Mueve una nota del inbox a PARA")
    si_move.add_argument("nota", help="Nombre o ruta de la nota")
    si_move.add_argument("destino", choices=list(DESTINOS), help="Categoría destino")
    si_move.add_argument("--target", default=".", help="Ruta del proyecto")

    si_purge = si.add_parser("purge", help="Clasifica y vacía el inbox (heurística PARA)")
    si_purge.add_argument("--dry-run", action="store_true", help="Simular sin mover archivos")
    si_purge.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    si_purge.add_argument("--target", default=".", help="Ruta del proyecto")

    si_clip = si.add_parser(
        "bookmarklet", help="Web Clipper: imprime el bookmarklet (y su HTML arrastrable)"
    )
    si_clip.add_argument(
        "--html", action="store_true",
        help="Generar el HTML con el enlace arrastrable (default: .context-map/clip-bookmarklet.html)",
    )
    si_clip.add_argument("--ruta", default="", help="Ruta del HTML a generar")
    si_clip.add_argument("--json", action="store_true", help="Salida JSON estructurada")

    s_wiki = sub.add_parser(
        "wiki",
        help="LLM Wiki (patrón Karpathy) del mundo conocimiento: resúmenes, entidades y lint",
    )
    sw = s_wiki.add_subparsers(dest="wiki_cmd", help="Acciones de la wiki")

    sw_ingest = sw.add_parser("ingest", help="Ingesta una fuente: página de resumen + índices + entry log + entidades")
    sw_ingest.add_argument("archivo", help="Archivo .md/.txt con el contenido del resumen")
    sw_ingest.add_argument("--titulo", default="", help="Título de la página (default: primera línea del archivo)")
    sw_ingest.add_argument("--fuente", default="", help="Origen (URL, video, PDF, conversación)")
    sw_ingest.add_argument("--entidades", default="", help="Conceptos separados por coma a crear/actualizar")
    sw_ingest.add_argument("--target", default=".", help="Ruta del proyecto")

    sw_query = sw.add_parser("query", help="Busca páginas relevantes CON CITAS")
    sw_query.add_argument("pregunta", help="Texto de la consulta")
    sw_query.add_argument("--limite", type=int, default=5, help="Máximo de resultados (default: 5)")
    sw_query.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sw_query.add_argument("--target", default=".", help="Ruta del proyecto")

    sw_ask = sw.add_parser("ask", help="Responde de forma extractiva con citas (sin LLM, local)")
    sw_ask.add_argument("pregunta", help="Pregunta a responder")
    sw_ask.add_argument("--limite", type=int, default=5, help="Máximo de fuentes (default: 5)")
    sw_ask.add_argument(
        "--llm", action="store_true",
        help="Mejorar la respuesta con LLM (requiere CTXMAP_LLM_API_KEY)",
    )
    sw_ask.add_argument("--no-llm", action="store_true", help="Forzar la síntesis extractiva local")
    sw_ask.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sw_ask.add_argument("--target", default=".", help="Ruta del proyecto")

    sw_llm = sw.add_parser("llm", help="Estado del LLM opcional de síntesis (env vars)")
    sw_llm.add_argument("--probar", action="store_true", help="Hacer una llamada mínima de prueba (usa red)")
    sw_llm.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sw_llm.add_argument("--target", default=".", help="Ruta del proyecto")

    sw_moc = sw.add_parser("moc", help="Regenera el MOC (mapa de contenido) de la wiki")
    sw_moc.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sw_moc.add_argument("--target", default=".", help="Ruta del proyecto")

    sw_lint = sw.add_parser("lint", help="Audita la salud de la wiki (enlaces, huérfanas, conceptos sin página)")
    sw_lint.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sw_lint.add_argument("--target", default=".", help="Ruta del proyecto")

    sw_emb = sw.add_parser(
        "embeddings",
        help="Estado/construcción del índice semántico opcional (sentence-transformers)",
    )
    sw_emb.add_argument(
        "--rebuild", action="store_true",
        help="Ignora la caché, carga el modelo y reconstruye el índice (usa red la 1ª vez)",
    )
    sw_emb.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    sw_emb.add_argument("--target", default=".", help="Ruta del proyecto")

    s_review = sub.add_parser(
        "review", help="Repaso espaciado (SM-2) de la wiki del mundo conocimiento"
    )
    srv = s_review.add_subparsers(dest="review_cmd", help="Acciones del repaso")

    srv_due = srv.add_parser("due", help="Páginas de la wiki para repasar hoy")
    srv_due.add_argument("--limite", type=int, default=20, help="Máximo de páginas (default: 20)")
    srv_due.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    srv_due.add_argument("--target", default=".", help="Ruta del proyecto")

    srv_grade = srv.add_parser("grade", help="Califica una página (0-5) y reprograma su repaso")
    srv_grade.add_argument("pagina", help="Título de la página o wikilink")
    srv_grade.add_argument("calidad", type=int, help="Calificación 0-5 (>=3 es acierto)")
    srv_grade.add_argument("--json", action="store_true", help="Salida JSON estructurada")
    srv_grade.add_argument("--target", default=".", help="Ruta del proyecto")

    return p
