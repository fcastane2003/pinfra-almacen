# Arquitectura del Sistema de Trazabilidad FIFO

## 📋 Resumen Ejecutivo

El sistema de **Trazabilidad FIFO (PEPS)** es un módulo especializado del almacén que rastrea inventario usando la lógica de **"Primero Entra, Primero Sale"**. Este documento explica:

1. **Cómo está diseñado el sistema**
2. **Qué son los "lotes" y cómo se relacionan con órdenes y facturas**
3. **De dónde vienen los datos de trazabilidad**
4. **Cómo se muestra la información al usuario**

---

## 🏗️ Diseño del Sistema

### Componentes Principales

```
┌─────────────────────────────────────────────────────────┐
│              SISTEMA DE TRAZABILIDAD FIFO               │
└─────────────────────────────────────────────────────────┘
           ↓                        ↓                   ↓
    ┌──────────────┐    ┌─────────────────┐    ┌───────────────┐
    │ Entrada FIFO │    │ Orden de Compra │    │  Factura      │
    │   (Lotes)    │    │   (Orden)       │    │  (Invoice)    │
    └──────────────┘    └─────────────────┘    └───────────────┘
           ↓                        ↓                   ↓
    Registra cada             Define qué         Confirma
    lote de producto          productos          detalles
                              se pedirán         del pago
```

### Tablas de Base de Datos

| Tabla | Propósito | Relación |
|-------|-----------|----------|
| `ordenes_compra` | Orden de compra emitida | Padre de lotes |
| `trazabilidad_lotes_fifo` | Registro de cada lote recibido | Hijo de OC, vinculado a factura |
| `facturas` | Comprobante de pago | Vinculada a 1 OC |
| `ordenes_compra_detalle` | Desglose de productos por OC | Define qué productos en cada OC |
| `productos` | Catálogo de productos | Vinculado a cada lote |
| `proveedores` | Información del proveedor | Vinculado a cada lote |

---

## 🎯 ¿Qué es un "LOTE"?

### Definición Técnica

Un **LOTE** es una **subdivisión de una Orden de Compra** utilizada para rastrear productos en el almacén usando la lógica FIFO.

### Estructura de un Lote

```
LOTE = {
  numero_lote:          "OC-910"           // Identifica el lote (NOW: OC number)
  orden_compra:         910                // OC padre
  factura:              "FAC-A4330"        // Factura asociada
  producto:             "Hipoclorito 10%"  // Qué producto
  cantidad_inicial:     20                 // Cuánto se recibió
  cantidad_disponible:  20                 // Cuánto queda sin usar
  cantidad_distribuida: 0                  // Cuánto se ha sacado
  fecha_entrada:        2025-12-08         // Cuándo llegó
  proveedor:            "COFUTRA"          // De quién
  estado:               "Disponible"       // ¿Hay stock?
}
```

### Ejemplo Real

```
╔═══════════════════════════════════════════════════════════════╗
║           ORDEN DE COMPRA OC-910 de COFUTRA                  ║
║           Factura: FAC-A4330                                 ║
╠═══════════════════════════════════════════════════════════════╣
║  Lote 1: Hipoclorito 10%           → 20 unidades              ║
║  Lote 2: Jabón Líquido (rojo)      → 40 unidades              ║
║  Lote 3: Jabón para trastes        → 20 unidades              ║
║  Lote 4: Fabuloso Concentrado      → 20 unidades              ║
║  Lote 5: Master Trapeador          → 9 unidades               ║
║  ... (13 productos más)                                       ║
╠═══════════════════════════════════════════════════════════════╣
║  Total: 100 unidades en 18 lotes de la OC-910                ║
║  Proveedor: COFUTRA                                           ║
║  Fecha Entrada: 2025-12-08                                   ║
║  Factura: FAC-A4330 ($7,011)                                 ║
╚═══════════════════════════════════════════════════════════════╝
```

---

## 🔗 Relaciones: Lotes ↔ Órdenes ↔ Facturas

### NO Son Lo Mismo

| Concepto | Definición | Cantidad |
|----------|-----------|----------|
| **Orden de Compra (OC)** | Solicitud para comprar productos | 1 por compra |
| **Factura** | Comprobante de pago | 1 por OC (1:1) |
| **Lote FIFO** | Registro de cada producto recibido | MUCHOS por OC |

### Diagrama de Relación

