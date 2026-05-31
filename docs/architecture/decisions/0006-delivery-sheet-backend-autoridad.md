# ADR-0006: Hoja de entrega 2D — autoridad en backend

**Estado:** Aceptado  
**Fecha:** 2026-05-31  
**Decisores:** Arq. Hector Nathanael Figuereo

## Contexto

Fase 3 requiere export PDF/DXF con escala declarada, marco útil y rotulación (SH-F3-01, SH-F3-09). Sin un contrato único, Godot y Python divergirían en tamaños de hoja y metadatos.

## Decisión

1. **`DeliverySheetSpec`** vive en Python (`axonbim.drawing.delivery_sheet`).
2. Godot **no** calcula geometría de hoja ni escala normativa; solicita `draw.get_sheet_defaults` y pasa el payload a export/validación.
3. Validación ejecutable vía `draw.validate_sheet` (evolución hacia SH-F3-10).

## Consecuencias

- Positivas: una sola verdad para PDF, DXF con layout y checklist MIVED futuro.
- Negativas: la UI debe serializar/deserializar el dict RPC; preview de cajetín en Godot es solo presentación.

## Alternativas rechazadas

- **Hoja definida solo en Godot:** viola arquitectura núcleo (backend autoridad).
- **Duplicar spec en GDScript:** riesgo de deriva frente a export Python.

## Referencias

- [`docs/architecture/delivery-sheet.md`](../delivery-sheet.md)
- [`docs/roadmap/fase-03-subhitos.md`](../../roadmap/fase-03-subhitos.md) SH-F3-01
