# FASE 1.2: DIAGNÓSTICO Y CORRECCIÓN DE COSTO PROMEDIO

## Resultados de Validación

### Resumen de Discrepancias
- **Productos Correctos**: 31 (29.81%)
- **Productos con Discrepancia**: 30 (28.85%)
- **Productos sin Facturas**: 43 (41.35%)
- **TOTAL VALIDADO**: 104 productos

### Análisis de Discrepancias

Las discrepancias en costo_promedio indican que el campo no se está actualizando automáticamente cuando se registran facturas.

#### Ejemplos de Discrepancias:
1. **Ajax amonia (g)** - SKU: PROD-003
   - Costo en BD: $10.02
   - Costo esperado: $24.00
   - Diferencia: $13.98
   - Facturas: 2

2. **Escoba de mijo** - SKU: PROD-026
   - Costo en BD: $13.16
   - Costo esperado: $56.92
   - Diferencia: $43.76
   - Facturas: 1

3. **Fabuloso** - SKU: PROD-028
   - Costo en BD: $16.38
   - Costo esperado: $26.00
   - Diferencia: $9.62
   - Facturas: 2

### Causa Raíz

El campo `costo_promedio` en la tabla `productos` no se actualiza automáticamente cuando:
1. Se registra una nueva factura
2. Se cambia el precio unitario en un detalle de factura
3. Se actualiza la cantidad en un detalle de factura

## Solución Propuesta

### Opción 1: Auto-recalcular (Recomendado)
Crear un script que:
1. Identifique todos los productos con discrepancias
2. Recalcule costo_promedio basado en facturas: `sum(cantidad * precio) / sum(cantidad)`
3. Actualice automáticamente en la BD
4. Genere reporte de cambios

### Opción 2: Agregar Trigger en BD
Crear trigger que recalcule costo_promedio cuando:
- Se crea/actualiza FacturaDetalle
- Se cambia estado de Factura a "Completada"

### Opción 3: Implementar en Código
Agregar método en modelo Producto que:
- Se ejecute al guardar factura
- Recalcule automáticamente

## Siguiente Paso

Procederé con **Opción 1** para:
1. Recalcular todos los costos de forma segura
2. Generar audit trail
3. Validar resultados
4. Luego implementar Opción 2 (trigger) para futuro
