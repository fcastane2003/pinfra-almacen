# ⚡ GUÍA RÁPIDA DE RESPALDOS Y RECUPERACIÓN

**Última actualización**: 12 de Enero de 2026  
**Versión**: 1.0  
**Estado**: ✅ OPERACIONAL

---

## 🚨 EN CASO DE EMERGENCIA

### SOS: El Sistema No Funciona

```
┌─────────────────────────────────────┐
│ 1. NO DESESPERES                    │
│ 2. Verifica el tipo de fallo        │
│ 3. Consulta esta guía               │
│ 4. Ejecuta el procedimiento         │
│ 5. Llama al administrador si falla  │
└─────────────────────────────────────┘
```

---

## 🔍 IDENTIFICAR EL TIPO DE FALLO

### Fallo Tipo 1: La BD No Abre
```
Síntomas:
├─ Error: "database is locked"
├─ Error: "unable to open database"
├─ El sistema muestra "500 error"
└─ Los datos no aparecen

→ IR A: RECUPERACIÓN ESCENARIO 1
```

### Fallo Tipo 2: Archivos Python Faltando
```
Síntomas:
├─ Error: "No module named 'src.routes'"
├─ Error: "ImportError: cannot import"
├─ La aplicación no inicia
└─ Archivos .py eliminados o dañados

→ IR A: RECUPERACIÓN ESCENARIO 2
```

### Fallo Tipo 3: Sistema Completo Offline
```
Síntomas:
├─ Nada funciona
├─ Múltiples errores
├─ El servidor no responde
└─ Pérdida completa

→ IR A: RECUPERACIÓN ESCENARIO 3
```

---

## 🔧 PROCEDIMIENTOS RÁPIDOS

### ⚡ ESCENARIO 1: Restaurar Base de Datos (5 min)

```powershell
# 1. DETENER LA APP
# Presionar Ctrl+C en terminal Flask

# 2. COPIAR LA BD DESDE RESPALDO
Copy-Item -Path "backups\respaldo_produccion_TIMESTAMP\base_datos\almacen_pinfra_TIMESTAMP.db" `
         -Destination "instance\almacen_pinfra.db" `
         -Force

# 3. VERIFICAR
python -c "from app import db; print('✅ BD OK')"

# 4. REINICIAR
python app.py

# 5. ¡LISTO! Sistema debe estar de nuevo online
```

**Tiempo**: 5-10 minutos  
**Riesgo**: BAJO  
**Datos perdidos**: NINGUNO (máx. últimas 24h)

---

### ⚡ ESCENARIO 2: Restaurar Código (10 min)

```powershell
# 1. DETENER LA APP
Ctrl+C

# 2. RESPALDAR CÓDIGO DAÑADO
Move-Item src src_dañado_$(Get-Date -Format 'yyyyMMddHHmmss')

# 3. RESTAURAR CÓDIGO NUEVO
Copy-Item "backups\respaldo_produccion_TIMESTAMP\codigo_fuente\src" `
         -Destination "src" `
         -Recurse -Force

# 4. RESTAURAR APP Y CONFIG
Copy-Item "backups\respaldo_produccion_TIMESTAMP\codigo_fuente\app.py" app.py -Force
Copy-Item "backups\respaldo_produccion_TIMESTAMP\codigo_fuente\config.py" config.py -Force

# 5. INSTALAR DEPENDENCIAS
pip install -r requirements.txt

# 6. REINICIAR
python app.py

# ✅ LISTO
```

**Tiempo**: 10-15 minutos  
**Riesgo**: BAJO  
**Validación**: Revisar logs

---

### ⚡ ESCENARIO 3: Recuperación Completa (30 min)

```powershell
# 1. CREAR ESTRUCTURA NUEVA (si es necesario)
mkdir almacen-pinfra\instance, almacen-pinfra\src, almacen-pinfra\logs
cd almacen-pinfra

# 2. RESTAURAR TODO DESDE RESPALDO
Copy-Item "RUTA_RESPALDO\respaldo_produccion_TIMESTAMP\*" . -Recurse -Force

# 3. RESTAURAR BD
Copy-Item "base_datos\almacen_pinfra_*.db" "instance\almacen_pinfra.db" -Force

# 4. RESTAURAR CÓDIGO
Copy-Item "codigo_fuente\*" . -Recurse -Force

# 5. RESTAURAR CONFIG
Copy-Item "configuracion\.env" . -Force
Copy-Item "configuracion\requirements.txt" . -Force

# 6. INSTALAR
pip install -r requirements.txt

# 7. VERIFICAR BD
python -c "from app import db; print('✅ BD'); import sys; sys.exit(0)"

# 8. INICIAR
python app.py

# ✅ SISTEMA RECUPERADO
```

**Tiempo**: 20-30 minutos  
**Riesgo**: BAJO  
**Validación**: Revisar all logs + probar login

---

## 📍 DÓNDE ESTÁN LOS RESPALDOS

```
C:\Users\francisco.castaneda\almacen-pinfra\
└── backups\
    └── respaldo_produccion_20260112_134523\
        ├── base_datos\
        │   └── almacen_pinfra_20260112_134523.db
        ├── codigo_fuente\
        │   ├── app.py
        │   ├── config.py
        │   └── src\
        ├── configuracion\
        │   ├── .env
        │   ├── docker-compose.yml
        │   └── requirements.txt
        └── metadata\
            └── INFO_RESPALDO.txt
```

**Nota**: Cambia `20260112_134523` por la fecha/hora actual

---

## ✅ CHECKLIST DE RECUPERACIÓN

