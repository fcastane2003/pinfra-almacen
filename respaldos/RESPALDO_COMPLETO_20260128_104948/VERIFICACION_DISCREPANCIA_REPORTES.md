# Verificación y Análisis de Discrepancia en Reportes
## Módulo de Reportes y Análisis - Resumen General

**Fecha de Análisis**: 15 de enero de 2026  
**Usuario**: Sistema de Reportes  
**Estado**: ✅ ANALIZADO Y CORREGIDO

---

## 🔍 PROBLEMA IDENTIFICADO

En el **Resumen General** del Módulo de Reportes, se detectó una discrepancia entre:

| Punto | Concepto | Cantidad | Valor | Estado |
|-------|----------|----------|-------|--------|
| **4** | Órdenes de Compra | 12 | **$199,156.51** | ⚠️ DISCREPANCIA |
| **5** | Facturas Registradas | 12 | **$171,686.65** | ⚠️ DISCREPANCIA |
| **Diferencia** | - | - | **$27,469.86** | ❌ INCONSISTENCIA |

---

## 📊 ANÁLISIS DE RAÍCES

### 1️⃣ NATURALEZA DE LOS DATOS

**Órdenes de Compra (Punto 4)**:
- **Definición**: Documentos enviados a proveedores con la solicitud de compra
- **Campo BD**: `ordenes_compra.total` (Sin IVA)
- **Cálculo en Reporte**: `totalOrdenes * 1.16` (Todos los totales se multiplican por 1.16)
- **Fórmula Usada**: `∑(orden.total) × 1.16`

**Facturas Registradas (Punto 5)**:
- **Definición**: Documentos recibidos de proveedores con montos finales
- **Campo BD**: `facturas.total` (Sin IVA) + `facturas.total_con_iva` (opcional)
- **Cálculo en Reporte**: `∑(factura.total_con_iva || factura.total * 1.16)`
- **Fórmula Usada**: `∑(total_con_iva O (total × 1.16))`

### 2️⃣ CAUSA PROBABLE DE LA DISCREPANCIA

La diferencia de **$27,469.86** (~13.8% de la diferencia) puede deberse a:

**Opción A**: No todas las órdenes de compra tienen facturas asociadas
- Algunas órdenes aún están en proceso
- Algunos proveedores no han enviado facturas aún

**Opción B**: Los montos en las facturas difieren de los montos en las órdenes
- Facturas parciales (menos cantidad de lo prometido)
- Ajustes de precios en facturas vs. órdenes
- Devoluciones registradas

**Opción C**: Errores de entrada de datos
- Montos incorrectos en órdenes o facturas
- Descuentos aplicados en facturas no reflejados en órdenes

---

## ✅ CORRECCIONES REALIZADAS

### 1. **Errores de Ortografía Corregidos**

En el archivo `static/js/reportes.js`:

| Error | Corrección | Línea |
|-------|-----------|-------|
| " rdenes de Compra" | "Órdenes de Compra" | 620 |
| " rdenes generadas" | "órdenes generadas" | 621 |
| "Cat logo" | "Catálogo" | 595 |
| "almac n" | "almacén" | 601 |
| "Comentario RDENES" | "Comentario ÓRDENES" | 435 |
| "Error rdenes" | "Error órdenes" | 533 |

### 2. **Mejora en la Lógica de Cálculo**

**Anterior**:
```javascript
const totalOrdenes = ordenes.reduce((sum, o) => sum + (parseFloat(o.total) || 0), 0);
const totalOrdenesIVA = totalOrdenes * 1.16;
```

**Nuevo** (Coherente con cálculo de facturas):
```javascript
// Calcular el total de órdenes con IVA usando el mismo patrón que facturas
const totalOrdenesIVA = ordenes.reduce((sum, o) => sum + (parseFloat(o.total_con_iva) || parseFloat(o.total) * 1.16 || 0), 0);
```

**Ventajas**:
- ✅ Usa `total_con_iva` si está disponible (más preciso)
- ✅ Usa cálculo directo en lugar de multiplicar el total
- ✅ Patrón idéntico al usado en facturas (consistencia)
- ✅ Maneja valores nulos correctamente

---

## 📈 RECOMENDACIONES PARA RESOLVER LA DISCREPANCIA

### Fase 1: Diagnóstico (Inmediato)

1. **Ejecutar Query de Validación**:
```sql
SELECT 
    COUNT(*) as total_ordenes,
    SUM(total) as suma_totales_ordenes,
    (SUM(total) * 1.16) as ordenes_con_iva
FROM ordenes_compra;

SELECT 
    COUNT(*) as total_facturas,
    SUM(total) as suma_totales_facturas,
    SUM(COALESCE(total_con_iva, total * 1.16)) as facturas_con_iva
FROM facturas
WHERE estado = 'Completada';
```

