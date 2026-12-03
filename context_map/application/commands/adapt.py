"""Comando adapt: detecta el ecosistema del proyecto y adapta las reglas agénticas.

Analiza el stack técnico (lenguaje, framework, test runner, entrypoints)
y las herramientas agénticas presentes (VS Code, Cursor, Windsurf,
JetBrains, Claude Code, Copilot, Hermes), y genera/actualiza los archivos
de reglas correspondientes (AGENTS.md contextual, CLAUDE.md, .cursorrules,
.windsurfrules, copilot-instructions, .hermes/).
"""

from __future__ import annotations

import logging

from context_map.application.commands._coste import detener
from context_map.application.commands._helpers import project_name
from context_map.core.audit.bitacora import CODIGO_RECHAZO
from context_map.domain.ecosystem import adaptar_ecosistema, detectar_ecosistema

logger = logging.getLogger(__name__)


def do_adapt(
    target: str = ".",
    project_name: str = "Repo",
    modo: str = "respect",
    quiet: bool = False,
) -> list[str]:
    """Detecta el ecosistema y genera las reglas agénticas adaptadas.

    Función reutilizable invocable desde el CLI (``ctxmap adapt``) o desde
    otros comandos (``init``, ``build``) para auto-adaptar el proyecto.

    Args:
        target (str): Ruta del proyecto a analizar.
        project_name (str): Nombre del proyecto.
        modo (str): 'respect' | 'merge' | 'overwrite'.
        quiet (bool): Si True, no imprime el reporte de detección.

    Returns:
        list[str]: Rutas de los archivos generados/actualizados.
    """
    eco = detectar_ecosistema(target)

    if not quiet:
        print()
        print(eco.resumen_texto())
        print()

    generados = adaptar_ecosistema(
        project_name=project_name,
        eco=eco,
        target_dir=target,
        modo=modo,
    )

    if generados and not quiet:
        print("✅ Reglas agénticas generadas/actualizadas:")
        for ruta in generados:
            print(f"   + {ruta}")
        print()
        print("💡 Reglas existentes que no se sobreescribieron (usa --overwrite para forzar):")
        print("   (ver 'Reglas existentes' en el reporte de arriba)")
    elif not generados and not quiet:
        print("⚠️ No se generaron reglas nuevas (todas ya existían).")

    return generados


def _reportar_revision(revision: dict[str, list[str]], quiet: bool) -> None:
    """Imprime el resultado de la revisión idempotente (salvo en modo quiet)."""
    if quiet:
        return
    creadas = len(revision["creados"])
    actualizadas = len(revision["actualizados"])
    if creadas or actualizadas:
        print(f"🔁 Reglas puestas al día: {creadas} nueva(s), {actualizadas} actualizada(s)")
    else:
        print("✅ Reglas agénticas ya al día (sin cambios).")


def _modo_de_escritura(args) -> str:
    """Modo con el que se escribirían las reglas ('respect' | 'merge' | 'overwrite')."""
    if getattr(args, "overwrite", False):
        return "overwrite"
    if getattr(args, "merge", False):
        return "merge"
    return "respect"


def _anunciar_antes_de_escribir(target: str, proyecto: str, modo: str, quiet: bool) -> list[str]:
    """Mide lo que ``adapt`` reescribiría y lo dice antes de pedir permiso.

    ``REG-LIM-004``: la tarea cara se anuncia. Aquí el costo no son segundos,
    son **archivos del usuario** (``AGENTS.md``, ``CLAUDE.md``, ``.hermes/``…),
    así que se enumeran con un ``dry_run`` real del adaptador —sin escribir— y se
    distingue lo que se crearía, lo que se sobrescribiría y lo que se respeta.

    Args:
        target (str): Raíz del proyecto.
        proyecto (str): Nombre del proyecto.
        modo (str): Modo de escritura con el que se ejecutaría.
        quiet (bool): Si True, solo la línea de rechazo.

    Returns:
        list[str]: Rutas y verbos de lo que se tocaría (vacío si no hay nada).
    """
    from context_map.domain.ecosystem.adaptador import adaptar_ecosistema

    try:
        eco = detectar_ecosistema(target)
        previsto = adaptar_ecosistema(
            project_name=proyecto, eco=eco, target_dir=target, modo=modo, dry_run=True
        )
    except OSError as err:  # noqa: BLE001 — el anuncio no puede tumbar el rechazo
        previsto = []
        logger.warning("No se pudo medir lo que adapt reescribiría: %s", err)

    if not quiet:
        print(
            f"[coste] Tarea cara: adapt · modo {modo} · {len(previsto)} archivo(s) de reglas"
            " (REG-EJE-004, REG-SAL-003)"
        )
        for ruta in previsto:
            print(f"   · {ruta}")
    print(
        f"[coste] Falta `--confirmar`: no se ejecuta "
        f"(código {CODIGO_RECHAZO}, REG-LIM-004). "
        "`adapt --revisar` no pide permiso: solo mantiene lo generado."
    )
    return previsto


def cmd_adapt(args) -> None:
    """Detecta el ecosistema y genera/actualiza las reglas agénticas adaptadas.

    Con ``--revisar`` solo ejecuta la revisión idempotente de las reglas propias
    de ContextMap (sin tocar AGENTS.md ni `.hermes/`), ideal para hooks/arranque.

    Sin ``--revisar`` **reescribe archivos del usuario**, así que mide lo que
    tocaría, lo anuncia y se detiene si falta ``--confirmar`` (REG-LIM-004): un
    aviso ignorable no es una puerta. ``--revisar`` queda libre porque no
    reescribe nada del usuario.

    Args:
        args: Namespace con ``target``, ``--project``, ``--overwrite``, ``--merge``,
            ``--revisar``, ``--quiet`` y ``--confirmar``.

    Raises:
        SystemExit: Con :data:`CODIGO_RECHAZO` si falta ``--confirmar``.
    """
    target = getattr(args, "target", None) or "."
    proj = project_name(args)
    quiet = bool(getattr(args, "quiet", False))

    from context_map.domain.ecosystem.adaptador import revisar_reglas_agente

    if getattr(args, "revisar", False):
        _reportar_revision(revisar_reglas_agente(proj, target_dir=target), quiet)
        return

    modo = _modo_de_escritura(args)
    if not getattr(args, "confirmar", False):
        _anunciar_antes_de_escribir(target, proj, modo, quiet)
        detener()

    if not quiet:
        print(f"🔍 Analizando ecosistema de '{target}'...")

    do_adapt(target=target, project_name=proj, modo=modo, quiet=quiet)
    # Revisión idempotente: pone al día SOLO lo nuestro (si ya está, no reescribe).
    _reportar_revision(revisar_reglas_agente(proj, target_dir=target), quiet)
