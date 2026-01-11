# 🎯 GUÍA RÁPIDA: Acceso al Sistema - Fase 4

**Estado**: ✅ OPERACIONAL  
**Servidor**: `http://127.0.0.1:5000`  
**Base de Datos**: SQLite (inicializada y lista)

---

## Acceso Inmediato

### 1️⃣ En tu Navegador
```
URL: http://127.0.0.1:5000
```

### 2️⃣ Credenciales de Login
```
Username: admin
Password: Admin123!
```

### 3️⃣ Presiona Enter
¡Listo! Ya deberías estar dentro del sistema.

---

## Si el Servidor No Está Corriendo

### Opción A: Terminal PowerShell
```powershell
cd c:\Users\francisco.castaneda\almacen-pinfra
python app.py
```

### Opción B: Background (Sin bloquear terminal)
```powershell
cd c:\Users\francisco.castaneda\almacen-pinfra
Start-Process python -ArgumentList @("app.py") `
  -RedirectStandardOutput "servidor.log" `
  -RedirectStandardError "servidor_error.log"

# Espera 5 segundos, luego abre http://127.0.0.1:5000
Start-Sleep -Seconds 5
```

---

## Verificación Rápida

### ¿Está corriendo el servidor?
```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 5000
```
Busca: `TcpTestSucceeded : True`

### ¿Funciona el login?
```powershell
$body = @{username="admin"; password="Admin123!"} | ConvertTo-Json
$r = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/auth/login" `
  -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
$r.StatusCode  # Debe ser 200
```

---

## Usuarios Disponibles (para pruebas)

| Username | Contraseña |
|----------|-----------|
| **admin** | **Admin123!** |
| francisco.castaneda | FCastaneda123 |
| cesar.carpio | CCarpio123 |
| maria.garcia | MGarcia123 |
| (9 usuarios más disponibles) | (Ver SOLUCION_ERROR_LOGIN_FASE4.md) |

---

## Problemas Comunes

### ❌ "No se puede conectar con el servidor remoto"
**Solución**: El servidor no está corriendo
```powershell
python app.py  # Inicia el servidor
```

### ❌ "Credenciales inválidas"  
**Solución**: Contraseña incorrecta  
- ✓ Correcta: `Admin123!`
- ✗ Incorrecta: `admin123` (sin mayúscula, sin signos)

### ❌ "Internal Server Error (500)"
**Solución**: Base de datos corrupta o no inicializada
```powershell
python init_db_tables.py
python setup_users.py
python app.py
```

---

## Archivos Importantes

| Archivo | Propósito |
|---------|-----------|
| `app.py` | Servidor Flask |
| `instance/almacen_pinfra.db` | Base de datos SQLite |
| `setup_users.py` | Crear usuarios por defecto |
| `init_db_tables.py` | Crear estructura de BD |

---

## Próximos Pasos (Fase 4)

Ahora que el sistema está accesible:

1. ✅ **Acceso al sistema**: LISTO
2. ⏭️ **Ejecutar validaciones**:
   ```bash
   python ejecutar_fase4_produccion.py
   python validar_seguridad_fase4.py
   python generar_reporte_final_fase4.py
   ```

3. ⏭️ **Ver reportes**:
   ```bash
   ls -la logs_fase4/
   ```

---

**¿Necesitas ayuda?**  
Ver: `SOLUCION_ERROR_LOGIN_FASE4.md` para detalles técnicos completos
