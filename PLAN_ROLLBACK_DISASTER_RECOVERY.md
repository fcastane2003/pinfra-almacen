# 🔄 PLAN DE ROLLBACK Y DISASTER RECOVERY - FASE 4
## Almacén PINFRA - Enero 2026

**Propósito**: Procedimientos para revertir cambios y recuperarse de desastres  
**Audiencia**: DevOps, DBA, Operaciones  
**Estado**: Activo desde deployment

---

## 1. PLAN DE ROLLBACK RÁPIDO

### Escenario 1: Rollback Inmediato (< 5 minutos)

**Situación**: Nueva versión introduce un bug crítico

**Procedimiento**:
```bash
# 1. Detener aplicación actual
docker-compose down

# 2. Restaurar código anterior
git rollback HEAD~1
# O si tiene etiquetas
git checkout v1.0.0

# 3. Reinicar aplicación
docker-compose up -d

# 4. Verificar health
curl http://localhost:8000/health
curl http://localhost:8000/api/health

# 5. Monitorear logs
docker-compose logs -f app

# 6. Confirmación de rollback
docker ps | grep app
```

**Tiempo total**: 3-5 minutos  
**Downtime**: 2-3 minutos

---

### Escenario 2: Rollback con Restauración de BD (5-15 minutos)

**Situación**: Migración de base de datos falló

**Procedimiento**:
```bash
# 1. Detener aplicación
docker-compose down

# 2. Listar backups disponibles
ls -lh /var/backups/db/

# 3. Restaurar base de datos
sudo -u postgres psql almacen_pinfra_prod < /var/backups/db/backup_2026_01_08_180000.sql

# 4. Restaurar código
git checkout v1.0.0

# 5. Reiniciar aplicación
docker-compose up -d

# 6. Verificar integridad
python -c "from database.models import db; from app import app; \
  with app.app_context(): \
    count = db.session.query(Producto).count(); \
    print(f'Productos: {count}')"

# 7. Validar endpoints
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/inventario
```

**Tiempo total**: 10-15 minutos  
**Downtime**: 5-10 minutos

---

### Escenario 3: Rollback Manual (15-30 minutos)

**Situación**: Rollback automático falló o no está disponible

**Procedimiento**:
```bash
# 1. Análisis del problema
docker-compose logs -f app --tail 100

# 2. Si es código:
git status
git diff HEAD~1
git revert HEAD

# 3. Si es base de datos:
# Conectar directamente
psql -U almacen_user -d almacen_pinfra_prod -h localhost

# Dentro de PostgreSQL:
SELECT version();
SELECT COUNT(*) FROM producto;
SELECT COUNT(*) FROM movimiento;
SELECT COUNT(*) FROM auditoria;

# Restaurar tablas específicas si es necesario
pg_restore -Fc -d almacen_pinfra_prod /var/backups/db/backup.sql

# 4. Validar aplicación
docker-compose down
docker-compose up -d

# 5. Pruebas finales
python test_smoke.py
```

**Tiempo total**: 20-30 minutos  
**Downtime**: Variable

---

## 2. DISASTER RECOVERY

### 2.1 Pérdida Total del Servidor

**RTO**: 2-4 horas  
**RPO**: < 1 hora (últimas transacciones pueden perderse)

**Procedimiento**:
```bash
# 1. En servidor de recuperación, preparar infraestructura
sudo bash setup_produccion.sh

# 2. Restaurar base de datos desde backup remoto
aws s3 cp s3://backups/almacen-pinfra/db/latest.sql.gz - | gunzip | \
  sudo -u postgres psql almacen_pinfra_prod

# 3. Descargar código
git clone <repo-url> /home/almacen-pinfra/almacen-pinfra
cd /home/almacen-pinfra/almacen-pinfra

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Restaurar configuración
aws s3 cp s3://backups/almacen-pinfra/.env.production .env.production

# 6. Iniciar aplicación
docker-compose up -d

# 7. Verificaciones
curl http://localhost:8000/health
curl http://localhost:8000/api/status
docker-compose logs -f app
```

---

### 2.2 Corrupción de Base de Datos

**Síntomas**:
- Queries lentas inesperadamente
- Errores "FATAL: index corrupted"
- Inconsistencias de datos