```
1 ORDEN (OC-910)
    ├── 1 FACTURA (FAC-A4330)
    │   └── Vinculada a: Proveedor, Fecha pago, Total
    │
    ├── 18 LOTES FIFO
    │   ├── Lote 1: Hipoclorito (20 uni)
    │   ├── Lote 2: Jabón Rojo (40 uni)
    │   ├── Lote 3: Jabón Trastes (20 uni)
    │   └── ... Lotes 4-18
    │
    └── 18 Detalles de OC (uno por producto)
        └── Cada detalle especifica: producto, cantidad, precio
```

### Caso Real: OC-910

```
OrdenCompra:
  id: 9
  numero: "OC-910"
  proveedor_id: 2 (COFUTRA)
  fecha_creacion: 2025-12-08
  total: $7,011

Factura (vinculada a OC-910):
  numero_factura: "FAC-A4330"
  orden_compra_id: 9
  proveedor_id: 2 (COFUTRA)
  fecha_factura: 2025-12-08
  total: $7,011

TrazabilidadLotesFifo (18 registros):
  [0] numero_lote: "OC-910"
      producto_id: 38 (Hipoclorito 10%)
      orden_compra_id: 9
      cantidad_inicial: 20
      
  [1] numero_lote: "OC-910"
      producto_id: 76 (Jabón Líquido Rojo)
      orden_compra_id: 9
      cantidad_inicial: 40
      
  ... [2-17] más lotes ...
```

---

## 📊 De Dónde Vienen los Datos

### Antes (Test Data) ❌

```python
# Archivo: create_trazabilidad_data.py (ELIMINADO)
# Generaba datos ficticios para demostración

LOTE-1-001  10 unidades
LOTE-1-002  10 unidades
LOTE-2-001  10 unidades
... (9 lotes de prueba)
```

### Ahora (Real Data) ✅

```python
# Archivo: load_real_trazabilidad.py (ACTIVO)

1. Obtiene todas las OrdenCompra que tienen Factura
   → Encuentra 10 OCs reales (OC-901 a OC-927)

2. Para cada OC, itera sus productos
   → Encuentra detalles de cada producto en esa OC

3. Crea TrazabilidadLotesFifo para cada producto
   → 1 lote por producto por OC
   → Resultado: ~100 lotes reales

4. Vincula automáticamente:
   → numero_lote: número de OC (ej: "OC-910")
   → numero_factura: de la factura asociada (ej: "FAC-A4330")
   → proveedor: del proveedor de la OC
   → cantidad: de los detalles de la OC
   → fecha: de la fecha de creación de la OC
```

### Proceso de Carga

```
PASO 1: Limpiar datos antiguos
────────────────────────────────
DELETE FROM trazabilidad_lotes_fifo 
WHERE numero_lote LIKE 'LOTE-%'
→ Eliminados 9 lotes de prueba

PASO 2: Obtener OCs reales
────────────────────────────────
SELECT OrdenCompra.* 
FROM ordenes_compra
WHERE orden_compra_id IN (
  SELECT DISTINCT orden_compra_id FROM facturas
)
→ Encontradas 10 OCs con facturas

PASO 3: Crear lotes desde OCs
────────────────────────────────
FOR EACH orden_compra:
  FOR EACH detalle_producto:
    CREATE TrazabilidadLotesFifo
      numero_lote = orden_compra.numero
      producto_id = detalle.producto_id
      cantidad_inicial = detalle.cantidad
      orden_compra_id = orden_compra.id
      proveedor_id = orden_compra.proveedor_id
      ...

→ Creados 100 lotes reales
```

---

## 🖥️ Cómo Se Muestra en la Interfaz

### Cambios en la Visualización

#### ANTES (Test Data)
```
┌─────────┬──────────┬──────────┬──────────┐
│ LOTE    │ Entrada  │ Distrib. │ Dispon.  │
├─────────┼──────────┼──────────┼──────────┤
│ LOTE-1  │    10    │    0     │    10    │
│ LOTE-2  │    10    │    0     │    10    │
│ LOTE-3  │    10    │    2     │     8    │
│ LOTE-4  │    10    │    0     │    10    │
└─────────┴──────────┴──────────┴──────────┘
```

#### AHORA (Real Data) ✅
```
┌──────────────────────────┬──────────┬──────────┬──────────┐
│ OC# | FACTURA#           │ Entrada  │ Distrib. │ Dispon.  │
├──────────────────────────┼──────────┼──────────┼──────────┤
│ OC-908 | FAC-19000035877 │   25     │    0     │    25    │
│ OC-909 | FAC-19000035998 │   252    │    0     │   252    │
│ OC-910 | FAC-A4330       │   20     │    0     │    20    │
│ OC-927 | FAC-19000036747 │   264    │    0     │   264    │
└──────────────────────────┴──────────┴──────────┴──────────┘
```

