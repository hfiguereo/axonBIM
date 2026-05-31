# Contrato de hoja de entrega 2D

Propósito en una frase: fijar metadatos de lámina (formato, escala, marco útil, rotulación) como **fuente única en backend** antes de PDF/cajetín MIVED.

## Decisión

Ver [ADR-0006](decisions/0006-delivery-sheet-backend-autoridad.md): Python define `DeliverySheetSpec`; Godot solo consume y muestra.

## Modelo

Implementación: [`../../src/axonbim/drawing/delivery_sheet.py`](../../src/axonbim/drawing/delivery_sheet.py).

| Campo | Tipo | Notas |
|-------|------|-------|
| `sheet_id` | string | Identificador estable en sesión/UI |
| `paper` | `A4` \| `A3` \| `A1` \| `A0` | ISO 216 |
| `orientation` | `portrait` \| `landscape` | |
| `scale_denominator` | int | Escala 1:N (ej. 100 → 1:100) |
| `project_name` | string | Obligatorio para validación |
| `sheet_title` | string | Ej. «Planta arquitectónica» |
| `revision` | string | Ej. `P01` |
| `drawing_area_mm` | `[x0,y0,x1,y1]` | Marco útil en mm, origen abajo-izq |
| `width_mm`, `height_mm` | float | Tamaño total de hoja |

## RPC

| Método | Uso |
|--------|-----|
| `draw.get_sheet_defaults` | Plantilla A3 planta con geometría calculada |
| `draw.validate_sheet` | Checklist mínimo antes de export (SH-F3-10 MVP) |

Detalle en [`jsonrpc-protocol.md`](jsonrpc-protocol.md).

## Relación con normativa

- Cajetín y campos obligatorios CCRD §3.7.2: pendiente extracción en [`ccrd-vol-i.md`](../normativa/mived/ccrd-vol-i.md).
- Hasta entonces, la plantilla interna no sustituye presentación reglamentaria oficial.

## Próximos pasos

- Ampliar `draw.export_plan` con filtro por `level` y paridad DXF con layout de hoja.
- Campos obligatorios CCRD §3.7.2 en cajetín cuando el extracto esté completo.
- Ampliar `draw.validate_sheet` con reglas MIVED cuando §4 esté extraído.
