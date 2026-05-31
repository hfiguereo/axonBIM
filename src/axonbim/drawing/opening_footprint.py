# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Simbología 2D de huecos en muro (SH-F3-04 / SH-F3-06).

Genera segmentos y arcos en el plano proyectado (metros UV) para aperturas en planta.
Convención MVP (planta ``top``):

- Tramo de vano sobre la cara exterior (+n) del muro caja.
- Jambas: tic corto hacia el interior (-n) en cada extremo del vano.
- Puerta (``sill_height_m`` bajo): arco de apertura 90° con bisagra en ``along_start_m``,
  hoja cerrada a lo largo del muro y giro hacia el interior.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from axonbim.geometry.wall_spec import WallSpec

_WORLD_EPS = 1e-9
_JAMB_TICK_M = 0.08
_DOOR_SILL_MAX_M = 0.15


@dataclass(frozen=True, slots=True)
class OpeningArcWorld:
    """Arco de giro de puerta en coordenadas mundo UV (planta)."""

    cx: float
    cy: float
    radius_m: float
    start_rad: float
    end_rad: float


@dataclass(frozen=True, slots=True)
class OpeningPlanSymbolWorld:
    """Geometría vectorial simbólica de huecos en planta."""

    segments: tuple[tuple[float, float, float, float], ...]
    arcs: tuple[OpeningArcWorld, ...]


def _z_band_intersects_view_range(
    z_low: float,
    z_high: float,
    view_range: dict[str, float],
) -> bool:
    """True si el rango vertical del hueco solapa la banda visible de planta."""
    cut = view_range["cut_plane_m"]
    top = view_range["top_m"]
    bottom = view_range["bottom_m"]
    depth = view_range["depth_m"]
    band_low = max(bottom, cut - depth)
    band_high = top
    seg_low = min(z_low, z_high)
    seg_high = max(z_low, z_high)
    return not (seg_high < band_low or seg_low > band_high)


def _wall_frame(
    spec: WallSpec,
) -> tuple[float, float, float, float, float, float, float, float] | None:
    """Eje del muro: ``x1, y1, ux, uy, nx, ny, offset, z0`` o ``None`` si degenerado."""
    x1, y1, z1 = spec.p1
    x2, y2, z2 = spec.p2
    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)
    if length < _WORLD_EPS:
        return None
    ux = dx / length
    uy = dy / length
    nx = -uy
    ny = ux
    offset = spec.thickness * 0.5
    z0 = min(z1, z2)
    return (x1, y1, ux, uy, nx, ny, offset, z0)


def _point_on_outer_face(
    x1: float,
    y1: float,
    ux: float,
    uy: float,
    nx: float,
    ny: float,
    offset: float,
    along_m: float,
) -> tuple[float, float]:
    return (x1 + ux * along_m + nx * offset, y1 + uy * along_m + ny * offset)


def opening_plan_symbols_world(
    view: str,
    specs: dict[str, WallSpec],
    view_range: dict[str, float],
) -> OpeningPlanSymbolWorld:
    """Segmentos y arcos simbólicos de huecos visibles en planta.

    Args:
        view: Vista ortogonal; solo ``top`` genera simbología en esta iteración.
        specs: ``guid`` → ``WallSpec`` con huecos opcionales.
        view_range: Rango de corte de planta.

    Returns:
        Tupla inmutable de segmentos UV y arcos de puerta.
    """
    if view != "top":
        return OpeningPlanSymbolWorld(segments=(), arcs=())
    segments: list[tuple[float, float, float, float]] = []
    arcs: list[OpeningArcWorld] = []
    for spec in specs.values():
        if not spec.openings:
            continue
        frame = _wall_frame(spec)
        if frame is None:
            continue
        x1, y1, ux, uy, nx, ny, offset, z0 = frame
        jamb_len = min(_JAMB_TICK_M, max(spec.thickness * 0.75, _WORLD_EPS))
        for opening in spec.openings:
            z_bottom = z0 + opening.sill_height_m
            z_top = z_bottom + opening.height_m
            if not _z_band_intersects_view_range(z_bottom, z_top, view_range):
                continue
            s0 = opening.along_start_m
            s1 = s0 + opening.width_m
            ox0, oy0 = _point_on_outer_face(x1, y1, ux, uy, nx, ny, offset, s0)
            ox1, oy1 = _point_on_outer_face(x1, y1, ux, uy, nx, ny, offset, s1)
            segments.append((ox0, oy0, ox1, oy1))
            for along in (s0, s1):
                jx, jy = _point_on_outer_face(x1, y1, ux, uy, nx, ny, offset, along)
                segments.append((jx, jy, jx - nx * jamb_len, jy - ny * jamb_len))
            if opening.sill_height_m <= _DOOR_SILL_MAX_M:
                hx, hy = ox0, oy0
                start_rad = math.atan2(uy, ux)
                end_rad = math.atan2(-ny, -nx)
                arcs.append(
                    OpeningArcWorld(
                        cx=hx,
                        cy=hy,
                        radius_m=opening.width_m,
                        start_rad=start_rad,
                        end_rad=end_rad,
                    )
                )
    return OpeningPlanSymbolWorld(
        segments=tuple(segments),
        arcs=tuple(arcs),
    )


def opening_footprint_segments_world(
    view: str,
    specs: dict[str, WallSpec],
    view_range: dict[str, float],
) -> list[tuple[float, float, float, float]]:
    """Segmentos UV en metros (compatibilidad con exportadores que solo usan líneas)."""
    return list(opening_plan_symbols_world(view, specs, view_range).segments)


def opening_fit_helper_segments(
    symbols: OpeningPlanSymbolWorld,
) -> list[tuple[float, float, float, float]]:
    """Segmentos auxiliares para encuadre (incluye bbox de arcos)."""
    extras: list[tuple[float, float, float, float]] = []
    for arc in symbols.arcs:
        r = arc.radius_m
        cx, cy = arc.cx, arc.cy
        extras.append((cx - r, cy, cx + r, cy))
        extras.append((cx, cy - r, cx, cy + r))
        for ang in (arc.start_rad, arc.end_rad):
            px = cx + r * math.cos(ang)
            py = cy + r * math.sin(ang)
            extras.append((cx, cy, px, py))
    return extras
