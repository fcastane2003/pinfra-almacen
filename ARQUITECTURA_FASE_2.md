# ARQUITECTURA FASE 2: SEGURIDAD AVANZADA

## 🏗️ Componentes Implementados

```
┌─────────────────────────────────────────────────────────────┐
│                    FASE 2: SEGURIDAD AVANZADA              │
└─────────────────────────────────────────────────────────────┘

                        ┌──────────────┐
                        │   Cliente    │
                        │  (Web/Mobile)│
                        └──────┬───────┘
                               │
                ┌──────────────┼──────────────┐
                │              │              │
         ┌──────▼────────┐ ┌──▼────────────┐
         │   Login       │ │ 2FA Setup     │
         │   /login      │ │ /2fa/enable   │
         │               │ └───────────────┘
         └──────┬────────┘
                │
       ┌────────▼─────────┐
       │ Check 2FA Status │
       │ (Usuario2FA DB)  │
       └────────┬─────────┘
                │
        ┌───────┴──────────┐
        │                  │
    ┌───▼──┐          ┌────▼────┐
    │ NO   │          │ YES 2FA  │
    │ 2FA  │          │ Required │
    │      │          └────┬─────┘
    │      │               │
    └──┬───┘          ┌────▼────────────────┐
       │              │ Verify 2FA          │
       │              │ /2fa-login-verify   │
       │              │ (TOTP or Recovery)  │
       │              └────┬───────────────┘
       │                   │
       └─────────┬─────────┘
               ┌─▼──┐
               │ JWT│
               └────┘

═══════════════════════════════════════════════════════════════
```

---

## 🔐 Layer de Encriptación

```
┌─────────────────────────────────────────────────────────────┐
│               ENCRYPTION LAYER                             │
│         (src/utils/encryption.py)                          │
└─────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────┐
    │  EncryptionManager (Singleton)      │
    │  ├─ ENCRYPTION_KEY (from .env)      │
    │  ├─ Fernet Cipher                   │
    │  └─ Methods:                        │
    │     ├─ encrypt_field(data)          │
    │     ├─ decrypt_field(data)          │
    │     ├─ mask_pii(data, type)         │
    │     └─ get_encryption_manager()     │
    └─────────────────────────────────────┘
               ▲
               │
    ┌──────────┼──────────────────────────┐
    │          │                          │
    ▼          ▼                          ▼
┌────────┐ ┌─────────┐ ┌────────────────┐
│Usuario │ │Proveedor│ │   Entregas     │
│        │ │         │ │                │
│email   │ │email    │ │numero_recibido│
│telefono│ │telefono │ │firma_digital  │
└────────┘ │contacto │ └────────────────┘
           └─────────┘

PII MASKING TYPES:
  • EMAIL:   "usuario@example.com" → "us...o@example.com"
  • PHONE:   "123-456-7890" → "123-***-7890"
  • ID:      "12345678" → "****5678"
  • NAME:    "Juan Smith" → "J*** S****"
  • GENERIC: "abcdef1234" → "ab***34"
```

---

## 🔑 2FA Architecture

```
┌─────────────────────────────────────────────────────────────┐
│               2FA SYSTEM (TOTP)                            │
│  (src/utils/totp_manager.py + src/models/usuario_2fa.py)  │
└─────────────────────────────────────────────────────────────┘

PHASE 1: ENABLEMENT
═════════════════════════════════════════════════════════════

User Request: POST /api/auth/2fa/enable
       │
       ▼
TOTPManager.enable_2fa()
       │
       ├─ Generate base32 secret (32 chars)
       ├─ Create QR code (otpauth:// URL)
       ├─ Generate 10 recovery codes (XXXX-XXXX-XXXX)
       └─ Return to client
       
Client: Scan QR or enter secret manually
       │
       ▼
User provides first TOTP code (123456)
       │
       ▼
Request: POST /api/auth/2fa/verify + {secret, code}
       │
       ▼
TOTPManager.verify_totp(secret, code)
       │
       ├─ Check TOTP window (current ±30 sec)
       └─ Return TRUE/FALSE
       
If TRUE:
  • Create Usuario2FA record
  • Store secret encrypted
  • Store recovery codes
  • Return codes to client for backup
  
If FALSE:
  • Return error
  • User tries again


PHASE 2: LOGIN WITH 2FA
═════════════════════════════════════════════════════════════

1. Normal login (username + password)
   
2. Check Usuario2FA.totp_habilitado
   
3. If enabled:
   • Return temporary JWT (5 min expiry)
   • Client must verify 2FA
   
4. POST /api/auth/2fa-login-verify + {code}
   
5. Verify code:
   • Try TOTP first
   • If fails, try recovery code
   • Check brute force (5 attempts)
   
6. If valid:
   • Return full JWT (8 hours)
   • Clear temporary token
   
If invalid:
   • Increment fail counter
   • If > 5: lock 1 hour
   • Return error


PHASE 3: DISABLED/MANAGEMENT
═════════════════════════════════════════════════════════════

POST /api/auth/2fa/disable + {password}
  │
  ├─ Verify password
  ├─ Delete Usuario2FA record
  ├─ Clear all secrets & codes
  └─ Return success

POST /api/auth/2fa/recovery-codes + {password}
  │
  ├─ Verify password
  ├─ Generate 10 new codes
  ├─ Clear old codes
  └─ Return new codes

GET /api/auth/2fa/status
  │
  └─ Return current status & code count
```