### ANTES
- [ ] Apagar la aplicación
- [ ] Identificar el tipo de fallo
- [ ] Localizar el respaldo
- [ ] Avisar a usuarios

### DURANTE
- [ ] Copiar archivos
- [ ] Verificar integridad
- [ ] Instalar dependencias si falta
- [ ] No interrumpir el proceso

### DESPUÉS
- [ ] Iniciar aplicación
- [ ] Probar con login
- [ ] Verificar datos intactos
- [ ] Avisar que sistema está OK
- [ ] Documentar el incidente

---

## 🔐 UBICACIONES CRÍTICAS

| Archivo/Carpeta | Ubicación | Función | Crítica |
|-----------------|-----------|---------|---------|
| `instance/almacen_pinfra.db` | `instance/` | BD principal | 🔴 SÍ |
| `app.py` | Raíz | App principal | 🔴 SÍ |
| `src/` | `src/` | Rutas y modelos | 🔴 SÍ |
| `.env` | Raíz | Variables | 🔴 SÍ |
| `config.py` | Raíz | Configuración | 🟡 Importante |
| `backups/` | `backups/` | Respaldos | 🔴 MUY SÍ |

---

## 📞 NÚMEROS DE EMERGENCIA

```
¿Falla la BD?
└─ Ejecuta: ESCENARIO 1 (5 min)

¿Falla el código?
└─ Ejecuta: ESCENARIO 2 (10 min)

¿Falla TODO?
└─ Ejecuta: ESCENARIO 3 (30 min)

¿Nada funciona?
└─ Llama al: [Administrador]
└─ WhatsApp: [Número emergencia]
```

---

## ⚙️ VERIFICAR QUE FUNCIONÓ

### Después de restaurar, verifica:

```bash
# 1. ¿Inicia la aplicación?
python app.py
# Debe decir: "Running on http://127.0.0.1:5000"

# 2. ¿Conecta a BD?
# No debe decir: "database is locked"
# Debe mostrar: "database loaded"

# 3. ¿Puedes abrir el navegador?
# http://localhost:5000

# 4. ¿Puedes hacer login?
# User: cualquier usuario registrado
# Pass: contraseña anterior

# 5. ¿Ves los datos?
# Requisiciones: ✅
# Productos: ✅
# Usuarios: ✅
```

---

## 🆘 SI AÚN NO FUNCIONA

### Opción 1: Intentar otra vez
```powershell
# Puede que no se copió bien
# Elimina y copia de nuevo:
rm instance\almacen_pinfra.db
Copy-Item "backups\respaldo_produccion_TIMESTAMP\base_datos\*.db" instance\ -Force
```

### Opción 2: Usar BD de prueba
```powershell
# Si la BD restaurada está corrupta:
# Puedes inicializar una BD nueva (pierdes datos)
# Pero el sistema funciona
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

### Opción 3: Llamar al soporte
```
Si nada funciona:
├─ NO TOQUES más archivos
├─ Documenta qué pasó
├─ Guarda los logs
└─ Llama al [Contacto de soporte]
```

---

## 📊 REFERENCIAS RÁPIDAS

### Archivos Importantes
- `PLAN_RECUPERACION_DESASTRES.md` - Plan completo
- `RESUMEN_SEGURIDAD_Y_RESPALDOS.md` - Documentación seguridad
- `AUDITORIA_EXHAUSTIVA_FLUJO_REQUISICIONES.md` - Validación sistema

### Comandos Útiles
```bash
# Verificar BD
python -c "from app import app, db; app.app_context().push(); print('✅ BD conectada')"

# Ver logs
tail -f logs/app.log

# Listar respaldos
ls -la backups/

# Tamaño de respaldo
du -sh backups/respaldo_produccion_*/
```

### URLs de Prueba (Desarrollo)
- App: `http://localhost:5000`
- API: `http://localhost:5000/api`
- Requisiciones: `http://localhost:5000/api/requisiciones/requisiciones`
- Productos: `http://localhost:5000/api/inventario/productos`

---

## ✨ TIPS PARA EVITAR PROBLEMAS

1. **Nunca elimines la carpeta `backups/`** ⚠️
2. **No edites el `.env` sin respaldo** ⚠️
3. **Mantén libre al menos 10 GB en disco** 💾
4. **Verifica respaldos mensualmente** 📋
5. **Documenta cambios importantes** 📝

---

## 🎯 RESUMEN EN 30 SEGUNDOS

```
Si el sistema falla:

1. ¿Quién está disponible? → Yo (Administrador)
2. ¿Qué falló? → Identifica el tipo (BD/Código/Todo)
3. ¿Dónde está el respaldo? → backups/respaldo_produccion_*/
4. ¿Cuánto tiempo? → 5-30 min según el fallo
5. ¿Cómo? → Copia desde respaldo y reinicia

✅ Sistema recuperado en minutos
```

---

## 📞 CONTACTO RÁPIDO

```
EMERGENCIA CRÍTICA:
Administrador: [Teléfono]
Email: admin@pinfra.com
Horario: 24/7

NORMAL (8am-6pm):
Soporte: soporte@pinfra.com
Teléfono: [Número]
```

---

**Documento preparado para:**
- Recuperación rápida
- Uso en emergencia
- Referencia sin complicaciones
- Personal con conocimiento básico

🚀 **¡Con esta guía, estás listo para cualquier emergencia!**

---

*Última verificación: 12 de Enero de 2026*  
*Próxima revisión: 12 de Febrero de 2026*  
*Versión: 1.0 - Estable*
