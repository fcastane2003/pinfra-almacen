# 🛠️ GUÍA DE MEJORAS - PLAN DE ACCIÓN DETALLADO
## Almacén PINFRA v2.0 - Optimización Progresiva
### Generado: 5 de enero de 2026

---

## 📋 TABLA DE CONTENIDOS

1. [Cambios Críticos Inmediatos](#cambios-críticos-inmediatos)
2. [Seguridad - Implementación](#seguridad--implementación)
3. [Performance - Optimizaciones](#performance--optimizaciones)
4. [Refactorización de Código](#refactorización-de-código)
5. [Documentación y Testing](#documentación-y-testing)
6. [Timeline de Implementación](#timeline-de-implementación)

---

## 🔴 CAMBIOS CRÍTICOS INMEDIATOS

### 1. CORREGIR CORS (⏱️ 5 minutos)

**Actual (VULNERABLE):**
```python
# config.py
CORS_ORIGINS = ["*"]
```

**Cambio a:**
```python
# config.py
CORS_ORIGINS = [
    "https://almacen.tuempresa.com",
    "https://admin.tuempresa.com",
    "http://localhost:3000",  # Solo desarrollo
]

# En app.py
from flask_cors import CORS
CORS(app, 
    resources={r"/api/*": {"origins": CORS_ORIGINS}},
    supports_credentials=True
)
```

---

### 2. VALIDAR VARIABLES DE ENTORNO (⏱️ 10 minutos)

**Agregar en app.py:**
```python
import os

def validate_config():
    """Validar que variables críticas no usen valores por defecto"""
    
    secret_key = os.getenv('SECRET_KEY')
    if not secret_key or 'almacen-pinfra-secret-key' in secret_key:
        raise ValueError(
            "ERROR CRÍTICO: SECRET_KEY debe estar en .env\n"
            "Generar con: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
        )
    
    jwt_secret = os.getenv('JWT_SECRET_KEY')
    if not jwt_secret or 'jwt-almacen-pinfra' in jwt_secret:
        raise ValueError(
            "ERROR CRÍTICO: JWT_SECRET_KEY debe estar en .env"
        )
    
    # Validar base de datos en producción
    if os.getenv('FLASK_ENV') == 'production':
        db_url = os.getenv('DATABASE_URL')
        if 'sqlite' in db_url:
            raise ValueError(
                "CRÍTICO: SQLite no es apropiado para producción multiusuario.\n"
                "Usar PostgreSQL en DATABASE_URL"
            )

# En create_app():
def create_app(config_env=None):
    if config_env == 'production':
        validate_config()
    # ... resto del código
```

**Actualizar .env.example:**
```env
# SEGURIDAD - CAMBIAR EN PRODUCCIÓN
SECRET_KEY=GENERAR_CON_COMANDO_ARRIBA
JWT_SECRET_KEY=GENERAR_CON_COMANDO_ARRIBA

# BASE DE DATOS
FLASK_ENV=development
DATABASE_URL=sqlite:///database/almacen.db
# Para producción: postgresql://user:pass@host/dbname

# CORS (Cambiar para producción)
CORS_ORIGINS=["http://localhost:3000"]
```

---

### 3. DESHABILITAR /test-login EN PRODUCCIÓN (⏱️ 2 minutos)

**En auth.py:**
```python
@auth_bp.route("/test-login", methods=["POST"])
def test_login():
    """Endpoint de prueba - SOLO DESARROLLO"""
    
    # Validación para no exposición
    if not app.debug:
        return jsonify({"error": "Endpoint no disponible en producción"}), 403
    
    # ... resto del código de login
```

---

### 4. MIGRAR RATE LIMITER A REDIS (⏱️ 30 minutos)

**requirements.txt - Agregar:**
```
redis==5.0.0
flask-limiter[redis]==3.5.0
```

**security.py - Reemplazar:**
```python
# ANTES
class RateLimiter:
    def __init__(self):
        self.requests = defaultdict(lambda: defaultdict(list))

# DESPUÉS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_limiter.strategies import MovingWindowRateLimiter

def create_limiter(app):
    """Crear rate limiter con Redis"""
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        storage_uri="redis://localhost:6379/1",  # BD 1 de Redis
        default_limits=["2000 per day", "500 per hour"],
        strategy=MovingWindowRateLimiter,
    )
    return limiter

# En app.py
limiter = create_limiter(app)
```

**Decoradores:**
```python
@app.route("/api/auth/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    pass

@app.route("/api/datos", methods=["GET"])
@limiter.limit("100 per minute")
def get_datos():
    pass
```

---

## 🔒 SEGURIDAD - IMPLEMENTACIÓN

### 5. AGREGAR ENCRIPTACIÓN DE DATOS SENSIBLES (⏱️ 1 hora)

**requirements.txt:**
```
cryptography==41.0.7
```

**crear: src/utils/encryption.py**
```python
"""
Encriptación de datos sensibles
"""
from cryptography.fernet import Fernet
import os

class DataEncryption:
    def __init__(self):
        key = os.getenv('ENCRYPTION_KEY')
        if not key:
            # Generar una nueva en primer uso
            key = Fernet.generate_key()
            print(f"ENCRYPTION_KEY={key.decode()}")
            raise ValueError("Agregar ENCRYPTION_KEY a .env")
        
        self.cipher = Fernet(key)
    
    def encrypt(self, data: str) -> str:
        """Encriptar string"""
        return self.cipher.encrypt(data.encode()).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """Desencriptar string"""
        return self.cipher.decrypt(encrypted_data.encode()).decode()

encryption = DataEncryption()

# Uso en modelos:
class Factura(BaseModel):
    numero_factura_encriptado = db.Column(db.String(255))
    
    @property
    def numero_factura(self):
        if self.numero_factura_encriptado:
            return encryption.decrypt(self.numero_factura_encriptado)
        return None
    
    @numero_factura.setter
    def numero_factura(self, value):
        self.numero_factura_encriptado = encryption.encrypt(value)
```

---

### 6. AGREGAR 2FA (⏱️ 2 horas)

**requirements.txt:**
```
pyotp==2.9.0
qrcode==7.4.2
```

**crear: src/services/2fa_service.py**
```python
"""
Servicio de autenticación de dos factores
"""
import pyotp
import qrcode
from io import BytesIO
import base64
from src.models import db, Usuario

class TwoFactorService:
    @staticmethod
    def generate_secret():
        """Generar secreto TOTP"""
        return pyotp.random_base32()
    
    @staticmethod
    def get_qr_code(user_email, secret):
        """Generar código QR para autenticador"""
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(
            user_email,
            issuer_name='Almacén PINFRA'
        )
        
        qr = qrcode.QRCode()
        qr.add_data(uri)
        qr.make()
        
        img = qr.make_image()
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        return base64.b64encode(buffer.getvalue()).decode()
    
    @staticmethod
    def verify_totp(secret, token):
        """Verificar código TOTP"""
        totp = pyotp.TOTP(secret)
        return totp.verify(token)

# En Usuario model:
class Usuario(BaseModel):
    totp_secret = db.Column(db.String(32))  # Secreto TOTP encriptado
    totp_enabled = db.Column(db.Boolean, default=False)
    backup_codes = db.Column(db.JSON)  # Códigos de backup
```

---

### 7. IMPLEMENTAR AUDIT LOGGING COMPLETO (⏱️ 1.5 horas)

**crear: src/models/audit.py**
```python
"""
Modelo de auditoría completo
"""
from src.models.base import BaseModel, db
from datetime import datetime
from flask import g, request

class AuditLog(BaseModel):
    """Registro de auditoría de todas las acciones"""
    __tablename__ = 'audit_logs'
    __table_args__ = (
        db.Index('idx_audit_usuario', 'usuario_id'),
        db.Index('idx_audit_entidad', 'entidad_tipo'),
        db.Index('idx_audit_fecha', 'fecha'),
    )
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    accion = db.Column(db.String(50))  # CREATE, UPDATE, DELETE, LOGIN, etc
    entidad_tipo = db.Column(db.String(50))  # requisicion, producto, usuario
    entidad_id = db.Column(db.Integer)
    
    valores_anteriores = db.Column(db.JSON)  # Before
    valores_nuevos = db.Column(db.JSON)      # After
    
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(255))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    resultado = db.Column(db.String(20))  # SUCCESS, ERROR
    descripcion = db.Column(db.Text)

# Decorador para auditar endpoints
def audit_action(entidad_tipo, accion):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # Ejecutar función
                result = f(*args, **kwargs)
                
                # Registrar en auditoría
                usuario_id = g.get('usuario_id', None)
                AuditLog.create(
                    usuario_id=usuario_id,
                    accion=accion,
                    entidad_tipo=entidad_tipo,
                    ip_address=request.remote_addr,
                    user_agent=request.user_agent.string,
                    resultado='SUCCESS'
                )
                
                return result
            except Exception as e:
                AuditLog.create(
                    usuario_id=g.get('usuario_id'),
                    accion=accion,
                    entidad_tipo=entidad_tipo,
                    ip_address=request.remote_addr,
                    resultado='ERROR',
                    descripcion=str(e)
                )
                raise
        return decorated_function
    return decorator

# Uso:
@requisiciones_bp.route('/create', methods=['POST'])
@jwt_required()
@audit_action('requisicion', 'CREATE')
def crear_requisicion():
    pass
```

---

## ⚡ PERFORMANCE - OPTIMIZACIONES

### 8. OPTIMIZAR QUERIES (N+1 Problem) (⏱️ 2 horas)

**Problema actual:**
```python
# MALO - N+1 queries
for p in Producto.query.all():
    valor = p.stock_actual * p.costo_promedio
    print(f"{p.nombre}: ${valor}")
```

**Solución:**
```python
# BUENO - Eager loading
from sqlalchemy.orm import joinedload

productos = Producto.query.options(
    joinedload(Producto.marca),
    joinedload(Producto.categoria),
    joinedload(Producto.unidad_medida)
).all()

for p in productos:
    valor = p.stock_actual * p.costo_promedio
    print(f"{p.nombre}: ${valor}")
```

**Crear utilidad:**
```python
# src/utils/query_optimizers.py
def optimized_producto_query():
    """Query optimizada de productos"""
    return Producto.query.options(
        joinedload(Producto.marca),
        joinedload(Producto.categoria),
        joinedload(Producto.unidad_medida),
        joinedload(Producto.lotes)
    )

# Uso:
@reportes_bp.route("/productos")
def get_productos():
    productos = optimized_producto_query().all()
    return jsonify([p.to_dict() for p in productos])
```

---

### 9. IMPLEMENTAR REDIS CACHE (⏱️ 1.5 horas)

**requirements.txt:**
```
redis==5.0.0
Flask-Caching==2.0.2
```

**crear: src/services/cache_service.py**
```python
"""
Servicio de caché con Redis
"""
from flask_caching import Cache
from functools import wraps
import hashlib
import json

cache = Cache(config={'CACHE_TYPE': 'redis', 'CACHE_REDIS_URL': 'redis://localhost:6379/0'})

def cache_key(*args, **kwargs):
    """Generar clave de caché único"""
    key_data = str(args) + str(kwargs)
    return hashlib.md5(key_data.encode()).hexdigest()

def cached_report(timeout=3600):
    """Decorador para cachear reportes"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            key = f"report_{f.__name__}_{cache_key(*args, **kwargs)}"
            
            # Intentar obtener de caché
            result = cache.get(key)
            if result:
                return result
            
            # Generar y cachear
            result = f(*args, **kwargs)
            cache.set(key, result, timeout=timeout)
            return result
        
        return decorated_function
    return decorator

# Uso:
@reportes_bp.route("/kardex/<int:producto_id>")
@cached_report(timeout=1800)  # 30 minutos
def get_kardex(producto_id):
    # Query costosa aquí
    return jsonify(data)
```

---

### 10. AÑADIR ÍNDICES FALTANTES (⏱️ 30 minutos)

**En modelos agregar índices:**
```python
# inventario.py
class MovimientoInventario(BaseModel):
    __table_args__ = (
        db.Index('idx_movimiento_producto', 'producto_id'),
        db.Index('idx_movimiento_fecha', 'fecha'),  # ← AGREGAR
        db.Index('idx_movimiento_tipo', 'tipo'),
        db.Index('idx_movimiento_fecha_producto', 'fecha', 'producto_id'),  # COMPOSITE
    )

# requisiciones.py
class Requisicion(BaseModel):
    __table_args__ = (
        db.Index('idx_requisicion_numero', 'numero'),
        db.Index('idx_requisicion_estado', 'estado'),
        db.Index('idx_requisicion_fecha', 'fecha_solicitud'),
        db.Index('idx_requisicion_solicitante', 'solicitante_id'),  # ← AGREGAR
    )
```

**Migración:**
```python
# database/migrations/add_missing_indexes.py
from flask_migrate import Migrate, MigrateCommand
from flask_script import Manager

# O manualmente en PostgreSQL:
"""
CREATE INDEX idx_movimiento_fecha ON movimientos_inventario(fecha);
CREATE INDEX idx_requisicion_solicitante ON requisiciones(solicitante_id);
"""
```

---

## 🔧 REFACTORIZACIÓN DE CÓDIGO

### 11. DIVIDIR reportes.py (⏱️ 3 horas)

**Actual:** 2,505 líneas en 1 archivo

**Nuevo:** Dividir en:
```
src/routes/reportes/
├── __init__.py
├── resumen.py         (150 líneas) - Resumen general
├── kardex.py          (400 líneas) - Reportes de kardex
├── inventario.py      (350 líneas) - Reportes de inventario
├── requisiciones.py   (400 líneas) - Reportes de requisiciones
├── compras.py         (300 líneas) - Reportes de compras
└── generators.py      (450 líneas) - Generadores PDF/Excel
```

**src/routes/reportes/__init__.py:**
```python
from flask import Blueprint
from .resumen import resumen_bp
from .kardex import kardex_bp
from .inventario import inventario_bp
from .requisiciones import req_bp
from .compras import compras_bp

reportes_bp = Blueprint('reportes', __name__, url_prefix='/api/reportes')

reportes_bp.register_blueprint(resumen_bp)
reportes_bp.register_blueprint(kardex_bp)
reportes_bp.register_blueprint(inventario_bp)
reportes_bp.register_blueprint(req_bp)
reportes_bp.register_blueprint(compras_bp)
```

---

### 12. CREAR ENUMS PARA ESTADOS (⏱️ 1 hora)

**crear: src/enums/requisicion_enums.py**
```python
"""
Enums para estados de requisición
"""
from enum import Enum

class RequisicionEstado(str, Enum):
    """Estados de requisición"""
    BORRADOR = "Borrador"
    PENDIENTE = "Pendiente"
    VALIDADA = "Validada"
    APROBADA = "Aprobada"
    ENTREGADA = "Entregada"
    COMPLETADA = "Completada"
    RECHAZADA = "Rechazada"

class MovimientoTipo(str, Enum):
    """Tipo de movimiento"""
    ENTRADA = "ENTRADA"
    SALIDA = "SALIDA"
    AJUSTE = "AJUSTE"
    DEVOLUCIÓN = "DEVOLUCIÓN"

# Uso en modelos:
estado = db.Column(
    db.String(20),
    default=RequisicionEstado.BORRADOR.value,
    check=RequisicionEstado
)
```

---

### 13. NORMALIZAR DATOS EXISTENTES (⏱️ 1 hora de ejecución)

**Script de migración:**
```python
# scripts/normalize_movimientos.py
"""
Normalizar tipos de movimiento existentes
"""
from app import create_app, db
from src.models.inventario import MovimientoInventario

app = create_app()

with app.app_context():
    # 'Entrada' → 'ENTRADA'
    MovimientoInventario.query.filter_by(tipo='Entrada').update(
        {'tipo': 'ENTRADA'},
        synchronize_session=False
    )
    
    # 'entrada' → 'ENTRADA'
    MovimientoInventario.query.filter_by(tipo='entrada').update(
        {'tipo': 'ENTRADA'},
        synchronize_session=False
    )
    
    # 'Salida' → 'SALIDA'
    MovimientoInventario.query.filter_by(tipo='Salida').update(
        {'tipo': 'SALIDA'},
        synchronize_session=False
    )
    
    # 'salida' → 'SALIDA'
    MovimientoInventario.query.filter_by(tipo='salida').update(
        {'tipo': 'SALIDA'},
        synchronize_session=False
    )
    
    db.session.commit()
    print("✓ Tipos de movimiento normalizados")
```

---

## 📚 DOCUMENTACIÓN Y TESTING

### 14. CREAR DOCUMENTACIÓN API (Swagger) (⏱️ 2 horas)

**requirements.txt:**
```
flask-restx==0.5.1
```

**crear: src/config/swagger.py**
```python
"""
Configuración de Swagger/OpenAPI
"""
from flask_restx import Api, Resource, fields

# En app.py:
from flask_restx import Api
from src.config.swagger import init_swagger

api = Api(
    app,
    version='2.0.0',
    title='Almacén PINFRA API',
    description='API REST para gestión de inventario y requisiciones',
    doc='/api/docs'
)

# Definir namespaces:
ns_requisiciones = api.namespace('requisiciones', description='Operaciones de requisiciones')

@ns_requisiciones.route('/<int:id>')
class RequisicionDetail(Resource):
    @api.doc('obtener_requisicion')
    @api.marshal_with(requisicion_model)
    def get(self, id):
        """Obtener requisición por ID"""
        pass

# Resultado: http://localhost:5000/api/docs
```

---

### 15. RE-IMPLEMENTAR TESTS BÁSICOS (⏱️ 3 horas)

**recrear: tests/test_auth.py**
```python
"""
Tests para autenticación
"""
import pytest
from app import create_app, db
from src.models import Usuario, Rol

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

def test_login_success(app):
    """Test login exitoso"""
    with app.test_client() as client:
        response = client.post('/api/auth/test-login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        assert response.status_code == 200
        assert 'access_token' in response.json

def test_login_invalid_password(app):
    """Test login con contraseña inválida"""
    with app.test_client() as client:
        response = client.post('/api/auth/test-login', json={
            'username': 'admin',
            'password': 'wrong_password'
        })
        assert response.status_code == 401
```

---

## 📅 TIMELINE DE IMPLEMENTACIÓN

### SEMANA 1 (Crítico)
- [ ] Restringir CORS → 5 min
- [ ] Validar .env → 10 min
- [ ] Deshabilitar /test-login → 2 min
- [ ] Migrar rate limiter a Redis → 30 min
- **Total: 1 hora**

### SEMANA 2-3 (Seguridad)
- [ ] Encriptación de datos → 1 hora
- [ ] Agregar 2FA → 2 horas
- [ ] Audit logging → 1.5 horas
- **Total: 4.5 horas**

### SEMANA 4 (Performance)
- [ ] Optimizar queries → 2 horas
- [ ] Implementar Redis cache → 1.5 horas
- [ ] Agregar índices BD → 30 min
- **Total: 4 horas**

### SEMANA 5-6 (Refactorización)
- [ ] Dividir reportes.py → 3 horas
- [ ] Crear Enums → 1 hora
- [ ] Normalizar datos → 1 hora
- **Total: 5 horas**

### SEMANA 7 (Documentación)
- [ ] Swagger API → 2 horas
- [ ] Tests básicos → 3 horas
- **Total: 5 horas**

---

## 💰 COSTO-BENEFICIO

| Mejora | Costo (horas) | Beneficio | Prioridad |
|--------|---------------|----------|-----------|
| CORS restringido | 0.1 | CRÍTICO | 🔴 |
| Validación .env | 0.2 | CRÍTICO | 🔴 |
| Rate limiter Redis | 0.5 | ALTO | 🔴 |
| Encriptación | 1 | ALTO | 🟠 |
| 2FA | 2 | MEDIO | 🟠 |
| Query optimization | 2 | ALTO | 🟠 |
| Redis cache | 1.5 | ALTO | 🟠 |
| Dividir reportes | 3 | MEDIO | 🟡 |
| Swagger | 2 | MEDIO | 🟡 |
| Tests | 3 | BAJO | 🟡 |
| **TOTAL** | **16 horas** | **EXCELENTE** | - |

---

## 🎯 RESULTADO ESPERADO

Después de implementar todas las mejoras:

```
ANTES
├── Seguridad: 6/10
├── Performance: 5/10
├── Escalabilidad: 3/10
├── Mantenibilidad: 6/10
└── TOTAL: 4.6/10

DESPUÉS
├── Seguridad: 8.5/10
├── Performance: 8/10
├── Escalabilidad: 7/10
├── Mantenibilidad: 8.5/10
└── TOTAL: 8/10

MEJORA: +3.4 puntos (+73%)
```

---

**Documento de mejoras completado**  
**Próximo paso: Comenzar implementación en Semana 1**