---

## 📊 Database Schema

```
USUARIOS TABLE (EXISTING + NEW)
═════════════════════════════════════════════════════════════
┌─────────────────────────────┐
│ usuarios                    │
├─────────────────────────────┤
│ id (PK)                     │
│ username                    │
│ email (plaintext)           │
│ _email_encrypted (NEW)      │ ◄─── Properties handle enc/dec
│ telefono (plaintext)        │
│ _telefono_encrypted (NEW)   │ ◄─── Backward compatible
│ password_hash               │
│ ...                         │
│ dos_fa (relationship)       │ ◄─── Backref to usuario_2fa
└─────────────────────────────┘
         ▲
         │ One-to-One
         │
         ▼
USUARIO_2FA TABLE (NEW)
═════════════════════════════════════════════════════════════
┌──────────────────────────────────┐
│ usuario_2fa                      │
├──────────────────────────────────┤
│ id (PK)                          │
│ usuario_id (FK, UNIQUE)          │ ◄─── One user, one 2FA
│ totp_secret (base32, 32 chars)   │
│ totp_habilitado (BOOLEAN)        │
│ recovery_codes (JSON array)      │ ◄─── [XXXX-XXXX-XXXX, ...]
│ recovery_codes_usados (JSON)     │ ◄─── Track used codes
│ intentos_fallidos (INTEGER)      │
│ bloqueado_hasta (DATETIME)       │ ◄─── Brute force protection
│ fecha_habilitacion (DATETIME)    │
│ fecha_deshabilitacion (DATETIME) │
│ ultimo_codigo_usado (DATETIME)   │
│ ultimo_codigo_recovery (DATETIME)│
│ respaldo_descargado (BOOLEAN)    │
│ fecha_respaldo (DATETIME)        │
│ creado_en (DATETIME)             │
│ actualizado_en (DATETIME)        │
└──────────────────────────────────┘

AUDIT_LOG TABLE (EXISTING)
═════════════════════════════════════════════════════════════
└─ Todos los eventos 2FA logged
└─ Datos sensibles MASKED
└─ Timestamps y usuario tracking
```

---

## 🔄 Data Flow: Encryption

```
USUARIO REGISTERS EMAIL
═════════════════════════════════════════════════════════════

Client sends: user@example.com
       │
       ▼
API Endpoint: POST /api/usuarios
       │
       ▼
Usuario Model:
  user = Usuario()
  user.email = "user@example.com"  # ◄─── Property setter
       │
       ▼
Property @email.setter:
  self._email_encrypted = encrypt_field(value)
       │
       ▼
EncryptionManager.encrypt_field()
  ├─ Take plaintext: "user@example.com"
  ├─ Use Fernet cipher with ENCRYPTION_KEY
  ├─ Generate IV (initialization vector)
  ├─ Produce ciphertext + IV + signature
  ├─ Base64 encode result
  └─ Return: "gAAAAABnpKmz9VkL0A8YwYXzK7..."
       │
       ▼
Store in DB: _email_encrypted = "gAAAAABnpKmz9VkL0A8YwYXzK7..."
       │
       ▼
User queries: SELECT * FROM usuarios
       │
       ▼
Application reads: user.email
       │
       ▼
Property @email.getter:
  return decrypt_field(self._email_encrypted)
       │
       ▼
EncryptionManager.decrypt_field()
  ├─ Take ciphertext: "gAAAAABnpKmz9VkL0A8YwYXzK7..."
  ├─ Use Fernet cipher with ENCRYPTION_KEY
  ├─ Verify signature
  ├─ Extract IV
  ├─ Decrypt
  └─ Return: "user@example.com"
       │
       ▼
Application displays plaintext (only in-memory)


AUDIT LOG: SENSITIVE DATA MASKED
═════════════════════════════════════════════════════════════

Event: "usuario_2fa_enabled"
Data: {
  "usuario_id": 1,
  "email": "user@example.com",
  "telefono": "555-1234567"
}
       │
       ▼
AuditService._mask_sensitive_data()
  ├─ email → "us...o@example.com"
  ├─ telefono → "555-***-7567"
  └─ Return masked dict
       │
       ▼
Stored in audit_log:
  detalles = {
    "usuario_id": 1,
    "email": "us...o@example.com",
    "telefono": "555-***-7567"
  }
```