### Información Mostrada

Cada lote ahora muestra:
- **OC# | Factura#**: Identificación clara del origen (OC y comprobante)
- **Cantidad Entrada**: Cuántas unidades se recibieron
- **Cantidad Distribuida**: Cuántas se han usado en requisiciones
- **Disponible**: Cuántas quedan sin usar
- **Fecha Entrada**: Cuándo llegó el lote
- **Estado**: Disponible, Parcial, o Agotado

---

## 🔄 Flujo Completo: De Compra a Salida

```
┌─────────────────────────────────────────────────────────────┐
│                    FLUJO FIFO COMPLETO                      │
└─────────────────────────────────────────────────────────────┘

1. CREAR ORDEN DE COMPRA
   ┌──────────────────────────────────┐
   │ OC-910 para COFUTRA              │
   │ - Hipoclorito 10% (20 uni)       │
   │ - Jabón Rojo (40 uni)            │
   │ - Jabón Trastes (20 uni)         │
   │ ... (15 productos más)           │
   └──────────────────────────────────┘
           ↓
2. RECIBIR FACTURA
   ┌──────────────────────────────────┐
   │ Factura FAC-A4330                │
   │ Vinculada a OC-910               │
   │ Total: $7,011                    │
   └──────────────────────────────────┘
           ↓
3. REGISTRAR ENTRADA (CREAR LOTES)
   ┌──────────────────────────────────┐
   │ Se crean 18 lotes FIFO:          │
   │ ├─ OC-910: Hipoclorito (20)      │
   │ ├─ OC-910: Jabón Rojo (40)       │
   │ └─ OC-910: ... (16 más)          │
   │ Estado: "Disponible"             │
   └──────────────────────────────────┘
           ↓
4. VISUALIZAR EN INVENTARIO
   ┌──────────────────────────────────┐
   │ Producto: Hipoclorito 10%        │
   │ Stock Total: 20 unidades         │
   │                                  │
   │ Trazabilidad FIFO:               │
   │ OC-910 | FAC-A4330: 20 disp.    │
   │ (Lote más antiguo - se usará     │
   │  primero por FIFO)               │
   └──────────────────────────────────┘
           ↓
5. CREAR REQUISICIÓN (SALIDA)
   ┌──────────────────────────────────┐
   │ REQ-001: Pedir 5 Hipoclorito     │
   │                                  │
   │ Sistema automáticamente:         │
   │ - Toma del lote FIFO más viejo   │
   │   (OC-910 | FAC-A4330)           │
   │ - Reduce: 20 - 5 = 15 disponible │
   └──────────────────────────────────┘
           ↓
6. LOTE PARCIAL
   ┌──────────────────────────────────┐
   │ OC-910 | FAC-A4330              │
   │ Entrada: 20                      │
   │ Distribuida: 5                   │
   │ Disponible: 15                   │
   │ Estado: "Parcial"                │
   └──────────────────────────────────┘
           ↓
7. AGOTAR LOTE
   ┌──────────────────────────────────┐
   │ REQ-002: Pedir 15 Hipoclorito    │
   │ Sistema:                         │
   │ - Usa los 15 restantes de OC-910 │
   │ - Disponible: 0                  │
   │ - Estado: "Agotado"              │
   └──────────────────────────────────┘
```

---

## 📈 Datos Reales Cargados

### Órdenes de Compra Activas

| OC | Factura | Proveedor | Fecha | Total | Lotes |
|----|---------|-----------|-------|-------|-------|
| OC-901 | FAC-COFUTRA001 | COFUTRA | 2025-12-08 | $7,011 | 2 |
| OC-902 | FAC-COFUTRA002 | COFUTRA | 2025-12-08 | $3,005 | 2 |
| OC-903 | FAC-P1234 | PROVEEDORA | 2025-12-08 | $4,002 | 3 |
| OC-908 | FAC-19000035877 | COFUTRA | 2025-12-03 | $6,006 | 3 |
| OC-909 | FAC-19000035998 | ABASTO | 2025-12-08 | $8,008 | 9 |
| OC-910 | FAC-A4330 | COFUTRA | 2025-12-08 | $7,011 | 18 |
| OC-927 | FAC-19000036747 | ABASTO | 2026-01-06 | $9,047 | 9 |
| ... | ... | ... | ... | ... | ... |

### Total de Lotes Creados: **100**

- Distribuidos entre 10 órdenes de compra
- Cada lote vinculado a su factura correspondiente
- Cada lote con cantidades reales de productos
- Fechas de entrada reales

---

## 🔐 Seguridad y Auditoría

### Campos de Auditoría por Lote

