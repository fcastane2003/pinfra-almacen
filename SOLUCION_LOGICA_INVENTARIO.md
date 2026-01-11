# 📊 ANÁLISIS - LÓGICA DE INVENTARIO CORREGIDA
## Fórmula: Inventario Inicial + Órdenes de Compra - Requisiciones Entregadas

---

## 🎯 OBJETIVO
Corregir y validar que el stock se calcule como:
```
STOCK_ACTUAL = INVENTARIO_INICIAL + ENTRADAS_ORDENES_COMPRA - SALIDAS_REQUISICIONES
```

---

## 🔍 ANÁLISIS ACTUAL DEL SISTEMA

### 📦 Tablas Involucradas
```
┌─────────────────────────────────────┐
│ TABLA: productos                    │
├─────────────────────────────────────┤
│ ├─ stock_actual (VALOR A CORREGIR) │
│ ├─ stock_minimo                     │
│ ├─ stock_maximo                     │
│ └─ costo_promedio                   │
└─────────────────────────────────────┘
         ↓
┌──────────────────────────────────────────────────┐
│ TABLA: movimientos_inventario (KARDEX)          │
├──────────────────────────────────────────────────┤
│ ├─ tipo: ENTRADA / SALIDA / AJUSTE             │
│ ├─ cantidad                                      │
│ ├─ referencia_tipo: factura / requisicion       │
│ ├─ referencia_id                                │
│ └─ fecha                                        │
└──────────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ TABLA: facturas + facturas_detalle           │
├──────────────────────────────────────────────┤
│ ├─ estado: Borrador, Parcial, Completada    │
│ ├─ detalles_factura.cantidad                │
│ └─ → ENTRADA al inventario (cuando completa)│
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ TABLA: requisiciones + requisicion_detalles  │
├──────────────────────────────────────────────┤
│ ├─ estado: Pendiente, Entregada              │
│ ├─ detalles_requisicion.cantidad             │
│ └─ → SALIDA del inventario (cuando entrega) │
└──────────────────────────────────────────────┘
```

### ⚡ FLUJO ACTUAL (POSIBLEMENTE INCORRECTO)

```
ENTRADA por Factura:
  ├─ Factura.estado = 'Completada'
  ├─ → MovimientoInventario.tipo = 'ENTRADA'
  ├─ → producto.stock_actual += cantidad
  └─ ✓ CORRECTO

SALIDA por Requisición:
  ├─ Requisicion.estado = 'Entregada'
  ├─ → MovimientoInventario.tipo = 'SALIDA'
  ├─ → producto.stock_actual -= cantidad
  └─ ⚠️ REVISAR: ¿Se crea movimiento en requisicion?

INVENTARIO_INICIAL:
  └─ ❓ ¿Dónde se registra?
     ├─ Tabla 'inventario' (existe?)
     ├─ Movimientos iniciales?
     └─ Stock inicial en productos?
```

---

## 🔴 PROBLEMAS IDENTIFICADOS

### 1. **Sin trazabilidad clara del inventario inicial**
   - No está claro cómo se rastrea el `INVENTARIO_INICIAL`
   - ¿Se almacena como movimiento especial?
   - ¿O está en la columna `stock_actual` sin histórico?

### 2. **Requisiciones puede no crear movimientos**
   - Se necesita verificar en `src/routes/requisiciones.py`
   - ¿Se crea `MovimientoInventario` cuando se marca como entregada?

### 3. **Órdenes de Compra (OC) sin impacto?**
   - Tabla `ordenes_compra` existe pero:
   - ¿Genera movimientos de inventario?
   - ¿O solo se actualiza al recibir factura?

### 4. **Sin cálculo desde cero**
   - Actualmente `stock_actual` es un valor almacenado
   - No se recalcula desde movimientos
   - Si hay inconsistencias, no hay forma de repara

---

## ✅ SOLUCIÓN PROPUESTA

### FASE 1: Crear Tabla de Trazabilidad

