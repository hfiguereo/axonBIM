# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Export DXF mínimo de proyecciones de muros (ezdxf). Fase 3-4: base para planos."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import ezdxf
from ezdxf.lldxf import const as ezdxf_const

from axonbim.drawing.layer_ids import DXF_ARCH_LAYER_SPECS, DXF_LAYER_OPENINGS, DXF_LAYER_WALLS
from axonbim.drawing.opening_footprint import OpeningArcWorld


def _add_opening_line(
    msp: Any,
    view: str,
    u1: float,
    v1: float,
    u2: float,
    v2: float,
) -> None:
    if view == "top":
        msp.add_line((u1, v1, 0.0), (u2, v2, 0.0), dxfattribs={"layer": DXF_LAYER_OPENINGS})
    elif view == "front":
        msp.add_line((u1, 0.0, v1), (u2, 0.0, v2), dxfattribs={"layer": DXF_LAYER_OPENINGS})
    else:
        msp.add_line((0.0, u1, v1), (0.0, u2, v2), dxfattribs={"layer": DXF_LAYER_OPENINGS})


def _add_opening_arc(
    msp: Any,
    view: str,
    arc: OpeningArcWorld,
) -> None:
    """Escribe un arco de puerta; ángulos en grados CCW desde +X (convención DXF)."""
    start_deg = math.degrees(arc.start_rad)
    end_deg = math.degrees(arc.end_rad)
    if view == "top":
        msp.add_arc(
            (arc.cx, arc.cy),
            arc.radius_m,
            start_deg,
            end_deg,
            dxfattribs={"layer": DXF_LAYER_OPENINGS},
        )
    elif view == "front":
        msp.add_arc(
            (arc.cx, 0.0),
            arc.radius_m,
            start_deg,
            end_deg,
            dxfattribs={"layer": DXF_LAYER_OPENINGS},
        )
    else:
        msp.add_arc(
            (0.0, arc.cx),
            arc.radius_m,
            start_deg,
            end_deg,
            dxfattribs={"layer": DXF_LAYER_OPENINGS},
        )


def write_wall_projection_dxf(
    path: Path,
    view: str,
    lines_world: list[tuple[float, float, float, float]],
    opening_lines_world: list[tuple[float, float, float, float]] | None = None,
    opening_arcs_world: list[OpeningArcWorld] | None = None,
) -> None:
    """Escribe segmentos 2D proyectados en el espacio modelo DXF (metros).

    Args:
        path: Ruta absoluta ``.dxf``.
        view: ``top`` → XY; ``front`` → XZ; ``right`` → YZ.
        lines_world: Cada tupla ``(u1, v1, u2, v2)`` en metros del plano proyectado (muros).
        opening_lines_world: Simbología lineal de huecos (capa ``AXON_OPENINGS``).
        opening_arcs_world: Arcos de giro de puerta (capa ``AXON_OPENINGS``).
    """
    # Los stubs de ezdxf no exponen ``new``; existe en runtime.
    doc = ezdxf.new("R2010", setup=True)  # type: ignore[attr-defined]
    for spec in DXF_ARCH_LAYER_SPECS:
        name: str = spec["name"]
        color: int = int(spec["color"])
        try:
            doc.layers.get(name)
        except ezdxf_const.DXFTableEntryError:
            doc.layers.add(name, color=color)
    msp = doc.modelspace()
    for u1, v1, u2, v2 in lines_world:
        if view == "top":
            msp.add_line((u1, v1, 0.0), (u2, v2, 0.0), dxfattribs={"layer": DXF_LAYER_WALLS})
        elif view == "front":
            msp.add_line((u1, 0.0, v1), (u2, 0.0, v2), dxfattribs={"layer": DXF_LAYER_WALLS})
        else:
            msp.add_line((0.0, u1, v1), (0.0, u2, v2), dxfattribs={"layer": DXF_LAYER_WALLS})
    for u1, v1, u2, v2 in opening_lines_world or []:
        _add_opening_line(msp, view, u1, v1, u2, v2)
    for arc in opening_arcs_world or []:
        _add_opening_arc(msp, view, arc)
    doc.saveas(str(path))
