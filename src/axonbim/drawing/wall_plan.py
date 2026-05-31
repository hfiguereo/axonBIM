# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Huella de muro en planta con doble línea (SH-F3-03).

Genera el contorno analítico (caras ±n y capas en extremos) en lugar de
proyectar todas las aristas de la malla caja — representación técnica en planta.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from axonbim.geometry.wall_spec import WallSpec

_WORLD_EPS = 1e-9
_MIN_SEGMENT_M = 1e-4


def _z_band_intersects_view_range(
    z_low: float,
    z_high: float,
    view_range: dict[str, float],
) -> bool:
    cut = view_range["cut_plane_m"]
    top = view_range["top_m"]
    bottom = view_range["bottom_m"]
    depth = view_range["depth_m"]
    band_low = max(bottom, cut - depth)
    band_high = top
    seg_low = min(z_low, z_high)
    seg_high = max(z_low, z_high)
    return not (seg_high < band_low or seg_low > band_high)


def _subtract_intervals(
    lo: float,
    hi: float,
    blocked: list[tuple[float, float]],
) -> list[tuple[float, float]]:
    if not blocked:
        return [(lo, hi)]
    merged: list[tuple[float, float]] = []
    for a, b in sorted(blocked):
        if not merged or a > merged[-1][1]:
            merged.append((a, b))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
    free: list[tuple[float, float]] = []
    cursor = lo
    for a, b in merged:
        if a > cursor:
            free.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < hi:
        free.append((cursor, hi))
    return free


def _point_on_wall_face(
    x1: float,
    y1: float,
    ux: float,
    uy: float,
    nx: float,
    ny: float,
    face_offset: float,
    along_m: float,
) -> tuple[float, float]:
    return (x1 + ux * along_m + nx * face_offset, y1 + uy * along_m + ny * face_offset)


def wall_plan_segments_world(
    view: str,
    specs: dict[str, WallSpec],
    view_range: dict[str, float],
) -> list[tuple[float, float, float, float]]:
    """Contorno de muro en planta: líneas paralelas ±grosor/2 con huecos recortados.

    Args:
        view: Solo ``top`` usa huella analítica; otras vistas devuelven lista vacía
            (el llamador debe usar proyección de malla).
        specs: ``guid`` → ``WallSpec``.
        view_range: Banda de corte vertical para planta.

    Returns:
        Segmentos ``(u1, v1, u2, v2)`` en metros UV.
    """
    if view != "top":
        return []
    lines: list[tuple[float, float, float, float]] = []
    for spec in specs.values():
        x1, y1, z1 = spec.p1
        x2, y2, z2 = spec.p2
        dx = x2 - x1
        dy = y2 - y1
        length = math.hypot(dx, dy)
        if length < _WORLD_EPS:
            continue
        z0 = min(z1, z2)
        z_top = z0 + spec.height
        if not _z_band_intersects_view_range(z0, z_top, view_range):
            continue
        ux = dx / length
        uy = dy / length
        nx = -uy
        ny = ux
        half = spec.thickness * 0.5
        blocked = [(op.along_start_m, op.along_start_m + op.width_m) for op in spec.openings]
        free = _subtract_intervals(0.0, length, blocked)
        for s0, s1 in free:
            if s1 - s0 < _MIN_SEGMENT_M:
                continue
            for face_offset in (half, -half):
                ax, ay = _point_on_wall_face(x1, y1, ux, uy, nx, ny, face_offset, s0)
                bx, by = _point_on_wall_face(x1, y1, ux, uy, nx, ny, face_offset, s1)
                lines.append((ax, ay, bx, by))
            ox0, oy0 = _point_on_wall_face(x1, y1, ux, uy, nx, ny, half, s0)
            ix0, iy0 = _point_on_wall_face(x1, y1, ux, uy, nx, ny, -half, s0)
            lines.append((ox0, oy0, ix0, iy0))
            ox1, oy1 = _point_on_wall_face(x1, y1, ux, uy, nx, ny, half, s1)
            ix1, iy1 = _point_on_wall_face(x1, y1, ux, uy, nx, ny, -half, s1)
            lines.append((ox1, oy1, ix1, iy1))
    return lines
