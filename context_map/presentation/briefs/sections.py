"""Submódulo de construcción de secciones Markdown para el brief de contexto."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from context_map.core.models import Node
from context_map.presentation.briefs.extractors import vault_nombre


def header(project_name: str) -> str:
    """Encabezado determinista del brief optimizado para LLM Prompt Caching.

    Mantiene un prefijo estático sin marcas temporales volátiles al inicio,
    maximizando la tasa de acierto de caché de prefijos (Cache Hits) en
    Claude 3.7, Gemini 2.5 y GPT-4o.
    """
    return f"""# {project_name} — Brief para Agentes

> **LEE esto ANTES de trabajar.** Este brief y el vault son la memoria viva del
> proyecto: qué es, por qué existe, qué cumple, qué está pendiente y qué riesgos tiene.
"""



def que_es_y_por_que_existe(project_name: str, proposito: str) -> str:
    """Sección de identidad: qué es el proyecto, por qué existe y qué cumple."""
    if proposito:
        descripcion = f"**{project_name}**: {proposito}"
    else:
        descripcion = (
            f"**{project_name}**: consulta `README.md` y el vault "
            f"`.context-map/{vault_nombre(project_name)}/1.0-PROPOSITO/` "
            "para conocer su identidad y propósito."
        )

    return f"""## ¿Qué es y por qué existe?

{descripcion}

Antes de tocar código, pregúntate y responde con el contexto del vault
(`1.0-PROPOSITO/1.1-Mapa-Mental-Narrativo.md` y `1.3-Proposito.md`):

- **¿Por qué existe este proyecto?** — qué problema resuelve.
- **¿Para qué sirve?** — qué valor entrega a quien lo usa.
- **¿Qué cumple?** — qué promesas y objetivos debe respetar (no romper).
- **¿Para quién es?** — usuarios y stakeholders (completar con la historia).
- **¿Qué NO es?** — límites y fuera de alcance (lo que el proyecto NO hace).
- **¿Qué NO tocar?** — reglas inamovibles del proyecto.

> Si una casilla está "pendiente de contexto", complétala con la historia real
> (conversaciones, README, decisiones) en una nota protegida de
> `7.0-MANUAL/` (p. ej. `GOBIERNO.md`) — el build jamás la borra y el agente
> la lee en cada actualización.

"""


def resumen_ejecutivo(name: str, stats: dict[str, Any], score: int, version: str = "") -> str:
    """Resumen ejecutivo principal."""
    total = stats["total"]
    tipos = ", ".join(f"{k}: {v}" for k, v in stats["por_tipo"].items())
    version_line = f"\n**Versión**: {version}" if version else ""

    return f"""## Resumen Ejecutivo

**Proyecto**: {name}
**Nodos totales**: {total}
**Distribución**: {tipos}
**Readiness**: {score}/100{version_line}
"""


def estado_proyecto(stats: dict[str, Any]) -> str:
    """Sección de estado detallado del proyecto."""
    return f"""## Estado del Proyecto

- **Ideas**: {stats["por_tipo"].get("IDEA", 0)} (features, conceptos)
- **Bases**: {stats["por_tipo"].get("BASE", 0)} (fundamentos)
- **Riesgos**: {stats["por_tipo"].get("RIESGO", 0)} (problemas potenciales)
- **Cambios**: {stats["por_tipo"].get("CAMBIO", 0)} (modificaciones)
- **Pendientes**: {stats["por_tipo"].get("FUTURO", 0)} (tareas por hacer)
- **Correcciones**: {stats["por_tipo"].get("CORRECCION", 0)} (bugs/fixes)
"""


def eficiencia_tokenizacion(brief_text_parcial: str, invariant_tokens: int = 0) -> str:
    """Sección de métricas de eficiencia de tokenización y Prompt Caching.

    Args:
        brief_text_parcial (str): Texto acumulado del brief para conteo de tokens.
        invariant_tokens (int): Tokens del prefijo estático invariante (congelado para caché).

    Returns:
        str: Sección en formato Markdown con estadísticas de tokens y caché.
    """
    from context_map.core.tokenization import TokenCounter
    c = TokenCounter()
    tokens = c.count_tokens(brief_text_parcial)
    linea_caching = ""
    if invariant_tokens > 0:
        linea_caching = f"\n- **Prefijo Invariante (Prompt Cache)**: `{invariant_tokens}` tokens deterministas (alta tasa de Cache Hit en Claude 3.7 / Gemini 2.5)."

    return f"""## 🧮 Eficiencia de Contexto & Presupuesto de Tokens

