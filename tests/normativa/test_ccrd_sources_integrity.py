# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Integridad del corpus normativo MIVED/CCRD en el repositorio."""

from __future__ import annotations

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_NORMATIVA = _REPO_ROOT / "docs" / "normativa"
_SOURCES_MIVED = _NORMATIVA / "sources" / "mived"
_EXTRACTS_MIVED = _NORMATIVA / "mived"

# Pares PDF canónico → extracto operativo (.md)
_MIVED_INTEGRATION: tuple[tuple[str, str], ...] = (
    ("ccrd-vol-i-2025.pdf", "ccrd-vol-i.md"),
    ("ccrd-vol-ii-2025.pdf", "ccrd-vol-ii.md"),
    ("ccrd-vol-ii-instalaciones-hidrosanitarias-2025.pdf", "ccrd-vol-ii-instalaciones-hidrosanitarias.md"),
    ("ccrd-vol-iii-instalaciones-electricas-2025.pdf", "ccrd-vol-iii-instalaciones-electricas.md"),
    ("ccrd-vol-iv-instalaciones-mecanicas-2025.pdf", "ccrd-vol-iv-instalaciones-mecanicas.md"),
    ("ccrd-vol-v-diseno-arquitectonico-2025.pdf", "ccrd-vol-v-diseno-arquitectonico.md"),
)


def test_mived_pdf_sources_exist() -> None:
    """Cada PDF integrado del CCRD debe existir bajo sources/mived/."""
    for pdf_name, _ in _MIVED_INTEGRATION:
        path = _SOURCES_MIVED / pdf_name
        assert path.is_file(), f"Falta PDF normativo: {path}"


def test_mived_operational_extracts_exist() -> None:
    """Cada volumen integrado debe tener extracto operativo en mived/."""
    for _, md_name in _MIVED_INTEGRATION:
        path = _EXTRACTS_MIVED / md_name
        assert path.is_file(), f"Falta extracto operativo: {path}"


def test_structural_split_pdfs_present() -> None:
    """Tomos estructurales parciales (referencia) permanecen en sources/."""
    for name in (
        "ccrd-vol-i-estructural-tomo-1-2025.pdf",
        "ccrd-vol-i-estructural-tomo-2-mhadl-2025.pdf",
    ):
        assert (_SOURCES_MIVED / name).is_file(), f"Falta PDF: {name}"
