# 🚀 Guía de Deployment a Producción

**Fecha**: 6 Enero 2026  
**Versión**: 1.0  
**Status**: FASE 4 - Testing Completado  
**Próximo paso**: Deployment a Producción

---

## 📋 Pre-Deployment Checklist

### Verificaciones de Código (✅ COMPLETADAS)
- [x] Todos los 110 unit tests pasando
- [x] Pruebas E2E de flujos principales completadas
- [x] Auditoría de seguridad ejecutada
- [x] Testing de performance validado
- [x] Code review completado
- [x] Documentación actualizada

### Verificaciones de Infraestructura
- [ ] Servidor de producción provisioned y configurado
- [ ] Base de datos replicada y respaldada
- [ ] SSL/TLS certificados válidos
- [ ] Firewall configurado con reglas correctas
- [ ] DNS apuntando correctamente
- [ ] Load balancer configurado (si aplica)
- [ ] CDN configurado para static files (opcional)

### Verificaciones de Seguridad
- [ ] HTTPS obligatorio en todas las rutas
- [ ] HSTS headers configurados
- [ ] CSP (Content Security Policy) definido
- [ ] CORS restrictivo
- [ ] Rate limiting activo
- [ ] WAF rules configuradas
- [ ] Backup encryption habilitada

### Verificaciones de Operaciones
- [ ] Logging centralizado configurado
- [ ] Monitoring y alertas activos
- [ ] Backup automático programado
- [ ] Disaster recovery plan listo
- [ ] Escalation contacts actualizados
- [ ] Support team capacitado
- [ ] Runbook distribuido

### Verificaciones de Datos
- [ ] Backup pre-deployment generado
- [ ] Data migration scripts testeados
- [ ] Database integrity validada
- [ ] Archivos sincronizados
- [ ] Permisos correctos en filesystem

### Verificaciones de Comunicación
- [ ] Usuarios notificados de cambios
- [ ] Changelog preparado
- [ ] Release notes generadas
- [ ] Training materials listos
- [ ] Support contacts publicados

---

## 🔧 Pasos de Deployment Detallados

### PASO 1: Preparación del Servidor (1-2 horas)

#### 1.1 Provisioning del servidor
```bash
# En el servidor de producción

# Instalar dependencias del sistema
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.10 python3-pip python3-venv
sudo apt install -y postgresql postgresql-contrib
sudo apt install -y nginx supervisor
sudo apt install -y redis-server
sudo apt install -y certbot python3-certbot-nginx

# Crear usuario para la aplicación
sudo useradd -m -s /bin/bash almacen-pinfra
sudo usermod -aG sudo almacen-pinfra
```

#### 1.2 Clonar y configurar aplicación
```bash
# Como usuario almacen-pinfra
cd /home/almacen-pinfra
git clone <repo-url> almacen-pinfra
cd almacen-pinfra

# Crear ambiente virtual
python3.10 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Crear directorio de logs
mkdir -p /var/log/almacen-pinfra
chown almacen-pinfra:almacen-pinfra /var/log/almacen-pinfra
```

#### 1.3 Configurar variables de entorno
```bash
# Crear archivo .env en producción
cat > /home/almacen-pinfra/almacen-pinfra/.env << EOF
FLASK_ENV=production
FLASK_DEBUG=0
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
DATABASE_URL=postgresql://user:password@localhost:5432/almacen_pinfra_prod
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
CORS_ORIGINS=["https://tu-dominio.com"]
LOG_LEVEL=INFO
ENVIRONMENT=production
EOF

# Restringir permisos
chmod 600 /home/almacen-pinfra/almacen-pinfra/.env
```

### PASO 2: Configuración de Base de Datos (1-2 horas)

#### 2.1 Crear base de datos
```bash
# Como usuario postgres
sudo -u postgres psql << EOF
CREATE DATABASE almacen_pinfra_prod;
CREATE USER almacen_user WITH PASSWORD 'secure_password_here';
ALTER ROLE almacen_user SET client_encoding TO 'utf8';
ALTER ROLE almacen_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE almacen_user SET default_transaction_deferrable TO on;
ALTER ROLE almacen_user SET default_transaction_readonly TO off;
GRANT ALL PRIVILEGES ON DATABASE almacen_pinfra_prod TO almacen_user;
\q
EOF
```

