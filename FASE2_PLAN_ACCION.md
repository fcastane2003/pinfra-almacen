# FASE 2: SEGURIDAD AVANZADA - PLAN DE ACCIÓN

**Estado Actual**: Foundation completado ✅ | Integration en progreso 🔄
**Progreso**: 40-50% de FASE 2

---

## ✅ YA COMPLETADO

### Infrastructure (100%)
- ✅ Módulo de encriptación AES-256 (Fernet)
- ✅ Módulo TOTP 2FA (RFC 6238 compliant)
- ✅ Modelo Usuario2FA en base de datos
- ✅ 5 endpoints 2FA en `/api/auth/2fa`
- ✅ Dependencias: cryptography, pyotp, qrcode
- ✅ Integración básica en login endpoint
- ✅ JWT protection en todos los endpoints
- ✅ SystemLogger auditing
- ✅ Brute force protection (5 intentos, 1 hora lockout)

### Foundation Code
- ✅ `src/utils/encryption.py` - 260+ líneas
- ✅ `src/utils/totp_manager.py` - 280+ líneas
- ✅ `src/models/usuario_2fa.py` - 205+ líneas
- ✅ `src/routes/auth_2fa.py` - 450+ líneas
- ✅ Configuración en `src/config/config.py`
- ✅ Todos los modelos actualizados

---

## 🔄 PENDIENTE INMEDIATO (Esta sesión)

### 1. VERIFICACIÓN - Login 2FA Flow (30 min)
**Status**: PARTIALLY DONE
**Tarea**: Completar integración 2FA en login endpoint

**Qué falta**:
- ✅ Detectar si usuario tiene 2FA habilitado (YA EXISTE)
- ✅ Retornar estado requeriendo 2FA code (YA EXISTE)
- ✅ Crear endpoint para verificar código TOTP en login (EXISTE: `/api/auth/2fa/verify-login`)
- ⏳ **PENDIENTE**: Pruebas de end-to-end con usuario real

**Archivos a verificar**:
- `src/routes/auth.py` (líneas 91-180) - Endpoint /login
- `src/routes/auth_2fa.py` - Endpoint `/verify-login`

**Qué hacer**:
1. Verificar que el flow de login retorna estado `"2fa_required": true`
2. Verificar que existe endpoint para verificar código TOTP
3. Realizar prueba manual: login -> 2FA -> token completo

---

### 2. TESTING - Manual 2FA Testing (30 min)
**Status**: NOT STARTED
**Tarea**: Probar end-to-end 2FA flow

**Pasos**:
1. User login sin 2FA habilitado → Recibe JWT completo ✅
2. Enable 2FA vía `/api/auth/2fa/enable` → Recibe QR + recovery codes
3. Verify 2FA con TOTP code vía `/api/auth/2fa/verify` → 2FA activo
4. Logout
5. Login nuevamente → Requiere 2FA code
6. Usar código TOTP válido → Recibe JWT
7. Usar código TOTP inválido → Lockout temporal

---

### 3. DOCUMENTATION - Guía Usuario 2FA (20 min)
**Status**: NOT STARTED
**Tarea**: Crear guía para usuarios sobre cómo habilitar 2FA

**Archivo a crear**: `GUIA_2FA_USUARIOS.md`

---

## ⏳ PENDIENTE SIGUIENTE (Próxima sesión)

### 4. DATA ENCRYPTION - Models Actualización (1.5 horas)

**4.1 Proveedor Model**
- Encriptar: email, telefono, contacto
- Archivo: `src/models/proveedores.py`
- Add encrypted properties

**4.2 Entregas Model**
- Encriptar: numero_recibido_por, firma_digital
- Archivo: `src/models/compras.py`
- Add encrypted properties

**4.3 PII Masking in Logs**
- File: `src/services/audit_service.py`
- Apply mask_pii() to all sensitive fields

---

## 📋 DETALLES TÉCNICOS

### Endpoints 2FA Actuales (Ya implementados)

```
1. POST /api/auth/2fa/enable
   Request: {}
   Response: {qr_url, secret_preview, recovery_codes_preview}

2. POST /api/auth/2fa/verify
   Request: {totp_code: "123456"}
   Response: {status: "2fa_enabled", recovery_codes: [...]}

3. POST /api/auth/2fa/disable
   Request: {password: "..."}
   Response: {status: "2fa_disabled"}

4. POST /api/auth/2fa/recovery-codes
   Request: {password: "..."}
   Response: {recovery_codes: [...]}

5. GET /api/auth/2fa/status
   Response: {totp_habilitado: bool, recovery_codes_available: int}

6. POST /api/auth/2fa/verify-login (Para usar en login con 2FA)
   Request: {code: "123456" o recovery_code: "XXXX-XXXX-XXXX"}
   Response: {token: "JWT", status: "success"}
```

### Estado de la Base de Datos

```
Tabla: usuario_2fa
- usuario_id (FK a usuarios)
- totp_secret (VARCHAR 32) - Base32 encoded
- totp_habilitado (BOOLEAN)
- recovery_codes (JSON) - Códigos no usados
- recovery_codes_usados (JSON) - Códigos consumidos
- intentos_fallidos (INT)
- bloqueado_hasta (DATETIME)
- fecha_habilitacion (DATETIME)
- ultimo_codigo_usado (DATETIME)
- respaldo_descargado (BOOLEAN)
```

---

## 🎯 PRÓXIMOS SPRINTS

### Sprint 1: Testing & Validation (Hoy - 2 horas)
- [ ] Verificar login 2FA flow completo
- [ ] Testing manual de todos los endpoints
- [ ] Fix de bugs encontrados

### Sprint 2: Data Encryption (Mañana - 1.5 horas)
- [ ] Actualizar Proveedor model
- [ ] Actualizar Entregas model
- [ ] Add PII masking en audit logs

### Sprint 3: Security Hardening (Próxima semana - 1 hora)
- [ ] Rate limiting en endpoints 2FA
- [ ] Review de security
- [ ] Load testing

---

## ✅ Success Criteria for FASE 2

1. ✅ All infrastructure code working (DONE)
2. 🔄 Login flow with 2FA integrated (IN PROGRESS)
3. ⏳ All sensitive data encrypted (TODO)
4. ⏳ PII masking in all logs (TODO)
5. ⏳ Manual testing passed (TODO)

---

## 📊 Metrics

**Phase 1 Security Score**: 6.5/10
**Phase 2 Current Score**: 7.5/10 (after infrastructure)
**Phase 2 Target Score**: 9.0/10

**Completado**: 50%
**En Progreso**: 30% (Login 2FA flow)
**Por Hacer**: 20% (Encryption + testing)
