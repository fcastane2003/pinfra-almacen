# ANÁLISIS DE ERRORES - INVENTARIO DE 104 PRODUCTOS

## RESUMEN GENERAL
- **Productos Correctos (OK)**: 53 ✅
- **Productos con Advertencia** (±1 unidad): 12 ⚠️
- **Productos con Error** (>1 unidad): 39 ❌
- **TOTAL**: 104 productos

---

## 🔴 ERRORES CRÍTICOS (Ordenados por magnitud)

### 1. PROD-009 - Bolsa Chica 24x24
- **Inventario Inicial**: 6,450
- **+ Inventario Recibido**: 10,000
- **- Requisiciones Entregadas**: 496
- **Stock Esperado**: 15,954
- **Stock Real (BD)**: 13,989
- **FALTA: -1,965 unidades** ⚠️ **CRÍTICO**

### 2. PROD-008 - Bolsa Gde 40x48
- **Inventario Inicial**: 700
- **+ Inventario Recibido**: 3,000
- **- Requisiciones Entregadas**: 594
- **Stock Esperado**: 3,106
- **Stock Real (BD)**: 3,940
- **EXCESO: +834 unidades** (Stock sobrevaluado)

### 3. PROD-065 - Papel Higienico (Rollo) Dalia
- **FALTA: -93 unidades**
- Stock Esperado: 269 | Stock Real: 176

### 4. PROD-077 - Fabuloso Concentrado
- **FALTA: -50 unidades**
- Stock Esperado: 100 | Stock Real: 50

### 5. PROD-074 - Toalla (Rollo) PETALO
- **FALTA: -41 unidades**
- Stock Esperado: 373 | Stock Real: 332

### 6. PROD-076 - Jabón Líquido para manos Rojo
- **FALTA: -40 unidades**
- Stock Esperado: 80 | Stock Real: 40

---

## 📊 ANÁLISIS POR TIPO DE DISCREPANCIA

### FALTA DE STOCK (Stock Real < Stock Esperado)
Productos con insuficiencia en inventario:

| # | SKU | Nombre | Falta |
|---|-----|--------|-------|
| 1 | PROD-009 | Bolsa Chica 24x24 | -1,965 |
| 2 | PROD-065 | Papel Higienico (Rollo) Dalia | -93 |
| 3 | PROD-077 | Fabuloso Concentrado | -50 |
| 4 | PROD-074 | Toalla (Rollo) PETALO | -41 |
| 5 | PROD-076 | Jabón Líquido para manos | -40 |
| 6 | PROD-072 | Shampoo para manos | -20 |
| 7 | PROD-003 | Ajax Amonia | -18 |
| 8 | PROD-037 | Guantes Rojo 8 | -16 |
| 9 | PROD-068 | Pino del Bosque | -15 |
| 10 | PROD-043 | Jabón para trastes | -14 |
| 11 | PROD-081 | Lámpara FLC Lineal | -25 |
| 12 | PROD-038 | Hipoclorito al 10% | -22 |
| 13 | PROD-067 | Pastillas media luna sanitizantes | -22 |
| 14 | PROD-036 | Guantes Rojo 7 | -10 |
| 15 | PROD-017 | Escoba plástico Hechicera | -7 |
| 16 | PROD-062 | Micro Fibra Gris | -6 |
| 17 | PROD-086 | Disco Melamina 20 | -5 |
| 18 | PROD-098 | Cuñas de 3 Pulgadas | -5 |
| 19 | PROD-099 | Espátula Flexible de 2 pulgadas | -5 |
| 20 | PROD-040 | Jabón con cloro | -4.5 |
| 21 | PROD-095 | Fibra para Trastes Verde con Amarillo | -3 |
| 22 | PROD-029 | Fibra Blanca | -2 |
| 23 | PROD-031 | Fibra Verde | -2 |
| 24 | PROD-084 | Lámpara Led Illux TL-1530 | -2 |

### EXCESO DE STOCK (Stock Real > Stock Esperado)
Productos con más inventario del esperado:

| # | SKU | Nombre | Exceso |
|---|-----|--------|--------|
| 1 | PROD-008 | Bolsa Gde 40x48 | +834 |
| 2 | PROD-032 | Franela Blanca | +25 |
| 3 | PROD-058 | Micro Fibra Amarilla | +22 |
| 4 | PROD-060 | Micro Fibra Azul | +16 |
| 5 | PROD-066 | Papel Higienico Petalo (colchón) | +14 |
| 6 | PROD-030 | Fibra Negra | +13 |
| 7 | PROD-034 | Guantes Amarillo 8 | +4 |
| 8 | PROD-046 | Limpia vidrios Azul | +4 |
| 9 | PROD-047 | Limpiador multiusos (fabuloso) | +4 |
| 10 | PROD-056 | Mechudo | +4 |
| 11 | PROD-088 | Guantes Rojo 9 | +5 |
| 12 | PROD-002 | Aceite lustrador para madera Rojo Botella | +2 |
| 13 | PROD-028 | Fabuloso | +2 |
| 14 | PROD-063 | Micro Fibra Verde | +2 |
| 15 | PROD-078 | Guantes Amarillo 9 | +2 |

