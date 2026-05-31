# CCRD Vol. V — Diseño arquitectónico en edificaciones (extracto operativo)

> **Documento fuente:** [`sources/mived/ccrd-vol-v-diseno-arquitectonico-2025.pdf`](../sources/mived/ccrd-vol-v-diseno-arquitectonico-2025.pdf)
> **Título oficial:** Código de Construcción de la República Dominicana — Diseño Arquitectónico en Edificaciones (Vol. V)
> **Autoridad emisora:** MIVED + CONARTED + ADED
> **Año:** 2025
> **Páginas:** 348
> **Vigencia:** Vigente desde su publicación (2025).
> **Estado de extracción:** 🟡 TOC integrado; constantes numéricas pendientes de extracción humana.

---

## 1. Identificación legal

- Mismo marco que Vol. I: Ley 160-21, CONARTED, ADED.
- **Sustituye operativamente** al histórico MOPC **R-016** (espacios mínimos en vivienda urbana) para proyectos bajo CCRD.
- En conflicto R-016 ↔ CCRD Vol. V: **prevalece el CCRD**.

## 2. Estructura del volumen (índice)

| Título | Contenido | Páginas aprox. | Aplicabilidad a AxonBIM |
|--------|-----------|----------------|-------------------------|
| **Título 1** | Espacios mínimos en viviendas urbanas | 2–40+ | 🔴 **Bloqueante Fase 3** (validador de áreas) |
| Cap. 1.1 | Consideraciones generales | 2 | 🟢 Contexto |
| Cap. 1.2 | Definiciones | 3 | 🟡 Pset / clasificación de locales |
| Cap. 1.3 | Espacios mínimos de la vivienda urbana | 4–39 | 🔴 Áreas y dimensiones mínimas |
| Cap. 1.4 | Ejemplos de relación de áreas en viviendas | 40+ | 🟢 Fixtures de validación |

### 2.1 Locales cubiertos por el Título 1 (campo de aplicación)

Extracción del índice normativo (lista de espacios sujetos a mínimos; **sin** valores numéricos hasta §4):

- Sala
- Comedor
- Comedor-cocina
- Cocina
- Patio de servicio
- Dormitorio principal y secundarios
- Baño principal y social
- Lavadero, balcón, circulaciones y otros locales habitacionales referenciados en Cap. 1.3

> **Para el agente:** los valores en m² y dimensiones lineales solo se implementan tras extracción explícita en §4. No reutilizar cifras del R-016 histórico salvo verificación cruzada aprobada por el autor.

## 3. Mapa de aplicación a AxonBIM

### 3.1 Fase 3 — Validación de planta residencial

| Sección | Qué desbloquea | Estado |
|---------|----------------|--------|
| Cap. 1.3 | Reglas de área mínima por tipo de local IFC / zona | 🟡 Tablas 2.x en PDF son **gráficas/raster** — requiere OCR (`ocrmypdf`) antes de extracción numérica |
| Cap. 1.4 | Casos de ejemplo para tests golden | 🟡 TODO(MIVED-CCRD-V): seleccionar 2–3 ejemplos sintéticos |
| Cap. 1.2 | Definiciones oficiales de local (IfcSpace / Pset) | 🟡 TODO(MIVED-CCRD-V) |

### 3.2 Relación con otros documentos del repo

| Documento | Relación |
|-----------|----------|
| [`mopc/r-016-espacios-minimos.md`](../mopc/r-016-espacios-minimos.md) | Referencia histórica; **no** usar como fuente primaria si Vol. V está vigente |
| [`ccrd-vol-i.md`](ccrd-vol-i.md) §3.7 | Planos arquitectónicos generales (complementa, no sustituye mínimos de área) |
| [`ccrd-vol-ii-instalaciones-hidrosanitarias.md`](ccrd-vol-ii-instalaciones-hidrosanitarias.md) | Dotaciones de agua vinculadas a tipología de local |

## 4. Constantes operativas extraídas

> Pendiente extracción manual desde el PDF. Mientras una fila figure como pendiente, el código debe usar `# TODO(MIVED-CCRD-V): pendiente Cap. 1.3 §<apartado>`.

### 4.1 Áreas mínimas por tipo de local (m²)

*Pendiente extracción de Cap. 1.3 (TABLAS 2.1–2.8). El PDF publicado contiene las tablas como imágenes; usar OCR antes de `pdftotext`:*

```bash
ocrmypdf docs/normativa/sources/mived/ccrd-vol-v-diseno-arquitectonico-2025.pdf /tmp/ccrd-v5-ocr.pdf -l spa --rotate-pages --deskew
pdftotext -layout /tmp/ccrd-v5-ocr.pdf -
```

*Los valores «Crítico» / «Satisfactorio» del capítulo deben transcribirse como datos numéricos operativos, no como texto corrido.*

### 4.2 Dimensiones lineales mínimas (m)

*Pendiente extracción de Cap. 1.3.*

### 4.3 Alturas libres mínimas (m)

*Pendiente extracción de Cap. 1.3.*

## 5. Plan de extracción (orden recomendado)

1. Cap. 1.2 Definiciones → vocabulario estable para validador y Psets.
2. Cap. 1.3 tablas numéricas → `tests/normativa/test_ccrd_vol_v_espacios.py`.
3. Cap. 1.4 ejemplos → fixtures sintéticos (sin copiar planos del PDF).

## 6. Para el agente

- Fuente **autoritativa** para espacios mínimos en vivienda urbana bajo CCRD 2025.
- Si el usuario pide validar áreas sin §4 completo, devolver error `MIVED_SPEC_MISSING` o listar TODOs pendientes — **no** reutilizar R-016 por defecto.
