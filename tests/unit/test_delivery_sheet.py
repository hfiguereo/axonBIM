# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Tests del contrato de hoja de entrega (SH-F3-01 / SH-F3-10)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from axonbim.drawing.delivery_sheet import (
    DeliverySheetSpec,
    sheet_geometry_mm,
    validate_sheet_spec,
)
from axonbim.handlers import draw as draw_handlers
from axonbim.ifc.session import reset_session


@pytest.fixture(autouse=True)
def _fresh_session() -> None:
    reset_session()


def test_sheet_geometry_a3_landscape() -> None:
    w, h, area = sheet_geometry_mm("A3", "landscape")
    assert w == 420.0
    assert h == 297.0
    x0, y0, x1, y1 = area
    assert x1 > x0
    assert y1 > y0


def test_delivery_sheet_spec_fills_geometry() -> None:
    spec = DeliverySheetSpec.default_planta_a3(project_name="Demo")
    assert spec.width_mm == 420.0
    assert spec.height_mm == 297.0
    assert spec.scale_denominator == 100


def test_validate_sheet_spec_warns_on_missing_date() -> None:
    spec = DeliverySheetSpec.default_planta_a3()
    result = validate_sheet_spec(spec)
    assert result.ok is True
    assert any(i.field == "date_iso" and i.severity == "warning" for i in result.issues)


def test_validate_sheet_spec_errors_on_tiny_drawing_area() -> None:
    spec = DeliverySheetSpec(
        sheet_id="x",
        paper="A4",
        orientation="portrait",
        scale_denominator=50,
        project_name="P",
        sheet_title="T",
        width_mm=210.0,
        height_mm=297.0,
        drawing_area_mm=(0.0, 0.0, 10.0, 10.0),
    )
    result = validate_sheet_spec(spec)
    assert result.ok is False


async def test_draw_get_sheet_defaults_rpc() -> None:
    out = await draw_handlers.get_sheet_defaults(
        {"project_name": "Casa demo", "scale_denominator": 75}
    )
    assert out["paper"] == "A3"
    assert out["scale_denominator"] == 75
    assert out["project_name"] == "Casa demo"
    assert len(out["drawing_area_mm"]) == 4


async def test_draw_validate_sheet_rpc() -> None:
    defaults = await draw_handlers.get_sheet_defaults({})
    out = await draw_handlers.validate_sheet(defaults)
    assert out["ok"] is True


async def test_draw_validate_sheet_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        await draw_handlers.validate_sheet({"sheet_id": "a", "extra": 1})
