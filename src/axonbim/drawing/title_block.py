# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Layout vectorial del cajetín MIVED (SH-F3-09 MVP).

Genera rectángulos y textos en mm con origen abajo-izquierda, alineado con
``DeliverySheetSpec`` y consumible por export PDF/DXF.
"""

from __future__ import annotations

from typing import Final

from pydantic import BaseModel, ConfigDict, Field

from axonbim.drawing.delivery_sheet import DeliverySheetSpec

_LABEL_FONT_PT: Final[float] = 7.0
_VALUE_FONT_PT: Final[float] = 9.0
_ROW_HEIGHT_MM: Final[float] = 12.0
_INNER_PAD_MM: Final[float] = 3.0


class TitleBlockText(BaseModel):
    """Etiqueta o valor de rotulación en el cajetín."""

    model_config = ConfigDict(extra="forbid")

    text: str
    x_mm: float
    y_mm: float
    font_size_pt: float = Field(default=_VALUE_FONT_PT, ge=4.0, le=24.0)
    bold: bool = False


class TitleBlockLayout(BaseModel):
    """Geometría 2D del bloque de título para una hoja."""

    model_config = ConfigDict(extra="forbid")

    border_mm: tuple[float, float, float, float]
    divider_lines_mm: list[tuple[float, float, float, float]]
    texts: list[TitleBlockText]


def build_title_block_layout(spec: DeliverySheetSpec) -> TitleBlockLayout:
    """Construye cajetín en franja derecha reservada por ``sheet_geometry_mm``.

    Args:
        spec: Hoja con ``width_mm``, ``height_mm``, ``margin_mm`` y
            ``title_block_width_mm`` ya calculados.

    Returns:
        Rectángulo exterior, líneas horizontales internas y textos de rotulación.
    """
    margin = spec.margin_mm
    tb_w = spec.title_block_width_mm
    x0 = spec.width_mm - margin - tb_w
    y0 = margin
    x1 = spec.width_mm - margin
    y1 = spec.height_mm - margin
    border = (x0, y0, x1, y1)

    row_y = y1 - _INNER_PAD_MM - _VALUE_FONT_PT * 0.35
    texts: list[TitleBlockText] = []
    dividers: list[tuple[float, float, float, float]] = []

    def _row(label: str, value: str) -> None:
        nonlocal row_y
        texts.append(
            TitleBlockText(
                text=label,
                x_mm=x0 + _INNER_PAD_MM,
                y_mm=row_y,
                font_size_pt=_LABEL_FONT_PT,
                bold=False,
            )
        )
        texts.append(
            TitleBlockText(
                text=value,
                x_mm=x0 + _INNER_PAD_MM,
                y_mm=row_y - _ROW_HEIGHT_MM * 0.45,
                font_size_pt=_VALUE_FONT_PT,
                bold=True,
            )
        )
        row_y -= _ROW_HEIGHT_MM
        dividers.append((x0, row_y + _ROW_HEIGHT_MM * 0.15, x1, row_y + _ROW_HEIGHT_MM * 0.15))

    scale_label = f"1:{spec.scale_denominator}"
    _row("PROYECTO", spec.project_name)
    _row("PLANO", spec.sheet_title)
    _row("ESCALA", scale_label)
    _row("REVISION", spec.revision)
    _row("LAMINA", spec.sheet_number)
    if spec.date_iso:
        _row("FECHA", spec.date_iso)
    if spec.drawn_by.strip():
        _row("ELABORADO", spec.drawn_by)

    return TitleBlockLayout(border_mm=border, divider_lines_mm=dividers, texts=texts)
