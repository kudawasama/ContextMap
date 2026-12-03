"""Contrato de la puerta de ``adapt`` (``REG-LIM-004`` y ``REG-EJE-004``).

``adapt`` reescribe archivos del usuario (``AGENTS.md``, ``CLAUDE.md``,
``.hermes/``). La norma del proyecto ya decía que hay que pedir permiso, pero el
motor no lo impedía: la regla se cumplía por obediencia. Aquí se fija que ahora
es una **puerta** —se anuncia lo que se tocaría y se detiene— y que ``--revisar``,
que solo mantiene los archivos generados, sigue libre para hooks y arranque.

Se prueba con árboles reales en ``tmp_path``: lo que se comprueba es qué archivos
aparecen en disco, no lo que el comando dice que hará.
"""

from __future__ import annotations

import argparse
import os

import pytest

from context_map.application.commands import adapt as cmd_adapt
from context_map.core.audit.bitacora import CODIGO_RECHAZO
from context_map.domain.ecosystem.adaptador import adaptar_ecosistema
from context_map.domain.ecosystem.detector import detectar_ecosistema


def _args(raiz, **extra) -> argparse.Namespace:
    """Namespace con los valores que el parser daría por defecto."""
    base = {
        "target": str(raiz),
        "project": "Prob",
        "overwrite": False,
        "merge": False,
        "revisar": False,
        "quiet": False,
        "confirmar": False,
    }
    base.update(extra)
    return argparse.Namespace(**base)


def _proyecto(tmp_path) -> str:
    """Proyecto mínimo: un README basta para que el detector sepa que hay algo."""
    raiz = str(tmp_path)
    with open(os.path.join(raiz, "README.md"), "w", encoding="utf-8") as f:
        f.write("# prob\n")
    return raiz


def test_sin_confirmar_se_detiene_y_no_escribe(tmp_path) -> None:
    """Un aviso ignorable no es una puerta: se detiene con código 2."""
    raiz = _proyecto(tmp_path)

    with pytest.raises(SystemExit) as salida:
        cmd_adapt.cmd_adapt(_args(raiz))

    assert salida.value.code == CODIGO_RECHAZO
    assert not os.path.exists(os.path.join(raiz, "AGENTS.md"))


def test_el_anuncio_enumera_lo_que_crearia(tmp_path, capsys) -> None:
    """Se mide antes: el dueño tiene que ver qué archivos aparecerían."""
    raiz = _proyecto(tmp_path)

    with pytest.raises(SystemExit):
        cmd_adapt.cmd_adapt(_args(raiz))

    salida = capsys.readouterr().out
    assert "Tarea cara: adapt" in salida
    assert "AGENTS.md (se crearía)" in salida
    assert "--confirmar" in salida


def test_con_confirmar_escribe(tmp_path) -> None:
    """El permiso se usa para eso: con `--confirmar` la tarea corre."""
    raiz = _proyecto(tmp_path)

    cmd_adapt.cmd_adapt(_args(raiz, confirmar=True, quiet=True))

    assert os.path.exists(os.path.join(raiz, "AGENTS.md"))


def test_revisar_no_pide_permiso_ni_toca_agents(tmp_path) -> None:
    """`--revisar` solo mantiene lo generado: es el modo de los hooks."""
    raiz = _proyecto(tmp_path)

    cmd_adapt.cmd_adapt(_args(raiz, revisar=True, quiet=True))

    assert not os.path.exists(os.path.join(raiz, "AGENTS.md"))


def test_overwrite_tambien_pide_permiso(tmp_path) -> None:
    """La excepción es `--revisar`, no el comando: sobrescribir es lo más caro."""
    raiz = _proyecto(tmp_path)

    with pytest.raises(SystemExit) as salida:
        cmd_adapt.cmd_adapt(_args(raiz, overwrite=True, quiet=True))

    assert salida.value.code == CODIGO_RECHAZO


def test_el_ensayo_no_escribe_nada(tmp_path) -> None:
    """`dry_run` es lo que permite anunciar sin tocar el proyecto."""
    raiz = _proyecto(tmp_path)
    eco = detectar_ecosistema(raiz)

    previsto = adaptar_ecosistema(
        project_name="Prob", eco=eco, target_dir=raiz, dry_run=True
    )

    assert previsto
    assert all("(se " in ruta or "(merge)" in ruta for ruta in previsto)
    assert sorted(os.listdir(raiz)) == ["README.md"]


def test_el_ensayo_distingue_respetar_de_sobrescribir(tmp_path) -> None:
    """Un archivo del usuario que ya existe no se anuncia como «se crearía»."""
    raiz = _proyecto(tmp_path)
    with open(os.path.join(raiz, "AGENTS.md"), "w", encoding="utf-8") as f:
        f.write("# reglas escritas a mano\n")
    eco = detectar_ecosistema(raiz)

    previsto = adaptar_ecosistema(
        project_name="Prob", eco=eco, target_dir=raiz, modo="overwrite", dry_run=True
    )

    assert "AGENTS.md (se sobrescribiría)" in previsto
    with open(os.path.join(raiz, "AGENTS.md"), encoding="utf-8") as f:
        assert "escritas a mano" in f.read()
