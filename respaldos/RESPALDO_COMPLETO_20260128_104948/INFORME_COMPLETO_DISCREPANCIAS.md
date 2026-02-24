# INFORME DETALLADO DE DISCREPANCIAS Y PLAN DE ACCIÓN

**Fecha:** 23 de Enero de 2026  
**Archivo fuente:** `REPORTE_DISCREPANCIAS.xlsx`  
**Datos:** 104 productos con inventario físico validado

---

## 1. SITUACIÓN ACTUAL

### Discrepancias Identificadas

#### A. Productos PENDIENTE (No recibidos - 4 productos)
Estos productos tienen órdenes de compra pero NO han llegado físicamente:

```
PROD-086  Disco Melamina 20               OC: 5  unidades
PROD-087  Disco Bonette 19                OC: 11 unidades
PROD-098  Cuñas de 3 Pulgadas             OC: 5  unidades
PROD-099  Espátula Flexible de 2 pulgadas OC: 5  unidades

Total OC pendiente de recibir: 26 unidades
```

**Acción requerida:** Marcar como "PENDIENTE" en sistema (no actualizar stock)

---

#### B. Requisiciones BLOQUEADAS (3 requisiciones)
El sistema bloquea estas requisiciones por stock insuficiente:

```
REQ-230126-025  Escoba plástico grande    Solicitante: Belem Garibay      23/01/2026
REQ-230126-035  Pino del Bosque           Solicitante: Armando Hernandez  23/01/2026
REQ-230126-039  Pino del Bosque           Solicitante: Rosa Isela         23/01/2026
```

**Problema raíz:**
- PROD-027 (Escoba plástico grande): Sistema = 0, Real = 0
- PROD-068 (Pino del Bosque): Sistema = 2, Real = 0

**Acción requerida:** Investigar qué pasó con estos productos (se entregaron más de lo que había)

---

#### C. Discrepancias Sistema vs Real (58 productos)

Los datos reales del Excel no coinciden con lo que marca el sistema actualmente.

**Ejemplo de productos con mayor diferencia:**

| SKU | Producto | Sistema | Real | Δ | Tipo |
|-----|----------|---------|------|---|------|
| PROD-008 | Bolsa Gde 40x48 | 3,940 | 2,430 | -1,510 | Sobre-consumo |
| PROD-074 | Toalla (Rollo) PETALO | 332 | 142 | -190 | Sobre-consumo |
| PROD-009 | Bolsa Chica 24x24 | 13,989 | 13,800 | -189 | Sobre-consumo |
| PROD-067 | Pastillas media luna sanitizantes | 134 | 124 | -10 | Sobre-consumo |
| PROD-065 | Papel Higiénico (Rollo) Dalia | 176 | 175 | -1 | Sobre-consumo |

**Tipo de discrepancias:**
- **Sobre-consumo:** Real < Sistema (se usó más de lo contabilizado)
- **Sub-consumo:** Real > Sistema (hay más de lo esperado - raro)

**Acción requerida:** Actualizar stock_actual a los valores REALES

---

#### D. Productos con Ceros Trasladados (3 productos - YA PROCESADOS)

```
PROD-075  Bolsa G 40x48 (Trasladado a PROD-008)
PROD-076  Jabón Líquido para manos Rojo (Trasladado)
PROD-077  Fabuloso Concentrado (Trasladado)
```

**Estado:** ✓ Ya manejados, mantener en 0

---

## 2. PLAN DE ACCIÓN

### FASE 1: ACTUALIZACIÓN MASIVA DE STOCKS

**Script:** `correccion_completa.py`

```bash
python correccion_completa.py
```

**Qué hace:**
1. Lee REPORTE_DISCREPANCIAS.xlsx
2. Para cada producto:
   - Si Real = "PENDIENTE" → No actualizar
   - Si Real ≠ Sistema → Actualizar stock_actual = Real
3. Crea movimientos de inventario (auditoría)
4. Registra cambios en BD

**Resultado esperado:**
- ✓ 58 productos actualizados
- ✓ Stock_actual = Real Físico para todos
- ✓ Sistema y realidad sincronizados
- ✓ Auditoría completa de cambios

**Tiempo estimado:** 2-3 minutos

---

### FASE 2: INVESTIGAR REQUISICIONES BLOQUEADAS

**Después de ejecutar FASE 1:**

**PROD-027: Escoba plástico grande**
```
Fórmula: Inicial (2) + OC (0) - Req (2) = Esperado (0)
Realidad: Stock = 0 ✓

Requisiciones que piden este producto:
- REQ-230126-025 (Belem Garibay) - ¿Por qué pide si no hay?
```

**PROD-068: Pino del Bosque**
```
Fórmula: Inicial (20) + OC (12) - Req (15) = Esperado (17)
Sistema actual: 2
Real Físico: 0 ← Se descuenta en FASE 1

Requisiciones que piden este producto:
- REQ-230126-035 (Armando Hernandez)
- REQ-230126-039 (Rosa Isela)
```

**Investigación necesaria:**
- ¿Se entregaron productos sin registrar en requisiciones?
- ¿Hay devoluciones no procesadas?
- ¿Error en datos iniciales del Excel?

**Sugerencia:** Consultar con Belem, Armando y Rosa sobre el estado de sus requisiciones

---

