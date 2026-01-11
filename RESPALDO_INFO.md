# 📦 RESPALDOS DE BASE DE DATOS

## 📋 Información Actual

**Fecha del Respaldo:** 7 de enero de 2026
**Ubicación:** `./backups/almacen_pinfra_RESPALDO_2026-01-07.db`
**Tamaño:** 612 KB

### Contenido del Respaldo

```
✓ Requisiciones:    77
✓ Órdenes Compra:   9
✓ Facturas:         9
✓ Productos:        104
✓ Usuarios:         15
✓ Esquema Completo: 50+ tablas
```

---

## 🔄 CÓMO RESTAURAR

### Opción 1: Script Automatizado (Recomendado)

```powershell
.\restore_backup.ps1
```

Este script:
- ✓ Detiene el servidor automáticamente
- ✓ Restaura la base de datos desde el respaldo
- ✓ Verifica que la restauración sea correcta
- ✓ Muestra el estado de los datos

### Opción 2: Manual

```powershell
# 1. Detener el servidor
taskkill /F /IM python.exe

# 2. Restaurar el respaldo
Copy-Item -Path ".\backups\almacen_pinfra_RESPALDO_2026-01-07.db" -Destination ".\instance\almacen_pinfra.db" -Force

# 3. Reiniciar el servidor
python app.py
```

---

## 📝 REGISTRO DE RESPALDOS

| Fecha | Archivo | Tamaño | Requisiciones | Órdenes | Facturas | Notas |
|-------|---------|--------|---------------|---------|----------|-------|
| 2026-01-07 | `almacen_pinfra_RESPALDO_2026-01-07.db` | 612 KB | 77 | 9 | 9 | Respaldo tras sincronización de esquema |

---

## ⚠️ NOTAS IMPORTANTES

1. **Uso en Emergencias:** Este respaldo está diseñado para recuperar rápidamente si algo sale mal.

2. **Datos Producción:** Contiene datos reales de producción - mantenlo seguro.

3. **Ubicación:** Guardar en `./backups/` para fácil acceso.

4. **Sincronización:** El respaldo incluye el esquema completo (usuario_2fa, etc.)

5. **Credenciales:** Usuario admin / admin123

---

## 🔐 Credenciales del Sistema

```
Usuario: admin
Contraseña: admin123
Rol: Administrador
```

---

## 📞 Soporte Rápido

Si necesitas restaurar:
1. Ejecuta: `.\restore_backup.ps1`
2. Espera confirmación: "✅ RESTAURACIÓN COMPLETADA EXITOSAMENTE"
3. Reinicia: `python app.py`
4. Accede: http://localhost:5000

**¡Problema resuelto!**