- **Brief Principal (`CONTEXT.md`)**: `{tokens}` tokens{linea_caching}
- **Optimización de Ventana**: **>99% de ahorro de tokens** (carga inmediata del mapa narrativo vs. inspección masiva de código).
"""


def aviso_frescura(frescura: str) -> str:
    """Sección que avisa si el contexto está desactualizado (o confirma que está al día)."""
    if not frescura:
        return "## Estado del Contexto\n\n✅ Contexto al día (último build).\n"
    return f"## Estado del Contexto\n\n⚠️ **{frescura}**\n"


#: Cuántos riesgos distintos caben en el brief (el resto vive en el vault).
LIMITE_RIESGOS = 5

#: Longitud máxima de un título y de su resumen.
MAX_TITULO_RIESGO = 80
MAX_RESUMEN_RIESGO = 120


def _recortar_por_palabra(texto: str, limite: int) -> str:
    """Recorta sin partir palabras: ``…standardize.py, con`` no dice nada.

    Args:
        texto (str): Texto a recortar.
        limite (int): Longitud máxima.

    Returns:
        str: El texto, o su corte en frontera de palabra con ``…``.
    """
    if len(texto) <= limite:
        return texto
    corte = texto[:limite].rsplit(" ", 1)[0].rstrip(" ,;:.-")
    return f"{corte}…" if corte else f"{texto[:limite]}…"


def _familia_de_riesgo(titulo: str) -> str:
    """Clase del riesgo: lo que va antes de los dos puntos.

    Los riesgos automáticos se llaman ``Archivos de alta complejidad: <archivo>``.
    Sin agrupar, cinco archivos distintos ocupan las cinco líneas del brief con el
    mismo diagnóstico y el lector no ve un problema: ve ruido repetido.

    Args:
        titulo (str): Título del riesgo.

    Returns:
        str: La familia, o el título completo si no tiene prefijo.
    """
    return titulo.split(":", 1)[0].strip() if ":" in titulo else titulo.strip()


def riesgos_criticos(nodes: list[Node]) -> str:
    """Sección de riesgos identificados, agrupados por familia."""
    from context_map.presentation.vault.consolidated.secciones_riesgos import (
        _es_riesgo_real,
    )

    riesgos = [n for n in nodes if n.type == "RIESGO" and _es_riesgo_real(n)]

    if not riesgos:
        return "## Riesgos Críticos\n\nNo hay riesgos identificados. ✅"

    familias: dict[str, list[Node]] = {}
    for riesgo in riesgos:
        familias.setdefault(_familia_de_riesgo(riesgo.title), []).append(riesgo)

    lines = ["## Riesgos Críticos\n"]
    for familia, grupo in list(familias.items())[:LIMITE_RIESGOS]:
        if len(grupo) == 1:
            titulo = _recortar_por_palabra(grupo[0].title.strip(), MAX_TITULO_RIESGO)
            lines.append(f"- ⚠️ **{titulo}**")
        else:
            clase = _recortar_por_palabra(familia, MAX_TITULO_RIESGO)
            lines.append(f"- ⚠️ **{clase}** · {len(grupo)} zona(s)")
        resumen = (grupo[0].summary or "").strip()
        if resumen and resumen != familia and not resumen.startswith(familia[:60]):
            lines.append(f"  {_recortar_por_palabra(resumen, MAX_RESUMEN_RIESGO)}")
    return "\n".join(lines)


def tareas_pendientes(nodes: list[Node], pendientes_manuales: list[str] | None = None) -> str:
    """Sección de tareas y elementos futuros."""
    futuros = [n for n in nodes if n.type == "FUTURO"]
    from context_map.presentation.vault.consolidated.secciones_backlog import _es_todo_codigo

    futuros = [n for n in futuros if not _es_todo_codigo(n)]
    manuales = pendientes_manuales or []

    if not futuros and not manuales:
        return "## Tareas Pendientes\n\nNo hay tareas pendientes. ✅"

    lines = ["## Tareas Pendientes\n"]

    if manuales:
        lines.append("### 📋 Pendientes del proyecto (backlog manual)")
        lines.append("")
        for titulo in manuales:
            lines.append(f"- {titulo}")
        lines.append("")
        lines.append("> Fuente: `7.0-MANUAL/BACKLOG.md` (pendientes conversados, con criterios de listo).")
        lines.append("")

    if futuros:
        lines.append("### 🔧 TODOs del código (deuda técnica)")
        lines.append("")
        for f in futuros[:5]:
            lines.append(f"- 📝 **{f.title[:80]}**")
            if f.summary and f.summary != f.title:
                lines.append(f"  {f.summary[:120]}")
    return "\n".join(lines)


def como_trabajar_aqui(project_name: str) -> str:
    """Sección de instrucciones para que el agente use y mantenga vivo el contexto."""
    vault = f".context-map/{vault_nombre(project_name)}"

    return f"""## Cómo trabajar aquí — dale vida al contexto

