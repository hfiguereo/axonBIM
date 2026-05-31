# (c) 2026 Arq. Hector Nathanael Figuereo. GPLv3.
"""Contrato de hoja de entrega 2D (SH-F3-01).

Define metadatos de lámina (formato, escala, marco útil, rotulación mínima)
como fuente única en backend antes de export PDF/DXF con cajetín (SH-F3-09).
"""

from __future__ import annotations

from typing import Final, Literal, cast

from pydantic import BaseModel, ConfigDict, Field, model_validator

PaperSize = Literal["A4", "A3", "A1", "A0"]
SheetOrientation = Literal["portrait", "landscape"]

#: Ancho x alto en mm (orientación vertical ISO).
_ISO_PAPER_PORTRAIT_MM: Final[dict[PaperSize, tuple[float, float]]] = {
    "A4": (210.0, 297.0),
    "A3": (297.0, 420.0),
    "A1": (594.0, 841.0),
    "A0": (841.0, 1189.0),
}

_DEFAULT_MARGIN_MM: Final[float] = 10.0
_DEFAULT_TITLE_BLOCK_MM: Final[float] = 80.0
_MIN_DRAWING_SPAN_MM: Final[float] = 50.0


class DeliverySheetSpec(BaseModel):
    """Metadatos mínimos de una hoja de plano para exportación MIVED."""

    model_config = ConfigDict(extra="forbid")

    sheet_id: str = Field(min_length=1, max_length=128)
    paper: PaperSize = "A3"
    orientation: SheetOrientation = "landscape"
    scale_denominator: int = Field(default=100, ge=1, le=10_000)
    project_name: str = Field(min_length=1, max_length=256)
    sheet_title: str = Field(min_length=1, max_length=256)
    revision: str = Field(default="P01", min_length=1, max_length=32)
    drawn_by: str = Field(default="", max_length=128)
    sheet_number: str = Field(default="1", min_length=1, max_length=32)
    date_iso: str = Field(default="", pattern=r"^(\d{4}-\d{2}-\d{2})?$")
    margin_mm: float = Field(default=_DEFAULT_MARGIN_MM, ge=0.0, le=50.0)
    title_block_width_mm: float = Field(default=_DEFAULT_TITLE_BLOCK_MM, ge=20.0, le=200.0)
    width_mm: float = Field(ge=1.0)
    height_mm: float = Field(ge=1.0)
    drawing_area_mm: tuple[float, float, float, float] = Field(
        description="Rectángulo útil (x_min, y_min, x_max, y_max) en mm, origen abajo-izq."
    )

    @model_validator(mode="before")
    @classmethod
    def _fill_geometry_if_missing(cls, data: object) -> object:
        if not isinstance(data, dict):
            return data
        if "width_mm" in data and "height_mm" in data and "drawing_area_mm" in data:
            return data
        paper = cast(PaperSize, data.get("paper", "A3"))
        orientation = cast(SheetOrientation, data.get("orientation", "landscape"))
        margin = float(data.get("margin_mm", _DEFAULT_MARGIN_MM))
        title_w = float(data.get("title_block_width_mm", _DEFAULT_TITLE_BLOCK_MM))
        w_mm, h_mm, area = sheet_geometry_mm(
            paper,
            orientation,
            margin_mm=margin,
            title_block_width_mm=title_w,
        )
        filled = dict(data)
        filled.setdefault("width_mm", w_mm)
        filled.setdefault("height_mm", h_mm)
        filled.setdefault("drawing_area_mm", area)
        return filled

    @classmethod
    def default_planta_a3(
        cls,
        *,
        project_name: str = "Proyecto sin título",
        sheet_title: str = "Planta arquitectónica",
        scale_denominator: int = 100,
    ) -> DeliverySheetSpec:
        """Plantilla A3 apaisada para planta (convención interna MVP)."""
        w_mm, h_mm, area = sheet_geometry_mm("A3", "landscape")
        return cls(
            sheet_id="sheet_planta_01",
            paper="A3",
            orientation="landscape",
            scale_denominator=scale_denominator,
            project_name=project_name,
            sheet_title=sheet_title,
            revision="P01",
            sheet_number="1",
            width_mm=w_mm,
            height_mm=h_mm,
            drawing_area_mm=area,
        )


class SheetValidationIssue(BaseModel):
    """Incidencia accionable de validación de hoja."""

    model_config = ConfigDict(extra="forbid")

    field: str
    message: str
    severity: Literal["error", "warning"] = "error"


class SheetValidationResult(BaseModel):
    """Resultado estructurado de ``draw.validate_sheet``."""

    model_config = ConfigDict(extra="forbid")

    ok: bool
    issues: list[SheetValidationIssue]


def sheet_geometry_mm(
    paper: PaperSize,
    orientation: SheetOrientation,
    *,
    margin_mm: float = _DEFAULT_MARGIN_MM,
    title_block_width_mm: float = _DEFAULT_TITLE_BLOCK_MM,
) -> tuple[float, float, tuple[float, float, float, float]]:
    """Calcula tamaño de hoja y marco útil (reserva cajetín a la derecha).

    Returns:
        ``width_mm``, ``height_mm``, ``drawing_area_mm`` como
        ``(x_min, y_min, x_max, y_max)`` con origen en esquina inferior izquierda.
    """
    pw, ph = _ISO_PAPER_PORTRAIT_MM[paper]
    if orientation == "landscape":
        width_mm, height_mm = ph, pw
    else:
        width_mm, height_mm = pw, ph
    x_min = margin_mm
    y_min = margin_mm
    x_max = max(x_min, width_mm - margin_mm - title_block_width_mm)
    y_max = max(y_min, height_mm - margin_mm)
    return (width_mm, height_mm, (x_min, y_min, x_max, y_max))


def validate_sheet_spec(spec: DeliverySheetSpec) -> SheetValidationResult:
    """Reglas ejecutables mínimas antes de export con cajetín (SH-F3-10 MVP)."""
    issues: list[SheetValidationIssue] = []
    x0, y0, x1, y1 = spec.drawing_area_mm
    if x1 - x0 < _MIN_DRAWING_SPAN_MM or y1 - y0 < _MIN_DRAWING_SPAN_MM:
        issues.append(
            SheetValidationIssue(
                field="drawing_area_mm",
                message="Marco útil demasiado pequeño (< 50 mm).",
            )
        )
    if spec.scale_denominator < 1:
        issues.append(
            SheetValidationIssue(
                field="scale_denominator",
                message="Escala 1:N requiere N >= 1.",
            )
        )
    if not spec.project_name.strip():
        issues.append(
            SheetValidationIssue(
                field="project_name",
                message="Nombre de proyecto obligatorio.",
            )
        )
    if not spec.sheet_title.strip():
        issues.append(
            SheetValidationIssue(
                field="sheet_title",
                message="Título de plano obligatorio.",
            )
        )
    if not spec.date_iso:
        issues.append(
            SheetValidationIssue(
                field="date_iso",
                message="Fecha ISO (YYYY-MM-DD) recomendada para entrega.",
                severity="warning",
            )
        )
    errors = [i for i in issues if i.severity == "error"]
    return SheetValidationResult(ok=len(errors) == 0, issues=issues)
