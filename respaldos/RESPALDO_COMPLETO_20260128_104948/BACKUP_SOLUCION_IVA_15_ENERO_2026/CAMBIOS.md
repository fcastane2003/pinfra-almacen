# RESUMEN DE CAMBIOS - FIX IVA

**Fecha:** 15 de enero de 2026  
**Ticket:** Discrepancia en reportes - Órdenes de Compra vs Facturas

---

## CAMBIO PRINCIPAL

### Archivo Modificado: `src/routes/compras.py`

**Líneas afectadas:** 115-120

#### Código ANTES (Incorrecto):
```python
ordenes_compra = []
for o in ocs:
    ordenes_compra.append({
        "id": o.id,
        "numero": o.numero,
        "fecha": o.fecha.strftime('%Y-%m-%d') if o.fecha else None,
        "proveedor": o.proveedor.nombre if o.proveedor else None,
        "subtotal": float(o.total) if o.total else 0.0,
        "iva": (float(o.total) * 0.16) if o.total else 0.0,
        "total": (float(o.total) * 1.16) if o.total else 0.0,  # ← BUG: IVA ya incluido
        "cantidad_detalles": len(o.detalles) if o.detalles else 0,
        # ...resto de campos
    })
```

#### Código DESPUÉS (Correcto):
```python
ordenes_compra = []
for o in ocs:
    ordenes_compra.append({
        "id": o.id,
        "numero": o.numero,
        "fecha": o.fecha.strftime('%Y-%m-%d') if o.fecha else None,
        "proveedor": o.proveedor.nombre if o.proveedor else None,
        "subtotal": float(o.total) if o.total else 0.0,
        "iva": (float(o.total) * 0.16) if o.total else 0.0,
        "total": float(o.total) if o.total else 0.0,           # ← SIN IVA
        "total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,  # ← CON IVA (NUEVO)
        "cantidad_detalles": len(o.detalles) if o.detalles else 0,
        # ...resto de campos
    })
```

---

## EXPLICACIÓN DEL CAMBIO

### El Problema
- Campo `total` retornaba: $148,005.73 × 1.16 = **$171,686.65**
- Frontend multiplicaba de nuevo: $171,686.65 × 1.16 = **$199,156.51** ❌

### La Solución
1. Campo `total` ahora retorna valor **SIN IVA** (raw de BD): **$148,005.73**
2. Nuevo campo `total_con_iva` retorna valor **CON IVA**: **$171,686.65**
3. Frontend usa `total_con_iva` directamente (sin multiplicar de nuevo)

### Matemática Validada
```
Valor BD (sin IVA):        $148,005.73
Valor con IVA (×1.16):     $171,686.65 ✓
Reporte muestra:           $171,686.65 ✓
```

---

## IMPACTO DE CAMBIOS

| Aspecto | Antes | Después |
|--------|-------|---------|
| Campo `total` | Con IVA ($171,686.65) | Sin IVA ($148,005.73) |
| Campo `total_con_iva` | No existía | Con IVA ($171,686.65) |
| Cálculo del reporte | Doble IVA | IVA correcto |
| Órdenes de Compra | $199,156.51 ❌ | $171,686.65 ✅ |

---

## VALIDACIONES APLICADAS

### 1. Limpieza de Caché
```powershell
# Eliminar __pycache__
Get-ChildItem -Path . -Filter "__pycache__" -Recurse | 
  Remove-Item -Force -Recurse

# Eliminar .pyc
Get-ChildItem -Path . -Filter "*.pyc" -Recurse | 
  Remove-Item -Force
```

### 2. Reinicio del Servidor
```powershell
# Detener procesos
Get-Process python | Stop-Process -Force

# Iniciar servidor limpio
python app.py
```

### 3. Verificación de Base de Datos (verify_fix.py)
```
Órdenes encontradas: 12
Suma sin IVA: $148,005.73 ✓
Suma con IVA: $171,686.65 ✓
Estado: [OK] CORRECTO
```

### 4. Simulación de Respuesta (simulate_response.py)
```
Total campo 'total': $148,005.73
Total campo 'total_con_iva': $171,686.65
Esperado: $171,686.65 ✓
Estado: [PERFECTO]
```

### 5. Verificación Manual en Navegador
- Reporte: Órdenes de Compra
- Valor mostrado: **$171,686.65** ✅
- Coincide con Facturas: **Sí** ✅

---

## ARCHIVOS EN ESTE BACKUP

```
BACKUP_SOLUCION_IVA_15_ENERO_2026/
├── SOLUCION_COMPLETA.md           ← Documentación completa
├── CAMBIOS.md                      ← Este archivo
├── INSTRUCCIONES_RESTAURACION.md   ← Cómo restaurar
├── src_respaldo/                   ← Copia de todo el código
│   ├── routes/
│   │   └── compras.py             ← Archivo modificado (IMPORTANTE)
│   ├── models/
│   ├── schemas/
│   └── ...
├── config.py                       ← Configuración
└── verify_fix.py                   ← Script de validación
```

---

## PARA AUDITORÍA

**Línea exacta modificada en `src/routes/compras.py`:**

Línea 120: 
```python
"total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,
```

Se agregó el campo `total_con_iva` y se cambió `total` de tener multiplicado el IVA a tener el valor sin multiplicar.

**Hash de cambio:**
- Fecha: 2026-01-15 13:00:00
- Responsable: Sistema de solución de bugs
- Descripción: Fix doble aplicación de IVA en endpoints de órdenes de compra

---

## ROLLBACK (si fuera necesario)

Si necesitas volver a la versión anterior:

1. Restaura `src_respaldo/routes/compras.py` al original
2. Limpia cache: `python -m py_compile src/routes/compras.py`
3. Reinicia servidor: `python app.py`

**NO SE RECOMIENDA:** El código anterior tiene el bug y mostrará valores incorrectos.

---

**Estado Final:** ✅ SOLUCIÓN IMPLEMENTADA Y VALIDADA
