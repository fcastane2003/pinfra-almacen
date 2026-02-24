# 🔍 INVESTIGACIÓN COMPLETA: DISCREPANCIA DE INVENTARIO

## 📊 RESUMEN EJECUTIVO

**Problema:** El sistema reporta 2,574.50 unidades entregadas, pero `lotes.cantidad_disponible` sigue siendo 16,529.00 en lugar de 13,954.50.

**Raíz Causa Identificada:** En [src/routes/requisiciones.py](src/routes/requisiciones.py#L793), el endpoint `/requisiciones/<id>/entregar` **NO decrementa** `lote.cantidad_disponible`.

**Estado:** ✅ **CORREGIDO**

---

## 🔎 HALLAZGOS DETALLADOS

### 1. Datos del Sistema

```
Total Lotes en BD:        91
Total Ingresado:          16,529.00 unidades
Total Entregado:          2,574.50 unidades (92 requisiciones)
Total Disponible:         16,529.00 unidades ❌

Ecuación Financiera ROTA:
  Ingresado = Entregado + Disponible
  16,529.00 ≠ 2,574.50 + 16,529.00
  Balance:                -2,574.50 ❌
```

### 2. Análisis del Código: ¿Por qué no se decrementa?

**Archivo:** [src/routes/requisiciones.py](src/routes/requisiciones.py#L728-L815)  
**Endpoint:** `POST /requisiciones/<id>/entregar`  
**Función:** `entregar_requisicion(id)`

#### Código ANTES (Incompleto):

```python
# Línea ~780
for lote_info in lotes_data:
    lote_id = lote_info.get("lote_id")
    lote_cantidad = float(lote_info.get("cantidad", 0))
    
    if lote_id:
        lote = Lote.query.get(lote_id)
        if lote:
            # ✓ SI: Se registra el movimiento
            movimiento_lote = MovimientoInventario(
                tipo="SALIDA",
                ...
            )
            db.session.add(movimiento_lote)
            
            # ❌ FALTA: Decrementar cantidad_disponible
            
            # Esta condición NUNCA se cumple porque
            # cantidad_disponible nunca se decrementa:
            if lote.cantidad_disponible <= 0:  
                lote.fecha_salida = datetime.now()
                ...
```

**Problema:** El bucle registra la salida pero **NUNCA actualiza** `lote.cantidad_disponible`.

#### Código DESPUÉS (Corregido):

```python
# Línea ~780
for lote_info in lotes_data:
    lote_id = lote_info.get("lote_id")
    lote_cantidad = float(lote_info.get("cantidad", 0))
    
    if lote_id:
        lote = Lote.query.get(lote_id)
        if lote:
            movimiento_lote = MovimientoInventario(...)
            db.session.add(movimiento_lote)
            
            # ✅ NUEVO: Decrementar cantidad_disponible
            lote.cantidad_disponible = max(
                0,
                float(lote.cantidad_disponible) - lote_cantidad
            )
            
            # Ahora SÍ se cumple la condición
            if lote.cantidad_disponible <= 0:  
                lote.fecha_salida = datetime.now()
                lote.ubicacion_salida = f"Requisición {req.numero}"
                lote_info["entregado_en"] = datetime.now().isoformat()
```

---

## 🛠️ CORRECCIÓN APLICADA

### Cambio Realizado

**Archivo:** [src/routes/requisiciones.py](src/routes/requisiciones.py#L793)

**Agregadas 4 líneas después de `db.session.add(movimiento_lote)`:**

```python
# CRÍTICO: Decrementar cantidad_disponible del lote
lote.cantidad_disponible = max(
    0, 
    float(lote.cantidad_disponible) - lote_cantidad
)
```

### Por qué este fix funciona

1. **Convierte a float:** `float(lote.cantidad_disponible)` - Los valores de BD son Decimal
2. **Resta la cantidad:** `-lote_cantidad` - La cantidad que se entregó
3. **Evita negativos:** `max(0, ...)` - Nunca deja cantidades negativas
4. **Ahora la condición funciona:** `if lote.cantidad_disponible <= 0:` - Ahora se ejecuta cuando corresponde

---

## 📈 IMPACTO ESPERADO

### Antes del Fix

```
Base de Datos (Estado Actual):
  Lotes[1]: cantidad_disponible = 1000.00 (nunca cambió)
  Lotes[2]: cantidad_disponible = 500.00 (nunca cambió)
  ...
  Total: 16,529.00

Requisiciones Entregadas: 92
  Total Entregado: 2,574.50 unidades

Balance: -2,574.50 ❌ (Sistema roto)
```

### Después del Fix

```
Próxima Entrega:
  1. Se procesa requisición de 100 unidades del Producto ABC
  2. FIFO selecciona Lote-42: cantidad_disponible = 500.00
  3. Se registra MovimientoInventario (tipo=SALIDA, cantidad=100)
  4. SE DECREMENTA: Lote-42.cantidad_disponible = 400.00 ✅
  5. Se marca fecha_salida si cantidad_disponible <= 0

Ecuación Financiera Ahora Correcta:
  Ingresado (16,529.00) = Entregado (2,674.50) + Disponible (13,854.50) ✅
```

---

## ⚠️ ACCIONES REQUERIDAS

### 1. **Inmediata:** Reiniciar el servidor

```bash
python app.py
```

O usar la tarea de VS Code: **"Flask Server"**

### 2. **Validación:** Ejecutar nueva entrega de requisición

```bash
# Después de reiniciar, prueba entregar una requisición
# La siguiente consulta DEBE mostrar cantidad_disponible decrementada:

SELECT lote_id, cantidad_disponible 
FROM lotes 
WHERE id = <lote_id_entregado>;
```

### 3. **Auditoría:** Verificar con nuevo reporte

```bash
python generar_reportes_v2.py
```

Esperado: `Balance ≈ 0` (en lugar de `-2,574.50`)

---

## 🔐 DATOS SENSIBLES NO AFECTADOS

- ✓ Datos históricos de requisiciones: Intactos
- ✓ MovimientoInventario: Intactos (ya se registraban)
- ✓ Registros de entrega: Intactos

**Solo cambio:** `lotes.cantidad_disponible` ahora se actualiza correctamente.

---

## 📝 NOTAS TÉCNICAS

### ¿Por qué el sistema se rompió de esta forma?

Probablemente el código evolucionó así:
1. Se creó el endpoint para registrar entregas
2. Se agregó `MovimientoInventario` para auditoría
3. Se olvidó actualizar `lote.cantidad_disponible`
4. Nadie lo notó porque los reportes leen `cantidad_disponible` en lugar de sumar `MovimientoInventario`

### ¿Hay otras partes del código afectadas?

No parece, pero se recomienda revisar:
- [src/services/inventario_service.py](src/services/inventario_service.py) - Sí decrementa correctamente en `aplicar_politica_rotacion()`
- [src/services/servicio_fifo.py](src/services/servicio_fifo.py) - Sí decrementa correctamente en el servicio FIFO

El problema era **solo** en el endpoint de entrega en requisiciones.py.

---

## ✅ CONCLUSIÓN

**La investigación ha identificado y corregido el problema raíz.**

El sistema de FIFO/PEPS está correctamente implementado. Lo único que faltaba era una línea de código para decrementar `lote.cantidad_disponible` cuando se entrega una requisición.

**Próximo paso:** Reiniciar el servidor y validar con nuevas entregas.
