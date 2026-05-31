# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Tests de huella analítica de muro en planta (SH-F3-03)."""

from __future__ import annotations

from axonbim.drawing.wall_plan import wall_plan_segments_world
from axonbim.geometry.wall_spec import WallOpeningSpec, WallSpec

_DEFAULT_VIEW_RANGE = {
    "cut_plane_m": 1.2,
    "top_m": 3.0,
    "bottom_m": 0.0,
    "depth_m": 1.2,
}


def test_wall_plan_top_emits_four_segments_for_rectangular_footprint() -> None:
    spec = WallSpec(
        p1=(0.0, 0.0, 0.0),
        p2=(4.0, 0.0, 0.0),
        height=3.0,
        thickness=0.2,
    )
    lines = wall_plan_segments_world("top", {"g": spec}, _DEFAULT_VIEW_RANGE)
    assert len(lines) == 4


def test_wall_plan_top_splits_long_edges_at_opening() -> None:
    spec = WallSpec(
        p1=(0.0, 0.0, 0.0),
        p2=(5.0, 0.0, 0.0),
        height=3.0,
        thickness=0.2,
        openings=(WallOpeningSpec(along_start_m=2.0, width_m=1.0, sill_height_m=0.5, height_m=2.0),),
    )
    lines = wall_plan_segments_world("top", {"g": spec}, _DEFAULT_VIEW_RANGE)
    assert len(lines) == 8


def test_wall_plan_non_top_returns_empty() -> None:
    spec = WallSpec(
        p1=(0.0, 0.0, 0.0),
        p2=(3.0, 0.0, 0.0),
        height=2.5,
        thickness=0.15,
    )
    assert wall_plan_segments_world("front", {"g": spec}, _DEFAULT_VIEW_RANGE) == []