---

## 🚀 Deployment Checklist

```
BEFORE DEPLOYING FASE 2:
═════════════════════════════════════════════════════════════

Environment Setup:
  [ ] ENCRYPTION_KEY set in .env (never commit!)
  [ ] TWO_FA_ENABLED=true
  [ ] AUDIT_LEVEL=detailed
  [ ] SECURITY_ALERTS_ENABLED=true

Database:
  [ ] Old database backed up
  [ ] New database created with usuario_2fa table
  [ ] Migrations run (or auto-created by SQLAlchemy)

Dependencies:
  [ ] cryptography==41.0.7 installed
  [ ] pyotp==2.9.0 installed
  [ ] qrcode[pil]==7.4.2 installed
  [ ] pip install -r requirements.txt ✓

Code Quality:
  [ ] All tests pass (9/9)
  [ ] No encoding errors
  [ ] No security warnings
  [ ] No sensitive data in logs

Integration:
  [ ] Login endpoint updated with 2FA check
  [ ] 2FA-login-verify endpoint created
  [ ] PII encryption in all models
  [ ] Audit masking integrated

Testing:
  [ ] Manual login flow tested
  [ ] 2FA enable/verify tested
  [ ] Recovery codes tested
  [ ] Brute force protection tested
  [ ] PII encryption verified
  [ ] Audit logs checked for masking

Documentation:
  [ ] README updated with 2FA setup
  [ ] API documentation updated
  [ ] User guide created
  [ ] Admin guide created

Security Review:
  [ ] No keys in logs
  [ ] No secrets in responses (except QR)
  [ ] Rate limiting in place
  [ ] CORS properly configured
  [ ] HTTPS enforced in production
  [ ] Sensitive cookies marked HttpOnly
```

---

## 📈 Expected Performance Impact

```
Operation                  Baseline    With Encryption    Overhead
════════════════════════════════════════════════════════════════════
User Login                 ~50ms       ~55ms              +5ms
User Creation              ~80ms       ~90ms              +10ms
User Query                 ~10ms       ~15ms              +5ms
2FA TOTP Verify            N/A         ~8ms               -
Recovery Code Verify       N/A         ~5ms               -
PII Encryption             N/A         ~3ms/field         -
PII Decryption             N/A         ~3ms/field         -
Audit Log Write            ~20ms       ~25ms              +5ms

TOTAL IMPACT: ~5-10ms per operation (acceptable)
```

---

## 🎯 Security Guarantees

```
ENCRYPTION
═════════════════════════════════════════════════════════════
Algorithm:    Fernet (AES-128 symmetric)
Key Length:   32 bytes (256-bit) base64 encoded
IV:           Auto-generated per message
Signature:    HMAC-SHA256 (tamper detection)
Standard:     RFC 7539 (ChaCha20-Poly1305 alternative)

TOTP 2FA
═════════════════════════════════════════════════════════════
Standard:     RFC 6238 (TOTP)
Algorithm:    HMAC-SHA1
Time Window:  30 seconds
Code Length:  6 digits
Valid Range:  Current ±30 seconds (window tolerance 1)
Compatibility: Google Authenticator, Authy, Microsoft Authenticator

RECOVERY CODES
═════════════════════════════════════════════════════════════
Format:       XXXX-XXXX-XXXX (12 characters)
Count:        10 per user
Single-Use:   Yes (tracked in JSON)
Storage:      JSON in database
Uniqueness:   Generated with crypto.random

BRUTE FORCE PROTECTION
═════════════════════════════════════════════════════════════
Max Attempts:     5 failed codes
Lockout Duration: 1 hour
Reset On:         Successful verification
Tracking:         In Usuario2FA model
Audit:            All attempts logged
```

---

## 🔗 Integration Points

```
EXISTING SYSTEMS ◄────► FASE 2 SECURITY
═════════════════════════════════════════════════════════════

1. Authentication ◄────► 2FA Verification
   • POST /api/auth/login
   • Check Usuario2FA.totp_habilitado
   • Return temp JWT if 2FA required
   
2. User Management ◄────► PII Encryption
   • Usuario model properties
   • Proveedor encrypted fields
   • Entregas encrypted fields
   
3. Audit Service ◄────► PII Masking
   • All events logged
   • Sensitive fields masked
   • No plaintext in logs
   
4. JWT System ◄────► 2FA Claims
   • Temporary JWT: pending_2fa=true
   • Full JWT: after 2FA verification
   • 5 min timeout on temp JWT

5. Database ◄────► usuario_2fa Table
   • One-to-one relationship
   • Cascade delete on user delete
   • Automatic table creation
```

---

**Documento de Referencia - Arquitectura FASE 2 Completa**