Este proyecto se gobierna por su contexto. El agente DEBE:

1. **Leer este brief** y explorar el vault (`{vault}/`): propósito (1.0),
   ideas (2.0), riesgos (4.0) y backlog (5.0).
2. **Revisar los riesgos** antes de hacer cambios y **ejecutar los tests** antes de cada commit.
3. **Inspeccionar el código real** — no suponer rutas ni lógica.
4. **Importar la historia del proyecto** (chats y conversaciones con el usuario).
5. **Mantener vivo el contexto**: después de implementar, actualizar el mapa
   (`ctxmap refresh .`) y **verificar el resultado** — el script propone, el
   agente dispone: si quedaron títulos crudos, métricas en este brief, plantillas
   vacías o notas sin alma, corregirlas (notas con alma en `7.0-MANUAL/`).
   El contexto que no se actualiza muere y el siguiente agente queda ciego.

> Comandos exactos, criterios de verificación y metodología para escribir notas
> con alma: `.context-map/contextmap-skill.md`
"""


def comandos_utiles() -> str:
    """Sección de comandos esenciales del CLI (solo la referencia; detalle en la skill)."""
    return """## Comandos Útiles

```bash
# Actualizar el contexto en 1 paso (scan + build preservando manuales + check)
ctxmap refresh .
```

> Lista completa de comandos y metodología de escritura: `.context-map/contextmap-skill.md`
"""


def conocimiento_relevante(panorama: dict[str, Any] | None = None) -> str:
    """Sección del Second Brain: páginas de la wiki relevantes para el agente.

    Va en el bloque dinámico del brief (después del boundary de prompt-cache),
    de modo que el conocimiento capturado por el usuario llegue a los agentes
    sin romper el prefijo invariante.

    Args:
        panorama (dict | None): Salida de ``panorama_conocimiento``.

    Returns:
        str: Bloque Markdown con las páginas, el inbox y los comandos de consulta.
    """
    panorama = panorama or {}
    paginas = panorama.get("paginas") or []
    total = int(panorama.get("total") or 0)
    inbox = int(panorama.get("inbox") or 0)
    repasos = int(panorama.get("repasos") or 0)

    lineas = [
        "## 🧠 Conocimiento Relevante (Second Brain)",
        "",
        "> Mundo PKM independiente en `90-CONOCIMIENTO/` (notas `namespace: knowledge`).",
        "> El código y el conocimiento son islas separadas: esto es lo capturado por el usuario.",
        "",
    ]
    if paginas:
        for p in paginas:
            icono = "🔖" if p.get("tipo") == "entidad" else "📄"
            lineas.append(f"- {icono} {p.get('cita') or p.get('titulo', '')}")
        restantes = total - len(paginas)
        if restantes > 0:
            lineas.append(f"- _(+{restantes} página(s) más en la wiki)_")
    else:
        lineas.append(
            '_Sin páginas todavía. Captura con `ctxmap inbox add "<texto>"` '
            "o `ctxmap ingest --url <web>`._"
        )
    if inbox:
        lineas.extend([
            "",
            f"📥 **Inbox pendiente de clasificar**: {inbox} nota(s) → `ctxmap inbox purge`.",
        ])
    if repasos:
        lineas.extend([
            "",
            f"🔁 **Repaso pendiente (SM-2)**: {repasos} página(s) → `ctxmap review due`.",
        ])
    lineas.extend([
        "",
        '> Consulta con citas: `ctxmap wiki query "<tema>"`.',
    ])
    return "\n".join(lineas)


def footer(fecha: str = "") -> str:
    """Pie de página del archivo con trazabilidad temporal y optimización de caché."""
    ts = fecha or datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"""---

> Este brief fue generado automáticamente por ContextMap IA.
> Última compilación: {ts}
> Optimizado para Prompt Caching (Claude 3.7 Sonnet, Gemini 2.5 Pro/Flash, GPT-4o).
"""

