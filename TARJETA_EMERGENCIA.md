# 📋 TARJETA DE REFERENCIA RÁPIDA - RESPALDOS

## 🆘 EN CASO DE EMERGENCIA

### El sistema falla → Ejecuta INMEDIATAMENTE:
```powershell
.\restore_backup.ps1
```

**Tiempo:** ~5 segundos ✓

---

## 📦 RESPALDO ACTUAL

| Concepto | Detalle |
|----------|---------|
| **Ubicación** | `./backups/almacen_pinfra_RESPALDO_2026-01-07.db` |
| **Tamaño** | 612 KB |
| **Fecha Creación** | 7 de enero de 2026 |
| **Datos Incluidos** | 77 req + 9 órdenes + 9 facturas + 104 prod + 15 usuarios |
| **Esquema** | Completo (35 tablas sincronizadas) |

---

## 🔑 ACCESO AL SISTEMA

```
URL:        http://localhost:5000
Usuario:    admin
Contraseña: admin123
```

---

## ⚡ COMANDOS ÚTILES

| Acción | Comando |
|--------|---------|
| **Restaurar** | `.\restore_backup.ps1` |
| **Nuevo respaldo** | `python backup_database.py` |
| **Ver respaldos** | `python backup_database.py --list` |
| **Diagnóstico** | `python diagnostico_sistema.py` |
| **Iniciar servidor** | `python app.py` |
| **Detener servidor** | `Ctrl+C` o `taskkill /F /IM python.exe` |

---

## 📁 ESTRUCTURA DE ARCHIVOS

```
almacen-pinfra/
├── instance/
│   └── almacen_pinfra.db          ← BD ACTIVA
├── backups/
│   └── almacen_pinfra_RESPALDO_*.db  ← RESPALDOS
├── restore_backup.ps1              ← RESTAURAR
├── backup_database.py              ← NUEVO RESPALDO
├── diagnostico_sistema.py          ← VERIFICAR
├── RESPALDO_INFO.md                ← INFO DETALLADA
├── GUIA_RESPALDOS_RAPIDA.md       ← ESTA GUÍA
└── ...otros archivos...
```

---

## ✅ CHECKLIST DE SEGURIDAD

- [x] Respaldo creado (612 KB)
- [x] Script de restauración disponible
- [x] Documentación completa
- [x] Datos verificados (77+9+9+104+15)
- [x] Esquema sincronizado
- [x] Sistema operacional

---

## 🚨 PROCEDIMIENTO DE EMERGENCIA

### Si el sistema NO arranca:

1. **Abre PowerShell** en la carpeta del proyecto
2. **Ejecuta:** `.\restore_backup.ps1`
3. **Espera:** Mensaje "✅ RESTAURACIÓN COMPLETADA"
4. **Reinicia:** `python app.py`
5. **Accede:** http://localhost:5000

**Tiempo total:** 10-15 segundos

### Si aún falla:

1. Verifica: `python diagnostico_sistema.py`
2. Contacta con tu equipo técnico
3. Tienes respaldo seguro en `./backups/`

---

## 💾 COPIA ADICIONAL

Para máxima seguridad, también has guardado un respaldo en:
`datos_iniciales/instance/almacen_pinfra.db`

---

**Creado:** 7 de enero de 2026
**Estado:** ✅ COMPLETAMENTE FUNCIONAL
**Próxima revisión:** Cuando sea necesario

---

## 🎯 RECUERDA

> "No hay problema pequeño ni grande. Siempre hay solución rápida."
>
> **— Francisco & Copilot** 🤝