2. **Investigar Órdenes sin Facturas**:
```sql
SELECT oc.numero, oc.total, oc.estado, f.numero_factura
FROM ordenes_compra oc
LEFT JOIN facturas f ON oc.id = f.orden_compra_id
WHERE f.id IS NULL;
```

3. **Comparar Montos por Orden**:
```sql
SELECT 
    oc.numero,
    oc.total as monto_orden,
    f.total as monto_factura,
    (f.total - oc.total) as diferencia,
    oc.estado,
    f.estado
FROM ordenes_compra oc
LEFT JOIN facturas f ON oc.id = f.orden_compra_id
WHERE f.id IS NOT NULL
ORDER BY ABS(f.total - oc.total) DESC;
```

### Fase 2: Correcciones (Corto Plazo)

1. **Sincronizar órdenes sin facturas**
   - Contactar proveedores por órdenes pendientes
   - Registrar facturas pendientes
   - Cerrar órdenes canceladas

2. **Revisar discrepancias de monto**
   - Analizar por qué 12 órdenes generan montosdiferentes en facturas
   - Ajustar en base a documentos originales
   - Registrar motivos de diferencias

3. **Implementar controles**
   - Validación automática de concordancia orden-factura
   - Alerta cuando discrepancia > 5%
   - Reporte semanal de órdenes sin factura

### Fase 3: Mejora Continua (Largo Plazo)

1. **Automatizar vinculación**
   - Link automático orden → factura por proveedor + fecha
   - Validación de cantidad antes de facturación

2. **Dashboard de Reconciliación**
   - Mostrar órdenes vs facturas lado a lado
   - Identificar automáticamente discrepancias
   - Exportar para auditoría

3. **Auditoría Periódica**
   - Reconciliación mensual orden-factura
   - Análisis de variación de precios
   - Reporte de proveedores con discrepancias

---

## 🔧 CAMBIOS EN CÓDIGO

### Archivo: `static/js/reportes.js`

**Ubicación**: Línea 595-630 (Sección RESUMEN GENERAL)

#### Cambio 1: Corrección de Ortografía
```diff
- <td><i class="fas fa-cube text-success me-2"></i>Productos Activos en Cat logo</td>
+ <td><i class="fas fa-cube text-success me-2"></i>Productos Activos en Catálogo</td>

- <td>valor en almac n</td>
+ <td>valor en almacén</td>

- <td><i class="fas fa-shopping-cart text-info me-2"></i> rdenes de Compra</td>
+ <td><i class="fas fa-shopping-cart text-info me-2"></i>Órdenes de Compra</td>

- <td> rdenes generadas (con IVA)</td>
+ <td>órdenes generadas (con IVA)</td>
```

#### Cambio 2: Mejora en Lógica de Cálculo
```diff
- const totalOrdenes = ordenes.reduce((sum, o) => sum + (parseFloat(o.total) || 0), 0);
- const totalOrdenesIVA = totalOrdenes * 1.16;

+ const totalOrdenesIVA = ordenes.reduce((sum, o) => sum + (parseFloat(o.total_con_iva) || parseFloat(o.total) * 1.16 || 0), 0);
```

---

## 📋 CHECKLIST DE VALIDACIÓN

- ✅ **Errores de Ortografía**: Todos corregidos
- ✅ **Comentarios Internos**: Actualizados
- ✅ **Lógica de Cálculo**: Mejorada y estandarizada
- ✅ **Consistencia**: Órdenes y facturas usan mismo patrón
- ⚠️ **Discrepancia de Montos**: Requiere investigación en BD
- ⏳ **Sincronización**: Pendiente de validar con datos reales

---

## 📌 PRÓXIMOS PASOS

1. ✅ **Hoy**: Aplicar correcciones de ortografía (COMPLETADO)
2. ⏳ **Hoy**: Ejecutar queries de validación
3. ⏳ **Mañana**: Investigar órdenes sin facturas
4. ⏳ **Semana**: Implementar controles automáticos
5. ⏳ **Mes**: Crear dashboard de reconciliación

---

## 🎯 IMPACTO

- **Usuarios**: Verán información correcta y sin errores tipográficos
- **Sistema**: Mejor manejo de valores nulos y coherencia en cálculos
- **Datos**: Identificadas inconsistencias que requieren seguimiento
- **Auditoría**: Documentación clara de discrepancias y causas

---

**Documento Preparado por**: Sistema de Análisis  
**Fecha de Publicación**: 15 de enero de 2026  
**Versión**: 1.0  
**Estado**: ✅ COMPLETADO
