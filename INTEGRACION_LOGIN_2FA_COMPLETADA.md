# INTEGRACION LOGIN FLOW CON 2FA - COMPLETADA

**Fecha**: 5 de enero 2026
**Estado**: ✅ FASE 2: 45-50% COMPLETADA

## Cambios Implementados

### 1. Modificación: `/api/auth/login` (src/routes/auth.py)

**Comportamiento Nuevo:**
- Cuando el usuario proporciona credenciales válidas, se verifica si tiene 2FA habilitado
- Si 2FA está activo:
  - Crea JWT temporal (5 min) con claim `pending_2fa: true`
  - Retorna `2fa_required: true` y `temp_access_token`
  - Cliente debe enviar código TOTP o recovery code al nuevo endpoint
- Si 2FA NO está activo:
  - Crea JWT completo (8 horas)
  - Login inmediato (comportamiento anterior)

**Implementación:**
```python
# Después de validar contraseña correcta
usuario_2fa = Usuario2FA.query.filter_by(usuario_id=usuario.id).first()

if usuario_2fa and usuario_2fa.totp_habilitado:
    # JWT temporal + pending_2fa claim
    temp_access_token = create_access_token(
        identity=str(usuario.id), 
        expires_delta=timedelta(minutes=5),
        additional_claims={"pending_2fa": True}
    )
    return jsonify({
        "2fa_required": True,
        "temp_access_token": temp_access_token,
        ...
    }), 200

# Sin 2FA - JWT completo
```

### 2. Nuevo Endpoint: `/api/auth/2fa-login-verify` (src/routes/auth.py)

**Propósito**: Verificar código 2FA después del login

**Autenticación**: JWT requerido con claim `pending_2fa: true`

**Parámetros de entrada:**
```json
{
  "totp_code": "123456"  // O
  "recovery_code": "XXXX-XXXX-XXXX"
}
```

**Comportamiento:**

1. **Validaciones:**
   - Verifica JWT temporal válido
   - Checa si usuario tiene 2FA habilitado
   - Verifica bloqueo por brute force (5 intentos fallidos = 1 hora de bloqueo)

2. **Verificación de Código:**
   - Intenta TOTP primero
   - Si falla, intenta recovery code
   - Incrementa contador de fallos si ambos fallan
   - Limpia contador si alguno es exitoso

3. **Respuesta Exitosa:**
   - Crea JWT completo (8 horas)
   - Refresh token (7 días)
   - Cookie httpOnly con access token
   - Registra en auditoría método usado (TOTP o RECOVERY)

4. **Respuesta Error:**
   - Código 401 con "Código 2FA inválido"
   - Muestra intentos restantes (antes del lockout)

**Auditoría:**
- `LOGIN_2FA_SUCCESS`: Login completado con 2FA
- `LOGIN_2FA_ERROR`: Error durante verificación
- `LOGIN_2FA_REQUIRED`: Login en espera de 2FA

## Flujo Completo de Autenticación

```
1. Cliente: POST /api/auth/login
   {username, password}
   ↓
2. Servidor: Valida credenciales
   ├─ Sin 2FA → JWT completo + login OK
   └─ Con 2FA → JWT temporal (5 min) + pending_2fa=true
   ↓
3. Cliente: POST /api/auth/2fa-login-verify
   {temp_access_token, totp_code}
   ↓
4. Servidor: Valida código TOTP/Recovery
   ├─ Válido → JWT completo + login OK
   └─ Inválido → Error 401 + intentos restantes
```

## Archivos Modificados

- **src/routes/auth.py**: 
  - Línea ~145-195: Modif. `/api/auth/login`
  - Línea ~247-396: Nuevo endpoint `/api/auth/2fa-login-verify`

## Dependencias de Importación

```python
from src.models import Usuario2FA
from src.utils.totp_manager import TOTPManager
from flask_jwt_extended import get_jwt
import json
from datetime import timedelta
```

## Estado de las Pruebas

✅ App se importa sin errores
✅ Todos los módulos 2FA funcionan
⏳ Tests de integración pendientes

## Próximos Pasos

1. **Encriptación en Proveedor** (30 min)
   - Agregar `_email_encrypted`, `_telefono_encrypted`, `_contacto_encrypted`

2. **Encriptación en Entregas** (20 min)
   - Agregar `_numero_recibido_por_encrypted`, `_firma_digital_encrypted`

3. **Auditoría con PII Masking** (20 min)
   - Integrar `mask_pii()` en SystemLogger

4. **Testing Completo** (30 min)
   - Tests manuales de login + 2FA
   - Verificación de audit logs
   - Testing de encryption

## Notas Importantes

- JWT temporal es de corta duración (5 min) para seguridad
- Brute force protection: 5 intentos = 1 hora de bloqueo
- Recovery codes son single-use (se marcan como usados)
- Todos los eventos registrados en auditoría con método 2FA
- Compatible con Google Authenticator, Authy, Microsoft Authenticator

**Total de cambios**: ~150 líneas de código nuevo
**Compatibilidad**: ✅ Backward compatible (sin 2FA funciona igual)
**Seguridad**: ✅ Tokens temporales, brute force protection, auditoría completa