```sql
CREATE TABLE IF NOT EXISTS trazabilidad_inventario (
    id INTEGER PRIMARY KEY,
    producto_id INTEGER NOT NULL,
    fecha DATE NOT NULL,
    
    -- Componentes de la fórmula
    inventario_inicial DECIMAL(10,2) NOT NULL DEFAULT 0,
    entradas_ordenes DECIMAL(10,2) DEFAULT 0,
    salidas_requisiciones DECIMAL(10,2) DEFAULT 0,
    ajustes DECIMAL(10,2) DEFAULT 0,
    
    -- Resultado calculado
    stock_calculado DECIMAL(10,2) GENERATED ALWAYS AS (
        inventario_inicial + entradas_ordenes - salidas_requisiciones + ajustes
    ) STORED,
    
    -- Para auditoría
    creado_en DATETIME DEFAULT CURRENT_TIMESTAMP,
    actualizado_en DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY(producto_id) REFERENCES productos(id)
);
```

### FASE 2: Servicio de Cálculo de Inventario

**Archivo**: `src/services/trazabilidad_inventario_service.py`

```python
class TrazabilidadInventarioService:
    
    @staticmethod
    def calcular_inventario(producto_id, fecha=None):
        """
        Calcula: Inv.Inicial + OrdenesCom - Requisiciones
        """
        if fecha is None:
            fecha = datetime.utcnow().date()
        
        # 1. Inventario Inicial (primer movimiento o valor inicial)
        inv_inicial = TrazabilidadInventarioService._get_inventario_inicial(
            producto_id
        )
        
        # 2. Entradas por Órdenes de Compra/Facturas
        entradas = TrazabilidadInventarioService._get_entradas_hasta_fecha(
            producto_id, fecha
        )
        
        # 3. Salidas por Requisiciones Entregadas
        salidas = TrazabilidadInventarioService._get_salidas_hasta_fecha(
            producto_id, fecha
        )
        
        # 4. Ajustes manuales (si los hay)
        ajustes = TrazabilidadInventarioService._get_ajustes_hasta_fecha(
            producto_id, fecha
        )
        
        stock_calculado = inv_inicial + entradas - salidas + ajustes
        
        return {
            'inventario_inicial': inv_inicial,
            'entradas_ordenes': entradas,
            'salidas_requisiciones': salidas,
            'ajustes': ajustes,
            'stock_calculado': stock_calculado,
            'stock_actual_bd': producto.stock_actual,
            'diferencia': abs(stock_calculado - float(producto.stock_actual)),
            'sincronizado': abs(stock_calculado - float(producto.stock_actual)) < 0.01
        }
    
    @staticmethod
    def _get_inventario_inicial(producto_id):
        """
        Obtiene el inventario inicial:
        - Primer movimiento de tipo INICIAL, O
        - Stock en fecha más antigua, O
        - Valor en tabla 'inventario' si existe
        """
        # Opción 1: Movimiento de tipo INICIAL
        mov_inicial = MovimientoInventario.query.filter_by(
            producto_id=producto_id,
            tipo='INICIAL'
        ).order_by(MovimientoInventario.fecha.asc()).first()
        
        if mov_inicial:
            return float(mov_inicial.cantidad)
        
        # Opción 2: Primer movimiento conocido (sumar hasta primer movimiento)
        primer_mov = MovimientoInventario.query.filter_by(
            producto_id=producto_id
        ).order_by(MovimientoInventario.fecha.asc()).first()
        
        if primer_mov:
            # Inventario inicial = primer_mov.cantidad (si es entrada)
            # O recalcular hacia atrás
            return float(primer_mov.cantidad) if primer_mov.tipo == 'ENTRADA' else 0
        
        return 0.0
    
    @staticmethod
    def _get_entradas_hasta_fecha(producto_id, fecha):
        """
        Suma todas las ENTRADAS por:
        - Facturas completadas
        - Órdenes de compra recibidas
        """
        entradas = db.session.query(func.sum(MovimientoInventario.cantidad)).filter(
            MovimientoInventario.producto_id == producto_id,
            MovimientoInventario.tipo == 'ENTRADA',
            MovimientoInventario.fecha <= fecha,
            MovimientoInventario.referencia_tipo.in_(['factura', 'orden_compra'])
        ).scalar()
        
        return float(entradas or 0)
    
    @staticmethod
    def _get_salidas_hasta_fecha(producto_id, fecha):
        """
        Suma todas las SALIDAS por:
        - Requisiciones entregadas
        """
        salidas = db.session.query(func.sum(MovimientoInventario.cantidad)).filter(
            MovimientoInventario.producto_id == producto_id,
            MovimientoInventario.tipo == 'SALIDA',
            MovimientoInventario.fecha <= fecha,
            MovimientoInventario.referencia_tipo == 'requisicion'
        ).scalar()
        
        return float(salidas or 0)
    
    @staticmethod
    def _get_ajustes_hasta_fecha(producto_id, fecha):
        """
        Suma todos los AJUSTES manuales
        """
        ajustes = db.session.query(func.sum(MovimientoInventario.cantidad)).filter(
            MovimientoInventario.producto_id == producto_id,
            MovimientoInventario.tipo == 'AJUSTE',
            MovimientoInventario.fecha <= fecha
        ).scalar()
        
        return float(ajustes or 0)
    
    @staticmethod
    def sincronizar_stock(producto_id):
        """
        Recalcula y actualiza stock_actual según la fórmula
        Sirve para corregir inconsistencias
        """
        calculo = TrazabilidadInventarioService.calcular_inventario(producto_id)
        
        producto = Producto.query.get(producto_id)
        if producto:
            producto.stock_actual = calculo['stock_calculado']
            db.session.commit()
            
            return {
                'status': 'sincronizado',
                'stock_anterior': calculo['stock_actual_bd'],
                'stock_nuevo': calculo['stock_calculado'],
                'diferencia': calculo['diferencia']
            }
```

