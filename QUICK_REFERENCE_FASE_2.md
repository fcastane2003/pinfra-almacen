# QUICK REFERENCE - FASE 2 IMPLEMENTATION

## 🚀 Start Here
```bash
# Verificar que todo está en orden
python test_fase2_init.py

# Debería mostrar:
# [OK] Encryption module
# [OK] TOTP module  
# [OK] Flask app
# [OK] Models
# [OK] 2FA routes
# ... (9 tests total)
# [SUCCESS] FASE 2 TESTS COMPLETADOS
```

---

## 📚 Documentación

| Archivo | Propósito | Lectura |
|---------|-----------|---------|
| `FASE_2_ESTADO_ACTUAL.md` | Estado completo de componentes | 5 min |
| `PLAN_INTEGRACION_FASE_2.md` | Plan detallado con pseudocódigo | 10 min |
| `RESUMEN_SESION_FASE_2.md` | Resumen ejecutivo de logros | 5 min |

---

## 🔑 Claves de Encriptación

**Ubicación**: `.env` variable `ENCRYPTION_KEY`
```env
ENCRYPTION_KEY=pbXc2I45iCQlu83v7F69to3GhAafUKW8DhbowFdf1-E=
```

**⚠️ IMPORTANTE**: 
- Generada una sola vez
- Nunca volver a generar (romper descifrado)
- Guardar en lugar seguro
- Nunca commitear a git

---

## 🔐 Código Quick Reference

### Encriptación
```python
from src.utils.encryption import encrypt_field, decrypt_field, mask_pii

# Cifrar
encrypted = encrypt_field("usuario@example.com")

# Descifrar
original = decrypt_field(encrypted)

# Enmascarar para logs
masked = mask_pii("usuario@example.com", "email")  # "us...o@example.com"
```

### TOTP 2FA
```python
from src.utils.totp_manager import TOTPManager

manager = TOTPManager(usuario_id, username, email)

# Habilitar 2FA
secret, qr_url = manager.enable_2fa()

# Verificar código
if manager.verify_totp(secret, "123456"):
    # Código válido
    pass

# Códigos de recuperación
codes = manager.generate_recovery_codes(10)
```

### Usuario2FA Model
```python
from src.models import Usuario2FA

# Crear
user_2fa = Usuario2FA(
    usuario_id=usuario.id,
    totp_secret=secret,
    recovery_codes=json.dumps(codes)
)
db.session.add(user_2fa)
db.session.commit()

# Consultar
user_2fa = Usuario2FA.query.filter_by(usuario_id=usuario.id).first()

# Verificar estado
if user_2fa.dos_fa_activo:
    # 2FA está habilitado
    pass

# Códigos disponibles
if user_2fa.recuperacion_disponible > 0:
    # Hay códigos de recuperación
    pass
```

### Endpoints 2FA
```python
# Habilitar 2FA
POST /api/auth/2fa/enable
Headers: Authorization: Bearer <JWT>
Response: {secret, qr_url, recovery_codes_preview}

# Verificar TOTP
POST /api/auth/2fa/verify
Headers: Authorization: Bearer <JWT>
Body: {secret, totp_code}
Response: {recovery_codes}

# Deshabilitar
POST /api/auth/2fa/disable
Headers: Authorization: Bearer <JWT>
Body: {password}
Response: {success}

# Regenerar códigos
POST /api/auth/2fa/recovery-codes
Headers: Authorization: Bearer <JWT>
Body: {password}
Response: {recovery_codes}

# Estado
GET /api/auth/2fa/status
Headers: Authorization: Bearer <JWT>
Response: {2fa_habilitado, recovery_available, etc}
```

---

## 📋 Next Tasks (In Order)

### TODAY (45 min + 30 min)
- [ ] Modify `/api/auth/login` to check 2FA
- [ ] Create `/api/auth/2fa-login-verify` endpoint
- [ ] Test manually

### THIS WEEK (1.5 hours)
- [ ] Add encryption to Proveedor model
- [ ] Add encryption to Entregas model
- [ ] Integrate PII masking in audit logs

### END OF WEEK (2 hours)
- [ ] Complete manual testing
- [ ] Security review
- [ ] Performance testing

---

## 🧪 Testing

```bash
# Run unit tests
python test_fase2_init.py

# Expected: All 9 tests pass
# If fails: Check logs for specific error

# Manual testing (after integration)
python test_2fa_login_flow.py
pytest test_2fa_login_complete.py -v
```

---

## 🔍 Troubleshooting

### Problem: "no such column: usuarios.email_encrypted"
**Solution**: Delete old database, it will recreate automatically
```bash
rm instance/almacen_pinfra.db
python app.py  # Will recreate with new schema
```

### Problem: UnicodeEncodeError with emojis
**Solution**: Already fixed in this session - all logging uses [SUCCESS] etc
```python
# ✅ DON'T DO THIS
logger.info(f"✅ 2FA enabled")

# ✅ DO THIS
logger.info(f"[SUCCESS] 2FA enabled")
```

### Problem: Config variables returning False
**Solution**: Make sure config.py has all FASE 2 variables
```python
# In src/config/config.py class Config:
ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY')
TWO_FA_ENABLED = os.getenv('TWO_FA_ENABLED', 'true').lower() == 'true'
# ... etc
```

---

## 📊 Current Status

| Component | Status | Location |
|-----------|--------|----------|
| Encryption | ✅ Ready | `src/utils/encryption.py` |
| TOTP | ✅ Ready | `src/utils/totp_manager.py` |
| Usuario2FA Model | ✅ Ready | `src/models/usuario_2fa.py` |
| 2FA Endpoints | ✅ Ready | `src/routes/auth_2fa.py` |
| Login Integration | ⏳ TODO | `src/routes/auth.py` |
| PII in Proveedor | ⏳ TODO | `src/models/proveedor.py` |
| PII in Entregas | ⏳ TODO | `src/models/entregas.py` |
| Audit Masking | ⏳ TODO | `src/services/audit_service.py` |

---

## 🎯 Success Criteria

- [ ] All 9 foundation tests pass
- [ ] Login works with 2FA
- [ ] Recovery codes work
- [ ] PII encrypted in all models
- [ ] PII masked in audit logs
- [ ] No sensitive data in logs
- [ ] Brute force protection working
- [ ] All manual tests pass

---

## 📞 Quick Help

**Need to regenerate encryption key?**
```bash
python -c "from src.utils.encryption import generate_encryption_key; print(generate_encryption_key())"
```

**Check 2FA status for a user?**
```python
from src.models import Usuario2FA
user_2fa = Usuario2FA.query.filter_by(usuario_id=1).first()
print(f"2FA enabled: {user_2fa.dos_fa_activo}")
print(f"Recovery codes left: {user_2fa.recuperacion_disponible}")
print(f"Locked: {user_2fa.esta_bloqueado}")
```

**View all audit logs?**
```python
from src.models import AuditLog
logs = AuditLog.query.all()
for log in logs:
    print(f"{log.creado_en} - {log.evento}: {log.detalles}")
```

---

## 🌟 Remember

1. **Encryption Key**: One-time generation, never change
2. **Recovery Codes**: Single-use, download immediately
3. **2FA Window**: 30 seconds total (code valid for ~60 seconds)
4. **Brute Force**: 5 failed attempts = 1 hour lockout
5. **Audit Trail**: ALL 2FA events logged with masking
6. **Backward Compat**: Works with non-2FA users seamlessly

---

**Ready to integrate? Start with PLAN_INTEGRACION_FASE_2.md**

