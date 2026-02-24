# ANÁLISIS DE DISCREPANCIAS - REPORTE EXCEL

## Resumen Ejecutivo

Basado en **REPORTE_DISCREPANCIAS.xlsx** con datos físicos validados:

### Problemas Identificados

**1. Productos PENDIENTES (No recibidos físicamente) - 4 Productos:**
- ✗ PROD-086: Disco Melamina 20 (OC: 5)
- ✗ PROD-087: Disco Bonette 19 (OC: 11)
- ✗ PROD-098: Cuñas de 3 Pulgadas (OC: 5)
- ✗ PROD-099: Espátula Flexible de 2 pulgadas (OC: 5)

**2. Requisiciones Bloqueadas por Stock Insuficiente - 3 Requisiciones:**
- REQ-230126-025: Escoba plástico grande (Belem Garibay) - 23/01/2026
- REQ-230126-035: Pino del Bosque (Armando Hernandez) - 23/01/2026
- REQ-230126-039: Pino del Bosque (Rosa Isela) - 23/01/2026

**3. Productos con Descrepancias Sistema vs Real - 58 Productos:**
Hay diferencias entre lo que marca el sistema y lo que existe físicamente (validado)

**4. Productos con Ceros Trasladados - 3 Productos:**
- PROD-075, PROD-076, PROD-077 (ya procesados, trasladados a otros productos)

---

## Plan de Corrección

### FASE 1: ACTUALIZAR STOCKS (Corrección Masiva)

**Acción:** Ejecutar `corregir_todos_stocks_desde_excel.py`

```bash
python corregir_todos_stocks_desde_excel.py
```

**Qué hace:**
- Actualiza `stock_actual` de cada producto al valor REAL del Excel
- Respeta productos PENDIENTE (no los actualiza)
- Genera log detallado de cambios

**Beneficio:** 
- Resuelve automáticamente las 58 discrepancias
- Sistema y físico coincidirán
- Desbloquea requisiciones cuando el stock sea suficiente

---

### FASE 2: MARCAR PRODUCTOS PENDIENTES

**Productos que NO han llegado:**
```
PROD-086: Disco Melamina 20
PROD-087: Disco Bonette 19
PROD-098: Cuñas de 3 Pulgadas
PROD-099: Espátula Flexible de 2 pulgadas
```

**Acción:** Agregar campo `estado_recepcion = 'PENDIENTE'` a estos productos

**Resultado:** El sistema no permitirá requisiciones hasta que lleguen

---

### FASE 3: LIBERAR REQUISICIONES BLOQUEADAS

**Después de actualizar stocks en FASE 1:**

**PROD-027 (Escoba plástico grande):**
- Stock actual: 0 → Stock real: 0 (se mantiene en 0)
- ⚠️ PROBLEMA: Las 3 requisiciones piden producto que no existe
- Solución: Revisar si es error de datos o de entrega

**PROD-068 (Pino del Bosque):**
- Stock actual: 2 → Stock real: 0 (se descuenta a 0)
- ⚠️ PROBLEMA: Las 2 requisiciones piden producto que no existe
- Solución: Similar al anterior

---

## Detalles de Discrepancias Principales

| SKU | Producto | Sistema | Real | Δ |
|-----|----------|---------|------|---|
| PROD-065 | Papel Higiénico (Rollo) Dalia | 176 | 175 | -1 |
| PROD-008 | Bolsa Gde 40x48 | 3940 | 2430 | -1510 |
| PROD-009 | Bolsa Chica 24x24 | 13989 | 13800 | -189 |
| PROD-074 | Toalla (Rollo) PETALO | 332 | 142 | -190 |
| PROD-067 | Pastillas media luna sanitizantes | 134 | 124 | -10 |

... y 53 productos más con discrepancias

---

## Próximos Pasos

1. ✓ Ejecutar `corregir_todos_stocks_desde_excel.py`
2. ✓ Verificar que PROD-027 y PROD-068 estén en 0
3. ✓ Investigar por qué las requisiciones piden productos agotados
4. ✓ Marcar 4 productos como PENDIENTE
5. ✓ Ejecutar `verificar_correccion_completa.py`

---

## Estadísticas

- **Total productos en Excel:** 104
- **Productos PENDIENTE:** 4
- **Productos con discrepancias:** 58
- **Requisiciones bloqueadas:** 3
- **Ceros trasladados:** 3 (ya procesados)
