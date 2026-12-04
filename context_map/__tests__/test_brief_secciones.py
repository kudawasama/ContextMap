"""Tests de las dos secciones del brief que más lee un agente.

Riesgos: los automáticos se llaman ``Archivos de alta complejidad: <archivo>``.
Sin agrupar, cinco archivos ocupaban las cinco líneas del brief con el mismo
diagnóstico (ruido repetido) y los títulos se cortaban a mitad de palabra
(``…standardize.py, con``). Identidad: el README de este repo abre con
``<div align="center">`` y un diagrama ASCII, y las dos cosas se colaban en el
propósito que encabeza el brief.
"""

from __future__ import annotations

import os

from context_map.core.models import Node
from context_map.presentation.briefs.sections import riesgos_criticos
from context_map.presentation.vault.consolidated.readme_extract import (
    _extract_proposito_biblia,
)


def _zona(archivo: str) -> Node:
    """Riesgo automático con la forma que escribe el escáner."""
    return Node(
        id=f"R-{archivo}",
        type="RIESGO",
        title=f"Archivos de alta complejidad: context_map/{archivo}, con 27 puntos",
        summary=f"Zona de alta complejidad: context_map/{archivo}.",
    )


def test_los_riesgos_de_la_misma_familia_ocupan_una_linea() -> None:
    """Cinco zonas del mismo tipo son un problema, no cinco."""
    nodes = [_zona(f"capa{i}.py") for i in range(5)]

    texto = riesgos_criticos(nodes)

    assert "· 5 zona(s)" in texto
    assert texto.count("- ⚠️") == 1


def test_riesgos_distintos_no_se_agrupan() -> None:
    """Agrupar no puede tapar diagnósticos diferentes."""
    nodes = [
        Node(id="R1", type="RIESGO", title="Sin tests en el dominio", summary="a"),
        Node(id="R2", type="RIESGO", title="Deuda de imports cruzados", summary="b"),
    ]

    texto = riesgos_criticos(nodes)

    assert texto.count("- ⚠️") == 2
    assert "Sin tests en el dominio" in texto
    assert "Deuda de imports cruzados" in texto


def test_el_titulo_largo_se_corta_entre_palabras() -> None:
    """`…standardize.py, con` no informa de nada: se corta en frontera de palabra."""
    nodes = [Node(
        id="R1",
        type="RIESGO",
        title="Archivos de alta complejidad: " + "context_map/core/normalization/" + "x" * 90,
        summary="",
    )]

    texto = riesgos_criticos(nodes)

    linea = [ln for ln in texto.splitlines() if ln.startswith("- ⚠️")][0]
    assert linea.endswith("…**")
    assert "con…" not in linea


def _readme(tmp_path, contenido: str) -> str:
    """Escribe un README en una carpeta y devuelve la carpeta."""
    raiz = str(tmp_path)
    with open(os.path.join(raiz, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(contenido)
    return raiz


def test_el_proposito_no_trae_html_ni_diagramas(tmp_path) -> None:
    """El hero centrado y el diagrama ASCII son ruido, no identidad."""
    raiz = _readme(tmp_path, """# Mi Proyecto

<div align="center">

# La frase que sí dice qué es

[![badge](https://img.shields.io/x.svg)](CHANGELOG.md)

</div>

```
   PROYECTO
      │
   ┌──┴──┐
   ▼     ▼
```

## El problema

Explicación real del proyecto.

## Cómo se instala

pip install mi-proyecto
""")

    proposito = _extract_proposito_biblia(raiz)

    assert proposito.startswith("La frase que sí dice qué es")
    assert "<div" not in proposito
    assert "│" not in proposito
    assert "Explicación real del proyecto." in proposito
    assert "pip install mi-proyecto" not in proposito
