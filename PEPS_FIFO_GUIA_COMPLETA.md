# 📊 MÓDULO PEPS/FIFO - GUÍA COMPLETA

**Fecha:** 15 de enero de 2026  
**Módulo:** Reportes y Análisis - PEPS/FIFO

---

## 1. ¿QUÉ ES PEPS/FIFO?

### Definición
- **PEPS** = Primeras Entradas, Primeras Salidas (español)
- **FIFO** = First In, First Out (inglés)

Es un **método de valuación de inventario** que asume que los productos que entraron primero son los primeros en salir.

### Principio
```
ENTRADA (más antiguo)  →  LOTE 1  →  SALIDA PRIMERO
ENTRADA (más nuevo)    →  LOTE 2  →  SALIDA SEGUNDO
```

### Ejemplo Real
```
Enero 10:  Recibo 100 unidades de producto X (Lote A) @ $10
Enero 20:  Recibo 50 unidades de producto X (Lote B) @ $12
Febrero 5: Vendo 60 unidades de producto X

¿Cuánto costó lo vendido?
- 60 unidades del Lote A (enero 10) @ $10 = $600
- Quedan: 40 de Lote A + 50 de Lote B

(Comparar: Si usara LIFO, venderías del Lote B primero)
```

---

## 2. FLUJO DE INFORMACIÓN - ALMACÉN PINFRA

### Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                    FLUJO PEPS/FIFO                          │
└─────────────────────────────────────────────────────────────┘

1. COMPRAS
   ├─ OrdenCompra
   │  ├─ ID: OC-001
   │  ├─ Proveedor: Distribuidora XYZ
   │  ├─ Fecha: 2026-01-10
   │  └─ Detalles (líneas de compra)
   │
   └─ DetallePedido (items en la orden)
      ├─ Producto: Destornillador Phillips
      ├─ Cantidad: 100
      └─ Costo Unitario: $2.50

2. RECEPCIÓN / FACTURACIÓN
   ├─ Factura (compra)
   │  ├─ ID: FA-001
   │  ├─ Número: INV-12345
   │  ├─ Proveedor: Distribuidora XYZ
   │  └─ Fecha: 2026-01-10
   │
   └─ DetalleFactura
      ├─ Producto: Destornillador Phillips
      ├─ Cantidad: 100
      └─ Precio Unit: $2.50

3. INGRESO A ALMACÉN (CREACIÓN DE LOTES)
   ├─ Lote
   │  ├─ ID: LOT-001
   │  ├─ Código: "20260110-DP-100"
   │  ├─ Producto: Destornillador Phillips
   │  ├─ Cantidad Inicial: 100
   │  ├─ Cantidad Disponible: 100
   │  ├─ Costo Unitario: $2.50
   │  ├─ Fecha Entrada: 2026-01-10  ← CLAVE PARA PEPS
   │  ├─ Fecha Vencimiento: 2026-12-31
   │  ├─ Origen: Factura FA-001
   │  └─ Estado: ACTIVO
   │
   └─ MovimientoInventario
      ├─ Tipo: ENTRADA
      ├─ Producto: Destornillador Phillips
      ├─ Cantidad: 100
      ├─ Costo Unitario: $2.50
      └─ Fecha: 2026-01-10

4. SALIDAS DEL ALMACÉN (MÉTODO PEPS)
   ├─ Requisición
   │  ├─ ID: REQ-001
   │  ├─ Solicitante: Jefe de Obra
   │  ├─ Fecha: 2026-01-15
   │  └─ Cantidad: 30
   │
   └─ Algoritmo PEPS:
      "Buscar lotes ordenados por fecha_entrada ASC"
      ├─ Lote más antiguo: LOT-001 (2026-01-10)
      ├─ Disponible: 100 → Usar 30
      ├─ Quedan en LOT-001: 70
      └─ Costo de salida: 30 × $2.50 = $75
   
   MovimientoInventario (SALIDA)
   ├─ Tipo: SALIDA
   ├─ Producto: Destornillador Phillips
   ├─ Cantidad: 30
   ├─ Costo Unitario: $2.50 (del Lote más antiguo)
   ├─ Lote Usado: LOT-001
   └─ Fecha: 2026-01-15