**Procedimiento**:
```bash
# 1. Detener aplicación
docker-compose down

# 2. Hacer backup del estado corrupto
pg_dump -Fc -d almacen_pinfra_prod > /var/backups/db/corrupted_backup.sql

# 3. Eliminar base de datos
sudo -u postgres dropdb almacen_pinfra_prod

# 4. Restaurar desde último backup bueno
sudo -u postgres createdb almacen_pinfra_prod
pg_restore -Fc -d almacen_pinfra_prod /var/backups/db/backup_ultimo_bueno.sql

# 5. Ejecutar VACUUM FULL
sudo -u postgres psql almacen_pinfra_prod -c "VACUUM FULL ANALYZE;"

# 6. Verificar integridad
sudo -u postgres psql almacen_pinfra_prod -c "SELECT COUNT(*) FROM producto;"

# 7. Reiniciar aplicación
docker-compose up -d
```

---

### 2.3 Fuga de Seguridad / Compromiso

**Acciones Inmediatas**:
```bash
# 1. Aislar servidor (firewall)
sudo iptables -F
sudo iptables -X
# Permitir solo SSH del admin
sudo iptables -A INPUT -p tcp --dport 22 -s ADMIN_IP -j ACCEPT
sudo iptables -A INPUT -j DROP

# 2. Detener aplicación
docker-compose down

# 3. Recolectar logs para análisis forense
tar czf /var/backups/logs_seguridad_$(date +%s).tar.gz /var/log/almacen-pinfra/
tar czf /var/backups/docker_logs_$(date +%s).tar.gz $(docker inspect --format='{{.LogPath}}' almacen_app)

# 4. Cambiar todas las contraseñas/tokens
NUEVA_SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
NUEVO_JWT=$(python -c 'import secrets; print(secrets.token_hex(32))')

# 5. Atualizar .env
sed -i "s/SECRET_KEY=.*/SECRET_KEY=$NUEVA_SECRET_KEY/" .env.production
sed -i "s/JWT_SECRET_KEY=.*/JWT_SECRET_KEY=$NUEVO_JWT/" .env.production

# 6. Resetear base de datos de sesiones
psql -U almacen_user -d almacen_pinfra_prod -c "TRUNCATE TABLE session;"
psql -U almacen_user -d almacen_pinfra_prod -c "DELETE FROM auditoria WHERE created_at < NOW() - INTERVAL '1 day';"

# 7. Redeployed con código limpio
git clone <repo-url> /home/almacen-pinfra/almacen-pinfra-clean
docker-compose -f /home/almacen-pinfra/almacen-pinfra-clean/docker-compose.yml up -d

# 8. Notificar usuarios
# Email: usuarios@empresa.com
# Mensaje: "Sistema restaurado después de incidente de seguridad. Por favor reinicie sesión."
```

---

## 3. BACKUP Y RESTAURACIÓN

### 3.1 Estrategia de Backups

```
Diario:   4 AM UTC (Full backup de BD + código)
Por hora: 2 AM, 8 AM, 2 PM, 8 PM UTC (Incremental BD)
Semanal:  Domingo 12 AM UTC (Full backup + archivos)
Mensual:  1° del mes 12 AM UTC (Full offline backup)
```

### 3.2 Script de Backup Automático

```bash
#!/bin/bash
# /usr/local/bin/backup_almacen.sh

BACKUP_DIR="/var/backups/db"
REMOTE_S3="s3://backups/almacen-pinfra"
FECHA=$(date +%Y%m%d_%H%M%S)

# Crear backup de BD
pg_dump -Fc -U almacen_user almacen_pinfra_prod > \
  $BACKUP_DIR/almacen_${FECHA}.sql.gz

# Crear backup de código
tar czf $BACKUP_DIR/codigo_${FECHA}.tar.gz \
  --exclude=.git --exclude=__pycache__ --exclude=venv \
  /home/almacen-pinfra/almacen-pinfra

# Subir a S3
aws s3 cp $BACKUP_DIR/almacen_${FECHA}.sql.gz $REMOTE_S3/db/
aws s3 cp $BACKUP_DIR/codigo_${FECHA}.tar.gz $REMOTE_S3/codigo/

# Limpiar backups locales antiguos
find $BACKUP_DIR -name "almacen_*.sql.gz" -mtime +7 -delete
find $BACKUP_DIR -name "codigo_*.tar.gz" -mtime +30 -delete

# Enviar notificación
echo "Backup completado: $FECHA" | mail -s "Backup Almacén" ops@empresa.com
```

