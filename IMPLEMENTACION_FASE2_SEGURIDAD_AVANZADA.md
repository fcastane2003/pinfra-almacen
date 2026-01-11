# 🔐 FASE 2: SEGURIDAD AVANZADA - PLAN DE IMPLEMENTACIÓN

## 🎯 Objetivo

Semana 2-3: Implementar 3 capas avanzadas de seguridad
- ✅ Módulo de Encriptación AES-256 (1 hora)
- ✅ Autenticación Multi-Factor 2FA (2 horas)
- ✅ Auditoría Completa (1.5 horas)

**Meta:** 8.5/10 → 9.0/10 (+5%)

---

## 🚀 PARTE 1: ENCRIPTACIÓN AES-256 (1 hora)

### ✅ Completado

**Archivo Creado:** `src/utils/encryption.py`

```python
# Características:
✅ Clase EncryptionManager
✅ Métodos encrypt/decrypt
✅ Funciones de enmascaramiento PII
✅ Generador de claves seguras
✅ Documentación de implementación
```

### 🔧 Próximos Pasos

#### 1. Generar clave de encriptación
```bash
# En terminal:
python -c "from src.utils.encryption import generate_encryption_key; print(generate_encryption_key())"

# Guardar output en .env:
ENCRYPTION_KEY=gAAAAABm...ejemplo...
```

#### 2. Instalar paquete cryptography
```bash
pip install cryptography==41.0.7
```

#### 3. Integrar en modelos (Usuario, Proveedor)

**En `src/models/usuario.py`:**

```python
from src.utils.encryption import encrypt_field, decrypt_field
from sqlalchemy.orm import synonym

class Usuario(db.Model):
    # Campo privado para almacenar dato cifrado
    _email_encrypted = db.Column('email_encrypted', db.Text, nullable=True)
    _telefono_encrypted = db.Column('telefono_encrypted', db.Text, nullable=True)
    
    # Property que cifra/descifra automáticamente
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
```

#### 4. Campos a cifrar por modelo

```
Usuario:
  - email
  - telefono
  - (opcional) nombre completo

Proveedor:
  - email
  - telefono
  - contacto

Entregas:
  - numero_recibido_por
  - firma_digital

MovimientoInventario:
  - autorizado_por (si es sensible)
```

#### 5. Enmascaramiento en logs

```python
from src.utils.encryption import mask_pii, PII_TYPES

logger.info(f"Login usuario: {mask_pii(email, PII_TYPES.EMAIL)}")
# Output: "Login usuario: ju...o@gmail.com"
```

---

## 🔐 PARTE 2: AUTENTICACIÓN MULTI-FACTOR 2FA (2 horas)

### ✅ Completado

**Archivo Creado:** `src/utils/totp_manager.py`

```python
# Características:
✅ Clase TOTPManager
✅ Generación de secretos TOTP
✅ Validación de códigos OTP
✅ Códigos de recuperación
✅ Respaldo de secretos
✅ Funciones de conveniencia
```

### 🔧 Próximos Pasos

#### 1. Instalar paquetes
```bash
pip install pyotp==2.9.0 qrcode[pil]==7.4.2
```

#### 2. Crear modelo Usuario2FA
**Archivo:** `src/models/usuario_2fa.py`

```python
from datetime import datetime

class Usuario2FA(db.Model):
    __tablename__ = 'usuario_2fa'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), unique=True, nullable=False)
    
    # TOTP
    totp_secret = db.Column(db.String(32), nullable=True)
    totp_habilitado = db.Column(db.Boolean, default=False)
    
    # Códigos de recuperación (JSON)
    recovery_codes = db.Column(db.JSON, nullable=True)
    
    # Auditoría
    fecha_habilitacion = db.Column(db.DateTime, nullable=True)
    ultimo_codigo_usado = db.Column(db.DateTime, nullable=True)
    intentos_fallidos = db.Column(db.Integer, default=0)
    bloqueado_hasta = db.Column(db.DateTime, nullable=True)
    
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    actualizado_en = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relación
    usuario = db.relationship('Usuario', backref='dos_fa', uselist=False)
```

#### 3. Crear endpoints 2FA
**En `src/routes/auth.py`:**

