# INSTRUCCIONES DE RESTAURACIÓN Y USO DEL BACKUP

**Fecha de Creación:** 15 de enero de 2026  
**Versión de Backup:** 1.0  
**Propósito:** Documentar la solución del problema de doble IVA

---

## 📋 CONTENIDO DEL BACKUP

Este directorio contiene una copia completa de la solución al problema de discrepancia de IVA:

```
BACKUP_SOLUCION_IVA_15_ENERO_2026/
│
├── 📄 SOLUCION_COMPLETA.md          ← Documentación técnica completa
├── 📄 CAMBIOS.md                    ← Resumen de cambios exactos
├── 📄 INSTRUCCIONES_RESTAURACION.md ← Este archivo
│
├── 📁 src_respaldo/                 ← Copia completa del código fuente
│   ├── routes/
│   │   ├── compras.py               ← ⭐ ARCHIVO CRÍTICO MODIFICADO
│   │   ├── requisiciones.py
│   │   ├── inventario.py
│   │   ├── usuarios.py
│   │   └── ...otros archivos...
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── compras.py
│   │   ├── inventario.py
│   │   └── ...
│   │
│   ├── schemas/
│   └── ...más carpetas...
│
├── 🐍 config.py                     ← Configuración del proyecto
├── 🐍 verify_fix.py                 ← Script para verificar la solución
└── 🐍 simulate_response.py           ← Script para simular respuesta API
```

---

## 🚀 CÓMO USAR ESTE BACKUP

### Opción 1: Consulta Rápida (SIN modificar proyecto)

Si solo quieres consultar qué se cambió:

```bash
# 1. Leer la solución completa
notepad "BACKUP_SOLUCION_IVA_15_ENERO_2026\SOLUCION_COMPLETA.md"

# 2. Ver resumen de cambios
notepad "BACKUP_SOLUCION_IVA_15_ENERO_2026\CAMBIOS.md"

# 3. Ver archivo específico que se modificó
code "BACKUP_SOLUCION_IVA_15_ENERO_2026\src_respaldo\routes\compras.py"
```

---

### Opción 2: Restauración Completa (Si el proyecto se daña)

Si necesitas restaurar la solución completa:

```powershell
# 1. Navegar a la carpeta del proyecto
cd c:\Users\francisco.castaneda\almacen-pinfra

# 2. Hacer backup de la carpeta actual (por seguridad)
Copy-Item "src" "src_respaldo_anterior_$(Get-Date -Format 'yyyyMMdd_HHmmss')" -Recurse

# 3. Restaurar los archivos del backup
Copy-Item "BACKUP_SOLUCION_IVA_15_ENERO_2026\src_respaldo\*" "src\" -Recurse -Force

# 4. Limpiar caché Python
Get-ChildItem -Path "src" -Filter "__pycache__" -Recurse | Remove-Item -Force -Recurse
Get-ChildItem -Path "src" -Filter "*.pyc" -Recurse | Remove-Item -Force

# 5. Reiniciar servidor
Get-Process python | Stop-Process -Force
python app.py
```

---

### Opción 3: Restauración Selectiva (Solo compras.py)

Si solo necesitas el archivo de compras modificado:

```powershell
# 1. Backup del archivo actual
Copy-Item "src\routes\compras.py" "src\routes\compras.py.backup"

# 2. Restaurar desde el backup
Copy-Item "BACKUP_SOLUCION_IVA_15_ENERO_2026\src_respaldo\routes\compras.py" "src\routes\" -Force

# 3. Limpiar caché
Get-ChildItem -Path "src" -Filter "__pycache__" -Recurse | Remove-Item -Force -Recurse
Get-ChildItem -Path "src" -Filter "*.pyc" -Recurse | Remove-Item -Force

# 4. Reiniciar servidor
Get-Process python | Stop-Process -Force
python app.py
```

---

## 🔍 CÓMO VERIFICAR QUE LA SOLUCIÓN ESTÁ ACTIVA

### Método 1: Ejecutar Script de Verificación

```powershell
# Navegar a la carpeta
cd c:\Users\francisco.castaneda\almacen-pinfra

# Ejecutar el script de verificación
python BACKUP_SOLUCION_IVA_15_ENERO_2026\verify_fix.py
```

**Salida esperada:**
```
Conectando a la base de datos...
[BD] Órdenes de compra encontradas: 12

Total de subtotal (sin IVA): $148,005.73
Total de IVA (16%): $23,680.92
Total con IVA: $171,686.65

[OK] CORRECTO: $171,686.65 = $171,686.65
Verificación exitosa ✓
```

---

### Método 2: Verificar en el Navegador

1. Abre: `http://localhost:5000/reportes`
2. Ve a la sección "Resumen General"
3. Verifica que ambos valores sean iguales:
   - **Órdenes de Compra:** $171,686.65 ✅
   - **Facturas Registradas:** $171,686.65 ✅

---

### Método 3: Inspeccionar el Código

```powershell
# Ver el cambio específico en compras.py
Select-String -Path "src\routes\compras.py" -Pattern "total_con_iva"

# Salida esperada:
# src\routes\compras.py:120:"total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,
```

---

## ⚙️ CÓMO RESTAURAR SI TUVISTE QUE ROLLBACK