---

## 4. PROCEDIMIENTOS DE TESTING

### 4.1 Simulacro Mensual de Disaster Recovery

**Primer lunes de cada mes - 30 minutos**

```bash
# 1. Notificar equipo (es un simulacro)
echo "SIMULACRO: Iniciando prueba de DR" | slack

# 2. Restaurar en servidor de test desde backup
psql -U postgres -c "DROP DATABASE test_almacen_pinfra;"
pg_restore -Fc -d test_almacen_pinfra < /var/backups/db/latest_backup.sql.gz

# 3. Validar integridad de datos
python test_data_integrity.py

# 4. Documentar resultado
echo "DR Test completado: ÉXITO/FALLO" >> /var/log/dr_tests.log

# 5. Validar que RTO/RPO se cumple
```

### 4.2 Test de Rollback Trimestral

**Primer jueves de trimestres - 1 hora**

```bash
# 1. Hacer backup actual
git tag test-rollback-$(date +%Y%m%d)
docker-compose down
pg_dump -Fc -U almacen_user almacen_pinfra_prod > /tmp/pre_rollback.sql

# 2. Hacer cambios "de prueba" que simularían un bug
# (NO hacer cambios reales en PROD)

# 3. Ejecutar rollback
git checkout v1.0.0
docker-compose up -d

# 4. Validar que rollback funcionó
curl http://localhost:8000/health

# 5. Restaurar a versión actual
git checkout main
docker-compose down
dropdb almacen_pinfra_prod
createdb almacen_pinfra_prod
pg_restore -Fc -d almacen_pinfra_prod < /tmp/pre_rollback.sql
docker-compose up -d
```

---

## 5. MATRIZ DE INCIDENTES

| Incidente | Severidad | RTO | RPO | Acción |
|-----------|-----------|-----|-----|--------|
| Bug en código | ALTA | 5 min | 0 | Rollback rápido |
| Caída de servidor | CRÍTICA | 2 hrs | 1 hr | Restore desde backup |
| Corrupción BD | CRÍTICA | 1-2 hrs | 1 hr | Restore de backup |
| Fuga seguridad | CRÍTICA | 4 hrs | 0 | Aislamiento + restore |
| Performance degradado | MEDIA | 30 min | 0 | Escalado o rollback |
| Falta de espacio disco | ALTA | 2 hrs | 0 | Limpiar logs/cache |

---

## 6. CONTACTOS DE EMERGENCIA

**Escalation On-Call**: Contactar en orden

1. **Ingeniero DevOps Principal**
   - Teléfono: +34 XXX XXX XXX
   - Email: devops@empresa.com
   - Slack: @devops-oncall

2. **DBA Senior**
   - Teléfono: +34 XXX XXX XXX
   - Email: dba@empresa.com
   - Slack: @dba-oncall

3. **Director de Operaciones**
   - Teléfono: +34 XXX XXX XXX
   - Email: ops-director@empresa.com

**Incident Commander**: Coordinar respuesta  
**Communication**: Notificar a usuarios cada 30 minutos

---

## 7. DOCUMENTACIÓN REQUERIDA

Al momento de cualquier incidente, documentar:

```
Fecha/Hora: _______________
Incidente: _________________
Severidad (CRÍTICA/ALTA/MEDIA): ______
Causa aparente: ______________
RTO/RPO requerido: ___________
Procedimiento ejecutado: _______
Resultado: ÉXITO/FALLO
Lecciones aprendidas: _________
Cambios recomendados: ________
```

---

## 8. VALIDACIÓN ANUAL

Cada diciembre, realizar:
1. ✅ Revisión completa del plan
2. ✅ Actualizar contactos
3. ✅ Validar que backups funcionan
4. ✅ Simular 2 escenarios diferentes
5. ✅ Documentar lecciones aprendidas
6. ✅ Actualizar playbooks

---

**Versión**: 1.0  
**Última revisión**: 8 Enero 2026  
**Próxima revisión**: 8 Enero 2027  
**Propietario**: DevOps Team
