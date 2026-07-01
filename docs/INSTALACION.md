# ⚡ INSTALACIÓN - Almacén PINFRA v2.0

Guía completa para instalar y configurar el sistema en su máquina.

## 📋 Requisitos Previos

- **Python**: 3.9 o superior
- **Git**: Para clonar el repositorio
- **Pip**: Gestor de paquetes Python
- **Base de Datos**: SQLite (incluida) o SQL Server (opcional)

---

## 🚀 Instalación Rápida (5 minutos)

### 1️⃣ Clonar Repositorio

```bash
git clone https://github.com/pinfra/almacen-pinfra.git
cd almacen-pinfra
```

### 2️⃣ Crear Entorno Virtual

**Windows**:
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac**:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Instalar Dependencias

```bash
pip install -r requirements.txt
```

Esto instala:
- Flask 3.0.0
- SQLAlchemy 2.0.45
- Flask-JWT-Extended 4.5.2
- Marshmallow 3.20.1
- Flask-Limiter 3.5.0
- Flask-WTF 1.2.1
- Pytest 7.4.3
- Y más...

### 4️⃣ Inicializar Base de Datos

```bash
python -m database.data.import_seed
```

Esto carga:
- Usuarios de prueba (admin:admin, user:user)
- 74 productos de ejemplo
- Proveedores de prueba
- Datos iniciales del sistema

### 5️⃣ Ejecutar Servidor

```bash
python app.py
```

**Salida esperada**:
```
✓ Sistema de logging inicializado
✓ Base de datos inicializada
✓ CSRF Protection configurado
✓ Rate Limiter inicializado
✓ Blueprint de autenticación registrado
...
* Running on http://127.0.0.1:5000
```

### 6️⃣ Acceder a la Aplicación

Abra navegador: http://127.0.0.1:5000

**Credenciales de prueba**:
- Usuario: `admin`
- Contraseña: `admin`

---

## 🔧 Configuración Avanzada

### Variables de Entorno

Crear archivo `.env` en raíz:

```env
# Entorno
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# Base de Datos
DATABASE_URL=sqlite:///almacen.db

# Azure (opcional)
AZURE_STORAGE_CONNECTION_STRING=
AZURE_SERVICE_BUS_CONNECTION_STRING=
AZURE_KEYVAULT_URL=

# Logging
LOG_LEVEL=DEBUG
LOG_FILE=logs/app.log
```

### Configuración de Base de Datos

**SQLite** (por defecto):
```python
# config.py
DATABASE_URL = 'sqlite:///almacen.db'
```

**SQL Server / Azure SQL**:
```python
DATABASE_URL = 'mssql+pyodbc://user:password@server/database?driver=ODBC+Driver+17+for+SQL+Server'
```

**PostgreSQL**:
```python
DATABASE_URL = 'postgresql://user:password@localhost/almacen'
```

---

## 🧪 Ejecutar Tests

```bash
# Todos los tests
pytest

# Con cobertura
pytest --cov=src tests/

# Tests específicos
pytest tests/test_suite.py::TestLogin -v

# Modo verbose
pytest -v
```

**Output esperado**:
```
tests/test_suite.py::TestLogin::test_login_exitoso PASSED
tests/test_suite.py::TestLogin::test_login_fallido PASSED
...
======================== 20 passed in 2.34s ========================
```

---

## 🐳 Usando Docker

### Build de imagen

```bash
docker build -t almacen-pinfra:latest .
```

### Ejecutar contenedor

```bash
docker run -p 5000:5000 \
  -e FLASK_ENV=production \
  -e DATABASE_URL=sqlite:///almacen.db \
  almacen-pinfra:latest
```

### Docker Compose

```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=mssql+pyodbc://user:pass@db/almacen
    depends_on:
      - db
  db:
    image: mcr.microsoft.com/mssql/server:2019-latest
    environment:
      - ACCEPT_EULA=Y
      - SA_PASSWORD=YourPassword123
```

Ejecutar:
```bash
docker-compose up
```

---

## 🌐 Despliegue en Azure

### Usando Azure App Service

1. **Crear App Service**:
```bash
az appservice plan create \
  --name almacen-plan \
  --resource-group almacen-rg \
  --sku B1 \
  --is-linux

az webapp create \
  --resource-group almacen-rg \
  --plan almacen-plan \
  --name almacen-pinfra \
  --runtime "python:3.11"
```

2. **Desplegar código**:
```bash
az webapp deployment source config-zip \
  --resource-group almacen-rg \
  --name almacen-pinfra \
  --src app.zip
```

3. **Configurar variables**:
```bash
az webapp config appsettings set \
  --resource-group almacen-rg \
  --name almacen-pinfra \
  --settings \
    FLASK_ENV=production \
    DATABASE_URL="mssql+pyodbc://..." \
    SECRET_KEY="..."
```

---

## 🔐 Configurar Seguridad

### 1️⃣ CSRF Protection

Ya está habilitado. Usar en formularios:
```javascript
// Obtener token
fetch('/api/auth/csrf-token')
  .then(r => r.json())
  .then(data => {
    // Usar data.csrf_token
  })
```

### 2️⃣ Rate Limiting

Configurado automáticamente:
- Login: 5 intentos/minuto
- Export: 2 intentos/minuto
- General: 100 solicitudes/minuto

### 3️⃣ JWT Tokens

Expiración:
- Access token: 8 horas
- Refresh token: 30 días

---

## 📊 Logs y Debugging

### Ubicación de logs
```
logs/
├── debug.log          # Logs de depuración
├── info.log           # Logs informativos
└── error.log          # Logs de errores
```

### Niveles de logging
```python
# En .env
LOG_LEVEL=DEBUG   # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Ver logs en tiempo real
```bash
tail -f logs/debug.log

# PowerShell
Get-Content logs/debug.log -Wait
```

---

## ⚠️ Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'flask'"
**Solución**: Activar entorno virtual e instalar dependencias
```bash
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Error: "Address already in use"
**Solución**: Cambiar puerto en app.py
```python
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001)  # Cambiar a 5001
```

### Error: "Database is locked"
**Solución**: SQLite tiene límite en concurrencia. Usar SQL Server para producción.

### Login fallido "Credenciales inválidas"
**Solución**: 
```bash
# Reinicializar base de datos
rm almacen.db
python -m database.data.import_seed
```

---

## 📱 Acceso Remoto

### Permitir conexiones externas

```python
# app.py
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)  # En lugar de 127.0.0.1
```

### Usar Ngrok para tunelización
```bash
ngrok http 5000
# Genera URL: https://xxxx-xx-xxx-xxx.ngrok.io
```

---

## 🔄 Actualizar Sistema

```bash
# Actualizar código
git pull origin main

# Actualizar dependencias
pip install -r requirements.txt --upgrade

# Actualizar base de datos (si hay migraciones nuevas)
python -m database.data.actualizar_estructura

# Reiniciar servidor
# (Presionar Ctrl+C y ejecutar nuevamente)
```

---

## 📚 Siguientes Pasos

1. **Leer** [GUIA_RAPIDA.md](GUIA_RAPIDA.md) para comenzar rápidamente
2. **Explorar** [API.md](API.md) para documentación de endpoints
3. **Entender** [ARQUITECTURA.md](ARQUITECTURA.md) para diseño del sistema
4. **Consultar** [MODELOS.md](MODELOS.md) para estructura de datos

---

**Documentación de Instalación**: Diciembre 2025
**Versión**: 2.0
**Estado**: ✅ Verificado y probado