---

## ⚠️ ADVERTENCIAS (Diferencia ≤ 1 unidad)

| # | SKU | Nombre | Diferencia |
|---|-----|--------|------------|
| 1 | PROD-012 | Bomba destapacaños | +1.0 |
| 2 | PROD-018 | Cloralex | +1.0 |
| 3 | PROD-019 | Cubeta Verde | +1.0 |
| 4 | PROD-020 | Detergente en Polvo | -1.0 |
| 5 | PROD-022 | Disco Bonet Canela | -1.0 |
| 6 | PROD-033 | Guantes Amarillo 7 | -1.0 |
| 7 | PROD-044 | Jalador para Piso | -1.0 |
| 8 | PROD-045 | Jalador para vidrios | -1.0 |
| 9 | PROD-049 | Limpiador para madera - Pledge | +1.0 |
| 10 | PROD-059 | Micro Fibra Amarilla (ch) | -1.0 |
| 11 | PROD-069 | Pinol | +1.0 |
| 12 | PROD-085 | Jalador para vidrios con esponja | -1.0 |

---

## 📝 PRODUCTOS CORRECTOS (53)

PROD-001, PROD-004, PROD-005, PROD-006, PROD-007, PROD-010, PROD-011, PROD-013, PROD-014, PROD-015, PROD-016, PROD-021, PROD-023, PROD-024, PROD-025, PROD-026, PROD-027, PROD-035, PROD-039, PROD-041, PROD-042, PROD-048, PROD-050, PROD-051, PROD-052, PROD-053, PROD-054, PROD-055, PROD-057, PROD-061, PROD-064, PROD-070, PROD-071, PROD-073, PROD-075, PROD-079, PROD-080, PROD-082, PROD-083, PROD-087, PROD-089, PROD-090, PROD-091, PROD-092, PROD-093, PROD-094, PROD-096, PROD-097, PROD-100, PROD-101, PROD-102, PROD-103, PROD-104

---

## 🔍 PATRONES OBSERVADOS

### 1. **Bolsas Plásticas (Productos principales)**
Los dos productos más grandes (Bolsa Chica y Bolsa Gde) tienen discrepancias significativas:
- PROD-009 (Bolsa Chica): **FALTA de 1,965 unidades** (posible entrega parcial registrada incorrectamente)
- PROD-008 (Bolsa Gde): **EXCESO de 834 unidades** (posible duplicación en registro)

### 2. **Productos de Papel/Higiene**
Mostran deficiencias consistentes:
- PROD-065 (Papel Higiénico Dalia): -93
- PROD-077 (Fabuloso): -50
- PROD-074 (Toalla PETALO): -41
- PROD-076 (Jabón Líquido): -40
- PROD-072 (Shampoo): -20

**Posible causa**: Problemas en el registro de requisiciones entregadas o entregas parciales no documentadas.

### 3. **Guantes (Múltiples referencias)**
Varios productos de guantes tienen errores menores (±1 a ±5 unidades):
- PROD-036 (Guantes Rojo 7): -10
- PROD-034 (Guantes Amarillo 8): +4
- PROD-088 (Guantes Rojo 9): +5

**Posible causa**: Diferencias en conteos físicos vs. registros de requisiciones.

### 4. **Micro Fibras (Múltiples referencias)**
Distribución inconsistente entre stock esperado y real:
- PROD-058 (Micro Fibra Amarilla): +22
- PROD-060 (Micro Fibra Azul): +16
- PROD-062 (Micro Fibra Gris): -6
- PROD-063 (Micro Fibra Verde): +2

**Posible causa**: Conteos físicos incorrectos o cambios de categoría de productos no registrados.

---

## 📋 PRÓXIMOS PASOS RECOMENDADOS

1. **Validación de Órdenes de Compra** (PROD-008, PROD-009)
   - Verificar recepción de OC para bolsas plásticas
   - Comparar con documentos de entrada al almacén

2. **Auditoría de Requisiciones** (PROD-065, PROD-074, PROD-076, PROD-077)
   - Verificar requisiciones entregadas vs. stock actual
   - Buscar entregas parciales no documentadas

3. **Conteo Físico** 
   - Hacer recuento físico de los 39 productos con error
   - Registrar valores reales en nuevo ciclo de inventario

4. **Correcciones en BD**
   - Para productos con FALTA: aumentar stock_actual
   - Para productos con EXCESO: reducir stock_actual (según conteo)
   - Para ADVERTENCIAS: ajustar ±1 unidad según conteo físico

5. **Revisión de Requisiciones Entregadas**
   - Especialmente los 14+ productos con FALTA considerable
   - Buscar registros duplicados o pérdidas no documentadas

---

**Generado**: 2026-01-22 15:47  
**Formato**: Análisis automatizado de discrepancias de inventario
**Base**: 104 productos validados contra BD