5. ACTUALIZACIÓN DE LOTE
   Lote LOT-001
   ├─ Cantidad Inicial: 100
   ├─ Cantidad Disponible: 70 (después de la salida)
   └─ Costo Unitario: $2.50 (sin cambios)

6. REPORTE PEPS/FIFO (Análisis)
   ├─ Producto: Destornillador Phillips
   ├─ SKU: DP-001
   ├─ Stock Actual: 70
   ├─ Costo Unitario: $2.50
   ├─ Valor Total: 70 × $2.50 = $175
   ├─ Lotes:
   │  └─ Lote LOT-001
   │     ├─ Código: 20260110-DP-100
   │     ├─ Cantidad: 70
   │     ├─ Costo Unit: $2.50
   │     ├─ Valor: $175
   │     └─ Fecha Entrada: 2026-01-10 ← Más antiguo
   └─ Fecha Entrada Más Antigua: 2026-01-10
```

---

## 3. TABLA DE DATOS - MODELO LOTE

### Estructura en Base de Datos

```sql
CREATE TABLE lotes (
    id INTEGER PRIMARY KEY,
    codigo_lote VARCHAR(100) UNIQUE NOT NULL,      -- "20260110-DP-100"
    producto_id INTEGER NOT NULL,                   -- FK a productos
    cantidad_inicial INTEGER NOT NULL,              -- 100
    cantidad_disponible INTEGER NOT NULL,           -- 70 (después de salidas)
    costo_unitario DECIMAL(10,2) NOT NULL,         -- 2.50
    fecha_entrada DATE NOT NULL,                    -- 2026-01-10 ← CLAVE PEPS
    fecha_vencimiento DATE,                         -- 2026-12-31
    origen_tipo VARCHAR(50),                        -- "FACTURA_COMPRA"
    origen_id INTEGER,                              -- ID de factura
    estado VARCHAR(20),                             -- "ACTIVO"
    creado_en TIMESTAMP,
    actualizado_en TIMESTAMP,
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);
```

### Campos Clave para PEPS/FIFO

| Campo | Propósito | Uso en PEPS |
|-------|-----------|------------|
| `codigo_lote` | Identificador único | Trazabilidad |
| `producto_id` | Relación con producto | Agrupar por producto |
| `cantidad_inicial` | Registro histórico | Auditoría |
| `cantidad_disponible` | Stock actual del lote | Cálculo disponible |
| `costo_unitario` | Costo del lote | Valuación |
| **`fecha_entrada`** | **Fecha de ingreso** | **¡CLAVE! Ordenamiento PEPS** |
| `fecha_vencimiento` | Caducidad | Identificar productos vencidos |
| `origen_id` | Referencia a factura | Trazabilidad |

---

## 4. ALGORITMO PEPS/FIFO

### Pseudocódigo

```python
def aplicar_peps(producto_id, cantidad_a_extraer):
    """
    Algoritmo FIFO: Extraer del lote más antiguo primero
    """
    # Paso 1: Obtener lotes ordenados por fecha (más antiguo primero)
    lotes = db.query(Lote).filter_by(
        producto_id=producto_id
    ).order_by(
        Lote.fecha_entrada.asc()  # ← CLAVE: ASC = más antiguos primero
    ).all()
    
    # Paso 2: Iterar lotes hasta satisfacer la cantidad
    cantidad_pendiente = cantidad_a_extraer
    lotes_utilizados = []
    
    for lote in lotes:
        if cantidad_pendiente <= 0:
            break
            
        # Cantidad a tomar de este lote
        cantidad_tomar = min(
            cantidad_pendiente,
            lote.cantidad_disponible
        )
        
        # Registrar uso
        lotes_utilizados.append({
            "lote_id": lote.id,
            "cantidad": cantidad_tomar,
            "costo_unitario": lote.costo_unitario,
            "valor": cantidad_tomar * lote.costo_unitario,
            "fecha_entrada": lote.fecha_entrada
        })
        
        # Actualizar lote
        lote.cantidad_disponible -= cantidad_tomar
        cantidad_pendiente -= cantidad_tomar
    
    return lotes_utilizados