Si tuviste que volver a la versión anterior y necesitas volver a aplicar la solución:

### Paso a Paso:

1. **Editar `src/routes/compras.py` (línea 119-120)**

```python
# Busca esta sección (aproximadamente línea 115):
"subtotal": float(o.total) if o.total else 0.0,
"iva": (float(o.total) * 0.16) if o.total else 0.0,
"total": (float(o.total) * 1.16) if o.total else 0.0,  # ← CAMBIAR ESTA LÍNEA
```

2. **Reemplaza por:**

```python
"subtotal": float(o.total) if o.total else 0.0,
"iva": (float(o.total) * 0.16) if o.total else 0.0,
"total": float(o.total) if o.total else 0.0,           # ← SIN IVA
"total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,  # ← NUEVA LÍNEA
```

3. **Limpia caché y reinicia:**

```powershell
# Limpiar
Get-ChildItem -Path "." -Filter "__pycache__" -Recurse | Remove-Item -Force -Recurse

# Reiniciar
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
python app.py
```

---

## 📊 DATOS CLAVE PARA AUDITORÍA

| Concepto | Valor |
|----------|-------|
| **Fecha de solución** | 15 de enero de 2026 |
| **Archivo modificado** | `src/routes/compras.py` |
| **Línea del cambio** | 119-120 |
| **Tipo de cambio** | Separación de campos de IVA |
| **Campo agregado** | `total_con_iva` |
| **Campo modificado** | `total` (de con IVA → sin IVA) |
| **Órdenes validadas** | 12 |
| **Suma correcta** | $171,686.65 |
| **IVA correcto** | $23,680.92 (16%) |

---

## ⚠️ CONSIDERACIONES IMPORTANTES

### ✅ LO QUE HACE BIEN LA SOLUCIÓN
- Separa responsabilidades (API vs Frontend)
- Elimina la doble multiplicación de IVA
- Mantiene compatibilidad hacia atrás (ambos campos disponibles)
- Facilita auditoría y reconciliación

### 🚫 NO HACER
- ❌ No uses `total` para mostrar al usuario (no tiene IVA)
- ❌ No multipliques `total_con_iva` de nuevo en el frontend
- ❌ No ignores este cambio si haces un merge futuro
- ❌ No elimines el campo `total_con_iva`

### ✔️ DEBES HACER
- ✅ Usar `total_con_iva` para mostrar valores al usuario
- ✅ Mantener ambos campos en la API por claridad
- ✅ Actualizar documentación de API si existe
- ✅ Informar a usuarios finales del cambio (muestra valores correctos ahora)

---

## 🆘 TROUBLESHOOTING

### Problema: Sigo viendo el valor incorrecto ($199,156.51)

**Solución:**
```powershell
# 1. Verificar que el archivo tiene el cambio
Select-String -Path "src\routes\compras.py" -Pattern "total_con_iva"

# 2. Si no aparece, restaurar desde backup
Copy-Item "BACKUP_SOLUCION_IVA_15_ENERO_2026\src_respaldo\routes\compras.py" "src\routes\"

# 3. Limpiar caché fuerte
rm -Recurse -Force -ErrorAction SilentlyContinue "__pycache__"
python -m py_compile src/routes/compras.py

# 4. Reiniciar
Get-Process python | Stop-Process -Force
python app.py

# 5. Esperar 10 segundos y recargar el navegador (F5 o Ctrl+Shift+R)
```

---

### Problema: El script verify_fix.py dice que falta `total_con_iva`

**Solución:**
El endpoint aún no retorna el campo. Asegúrate de:
1. Haber restaurado correctamente `src/routes/compras.py`
2. Haber limpiado el caché Python
3. Haber reiniciado el servidor
4. Haber esperado a que el servidor se inicie completamente (ver "Running on http://localhost:5000")

---

### Problema: No puedo restaurar porque Windows dice "archivo en uso"

**Solución:**
```powershell
# 1. Detener todos los procesos Python
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# 2. Ahora restaurar
Copy-Item "BACKUP_SOLUCION_IVA_15_ENERO_2026\src_respaldo\routes\compras.py" "src\routes\" -Force

# 3. Reiniciar
python app.py
```

---

## 📞 INFORMACIÓN DE CONTACTO PARA SOPORTE

Si necesitas más información:

1. **Revisar:** `SOLUCION_COMPLETA.md` - Documentación técnica
2. **Revisar:** `CAMBIOS.md` - Cambios específicos
3. **Ejecutar:** `verify_fix.py` - Verificar estado

---

## ✅ CHECKLIST DE RESTAURACIÓN

- [ ] Leí `SOLUCION_COMPLETA.md`
- [ ] Leí `CAMBIOS.md`
- [ ] Ejecuté o planeo ejecutar `verify_fix.py`
- [ ] Limpiaste el caché Python (`__pycache__`, `.pyc`)
- [ ] Reiniciaste el servidor
- [ ] Verificaste en el navegador
- [ ] Los valores ahora son consistentes ($171,686.65 = $171,686.65)
- [ ] Documenté cualquier cambio adicional que hice

---

**Generado:** 15 de enero de 2026  
**Versión:** 1.0  
**Estado:** ✅ Backup completo y documentado
