# PLAN DE INTEGRACIÓN - FASE 2 (Continuación)

**Fecha Inicio**: 2026-01-05
**Duración Estimada**: 4-5 horas
**Objetivo**: Completar integración de 2FA en login y auditoría

---

## 🎯 TAREAS INMEDIATAS (Hoy - 1.5 horas)

### 1. Integración en Login Flow [45 min]
**Archivo**: `src/routes/auth.py`
**Tarea**: Modificar endpoint `/api/auth/login`

**Cambios requeridos**:
1. Después de validación de password exitosa:
   - Consultar `Usuario2FA.totp_habilitado` para el usuario
   - Si FALSE: retornar JWT normal (comportamiento actual)
   - Si TRUE: retornar JWT temporal + mensaje requiriendo 2FA

2. Crear nuevo endpoint `/api/auth/2fa-login-verify`
   - Recibir: token temporal + código TOTP o recovery code
   - Validar código
   - Retornar JWT completo

**Pseudocódigo**:
```python
@auth_bp.route('/login', methods=['POST'])
def login():
    # ... validar password ...
    
    # NUEVO: Verificar 2FA
    usuario_2fa = Usuario2FA.query.filter_by(usuario_id=usuario.id).first()
    
    if usuario_2fa and usuario_2fa.totp_habilitado:
        # Retornar token temporal (5 minutos)
        temp_token = create_access_token(
            identity=usuario.id,
            additional_claims={'pending_2fa': True},
            expires_delta=timedelta(minutes=5)
        )
        return {
            'success': True,
            'message': 'Se requiere código 2FA',
            'temp_token': temp_token,
            'requires_2fa': True
        }, 202
    
    # Retornar JWT completo como antes
    return {
        'access_token': create_access_token(identity=usuario.id),
        'user': usuario.to_dict()
    }, 200

@auth_bp.route('/2fa-login-verify', methods=['POST'])
@jwt_required()
def verify_2fa_login():
    from flask_jwt_extended import get_jwt
    claims = get_jwt()
    
    if not claims.get('pending_2fa'):
        return {'error': 'No hay verificación 2FA pendiente'}, 400
    
    usuario_id = get_jwt_identity()
    data = request.json
    
    usuario_2fa = Usuario2FA.query.filter_by(usuario_id=usuario_id).first()
    
    # Validar TOTP o recovery code
    if not usuario_2fa.verificar_codigo(data.get('code')):
        return {'error': 'Código inválido'}, 400
    
    # Retornar JWT completo
    return {
        'access_token': create_access_token(identity=usuario_id),
        'user': Usuario.query.get(usuario_id).to_dict()
    }, 200
```

### 2. Nuevos Métodos en Usuario2FA [30 min]
**Archivo**: `src/models/usuario_2fa.py`
**Tarea**: Agregar método para verificar códigos durante login

```python
def verificar_codigo(self, codigo: str) -> bool:
    """Verifica TOTP o recovery code durante login"""
    
    # Verificar si está bloqueado
    if self.esta_bloqueado:
        logger.warning(f"[ERROR] Usuario {self.usuario_id} intenta login mientras bloqueado")
        return False
    
    # Intentar TOTP primero
    if verify_totp_code(self.totp_secret, codigo):
        self.registrar_codigo_usado()
        self.resetear_intentos_fallidos()
        logger.info(f"[SUCCESS] TOTP valido en login para usuario {self.usuario_id}")
        return True
    
    # Intentar recovery code
    if self.verificar_codigo_recuperacion(codigo):
        self.resetear_intentos_fallidos()
        logger.info(f"[SUCCESS] Recovery code valido en login para usuario {self.usuario_id}")
        return True
    
    # Incrementar intentos fallidos
    self.incrementar_intentos_fallidos()
    logger.warning(f"[ERROR] Codigo 2FA invalido para usuario {self.usuario_id}")
    return False

def verificar_codigo_recuperacion(self, codigo: str) -> bool:
    """Verifica y usa un recovery code"""
    try:
        recovery_codes = json.loads(self.recovery_codes or '[]')
        recovery_usados = json.loads(self.recovery_codes_usados or '[]')
        
        codigo_limpio = codigo.replace('-', '')
        
        if codigo_limpio in recovery_codes and codigo_limpio not in recovery_usados:
            recovery_usados.append(codigo_limpio)
            self.recovery_codes_usados = json.dumps(recovery_usados)
            self.ultimo_codigo_recovery_usado = datetime.utcnow()
            db.session.commit()
            return True
        
        return False
    except Exception as e:
        logger.error(f"[ERROR] Error verificando recovery code: {e}")
        return False
```

