#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test de inicializacion FASE 2"""

import os, sys

print("=" * 60)
print("[TEST] INICIALIZACION - FASE 2")
print("=" * 60)

try:
    print("\n1. Importando modulos de encriptacion...")
    from src.utils.encryption import (
        encrypt_field,
        decrypt_field,
        mask_pii,
        get_encryption_manager,
        PII_TYPES,
    )

    print("   [OK] Encryption module OK")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n2. Importando modulo TOTP...")
    from src.utils.totp_manager import (
        TOTPManager,
        get_totp_qr_code_url,
        verify_totp_code,
    )

    print("   [OK] TOTP module OK")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n3. Creando aplicacion Flask...")
    from app import create_app

    app = create_app()
    print("   [OK] Flask app created")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n4. Importando modelos...")
    from src.models import Usuario, Usuario2FA, db

    print("   [OK] Models imported")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n5. Importando rutas 2FA...")
    from src.routes import auth_2fa_bp

    print("   [OK] auth_2fa_bp imported")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n6. Probando encriptacion...")
    test_data = "test@example.com"
    encrypted = encrypt_field(test_data)
    decrypted = decrypt_field(encrypted)
    assert decrypted == test_data
    print(f"   [OK] Encryption works")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n7. Probando enmascaramiento PII...")
    email = "usuario@example.com"
    phone = "123-456-7890"
    masked_email = mask_pii(email, PII_TYPES.EMAIL)
    masked_phone = mask_pii(phone, PII_TYPES.PHONE)
    print(f"   [OK] Email: {masked_email}")
    print(f"   [OK] Phone: {masked_phone}")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n8. Probando TOTP...")
    manager = TOTPManager(1, "testuser", "test@example.com")
    secret = manager.generate_secret()
    print(f"   [OK] Secret: {secret[:10]}...")
    recovery_codes = manager.generate_recovery_codes(5)
    print(f"   [OK] Recovery codes: {len(recovery_codes)}")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

try:
    print("\n9. Verificando configuracion...")
    from src.config import config

    cfg = config["development"]
    print(f"   [OK] ENCRYPTION_KEY: {hasattr(cfg, 'ENCRYPTION_KEY')}")
    print(f"   [OK] TWO_FA_ENABLED: {hasattr(cfg, 'TWO_FA_ENABLED')}")
    print(f"   [OK] TOTP_ISSUER: {hasattr(cfg, 'TOTP_ISSUER')}")
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("[SUCCESS] FASE 2 TESTS COMPLETADOS")
print("=" * 60)
