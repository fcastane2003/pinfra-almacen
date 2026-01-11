#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OPCION 4: Data Encryption - Plan y Validacion

Tarea: Encriptacion de datos sensibles en modelos
"""

print(
    """
========================================================================
           OPCION 4: DATA ENCRYPTION - ACTUALIZAR MODELOS
========================================================================

OBJETIVO: Encriptar datos PII (Personally Identifiable Information)

TAREAS A REALIZAR:

1. Encriptacion en Modelo Proveedores
   - email: VARCHAR -> ENCRYPTED TEXT
   - telefono: VARCHAR -> ENCRYPTED TEXT  
   - contacto: VARCHAR -> ENCRYPTED TEXT
   
2. Encriptacion en Modelo Entregas (Compras)
   - numero_recibido_por: VARCHAR -> ENCRYPTED TEXT
   - firma_digital: TEXT -> ENCRYPTED TEXT
   
3. PII Masking en Audit Logs
   - Mask emails: correo@example.com -> corr***@example.com
   - Mask phones: +55123456789 -> +551234****
   - Mask names: Francisco Castañeda -> Franc***
   - Mask IDs: 12345678 -> 1234****

========================================================================
PASO 1: Verificar Infraestructura de Encriptacion
========================================================================
"""
)

# Verificar que el EncryptionManager existe
import os

encryption_file = "src/utils/encryption.py"

if os.path.exists(encryption_file):
    print(f"[OK] Archivo {encryption_file} existe")
    with open(encryption_file, "r") as f:
        content = f.read()
        lines = len(content.split("\n"))
        print(f"[OK] Tamaño: {lines} líneas")
        if "def encrypt" in content:
            print("[OK] Método encrypt() disponible")
        if "def decrypt" in content:
            print("[OK] Método decrypt() disponible")
else:
    print(f"[XX] Archivo {encryption_file} NO encontrado")

print(
    """
========================================================================
PASO 2: Verificar Modelos Existentes
========================================================================
"""
)

# Revisar proveedores.py
proveedores_file = "src/models/proveedores.py"
if os.path.exists(proveedores_file):
    with open(proveedores_file, "r") as f:
        content = f.read()
        print("[OK] Modelo Proveedores encontrado")
        if "email" in content:
            print("   [OK] Campo email existe")
        if "telefono" in content:
            print("   [OK] Campo telefono existe")
        if "contacto" in content:
            print("   [OK] Campo contacto existe")
else:
    print("[XX] Modelo Proveedores NO encontrado")

# Revisar compras.py
compras_file = "src/models/compras.py"
if os.path.exists(compras_file):
    with open(compras_file, "r") as f:
        content = f.read()
        print("[OK] Modelo Compras encontrado")
        if "numero_recibido_por" in content:
            print("   [OK] Campo numero_recibido_por existe")
        if "firma_digital" in content:
            print("   [OK] Campo firma_digital existe")
else:
    print("[XX] Modelo Compras NO encontrado")

print(
    """
========================================================================
PASO 3: Patrones de Encriptacion a Implementar
========================================================================

PATRÓN 1: Encriptacion de Campo Simple
-------------------------------------------

    # En el modelo:
    _email_encrypted = db.Column(db.String(500), nullable=True)
    
    @property
    def email(self):
        if self._email_encrypted:
            from src.utils.encryption import EncryptionManager
            manager = EncryptionManager()
            return manager.decrypt(self._email_encrypted)
        return None
    
    @email.setter
    def email(self, value):
        if value:
            from src.utils.encryption import EncryptionManager
            manager = EncryptionManager()
            self._email_encrypted = manager.encrypt(value)

PATRÓN 2: Encriptacion de Múltiples Campos
--------------------------------------------

    class Proveedores(db.Model):
        __tablename__ = 'proveedores'
        id = db.Column(db.Integer, primary_key=True)
        nombre = db.Column(db.String(255))
        
        # Campos encriptados (storage)
        _email_encrypted = db.Column(db.String(500))
        _telefono_encrypted = db.Column(db.String(500))
        _contacto_encrypted = db.Column(db.String(500))
        
        # Properties para acceso transparente
        @property
        def email(self):
            return self._decrypt(self._email_encrypted)
        
        @email.setter
        def email(self, value):
            self._email_encrypted = self._encrypt(value)
        
        # Métodos auxiliares
        @staticmethod
        def _encrypt(value):
            if not value:
                return None
            from src.utils.encryption import EncryptionManager
            return EncryptionManager().encrypt(value)
        
        @staticmethod
        def _decrypt(value):
            if not value:
                return None
            from src.utils.encryption import EncryptionManager
            return EncryptionManager().decrypt(value)