```

### Ejemplo Paso a Paso

**Escenario: 3 lotes en almacén, extraer 150 unidades**

```
ESTADO INICIAL:
┌─────────┬──────────┬─────────────┬──────────────────┐
│ Lote    │ Cantidad │ Fecha       │ Costo Unit       │
├─────────┼──────────┼─────────────┼──────────────────┤
│ LOT-001 │ 100      │ 2026-01-10  │ $2.50 (más viejo)│
│ LOT-002 │ 80       │ 2026-01-15  │ $2.60            │
│ LOT-003 │ 50       │ 2026-01-20  │ $2.70 (más nuevo)│
└─────────┴──────────┴─────────────┴──────────────────┘
Total disponible: 230 unidades

EXTRACCIÓN PEPS (150 unidades):

Paso 1: Tomar de LOT-001 (el más antiguo)
  ├─ Disponible: 100
  ├─ Necesitamos: 150
  ├─ Tomamos: 100
  ├─ Cantidad de LOT-001: 100 × $2.50 = $250.00
  └─ Pendiente: 50

Paso 2: Tomar de LOT-002 (segundo más antiguo)
  ├─ Disponible: 80
  ├─ Necesitamos: 50
  ├─ Tomamos: 50
  ├─ Cantidad de LOT-002: 50 × $2.60 = $130.00
  └─ Pendiente: 0 ✓

ESTADO FINAL:
┌─────────┬──────────┬─────────────┬──────────────────┐
│ Lote    │ Cantidad │ Fecha       │ Costo Unit       │
├─────────┼──────────┼─────────────┼──────────────────┤
│ LOT-001 │ 0        │ 2026-01-10  │ $2.50 (AGOTADO)  │
│ LOT-002 │ 30       │ 2026-01-15  │ $2.60            │
│ LOT-003 │ 50       │ 2026-01-20  │ $2.70            │
└─────────┴──────────┴─────────────┴──────────────────┘
Total disponible: 80 unidades

VALUACIÓN DE SALIDA:
  Total extraído: 150 unidades
  Costo total: $250.00 + $130.00 = $380.00
  Costo promedio: $380.00 ÷ 150 = $2.533/unidad
```

---

## 5. REPORTE PEPS/FIFO - ESTRUCTURA DE DATOS

### Respuesta del API

```json
{
  "success": true,
  "data": [
    {
      "producto_id": 1,
      "sku": "DP-001",
      "nombre": "Destornillador Phillips",
      "stock_actual": 80,
      "costo_unitario": 2.50,
      "valor_total_inventario": 200.00,
      "fecha_entrada_mas_antigua": "2026-01-10",
      "lotes": [
        {
          "lote_id": 1,
          "codigo_lote": "20260110-DP-100",
          "cantidad": 100,
          "costo_unitario": 2.50,
          "fecha_entrada": "2026-01-10",
          "fecha_vencimiento": "2026-12-31",
          "valor_lote": 250.00
        },
        {
          "lote_id": 2,
          "codigo_lote": "20260115-DP-80",
          "cantidad": 80,
          "costo_unitario": 2.60,
          "fecha_entrada": "2026-01-15",
          "fecha_vencimiento": "2026-12-31",
          "valor_lote": 208.00
        }
      ]
    }
  ],
  "resumen": {
    "productos_analizados": 1
  }
}
```

### Tabla HTML Esperada

```
┌────┬─────┬────────────────────┬────────┬──────────┬─────────────┬────────────┬──────────────────┐
│ ID │SKU  │ Producto           │ Lote   │Fecha Ent │ Stock       │ Costo Unit │ Valor Total      │
├────┼─────┼────────────────────┼────────┼──────────┼─────────────┼────────────┼──────────────────┤
│ 1  │DP-01│ Destornillador Phll│20260110│2026-01-10│ 100        │ $2.50      │ $250.00         │
│    │     │                    │20260115│2026-01-15│ 80         │ $2.60      │ $208.00         │
│    │     │                    │        │ (TOTAL) │ 180        │ (promedio) │ $458.00         │
├────┼─────┼────────────────────┼────────┼──────────┼─────────────┼────────────┼──────────────────┤
│ 2  │TU-01│ Tuerca Acero       │20260101│2026-01-01│ 500        │ $0.50      │ $250.00         │
│    │     │                    │20260108│2026-01-08│ 300        │ $0.55      │ $165.00         │
│    │     │                    │        │ (TOTAL) │ 800        │ (promedio) │ $415.00         │
└────┴─────┴────────────────────┴────────┴──────────┴─────────────┴────────────┴──────────────────┘
```

---

## 6. RELACIÓN: ORDEN DE COMPRA → FACTURA → LOTE

### Flujo Transaccional

```
1. ORDEN DE COMPRA (OC-001)
   └─ Solicitante crea orden a proveedor
   └─ Estado: Pendiente