#### 2.2 Ejecutar migraciones
```bash
# En la aplicación
cd /home/almacen-pinfra/almacen-pinfra

# Activar venv
source venv/bin/activate

# Ejecutar inicialización de BD
python database/init_data.py

# Verificar conexión
python -c "from app import db; db.create_all(); print('✓ DB inicializada')"
```

#### 2.3 Backup pre-deployment
```bash
# Crear backup de la base de datos
pg_dump -U almacen_user almacen_pinfra_prod > /backups/almacen_pinfra_pre_deployment_$(date +%Y%m%d_%H%M%S).sql

# Comprimir
gzip /backups/almacen_pinfra_pre_deployment_*.sql

# Copiar a almacenamiento seguro
cp /backups/almacen_pinfra_pre_deployment_*.sql.gz /mnt/backup-storage/
```

### PASO 3: Configuración de Web Server (1 hora)

#### 3.1 Configurar Nginx
```bash
# Crear archivo de configuración de Nginx
sudo tee /etc/nginx/sites-available/almacen-pinfra > /dev/null << 'EOF'
server {
    listen 80;
    server_name tu-dominio.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/tu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Content-Security-Policy "default-src 'self'" always;
    
    # Proxy Configuration
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Static files
    location /static/ {
        alias /home/almacen-pinfra/almacen-pinfra/static/;
        expires 1d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

# Habilitar sitio
sudo ln -sf /etc/nginx/sites-available/almacen-pinfra /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 3.2 Configurar SSL con Certbot
```bash
# Obtener certificado
sudo certbot certonly --nginx -d tu-dominio.com

# Auto-renovación
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### PASO 4: Configuración de Application Server (1 hora)

#### 4.1 Configurar Supervisor para Gunicorn
```bash
# Instalar Gunicorn
source /home/almacen-pinfra/almacen-pinfra/venv/bin/activate
pip install gunicorn

# Crear archivo de configuración Supervisor
sudo tee /etc/supervisor/conf.d/almacen-pinfra.conf > /dev/null << 'EOF'
[program:almacen-pinfra]
command=/home/almacen-pinfra/almacen-pinfra/venv/bin/gunicorn \
    --workers=4 \
    --worker-class=sync \
    --bind=127.0.0.1:5000 \
    --timeout=60 \
    --access-logfile=/var/log/almacen-pinfra/access.log \
    --error-logfile=/var/log/almacen-pinfra/error.log \
    --log-level=info \
    wsgi:app

directory=/home/almacen-pinfra/almacen-pinfra
user=almacen-pinfra
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
EOF

# Habilitar y iniciar
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start almacen-pinfra
```

### PASO 5: Configuración de Monitoring y Logging (1 hora)

#### 5.1 Configurar Logging Centralizado
```bash
# Instalar ELK Stack o alternativa (ej: Syslog)
sudo apt install -y logstash filebeat

# Configurar rotación de logs
sudo tee /etc/logrotate.d/almacen-pinfra > /dev/null << 'EOF'
/var/log/almacen-pinfra/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 almacen-pinfra almacen-pinfra
    sharedscripts
    postrotate
        supervisorctl restart almacen-pinfra > /dev/null
    endscript
}
EOF
```

#### 5.2 Configurar Alertas
```bash
# Si usas Prometheus + AlertManager
# Crear archivo de alertas en /etc/prometheus/alerts.yml

# Si usas DataDog/New Relic:
# Instalar agente y configurar
pip install datadog

# Si usas CloudWatch/Azure Monitor:
# Configurar credenciales en .env
```

### PASO 6: Ejecución del Deployment (30 minutos)

#### 6.1 Realizar backup final
```bash
# Backup final antes de deployment
pg_dump -U almacen_user almacen_pinfra_prod | gzip > /backups/pre-deployment-final-$(date +%Y%m%d_%H%M%S).sql.gz

# Backup de archivos
tar -czf /backups/app-files-pre-deployment-$(date +%Y%m%d_%H%M%S).tar.gz /home/almacen-pinfra/almacen-pinfra
```

#### 6.2 Actualizar código
```bash
cd /home/almacen-pinfra/almacen-pinfra
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
```

#### 6.3 Ejecutar migraciones
```bash
# Si hay cambios de schema
python database/init_data.py
# O si usas Alembic:
# flask db upgrade
```

