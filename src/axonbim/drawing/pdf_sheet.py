# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Export PDF de hoja de entrega con cajetín (SH-F3-08 MVP)."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Final

from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from axonbim.drawing.delivery_sheet import DeliverySheetSpec
from axonbim.drawing.opening_footprint import OpeningArcWorld
from axonbim.drawing.title_block import TitleBlockLayout, build_title_block_layout

_WORLD_EPS: Final[float] = 1e-9
_DRAWING_INNER_PAD_MM: Final[float] = 4.0
_WALL_LINE_WIDTH_PT: Final[float] = 0.6
_OPENING_LINE_WIDTH_PT: Final[float] = 0.4
_BORDER_LINE_WIDTH_PT: Final[float] = 0.8


def _mm_per_world_m(scale_denominator: int) -> float:
    """Metros modelo → milímetros papel para escala 1:N."""
    return 1000.0 / float(scale_denominator)


def _mm_mapping_from_world_lines(
    lines_world: list[tuple[float, float, float, float]],
    *,
    area_mm: tuple[float, float, float, float],
) -> tuple[float, float, float, float, float, float]:
    """Calcula escala y offsets para encajar segmentos UV en el marco útil (mm).

    Returns:
        ``min_u``, ``min_v``, ``scale_mm_per_m``, ``off_x_mm``, ``off_y_mm``,
        ``world_span`` (máximo de u/v usado para vacío).
    """
    x0, y0, x1, y1 = area_mm
    inner_w = max(1.0, (x1 - x0) - 2.0 * _DRAWING_INNER_PAD_MM)
    inner_h = max(1.0, (y1 - y0) - 2.0 * _DRAWING_INNER_PAD_MM)
    if not lines_world:
        return (0.0, 0.0, 1.0, x0 + _DRAWING_INNER_PAD_MM, y0 + _DRAWING_INNER_PAD_MM, 1.0)
    us = [x for line in lines_world for x in (line[0], line[2])]
    vs = [y for line in lines_world for y in (line[1], line[3])]
    min_u = min(us)
    max_u = max(us)
    min_v = min(vs)
    max_v = max(vs)
    span_u = max(max_u - min_u, _WORLD_EPS)
    span_v = max(max_v - min_v, _WORLD_EPS)
    scale_mm_per_m = min(inner_w / span_u, inner_h / span_v)
    if scale_mm_per_m <= 0.0:
        scale_mm_per_m = 1.0
    off_x = x0 + _DRAWING_INNER_PAD_MM + (inner_w - span_u * scale_mm_per_m) * 0.5
    off_y = y0 + _DRAWING_INNER_PAD_MM + (inner_h - span_v * scale_mm_per_m) * 0.5
    return (min_u, min_v, scale_mm_per_m, off_x, off_y, max(span_u, span_v))


def _world_to_page_mm(
    u: float,
    v: float,
    *,
    min_u: float,
    min_v: float,
    scale_mm_per_m: float,
    off_x_mm: float,
    off_y_mm: float,
) -> tuple[float, float]:
    x_mm = off_x_mm + (u - min_u) * scale_mm_per_m
    y_mm = off_y_mm + (v - min_v) * scale_mm_per_m
    return (x_mm, y_mm)


def _draw_title_block(c: canvas.Canvas, layout: TitleBlockLayout) -> None:
    x0, y0, x1, y1 = layout.border_mm
    c.setLineWidth(_BORDER_LINE_WIDTH_PT)
    c.rect(x0 * mm, y0 * mm, (x1 - x0) * mm, (y1 - y0) * mm)
    c.setLineWidth(0.3)
    for lx0, ly0, lx1, ly1 in layout.divider_lines_mm:
        c.line(lx0 * mm, ly0 * mm, lx1 * mm, ly1 * mm)
    for entry in layout.texts:
        font = "Helvetica-Bold" if entry.bold else "Helvetica"
        c.setFont(font, entry.font_size_pt)
        c.drawString(entry.x_mm * mm, entry.y_mm * mm, entry.text)


def _draw_drawing_area_frame(c: canvas.Canvas, area_mm: tuple[float, float, float, float]) -> None:
    x0, y0, x1, y1 = area_mm
    c.setLineWidth(_BORDER_LINE_WIDTH_PT)
    c.rect(x0 * mm, y0 * mm, (x1 - x0) * mm, (y1 - y0) * mm)