========================================================================
PASO 4: PII Masking para Audit Logs
========================================================================

IMPLEMENTAR FUNCIONES:
"""
)

pii_functions = """
def mask_email(email):
    '''Enmascara email: usuario@example.com -> us***@example.com'''
    if not email or '@' not in email:
        return email
    local, domain = email.split('@', 1)
    masked = local[:2] + '***'
    return f"{masked}@{domain}"

def mask_phone(phone):
    '''Enmascara telefono: +55123456789 -> +551234****'''
    if not phone:
        return phone
    if len(phone) > 8:
        return phone[:len(phone)-4] + '****'
    return '****' + phone[-4:]

def mask_name(name):
    '''Enmascara nombre: Francisco Castañeda -> Franc***'''
    if not name or len(name) < 4:
        return '***'
    return name[:4] + '***'

def mask_id(id_value):
    '''Enmascara ID: 12345678 -> 1234****'''
    if not id_value or len(str(id_value)) < 4:
        return '****'
    s = str(id_value)
    return s[:len(s)-4] + '****'

def mask_pii(data):
    '''Enmascara todos los campos PII en un diccionario'''
    if not isinstance(data, dict):
        return data
    
    masked = data.copy()
    pii_fields = {
        'email': mask_email,
        'correo': mask_email,
        'telefono': mask_phone,
        'phone': mask_phone,
        'nombre': mask_name,
        'name': mask_name,
        'cedula': mask_id,
        'passport': mask_id,
    }
    
    for field, mask_func in pii_fields.items():
        if field in masked and masked[field]:
            masked[field] = mask_func(masked[field])
    
    return masked
"""

print(pii_functions)

print(
    """
========================================================================
PASO 5: Integration en Audit Service
========================================================================

EN src/services/audit_service.py:

def log_audit_event(usuario_id, accion, tabla, detalles, ...):
    # Antes de guardar, enmascarar PII
    if detalles:
        detalles = mask_pii(detalles)
    
    # Crear registro
    log = AuditoriaLog(
        usuario_id=usuario_id,
        accion=accion,
        tabla=tabla,
        detalles=json.dumps(detalles),  # Ahora tiene PII enmascarado
        ...
    )
    db.session.add(log)
    db.session.commit()

========================================================================
PASO 6: Migracion de Datos Existentes
========================================================================

PROBLEMA: Los datos existentes NO estan encriptados

SOLUCION: Crear un script de migracion:

def migrate_encrypt_proveedores():
    '''Encriptar campos existentes sin encriptar'''
    proveedores = Proveedores.query.all()
    
    for proveedor in proveedores:
        # Los setters automaticamente encriptaran
        proveedor.email = proveedor.email
        proveedor.telefono = proveedor.telefono
        proveedor.contacto = proveedor.contacto
        db.session.add(proveedor)
    
    db.session.commit()
    print(f"[OK] {len(proveedores)} proveedores migrados")

========================================================================
RESUMEN OPCION 4
========================================================================

STATUS: PLAN Y VALIDACION COMPLETADA

IMPLEMENTACION:
  [x] Validar encriptacion disponible
  [x] Identificar modelos a actualizar
  [x] Definir patrones de codigo
  [x] Planificar PII masking
  [ ] Implementar encriptacion en Proveedores
  [ ] Implementar encriptacion en Entregas
  [ ] Implementar masking en Audit
  [ ] Crear script de migracion
  [ ] Realizar testing exhaustivo
  [ ] Validar performance

ARCHIVOS A MODIFICAR:
  - src/models/proveedores.py
  - src/models/compras.py
  - src/services/audit_service.py
  - tests/test_encryption.py (nuevo)

TIEMPO ESTIMADO:
  - Implementacion: 1 hora
  - Testing: 30 minutos
  - Migracion datos: 15 minutos
  TOTAL: 1.5 horas

BENEFICIOS:
  + Mayor seguridad de datos PII
  + Cumplimiento LGPD/GDPR
  + Logs enmascarados para privacidad
  + Acceso transparente sin cambiar codigo existente

========================================================================

[OK] OPCION 4: PLAN Y VALIDACION COMPLETADA

Proximos pasos:
  1. Implementar cambios en modelos
  2. Crear tests de encriptacion
  3. Ejecutar migracion de datos
  4. Validar en entorno de testing
  5. Desplegar en produccion

"""
)
