# 🔧 REFERENCIA RÁPIDA - CAMBIOS DE SEGURIDAD FASE 1

## 📌 Cambios Críticos Implementados (Semana 1)

### ⚡ Acceso Rápido a Cambios

| Cambio | Archivo | Línea | Verificación |
|--------|---------|-------|----------------|
| CORS Restringido | config.py | 38-43 | `CORS_ORIGINS = os.getenv(...).split(",")` |
| SECRET_KEY | config.py | 15-21 | Raise si no existe |
| JWT_SECRET_KEY | config.py | 24-30 | Raise si no existe |
| /test-login | auth.py | 21-30 | `if not current_app.debug: return 403` |
| Rate Limiter | security.py | 1-25 | Documentación Redis |

---

## 🔐 Variables de Entorno Obligatorias

```dotenv
# OBLIGATORIO - La app NO inicia sin esto:
SECRET_KEY=abc123def456...  (mínimo 32 caracteres)
JWT_SECRET_KEY=xyz789...     (mínimo 32 caracteres)

# RECOMENDADO - Personalizar según ambiente:
CORS_ORIGINS=http://localhost:3000,http://localhost:5000

# OPTIONAL:
REDIS_URL=redis://localhost:6379/0  (requerido en Fase 2)
```

---

## ✅ Verificación de Seguridad

### Comando para Validar Cambios
```bash
# Verificar que los archivos tienen los cambios
cd "c:\Users\francisco.castaneda\almacen-pinfra"

# Buscar CORS restringido:
grep -n "CORS_ORIGINS = os.getenv" config.py

# Buscar SECRET_KEY validado:
grep -A 4 "SECRET_KEY = os.getenv" config.py | grep -c "raise ValueError"

# Buscar /test-login protegido:
grep -A 3 "@auth_bp.route.*test-login" src/routes/auth.py | grep "current_app.debug"
```

---

## 🧪 Test Rápido de CORS

### Antes (❌ INSEGURO)
```curl
curl -X GET http://localhost:5000/api/requisiciones \
  -H "Origin: https://cualquier-dominio.com"
# Respuesta: Access-Control-Allow-Origin: *
```

### Después (✅ SEGURO)
```curl
curl -X GET http://localhost:5000/api/requisiciones \
  -H "Origin: https://no-autorizado.com"
# Respuesta: CORS error (sin Access-Control headers)

curl -X GET http://localhost:5000/api/requisiciones \
  -H "Origin: http://localhost:3000"
# Respuesta: Access-Control-Allow-Origin: http://localhost:3000
```

---

## 🚀 Test de Seguridad de Secrets

### Verificar que app requiere variables
```bash
# Debe fallar sin .env:
python app.py
# ERROR: SECRET_KEY no configurado en .env

# Debe fallar con .env vacío:
# (con .env pero sin SECRET_KEY/JWT_SECRET_KEY)
python app.py
# ERROR: SECRET_KEY no configurado en .env
```

---

## 🧩 Test de /test-login

### En Desarrollo (debug=True)
```bash
curl -X POST http://localhost:5000/auth/test-login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin"}'
# Respuesta: 200 OK + token
```

### En Producción (debug=False)
```bash
curl -X POST http://tudominio.com/auth/test-login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin"}'
# Respuesta: 403 Forbidden
# {"error": "Endpoint no disponible en producción"}
```

---

## 📋 Configuración por Ambiente

### DESARROLLO (localhost)
```dotenv
FLASK_ENV=development
DEBUG=True
CORS_ORIGINS=http://localhost:3000,http://localhost:5000
SECRET_KEY=<generar_con_secrets.token_hex(32)>
JWT_SECRET_KEY=<generar_con_secrets.token_hex(32)>
DATABASE_URL=sqlite:///./database/almacen.db
```

### PRODUCCIÓN
```dotenv
FLASK_ENV=production
DEBUG=False
CORS_ORIGINS=https://tudominio.com,https://admin.tudominio.com
SECRET_KEY=<generar_nuevo_para_producción>
JWT_SECRET_KEY=<generar_nuevo_para_producción>
DATABASE_URL=postgresql://user:pass@host:5432/almacen_pinfra
REDIS_URL=redis://:password@redis.prod.com:6379/0
```

---

## 🔍 Monitoreo y Logs

### Verificar que CORS está funcionando
```bash
# Ver en app.log si CORS está configurado:
tail -f logs/app.log | grep CORS
# Debería mostrar los dominios permitidos

# Ver todas las rutas registradas:
grep "OK] auth_bp registrado" logs/app.log
```

---

## ⚠️ Troubleshooting

### Problema: "SECRET_KEY no configurado"
```bash
# Solución:
python -c "import secrets; print(secrets.token_hex(32))"
# Copiar salida y agregar a .env:
# SECRET_KEY=<salida_del_comando>
```

### Problema: CORS rechaza mi dominio
```bash
# Verificar que está en .env:
grep CORS_ORIGINS .env

# Agregar tu dominio:
CORS_ORIGINS=http://localhost:3000,https://tudominio.com

# Reiniciar app
```

### Problema: /test-login retorna 403
```bash
# Normal si DEBUG=False (producción)
# Para habilitar en desarrollo:
# DEBUG=True en .env
# Reiniciar app
```

---

## 🔄 Comandos Útiles

### Generar claves seguras
```bash
# Opción 1: Python
python -c "import secrets; print(secrets.token_hex(32))"

# Opción 2: OpenSSL (si está instalado)
openssl rand -hex 32
```

### Verificar .env
```bash
# Ver variables cargadas:
grep -E "^(SECRET_KEY|JWT_SECRET_KEY|CORS_ORIGINS)" .env

# Contar líneas configuradas:
grep "=" .env | wc -l
```

### Testar importación de app
```bash
python -c "from app import app; print('✅ App cargada correctamente')"
```

---

## 📞 Cambios Próximos (FASE 2)

### Semana 2: Prepara para migración a Redis
```bash
# Instalar paquetes (cuando llegue el momento):
pip install redis flask-limiter

# Crear archivo:
src/utils/redis_limiter.py

# Actualizar config.py:
REDIS_URL = os.getenv("REDIS_URL")
```

---

## ✨ Mejores Prácticas

### Nunca hardcodear secretos
```python
# ❌ NUNCA:
SECRET_KEY = "mi-clave-super-segura"

# ✅ SIEMPRE:
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("ERROR: SECRET_KEY no configurado")
```

### CORS debe ser restrictivo
```python
# ❌ NUNCA:
CORS_ORIGINS = ["*"]

# ✅ SIEMPRE:
CORS_ORIGINS = [
    "https://tudominio.com",
    "https://admin.tudominio.com"
]
```

### Variables de entorno siempre en .env
```bash
# ✅ CORRECTO:
.env (no comitear a git)
.env.example (comitear como referencia)

# Verificar .gitignore:
echo .env >> .gitignore
```

---

**Última Actualización:** 5 de Enero 2026  
**Estatus:** ✅ Implementado  
**Próxima Fase:** Semana 2 - Encriptación + 2FA