def write_delivery_sheet_pdf(
    path: Path,
    spec: DeliverySheetSpec,
    *,
    wall_lines_world: list[tuple[float, float, float, float]],
    opening_lines_world: list[tuple[float, float, float, float]] | None = None,
    opening_arcs_world: list[OpeningArcWorld] | None = None,
) -> None:
    """Escribe PDF vectorial A3/A4 con marco, cajetín y geometría 2D en escala 1:N.

    Args:
        path: Ruta absoluta del PDF de salida.
        spec: Metadatos y geometría de hoja (``drawing_area_mm`` en mm).
        wall_lines_world: Segmentos UV en metros (planta u orientación acordada).
        opening_lines_world: Simbología lineal de huecos (opcional).
        opening_arcs_world: Arcos de puerta en metros (opcional).
    """
    opening_lines_world = opening_lines_world or []
    opening_arcs_world = opening_arcs_world or []
    fit_source = wall_lines_world + opening_lines_world
    min_u, min_v, scale_mm, off_x, off_y, _ = _mm_mapping_from_world_lines(
        fit_source,
        area_mm=spec.drawing_area_mm,
    )

    page_w = spec.width_mm * mm
    page_h = spec.height_mm * mm
    c = canvas.Canvas(str(path), pagesize=(page_w, page_h))

    c.setLineWidth(_BORDER_LINE_WIDTH_PT)
    c.rect(
        spec.margin_mm * mm,
        spec.margin_mm * mm,
        (spec.width_mm - 2.0 * spec.margin_mm) * mm,
        (spec.height_mm - 2.0 * spec.margin_mm) * mm,
    )

    _draw_drawing_area_frame(c, spec.drawing_area_mm)
    _draw_title_block(c, build_title_block_layout(spec))

    c.setLineWidth(_WALL_LINE_WIDTH_PT)
    c.setStrokeColorRGB(0.0, 0.0, 0.0)
    for u1, v1, u2, v2 in wall_lines_world:
        x1, y1 = _world_to_page_mm(
            u1, v1, min_u=min_u, min_v=min_v, scale_mm_per_m=scale_mm, off_x_mm=off_x, off_y_mm=off_y
        )
        x2, y2 = _world_to_page_mm(
            u2, v2, min_u=min_u, min_v=min_v, scale_mm_per_m=scale_mm, off_x_mm=off_x, off_y_mm=off_y
        )
        c.line(x1 * mm, y1 * mm, x2 * mm, y2 * mm)

    c.setLineWidth(_OPENING_LINE_WIDTH_PT)
    for u1, v1, u2, v2 in opening_lines_world:
        x1, y1 = _world_to_page_mm(
            u1, v1, min_u=min_u, min_v=min_v, scale_mm_per_m=scale_mm, off_x_mm=off_x, off_y_mm=off_y
        )
        x2, y2 = _world_to_page_mm(
            u2, v2, min_u=min_u, min_v=min_v, scale_mm_per_m=scale_mm, off_x_mm=off_x, off_y_mm=off_y
        )
        c.line(x1 * mm, y1 * mm, x2 * mm, y2 * mm)

    for arc in opening_arcs_world:
        cx, cy = _world_to_page_mm(
            arc.cx,
            arc.cy,
            min_u=min_u,
            min_v=min_v,
            scale_mm_per_m=scale_mm,
            off_x_mm=off_x,
            off_y_mm=off_y,
        )
        radius_mm = arc.radius_m * scale_mm
        start_deg = math.degrees(arc.start_rad)
        extent_deg = math.degrees(arc.end_rad - arc.start_rad)
        c.arc(
            (cx - radius_mm) * mm,
            (cy - radius_mm) * mm,
            (cx + radius_mm) * mm,
            (cy + radius_mm) * mm,
            start_deg,
            extent_deg,
        )

    scale_note = f"Escala 1:{spec.scale_denominator}  ({_mm_per_world_m(spec.scale_denominator):.1f} mm/m)"
    c.setFont("Helvetica", 7)
    x0, y0, _, _ = spec.drawing_area_mm
    c.drawString((x0 + 2.0) * mm, (y0 + 2.0) * mm, scale_note)

    c.save()