```python
@auth_bp.route("/2fa/enable", methods=["POST"])
@jwt_required()
def enable_2fa():
    """Generar QR para habilitar 2FA"""
    usuario_id = get_jwt_identity()
    usuario = Usuario.query.get(usuario_id)
    
    # Generar secreto
    manager = TOTPManager(usuario.id, usuario.username, usuario.email)
    secret, qr_url = manager.enable_2fa()
    
    return jsonify({
        "secret": secret,
        "qr_url": qr_url,
        "instrucciones": [
            "1. Escanear QR con Google Authenticator, Authy, etc.",
            "2. Ingresar código verificación en siguiente paso",
            "3. Guardar códigos de recuperación en lugar seguro"
        ]
    }), 200


@auth_bp.route("/2fa/verify", methods=["POST"])
@jwt_required()
def verify_2fa():
    """Verificar código y habilitar 2FA"""
    usuario_id = get_jwt_identity()
    data = request.get_json()
    
    secret = data.get("secret")
    code = data.get("code")
    
    manager = TOTPManager(usuario_id, "", "")
    if not manager.verify_totp(secret, code):
        return jsonify({"error": "Código inválido"}), 401
    
    # Generar recovery codes
    recovery_codes = manager.generate_recovery_codes()
    
    # Guardar en BD
    usuario_2fa = Usuario2FA.query.filter_by(usuario_id=usuario_id).first()
    if not usuario_2fa:
        usuario_2fa = Usuario2FA(usuario_id=usuario_id)
    
    usuario_2fa.totp_secret = secret
    usuario_2fa.totp_habilitado = True
    usuario_2fa.recovery_codes = recovery_codes
    usuario_2fa.fecha_habilitacion = datetime.utcnow()
    
    db.session.add(usuario_2fa)
    db.session.commit()
    
    return jsonify({
        "mensaje": "2FA habilitado",
        "recovery_codes": recovery_codes,
        "advertencia": "Guardar estos códigos en lugar seguro"
    }), 200
```

#### 4. Modificar login para incluir 2FA

```python
@auth_bp.route("/login", methods=["POST"])
def login():
    # ... validaciones previas ...
    
    usuario = Usuario.query.filter_by(username=username).first()
    
    if not usuario or not usuario.verify_password(password):
        return jsonify({"error": "Credenciales inválidas"}), 401
    
    # Verificar 2FA
    usuario_2fa = Usuario2FA.query.filter_by(usuario_id=usuario.id).first()
    
    if usuario_2fa and usuario_2fa.totp_habilitado:
        # Requiere código 2FA
        totp_code = request.json.get("totp_code")
        
        if not totp_code:
            return jsonify({
                "error": "Se requiere código 2FA",
                "2fa_required": True,
                "usuario_id": usuario.id  # Temporal, para segunda verificación
            }), 202
        
        # Validar código
        manager = TOTPManager(usuario.id, usuario.username, usuario.email)
        if not manager.verify_totp(usuario_2fa.totp_secret, totp_code):
            # Verificar recovery code
            recovery_codes = usuario_2fa.recovery_codes or []
            updated_codes = manager.verify_recovery_code(totp_code, json.dumps(recovery_codes))
            
            if not updated_codes:
                usuario_2fa.intentos_fallidos += 1
                if usuario_2fa.intentos_fallidos >= 5:
                    usuario_2fa.bloqueado_hasta = datetime.utcnow() + timedelta(hours=1)
                db.session.commit()
                return jsonify({"error": "Código 2FA inválido"}), 401
            
            # Recovery code válido
            usuario_2fa.recovery_codes = json.loads(updated_codes)
            usuario_2fa.intentos_fallidos = 0
    
    # Crear tokens JWT
    access_token = create_access_token(identity=str(usuario.id))
    refresh_token = create_refresh_token(identity=str(usuario.id))
    
    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "usuario": {...}
    }), 200
```

---

## 📊 PARTE 3: AUDITORÍA COMPLETA (1.5 horas)

### ✅ Preparación

**Archivo Existente:** `src/services/audit_service.py` (actualizar)

### 🔧 Mejoras Necesarias

#### 1. Mejorar SystemLogger

```python
from src.utils.encryption import mask_pii, PII_TYPES
from datetime import datetime
import json

class SystemLogger:
    """Logger de auditoría mejorado"""
    
    @staticmethod
    def log_login(usuario_id, usuario_email, ip_address, success=True, razon=None):
        """Registrar intento de login"""
        entrada_auditoria = AuditoriaLogs(
            usuario_id=usuario_id if success else None,
            accion="LOGIN",
            entidad="Usuario",
            detalles={
                "email": mask_pii(usuario_email, PII_TYPES.EMAIL),
                "ip": ip_address,
                "exitoso": success,
                "razon": razon
            },
            nivel="INFO" if success else "WARNING",
            creado_en=datetime.utcnow()
        )
        db.session.add(entrada_auditoria)
        db.session.commit()
    
    @staticmethod
    def log_2fa_event(usuario_id, tipo_evento, exitoso, detalles=None):
        """Registrar eventos de 2FA"""
        entrada = AuditoriaLogs(
            usuario_id=usuario_id,
            accion=tipo_evento,
            entidad="2FA",
            detalles=detalles or {},
            nivel="SECURITY" if not exitoso else "INFO"
        )
        db.session.add(entrada)
        db.session.commit()
    
    @staticmethod
    def log_permission_change(usuario_id, usuario_afectado_id, cambios):
        """Registrar cambios de permisos"""
        entrada = AuditoriaLogs(
            usuario_id=usuario_id,
            accion="PERMISSION_CHANGE",
            entidad="Usuario",
            entidad_id=usuario_afectado_id,
            detalles={"cambios": cambios},
            nivel="SECURITY"
        )
        db.session.add(entrada)
        db.session.commit()
```