### 3. Pruebas Manuales del Login 2FA [15 min]
**Archivo**: `test_2fa_login_flow.py` (CREAR)

```bash
# 1. Login sin 2FA (usuario existente sin 2FA)
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password"}'
# Esperado: JWT completo

# 2. Habilitar 2FA en usuario admin
curl -X POST http://localhost:5000/api/auth/2fa/enable \
  -H "Authorization: Bearer <JWT_ADMIN>"
# Obtener secret y codes

# 3. Verificar 2FA
# Usar código TOTP con 30-second window
curl -X POST http://localhost:5000/api/auth/2fa/verify \
  -H "Authorization: Bearer <JWT_ADMIN>" \
  -H "Content-Type: application/json" \
  -d '{"secret":"...","totp_code":"...","otp":"..."}'

# 4. Login con 2FA
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password"}'
# Esperado: JWT temporal + requires_2fa: True

# 5. Verificar 2FA en login
curl -X POST http://localhost:5000/api/auth/2fa-login-verify \
  -H "Authorization: Bearer <TEMP_JWT>" \
  -H "Content-Type: application/json" \
  -d '{"code":"123456"}'
# Esperado: JWT completo
```

---

## 📋 TAREAS CORTAS (1-2 horas)

### 4. Integración PII en Proveedor [45 min]
**Archivo**: `src/models/proveedor.py`

```python
# Agregar importes
from src.utils.encryption import encrypt_field, decrypt_field

# Actualizar columnas
_email_encrypted = db.Column(db.String(256))
_telefono_encrypted = db.Column(db.String(256))
_contacto_encrypted = db.Column(db.String(512))

# Agregar properties
@property
def email(self):
    return decrypt_field(self._email_encrypted) if self._email_encrypted else None

@email.setter
def email(self, value):
    self._email_encrypted = encrypt_field(value) if value else None

@property
def telefono(self):
    return decrypt_field(self._telefono_encrypted) if self._telefono_encrypted else None

@telefono.setter
def telefono(self, value):
    self._telefono_encrypted = encrypt_field(value) if value else None

@property
def contacto(self):
    return decrypt_field(self._contacto_encrypted) if self._contacto_encrypted else None

@contacto.setter
def contacto(self, value):
    self._contacto_encrypted = encrypt_field(value) if value else None
```

### 5. Integración PII en Entregas [30 min]
**Archivo**: `src/models/entregas.py`

```python
# Similar a Proveedor
_numero_recibido_por_encrypted = db.Column(db.String(256))
_firma_digital_encrypted = db.Column(db.String(512))

@property
def numero_recibido_por(self):
    return decrypt_field(self._numero_recibido_por_encrypted) if self._numero_recibido_por_encrypted else None

@numero_recibido_por.setter
def numero_recibido_por(self, value):
    self._numero_recibido_por_encrypted = encrypt_field(value) if value else None

@property
def firma_digital(self):
    return decrypt_field(self._firma_digital_encrypted) if self._firma_digital_encrypted else None

@firma_digital.setter
def firma_digital(self, value):
    self._firma_digital_encrypted = encrypt_field(value) if value else None
```

### 6. Integración PII Masking en Auditoría [30 min]
**Archivo**: `src/services/audit_service.py`