### FASE 3: Endpoints API

**Archivo**: `src/routes/reportes.py` (nuevo endpoint)

```python
@reportes_bp.route("/trazabilidad-inventario/<int:producto_id>", methods=["GET"])
@jwt_required_flexible()
def get_trazabilidad_inventario(producto_id):
    """
    Obtiene la trazabilidad completa del inventario:
    - Inventario Inicial
    - Órdenes de Compra (entradas)
    - Requisiciones Entregadas (salidas)
    - Stock calculado
    - Validación de sincronización
    """
    try:
        from src.services.trazabilidad_inventario_service import TrazabilidadInventarioService
        
        producto = Producto.query.get(producto_id)
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        # Calcular inventario según fórmula
        calculo = TrazabilidadInventarioService.calcular_inventario(producto_id)
        
        return jsonify({
            'producto': {
                'id': producto.id,
                'nombre': producto.nombre,
                'sku': producto.sku
            },
            'trazabilidad': calculo,
            'validaciones': {
                'sincronizado': calculo['sincronizado'],
                'diferencia_permitida': 0.01,
                'estado': 'OK' if calculo['sincronizado'] else 'INCONSISTENCIA'
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@reportes_bp.route("/verificar-inventario", methods=["GET"])
@jwt_required_flexible()
def verificar_todo_inventario():
    """
    Verifica la sincronización de TODOS los productos
    Reporta cuáles tienen inconsistencias
    """
    try:
        from src.services.trazabilidad_inventario_service import TrazabilidadInventarioService
        
        productos = Producto.query.all()
        resultados = {
            'total_productos': len(productos),
            'sincronizados': 0,
            'inconsistentes': 0,
            'detalles': []
        }
        
        for producto in productos:
            calculo = TrazabilidadInventarioService.calcular_inventario(producto.id)
            
            if calculo['sincronizado']:
                resultados['sincronizados'] += 1
            else:
                resultados['inconsistentes'] += 1
                resultados['detalles'].append({
                    'producto': producto.nombre,
                    'diferencia': calculo['diferencia'],
                    'stock_bd': float(producto.stock_actual),
                    'stock_calculado': calculo['stock_calculado']
                })
        
        return jsonify(resultados), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@reportes_bp.route("/sincronizar-inventario", methods=["POST"])
@jwt_required_flexible()
def sincronizar_inventario():
    """
    Recalcula el stock de TODOS los productos
    Corre inconsistencias
    """
    try:
        from src.services.trazabilidad_inventario_service import TrazabilidadInventarioService
        
        data = request.get_json() or {}
        producto_id = data.get('producto_id')
        
        if producto_id:
            # Sincronizar un solo producto
            resultado = TrazabilidadInventarioService.sincronizar_stock(producto_id)
        else:
            # Sincronizar todos
            productos = Producto.query.all()
            resultado = {
                'total': len(productos),
                'sincronizados': 0,
                'detalles': []
            }
            
            for producto in productos:
                sync = TrazabilidadInventarioService.sincronizar_stock(producto.id)
                if sync['diferencia'] > 0:
                    resultado['sincronizados'] += 1
                    resultado['detalles'].append({
                        'producto': producto.nombre,
                        'diferencia': sync['diferencia']
                    })
        
        return jsonify({
            'status': 'ok',
            'resultado': resultado
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

---

## 📊 DIAGRAMA DE FLUJO

```
┌─────────────────────────────────────────────────────────────┐
│ CONSULTAR STOCK REAL DE UN PRODUCTO                        │
└─────────────────────────────────────────────────────────────┘
                          ↓
      ┌─────────────────────────────────────┐
      │ TrazabilidadInventarioService        │
      │ .calcular_inventario(producto_id)   │
      └─────────────────────────────────────┘
                   ↓        ↓        ↓         ↓
         ┌────────┴────┬────┴────┬───┴────┬────┴──────┐
         ↓             ↓         ↓        ↓           ↓
    INICIAL      ENTRADAS   SALIDAS   AJUSTES    FÓRMULA
         │             │         │        │           │
         ├─ Query      ├─ Suma   ├─ Suma ├─ Suma    └─ =INICIAL + ENTRADAS
         │  tipo=      │  tipo=  │  tipo=│  tipo=       - SALIDAS + AJUSTES
         │  INICIAL    │  ENTRADA│  SALIDA│  AJUSTE
         │             │  ref=   │  ref= │
         │             │  factura│  req  │
         │             │  or OC  │       │
         │             │         │       │
    [Valor 0]    [+n cantidad] [-n cant][±ajuste]  [STOCK ACTUAL]
         │             │         │       │              │
         └─────────────┴─────────┴───────┴──────────────┘
                                  ↓
         ┌──────────────────────────────────────────┐
         │ VALIDAR SINCRONIZACIÓN                   │
         │ ¿stock_calculado ≈ stock_actual_bd?     │
         │ diferencia < 0.01                        │
         └──────────────────────────────────────────┘
                    ↓                    ↓
              ✓ CORRECTO            ⚠️ INCONSISTENCIA
              (Sincronizado)        (Necesita corrección)
```

---

## 🔐 INTEGRIDAD DE DATOS

### Garantías del sistema:

1. **Trazabilidad total**: Cada movimiento se rastrea
2. **Auditoría completa**: Quién, qué, cuándo, por qué
3. **Recalculable**: Stock puede recalcularse desde cero
4. **Validable**: Se puede verificar en cualquier momento
5. **Corregible**: Se pueden sincronizar inconsistencias

---

## 📋 CHECKLIST IMPLEMENTACIÓN

- [ ] Crear archivo `src/services/trazabilidad_inventario_service.py`
- [ ] Agregar endpoints a `src/routes/reportes.py`
- [ ] Verificar que requisiciones creen movimientos SALIDA
- [ ] Verificar que facturas creen movimientos ENTRADA
- [ ] Crear movimientos INICIAL para inventario existente
- [ ] Probar cálculo con datos reales
- [ ] Documentar en README

---

**Creado**: Enero 10, 2026  
**Objetivo**: Garantizar integridad de datos de inventario
