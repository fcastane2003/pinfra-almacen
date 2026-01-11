# Acceso al Sistema - Almacén PINFRA v2.0

## Status: ✅ OPERACIONAL

El sistema está corriendo correctamente en `http://127.0.0.1:5000`

---

## 🔐 Credenciales de Acceso

### Usuario Administrativo
- **Username:** `admin`
- **Password:** `pinfra123`
- **Rol:** Administrador
- **Status:** ✅ Activo

---

## 📋 Pasos para Ingresar

### 1. Verificar que el servidor está corriendo
```bash
# Terminal PowerShell en el directorio del proyecto
python app.py
```

**Esperar hasta ver:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: off
 * Press CTRL+C to quit
```

### 2. Abrir el navegador
- **URL:** `http://127.0.0.1:5000`
- **Navegadores soportados:** 
  - Chrome/Edge (recomendado)
  - Firefox
  - Safari

### 3. Ingreso de credenciales
1. Ingresar username: `admin`
2. Ingresar password: `pinfra123`
3. Hacer click en "Iniciar Sesión"

### 4. Autenticación 2FA
- El sistema solicitará un código TOTP (2FA)
- Si no tienes el código, usa un "recovery code"
- **Status 2FA:** ✅ Habilitado para usuario admin

---

## 🚀 Nuevas Funcionalidades (Enero 2026)

### OPCION 4: Encriptación de Datos ✅
- **Estado:** Implementada
- **Alcance:** Datos sensibles (PII) en Proveedores
- **Campos encriptados:**
  - Email (Fernet AES-256)
  - Teléfono (Fernet AES-256)
  - Contacto (Fernet AES-256)
- **Entregas:** Preparado para encriptación (0 registros actualmente)

### OPCION 5: Rate Limiting Avanzado ✅
- **Estado:** Implementado
- **Protección:** 4 niveles de rate limiting en endpoints 2FA
- **Endpoints protegidos:**
  - `/api/auth/2fa/enable` - 20 req/min por IP, 5 req/min por usuario
  - `/api/auth/2fa/verify` - 30 req/min por IP, 10 req/min por usuario
  - `/api/auth/login` - 30 req/min por IP, 10 req/min por usuario
  - `/api/auth/status` - 60 req/min por IP, 20 req/min por usuario
  - `/api/auth/disable` - 10 req/min por IP, 5 req/min por usuario
  - `/api/auth/recovery` - 10 req/min por IP, 3 req/min por usuario
- **Lockout:** 3-5 fallos = 10-15 minutos de bloqueo temporal

---

## 🔧 Troubleshooting

### Error 503 - Service Unavailable
**Causa:** El servidor Flask no está corriendo
**Solución:**
```bash
# Verifica que el servidor esté corriendo
python app.py
```

### Página en blanco o CSS roto
**Causa:** Caché del navegador desactualizado
**Solución:**
- Presiona `Ctrl+Shift+Delete` para limpiar caché
- O abre en navegación privada: `Ctrl+Shift+P`

### 2FA no funciona
**Causa:** Reloj del dispositivo desincronizado
**Solución:**
- Sincronizar reloj del sistema
- Usar "Recovery Code" como alternativa

### Service Worker caché antiguo
**Causa:** PWA caché persistente
**Solución:**
```
DevTools > Application > Service Workers > Unregister
DevTools > Application > Storage > Clear site data
F5 para recargar
```

---

## 📊 Dashboard Disponible

Una vez logueado, accede a:
- **Inventario:** Ver stock de productos
- **Requisiciones:** Crear y gestionar requisiciones
- **Compras:** Gestionar órdenes de compra
- **Proveedores:** Ver datos de proveedores (campos sensibles encriptados)
- **Reportes:** Generar reportes de auditoría
- **Usuarios:** Gestión de usuarios y roles
- **Configuración:** Configurar 2FA y preferencias

---

## 🛡️ Seguridad Implementada

### Autenticación
- ✅ 2FA TOTP (Time-based OTP)
- ✅ Recovery Codes
- ✅ Contraseña encriptada (bcrypt)

### Encriptación
- ✅ PII masking en logs
- ✅ Fernet AES-256 para datos sensibles
- ✅ HTTPS recomendado para producción

### Rate Limiting
- ✅ 4 niveles de protección
- ✅ Lockout temporal tras intentos fallidos
- ✅ Alertas configuradas

### Auditoría
- ✅ Todos los accesos registrados
- ✅ Trazabilidad completa de cambios
- ✅ Logs en `C:\Users\francisco.castaneda\logs`

---

## 📞 Soporte

**Última actualización:** 8 de enero de 2026
**Versión:** v2.0
**Base de datos:** SQLite (instance/almacen_pinfra.db)
**Backup disponible:** instance/almacen_pinfra_COMPLETO_20260108_085029.db

---

## ✅ Checklist Pre-acceso

- [ ] Servidor Flask corriendo en puerto 5000
- [ ] Base de datos SQLite accesible
- [ ] Navegador actualizado
- [ ] JavaScript habilitado
- [ ] Caché del navegador limpiado (si es necesario)
- [ ] Red/Conexión activa

**Una vez completados todos los checks, accede a `http://127.0.0.1:5000`**

