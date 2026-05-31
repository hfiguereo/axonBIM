# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Tests de cajetín y export PDF (SH-F3-08 / SH-F3-09)."""

from __future__ import annotations

from pathlib import Path

import pytest

from axonbim.drawing.delivery_sheet import DeliverySheetSpec
from axonbim.drawing.pdf_sheet import write_delivery_sheet_pdf
from axonbim.drawing.title_block import build_title_block_layout
from axonbim.handlers import draw as draw_handlers
from axonbim.handlers import ifc as ifc_handlers
from axonbim.ifc.session import reset_session


@pytest.fixture(autouse=True)
def _fresh_session() -> None:
    reset_session()


def test_title_block_layout_includes_project_fields() -> None:
    spec = DeliverySheetSpec.default_planta_a3(project_name="Casa Norte", sheet_title="Planta PB")
    layout = build_title_block_layout(spec)
    x0, y0, x1, y1 = layout.border_mm
    assert x1 > x0 and y1 > y0
    joined = " ".join(t.text for t in layout.texts)
    assert "Casa Norte" in joined
    assert "Planta PB" in joined
    assert "1:100" in joined


def test_write_delivery_sheet_pdf_creates_file(tmp_path: Path) -> None:
    spec = DeliverySheetSpec.default_planta_a3(project_name="Demo PDF")
    out = tmp_path / "planta.pdf"
    write_delivery_sheet_pdf(
        out,
        spec,
        wall_lines_world=[(0.0, 0.0, 4.0, 0.0), (4.0, 0.0, 4.0, 3.0)],
    )
    assert out.is_file()
    assert out.read_bytes()[:4] == b"%PDF"


async def test_draw_export_plan_pdf(tmp_path: Path) -> None:
    await ifc_handlers.create_wall(
        {
            "p1": {"x": 0.0, "y": 0.0},
            "p2": {"x": 5.0, "y": 0.0},
            "height": 3.0,
            "thickness": 0.2,
        }
    )
    out = tmp_path / "entrega.pdf"
    result = await draw_handlers.export_plan(
        {
            "format": "pdf",
            "out_path": str(out),
            "norma": "MIVED",
            "sheet": {"date_iso": "2026-05-31", "scale_denominator": 50},
        }
    )
    assert result["ok"] is True
    assert result["format"] == "pdf"
    assert out.is_file()
    assert result["segment_count"] >= 4