2. PROVEEDOR ENVÍA FACTURA
   └─ Factura (INV-12345)
   └─ Referencia: OC-001
   └─ Estado: Recibida

3. RECEPCIÓN FÍSICA
   └─ Inspección y validación
   └─ Se crea LOTE
   └─ Código Lote: "YYYYMMDD-SKU-QTY"
   └─ Origen: Factura INV-12345

4. INGRESO A ALMACÉN
   └─ Lote agregado al inventario
   └─ Movimiento: ENTRADA
   └─ Status: Disponible

RELACIÓN: OC-001 → INV-12345 → LOT-001

En base de datos:
Lote.origen_tipo = "FACTURA"
Lote.origen_id = (id de Factura)
Factura.referencia_compra = "OC-001"
```

---

## 7. CÁLCULOS PEPS/FIFO

### Valuación de Inventario

```
MÉTODO PEPS:

Stock Total del Producto = 180 unidades

Valuación por Lote (PEPS):
├─ Lote 1 (más antiguo):  100 × $2.50 = $250.00
├─ Lote 2 (más nuevo):     80 × $2.60 = $208.00
└─ TOTAL INVENTARIO:                     $458.00

Costo Promedio Ponderado:
  ($250.00 + $208.00) ÷ 180 = $2.544 por unidad

Vs. LIFO (Último en Entrar, Primero en Salir):
├─ Lote 2 (más nuevo):     80 × $2.60 = $208.00
├─ Lote 1 (más antiguo):  100 × $2.50 = $250.00
└─ TOTAL INVENTARIO:                     $458.00
   (Mismo total, pero diferente orden de consumo)
```

---

## 8. INDICADORES CLAVE

```
PARA ANÁLISIS PEPS/FIFO:

1. ROTACIÓN DE INVENTARIO
   Unidades Vendidas ÷ Stock Promedio
   Ejemplo: 150 unidades / 115 promedio = 1.3x en período

2. DÍAS DE INVENTARIO
   365 ÷ Rotación de Inventario
   Ejemplo: 365 ÷ 1.3 = 281 días

3. ANTIGÜEDAD DE STOCK
   Fecha Actual - Fecha Entrada Más Antigua
   Ejemplo: 2026-01-22 - 2026-01-10 = 12 días

4. RIESGO DE OBSOLESCENCIA
   Si días_inventario > días_hasta_vencimiento = ALTO RIESGO
   
5. TASA DE AGOTAMIENTO DE LOTES
   Lotes Agotados ÷ Total de Lotes
   Ejemplo: 2 ÷ 5 = 40% de lotes agotados
```

---

## 9. POSIBLES ERRORES Y SOLUCIONES

### Error: 500 Internal Server Error

```
CAUSAS POSIBLES:

1. Falta el modelo Lote
   ✗ No se importó correctamente
   ✓ Solución: Verificar import en routes/reportes.py

2. Tabla lotes no existe en BD
   ✗ Migraciones no ejecutadas
   ✓ Solución: Ejecutar flask db upgrade

3. Productos sin lotes
   ✗ Lógica no maneja el caso
   ✓ Solución: Crear lotes por defecto para stock sin asignar

4. Relación producto_id inválida
   ✗ Producto eliminado pero lote sigue referenciando
   ✓ Solución: Validar integridad referencial

5. Datos nulos en cálculos
   ✗ costo_unitario o cantidad NULL
   ✓ Solución: Validar NOT NULL o usar coalesce()
```

---

## 10. IMPLEMENTACIÓN CORRECTA

### Checklist

- [ ] Tabla `lotes` existe con estructura correcta
- [ ] Modelo `Lote` importado en routes/reportes.py
- [ ] Campo `fecha_entrada` existente en Lote
- [ ] Ordenamiento `.order_by(Lote.fecha_entrada.asc())`
- [ ] Manejo de productos sin lotes
- [ ] Validación de valores NULL
- [ ] Cálculo de valor_lote = cantidad × costo
- [ ] Respuesta JSON con estructura esperada
- [ ] Testing con datos reales

---

**Próximo paso:** Revisar el código actual y corregir el error 500.
