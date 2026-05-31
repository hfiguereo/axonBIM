# CCRD Vol. II (instalaciones hidrosanitarias) — Extracto operativo

> **Documento fuente:** [`sources/mived/ccrd-vol-ii-instalaciones-hidrosanitarias-2025.pdf`](../sources/mived/ccrd-vol-ii-instalaciones-hidrosanitarias-2025.pdf)
> **Título oficial:** CCRD — Instalaciones Hidrosanitarias en Edificaciones
> **Autoridad emisora:** MIVED + CONARTED + ADED
> **Año:** 2025
> **Páginas:** 161
> **Vigencia:** Vigente (2025).
> **Estado de extracción:** 🟡 TOC integrado; constantes pendientes.

---

## 1. Identificación legal

- Edición temática del CCRD (no confundir con [`ccrd-vol-ii-2025.pdf`](../sources/mived/ccrd-vol-ii-2025.pdf), volumen estructural homónimo).
- **Sustituye / complementa** al histórico MOPC **R-008** (instalaciones sanitarias) donde el CCRD cubre el tema.

## 2. Estructura (índice resumido)

| Título / capítulo | Contenido | Relevancia AxonBIM |
|-------------------|-----------|-------------------|
| Guía introductoria | Presentación, alcance, estructura del código | 🟢 |
| **Título 1** Consideraciones generales | | |
| Cap. 1.1 | Objetivo y campo de aplicación | 🟢 |
| Cap. 1.2 | Definiciones y notaciones | 🟡 |
| Cap. 1.3 | **Presentación de planos** | 🔴 Fase 3 (planos hidrosanitarios) |
| Cap. 1.4 | **Contenido de los planos** | 🔴 Fase 3 |
| Cap. 1.5 | Cálculos hidráulicos | 🔵 Post-v1.0 |
| Cap. 1.6 | Construcción, supervisión, inspección | 🟢 |
| **Título 2** Abastecimiento y distribución de agua | Dotaciones, acometidas, distribución, almacenamiento | 🔵 Post-v1.0 |
| Títulos siguientes | Evacuación, ventilación, aguas residuales (ver PDF) | 🔵 Post-v1.0 |

## 3. Aplicación a AxonBIM

### Fase 3 (planos)

- Cap. 1.3–1.4 definen qué debe figurar en planos hidrosanitarios exportados — **pendiente extracción** antes de checklist MIVED automatizado (SH-F3-10).
- Simbología específica de instalaciones: coordinar con [`draw-delivery-layers.md`](../../architecture/draw-delivery-layers.md) cuando exista capa dedicada.

### Post-v1.0

- Dotaciones por tipo de local enlazan con validador de espacios ([`ccrd-vol-v-diseno-arquitectonico.md`](ccrd-vol-v-diseno-arquitectonico.md)).

## 4. Constantes operativas

*Pendiente extracción. Usar `# TODO(MIVED-CCRD-VII-H): pendiente Cap. <n> §<apartado>`.*

## 5. Para el agente

- No confundir este PDF con el Vol. II estructural (`ccrd-vol-ii-2025.pdf`).
- Jerarquía: CCRD hidrosanitario > R-008 histórico.