### FASE 3: MARCAR PRODUCTOS PENDIENTE

**Después de FASE 1, productos a marcar:**

```
PROD-086  Disco Melamina 20               (OC: 5)
PROD-087  Disco Bonette 19                (OC: 11)
PROD-098  Cuñas de 3 Pulgadas             (OC: 5)
PROD-099  Espátula Flexible de 2 pulgadas (OC: 5)
```

**Acción en sistema:**
- Ir a cada producto
- Agregar observación: "Pendiente de recepción desde [fecha]"
- O crear campo `estado_recepcion = "PENDIENTE"`

**Resultado:**
- ✓ Sistema no permitirá requisiciones para estos productos
- ✓ Auditoría clara de qué está esperándose

---

### FASE 4: VERIFICACIÓN FINAL

**Script:** `verificar_correccion_completa.py`

```bash
python verificar_correccion_completa.py
```

**Validaciones:**
- ✓ Stock_actual = Real Físico (sin diferencias > 0.1%)
- ✓ Requisiciones desbloqueadas (si hay stock)
- ✓ 4 productos marcados como PENDIENTE
- ✓ Auditoría de movimientos correcta

---

## 3. DATOS DETALLADOS POR CATEGORÍA

### Categoría 1: Limpieza (Cambios significativos)

| SKU | Producto | Sistema | Real | Δ |
|-----|----------|---------|------|---|
| PROD-008 | Bolsa Gde 40x48 | 3,940 | 2,430 | -1,510 |
| PROD-009 | Bolsa Chica 24x24 | 13,989 | 13,800 | -189 |
| PROD-046 | Limpia vidrios Azul(g) | 28 | 28 | 0 |

### Categoría 2: Papel (Cambios significativos)

| SKU | Producto | Sistema | Real | Δ |
|-----|----------|---------|------|---|
| PROD-065 | Papel Higiénico (Rollo) Dalia | 176 | 175 | -1 |
| PROD-074 | Toalla (Rollo) PETALO | 332 | 142 | -190 |
| PROD-066 | Papel Higiénico Petalo (colchón) | 375 | 375 | 0 |

### Categoría 3: Desinfectantes (Cambios)

| SKU | Producto | Sistema | Real | Δ |
|-----|----------|---------|------|---|
| PROD-003 | Ajax Amonia (g) | 36 | 36 | 0 |
| PROD-018 | Cloralex | 50 | 50 | 0 |
| PROD-067 | Pastillas media luna sanitizantes | 134 | 124 | -10 |

---

## 4. ESTADÍSTICAS RESUMIDAS

```
Total de productos en Excel:          104
├─ Productos PENDIENTE:               4
├─ Productos con discrepancias:       58
├─ Requisiciones bloqueadas:          3
├─ Ceros trasladados (procesados):    3
└─ Productos correctos (sin cambios): 36

Movimientos de inventario que se crearán: 58 (uno por cada cambio)
Unidades totales afectadas: ~3,500+
```

---

## 5. ORDEN DE EJECUCIÓN

```
Paso 1: Ejecutar correccion_completa.py
        ↓
Paso 2: Revisar output (debe mostrar 58 actualizaciones)
        ↓
Paso 3: Investigar requisiciones bloqueadas (PROD-027, PROD-068)
        ↓
Paso 4: Marcar 4 productos como PENDIENTE
        ↓
Paso 5: Ejecutar verificar_correccion_completa.py
        ↓
Paso 6: Generar reporte final
```

**Tiempo total estimado:** 30-45 minutos (incluye investigación manual)

---

## 6. CONSIDERACIONES IMPORTANTES

⚠️ **ADVERTENCIAS:**

1. **Stock CERO en productos solicitados:** Las 3 requisiciones piden productos que NO existen
   - Esto sugiere que hubo entregas no registradas
   - O hay error en datos iniciales del Excel

2. **Cambios grandes (>100 unidades):** PROD-008 (1,510 unidades menos)
   - Verificar si es correcto
   - Podría ser consumo no registrado

3. **Productos PENDIENTE:** Esperar físicamente antes de desbloquear (26 unidades)
   - No actualizar stock hasta que lleguen

4. **Auditoría:** Todos los cambios quedarán registrados
   - Usuario: admin
   - Tipo: AJUSTE_INVENTARIO
   - Referencia: CORRECCION_EXCEL

---

## 7. ARCHIVOS GENERADOS

```
✓ REPORTE_DISCREPANCIAS_ANALISIS.md        ← Resumen rápido
✓ INFORME_COMPLETO_DISCREPANCIAS.md        ← Este archivo (detallado)
✓ correccion_completa.py                   ← Script de corrección
✓ verificar_correccion_completa.py         ← Script de verificación
✓ leer_excel_discrepancias.py              ← Script de lectura
```

---

## 8. PREGUNTAS PENDIENTES PARA ACLARAR

1. ¿Por qué PROD-027 y PROD-068 están en 0 si hay requisiciones que los solicitan?
2. ¿Se puede confirmar que los datos del Excel "Real" son correctos?
3. ¿Hay pérdidas de inventario documentadas?
4. ¿Las 3 requisiciones bloqueadas se completaron o están realmente pendientes?

---

**Autor:** Sistema de Análisis Automatizado  
**Fecha:** 23 de Enero de 2026  
**Estado:** Listo para ejecutar FASE 1