#### 6.4 Restart de servicios
```bash
# Reiniciar aplicación
sudo supervisorctl restart almacen-pinfra

# Reiniciar Nginx
sudo systemctl restart nginx

# Verificar estado
sudo supervisorctl status almacen-pinfra
sudo systemctl status nginx
```

#### 6.5 Health checks
```bash
# Esperar 30 segundos para que la app inicie
sleep 30

# Verificar que está respondiendo
curl -I https://tu-dominio.com/api/status

# Verificar logs
tail -f /var/log/almacen-pinfra/error.log
tail -f /var/log/almacen-pinfra/access.log
```

### PASO 7: Post-Deployment Validation (30 minutos)

#### 7.1 Validar endpoints principales
```bash
# Ejecutar tests de humo (smoke tests)
python test_e2e_simple.py

# Verificar que todos los módulos están cargados
curl -s https://tu-dominio.com/api/status | jq '.modules'

# Verificar base de datos
curl -s https://tu-dominio.com/api/inventario/productos | wc -l
```

#### 7.2 Validar performance
```bash
# Medir tiempo de respuesta
time curl -s https://tu-dominio.com/api/status > /dev/null

# Validar metricas Prometheus
curl -s https://tu-dominio.com/metrics | head -20
```

#### 7.3 Validar seguridad
```bash
# Verificar HTTPS redirection
curl -I http://tu-dominio.com/ | grep "301\|302"

# Verificar headers de seguridad
curl -I https://tu-dominio.com/ | grep -E "X-Content-Type|X-Frame|HSTS"
```

---

## ⚙️ Configuración de Servicios

### Redis
```bash
# Instalación y configuración
sudo apt install -y redis-server

# Configurar en /etc/redis/redis.conf:
# - bind 127.0.0.1
# - requirepass <strong_password>
# - maxmemory 256mb

sudo systemctl restart redis-server
```

### PostgreSQL
```bash
# Configurar en /etc/postgresql/13/main/postgresql.conf:
# - shared_buffers = 256MB
# - effective_cache_size = 1GB
# - work_mem = 16MB
# - maintenance_work_mem = 64MB

sudo systemctl restart postgresql
```

---

## 🔄 Plan de Rollback

Si algo falla después del deployment:

### Rollback Inmediato (5 minutos)
```bash
# 1. Parar la aplicación
sudo supervisorctl stop almacen-pinfra

# 2. Revert código
cd /home/almacen-pinfra/almacen-pinfra
git revert HEAD  # O git reset --hard HEAD~1

# 3. Restablecer BD (si hay cambios de schema)
sudo -u postgres psql almacen_pinfra_prod < /backups/pre-deployment-final.sql

# 4. Reiniciar
sudo supervisorctl start almacen-pinfra
```

### Validar después de Rollback
```bash
# Verificar que la app está up
sleep 10
curl -I https://tu-dominio.com/api/status

# Verificar logs
tail -f /var/log/almacen-pinfra/error.log
```

---

## 📊 Checklist Final

Antes de presionar el botón de deployment:

```
✓ Todos los 110 unit tests PASANDO
✓ E2E tests completados
✓ Security audit sin vulnerabilidades críticas
✓ Performance tests en rangos aceptables
✓ Backup pre-deployment realizado
✓ SSL certificados configurados
✓ Nginx correctamente configurado
✓ Supervisor/Gunicorn testeados localmente
✓ Base de datos migrada
✓ Logging centralizado funcionando
✓ Monitoring y alertas activas
✓ Runbook de soporte distribuido
✓ Team notificado
✓ Rollback procedure testeado
✓ Contactos de escalación actualizados
```

---

## 🎯 Duración Estimada

- **Preparación**: 1 día (tareas 1-3)
- **Configuración**: 0.5 día (tareas 4-5)
- **Deployment**: 0.5 horas (tarea 6)
- **Validación**: 0.5 horas (tarea 7)

**Total**: 1.5 días de trabajo

---

## 📞 Contactos de Emergencia

```
Líder Técnico: [contacto]
DBA: [contacto]
DevOps: [contacto]
Support Manager: [contacto]
Escalation: [contacto]
```

---

**Creado**: 6 Enero 2026  
**Status**: Listo para deployment  
**Próximo**: Ejecutar deployment

✅ **Guía de deployment completada y lista para uso**