#### 2. Crear dashboard de auditoría básico

**Endpoint:** `GET /api/sistema/auditoria`

```python
@sistema_bp.route("/auditoria", methods=["GET"])
@jwt_required()
def obtener_auditoria():
    """Obtener logs de auditoría (solo administrador)"""
    usuario = Usuario.query.get(get_jwt_identity())
    
    if usuario.rol_obj.codigo != "ADMIN":
        return jsonify({"error": "Acceso denegado"}), 403
    
    # Parámetros
    pagina = request.args.get("pagina", 1, type=int)
    limit = request.args.get("limit", 50, type=int)
    nivel = request.args.get("nivel", None)
    
    query = AuditoriaLogs.query
    
    if nivel:
        query = query.filter_by(nivel=nivel)
    
    logs = query.order_by(AuditoriaLogs.creado_en.desc()).paginate(pagina, limit)
    
    return jsonify({
        "total": logs.total,
        "pagina": pagina,
        "logs": [{
            "id": log.id,
            "usuario": log.usuario.nombre if log.usuario else "SISTEMA",
            "accion": log.accion,
            "entidad": log.entidad,
            "nivel": log.nivel,
            "detalles": log.detalles,
            "creado_en": log.creado_en.isoformat()
        } for log in logs.items]
    }), 200
```

#### 3. Alertas automáticas

```python
def enviar_alerta_seguridad(tipo_alerta, usuario_id, detalles):
    """Enviar alerta de seguridad"""
    from src.models import ConfiguracionSistema
    
    config = ConfiguracionSistema.query.filter_by(
        clave="SECURITY_ALERTS_ENABLED"
    ).first()
    
    if not config or config.valor.lower() != "true":
        return
    
    usuario = Usuario.query.get(usuario_id)
    
    if tipo_alerta == "FAILED_LOGIN":
        # Alerta por intento de login fallido
        mensaje = f"⚠️ {detalles['intentos']} intentos fallidos en {detalles['ip']}"
    
    elif tipo_alerta == "PRIVILEGE_CHANGE":
        # Alerta por cambio de permisos
        mensaje = f"🔐 Se modificaron permisos del usuario {detalles['usuario_afectado']}"
    
    elif tipo_alerta == "DATA_EXPORT":
        # Alerta por exportación de datos
        mensaje = f"📊 Se exportaron datos: {detalles['cantidad']} registros"
    
    # Guardar alerta en BD
    alerta = Alerta(
        tipo="SECURITY",
        titulo=tipo_alerta,
        mensaje=mensaje,
        detalles=detalles,
        nivel="ALTO",
        usuario_id=usuario_id
    )
    db.session.add(alerta)
    db.session.commit()
```

---

## 📝 Checklist de Implementación FASE 2

### Encriptación
- [ ] Generar ENCRYPTION_KEY y agregar a .env
- [ ] Instalar cryptography
- [ ] Integrar en modelo Usuario (email, telefono)
- [ ] Integrar en modelo Proveedor
- [ ] Integrar en modelo Entregas
- [ ] Actualizar routes para transparencia con propiedades
- [ ] Tests de encriptación/desencriptación

### 2FA
- [ ] Instalar pyotp y qrcode
- [ ] Crear modelo Usuario2FA
- [ ] Crear endpoints /2fa/enable, /2fa/verify
- [ ] Modificar login para verificar 2FA
- [ ] Crear interfaz generador de QR
- [ ] Tests de 2FA

### Auditoría
- [ ] Mejorar SystemLogger
- [ ] Integrar mask_pii en todos los logs
- [ ] Crear endpoint GET /auditoria
- [ ] Implementar alertas automáticas
- [ ] Dashboard básico de auditoría
- [ ] Tests de auditoría

---

## 🎯 Métricas de Éxito FASE 2

```
Antes (FASE 1):     8.5/10
Después (FASE 2):   9.0/10 (+5%)

Componentes:
- Encriptación:     0/10 → 9/10
- 2FA:              0/10 → 8/10
- Auditoría:        5/10 → 9/10
- Promedio:         8.5/10 → 8.7/10
```

---

## 📚 Referencias

- [Cryptography Fernet](https://cryptography.io/en/latest/fernet/)
- [PyOTP TOTP](https://github.com/pyauth/pyotp)
- [RFC 6238 TOTP](https://tools.ietf.org/html/rfc6238)
- [OWASP: Sensitive Data Exposure](https://owasp.org/www-project-top-ten/)

---

**Estatus:** 🚀 INICIADA  
**Tiempo Estimado:** 4.5 horas  
**Próxima Revisión:** Cuando se complete cada módulo