```python
{
  "id": 1,
  "numero_lote": "OC-910",           # QUÉ (identificador)
  "producto_id": 38,                 # QUITÓ PRODUCTO
  "orden_compra_id": 9,              # DESDE QUÉ OC
  "numero_factura": "FAC-A4330",     # CON QUÉ FACTURA
  "proveedor_id": 2,                 # DE QUIÉN
  "cantidad_inicial": 20,            # CUÁNTO
  "cantidad_disponible": 20,         # CUÁNTO QUEDA
  "cantidad_distribuida": 0,         # CUÁNTO SE USÓ
  "fecha_entrada": "2025-12-08",     # CUÁNDO
  "estado": "Disponible",            # ESTADO ACTUAL
  "creado_en": "2026-01-08T...",     # TIMESTAMP CREACIÓN
  "actualizado_en": "2026-01-08T..." # ÚLTIMA ACTUALIZACIÓN
}
```

### Trazabilidad Completa

✅ Cada lote es rastreable hasta:
- La orden de compra original
- El comprobante de pago (factura)
- El proveedor
- La fecha exacta de recepción
- Cada requisición que lo utiliza

---

## 🎯 Casos de Uso

### Caso 1: Verificar Trazabilidad de Producto

**Usuario**: "¿De dónde vino este Hipoclorito?"

**Respuesta**:
```
Hipoclorito 10% (20 unidades)
└─ Lote: OC-910 | FAC-A4330
   ├─ Orden: OC-910
   ├─ Factura: FAC-A4330
   ├─ Proveedor: COFUTRA
   ├─ Fecha: 2025-12-08
   └─ Stock Disponible: 20
```

### Caso 2: Control de Calidad por Fecha

**Usuario**: "¿Cuáles productos llegaron en diciembre?"

**Respuesta**: Sistema filtra por fecha_entrada y muestra todos los lotes de esa fecha.

### Caso 3: Auditoría de Factura

**Usuario**: "¿Qué se incluyó en la factura FAC-A4330?"

**Respuesta**: Sistema busca todos los lotes con FAC-A4330 y lista productos/cantidades.

---

## 🔧 Modificaciones Realizadas

### Archivos Creados
- ✅ `load_real_trazabilidad.py` - Script para cargar datos reales
- ✅ `ARQUITECTURA_TRAZABILIDAD_FIFO.md` - Este documento

### Archivos Modificados
- ✅ `src/models/trazabilidad_fifo.py` - Agregó campo `numero_factura` a `to_dict()`
- ✅ `static/js/trazabilidad_fifo.js` - Modificó vista para mostrar "OC# | Factura#"

### Archivos Eliminados
- ✅ `create_trazabilidad_data.py` - Datos de prueba ya no necesarios
- ✅ Test lotes: LOTE-1-001 hasta LOTE-3-003 (9 registros)

---

## 📝 Resumen

| Aspecto | Antes | Ahora |
|--------|-------|-------|
| **Datos** | 9 lotes ficticios | 100 lotes reales |
| **Origen** | Script de prueba | Órdenes de compra reales |
| **Identificación** | LOTE-X-YYY | OC-### \| FAC-XXXXX |
| **Trazabilidad** | Limitada | Completa (OC + Factura) |
| **Proveedores** | Ficticios | Reales (COFUTRA, ABASTO, etc.) |
| **Facturas** | No vinculadas | Vinculadas a cada OC |
| **Control** | Demostrativo | Operacional |

---

## 📞 Preguntas Frecuentes

**P: ¿Un lote siempre es un solo producto?**
R: Sí, en nuestro diseño cada lote FIFO = 1 producto de 1 OC. Esto permite rastreo preciso.

**P: ¿Puedo tener múltiples lotes del mismo producto?**
R: Sí, si vienen de diferentes OCs o en diferentes fechas. El sistema usa FIFO para determinar cuál usar primero.

**P: ¿Qué pasa cuando se agota un lote?**
R: El estado cambia a "Agotado" y el sistema automáticamente usa el siguiente lote FIFO más antiguo en requisiciones futuras.

**P: ¿Puedo ver histórico de movimientos?**
R: Sí, la tabla `distribucion_salidas_lote` registra cada movimiento lote-a-requisición.

**P: ¿Por qué aparece "OC# | Factura#"?**
R: Proporciona trazabilidad bidireccional: identificas tanto el pedido como el comprobante de pago en una sola referencia.

---

**Documento generado**: 2026-01-08  
**Versión del Sistema**: Almacén PINFRA v2.0 - Fase 4  
**Datos Reales**: Cargados y operacionales ✅