```python
from src.utils.encryption import mask_pii, PII_TYPES

class AuditService:
    @staticmethod
    def log_event(usuario_id, evento, detalles, modelo=None):
        # Aplicar masking a detalles sensibles
        detalles_masked = AuditService._mask_sensitive_data(detalles)
        
        # Guardar con datos enmascarados
        audit_log = AuditLog(
            usuario_id=usuario_id,
            evento=evento,
            detalles=json.dumps(detalles_masked),
            modelo=modelo
        )
        db.session.add(audit_log)
        db.session.commit()
    
    @staticmethod
    def _mask_sensitive_data(detalles: dict) -> dict:
        """Enmascara datos sensibles en detalles"""
        sensitive_fields = {
            'email': PII_TYPES.EMAIL,
            'telefono': PII_TYPES.PHONE,
            'cedula': PII_TYPES.ID,
            'id_cedula': PII_TYPES.ID,
            'nombre': PII_TYPES.NAME,
            'contacto': PII_TYPES.NAME,
        }
        
        masked = detalles.copy()
        for field, pii_type in sensitive_fields.items():
            if field in masked and masked[field]:
                masked[field] = mask_pii(str(masked[field]), pii_type)
        
        return masked
```

---

## ✅ TAREAS DE VALIDACIÓN (1 hora)

### 7. Tests Completos de 2FA Login [30 min]
**Crear**: `test_2fa_login_complete.py`

```python
import unittest
from app import create_app
from src.models import db, Usuario, Usuario2FA

class Test2FALogin(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
    
    def test_login_without_2fa(self):
        # Login normal sin 2FA
        pass
    
    def test_login_with_2fa_using_totp(self):
        # Login con TOTP válido
        pass
    
    def test_login_with_2fa_using_recovery_code(self):
        # Login con recovery code
        pass
    
    def test_login_2fa_brute_force_protection(self):
        # 5 intentos fallidos = bloqueado 1 hora
        pass
    
    def test_pii_encryption_in_models(self):
        # Verificar que email/telefono en Proveedor está cifrado
        pass
    
    def test_pii_masking_in_audit(self):
        # Verificar que audit logs muestran datos enmascarados
        pass
```

### 8. Audit Trail Verification [15 min]
**Tasks**:
- Verificar que todos los eventos 2FA se registran en audit log
- Verificar que datos sensibles están enmascarados en logs
- Verificar timestamps y usuario_id correctos

### 9. Security Review [15 min]
**Checklist**:
- [ ] No hay keys en logs
- [ ] No hay TOTP secrets en respuestas (excepto provisioning)
- [ ] Recovery codes no enviados en email sin encripción
- [ ] Passwords no logged en texto plano
- [ ] Rate limiting en 2FA endpoints
- [ ] Session invalidation after 2FA changes

---

## 📊 Timeline Estimado

| Tarea | Duración | Status |
|-------|----------|--------|
| Integración Login + 2FA | 1h | TODO |
| PII Encryption Proveedor | 45min | TODO |
| PII Encryption Entregas | 30min | TODO |
| PII Masking Auditoría | 30min | TODO |
| Tests Completos | 30min | TODO |
| Audit Trail Verification | 15min | TODO |
| Security Review | 15min | TODO |
| **Total** | **~4.5h** | **TODO** |

---

## 🎯 Success Criteria

✅ All 2FA login flows working
✅ PII encrypted in database (Proveedor, Entregas, Usuario)
✅ PII masked in audit logs
✅ No sensitive data exposed in API responses
✅ Brute force protection working
✅ Rate limiting in place
✅ All tests passing

---

## 📝 Notas Importantes

1. **Database Migration**: No migration needed - new columns auto-created by SQLAlchemy
2. **Backward Compatibility**: Existing endpoints still work with non-2FA users
3. **Encryption Key**: Must be kept in .env, never committed to git
4. **Recovery Codes**: Download immediately after 2FA setup - no way to recover later
5. **TOTP Window**: Set to 1 step (±30 seconds) - accounts for time skew

---

## 🚀 Próximo Paso

Comenzar con tarea #1: Integración en Login Flow

Comando para iniciar:
```bash
# 1. Backup de auth.py por si acaso
cp src/routes/auth.py src/routes/auth.py.backup

# 2. Implementar cambios del plan
# ... editar src/routes/auth.py ...

# 3. Ejecutar tests
python -m pytest test_2fa_login_flow.py -v

# 4. Probar manualmente si tests pasan
curl -X POST http://localhost:5000/api/auth/login ...
```

