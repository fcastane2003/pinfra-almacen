# 📞 Runbook de Soporte para Producción

**Versión**: 1.0  
**Fecha**: 6 Enero 2026  
**Ambiente**: Producción  
**Contactos**: Ver sección de escalación

---

## 🚨 Alertas Críticas

### Alert: Aplicación Down (Crítica)

**Síntomas**:
- HTTP 503 Service Unavailable
- No responde en https://tu-dominio.com
- Supervisor muestra status FATAL

**Investigación inmediata**:
```bash
# 1. Verificar status de supervisorctl
sudo supervisorctl status almacen-pinfra

# 2. Ver logs de error
tail -100 /var/log/almacen-pinfra/error.log

# 3. Verificar recursos del servidor
free -h  # Memoria
df -h    # Disco
top -b -n 1  # CPU y procesos

# 4. Verificar base de datos
sudo systemctl status postgresql
psql -U almacen_user -d almacen_pinfra_prod -c "SELECT 1"

# 5. Verificar Redis
redis-cli ping

# 6. Ver logs de Nginx
tail -100 /var/log/nginx/error.log
```

**Acciones correctivas**:
```bash
# Si la app no está corriendo:
sudo supervisorctl start almacen-pinfra

# Si hay memory leak:
sudo supervisorctl restart almacen-pinfra

# Si la BD está caída:
sudo systemctl restart postgresql

# Si Nginx está con problemas:
sudo systemctl restart nginx
```

**Escalación**:
- Si persiste después de restart → Contactar DevOps (Level 2)
- Si hay error 500 → Contactar Dev Team (Level 3)
- Si database inaccessible → Contactar DBA (Level 4)

---

### Alert: Response Time Alto (Alta)

**Síntomas**:
- Solicitudes tardando >2 segundos
- Usuarios reportan lentitud
- CPU alto (>80%)

**Investigación**:
```bash
# Ver queries lentas
# En PostgreSQL:
SELECT pid, usename, query, query_start
FROM pg_stat_activity
WHERE query != '<IDLE>'
ORDER BY query_start;

# Ver procesos heavies
ps aux --sort=-%cpu | head -10

# Ver carga del sistema
uptime
```

**Acciones correctivas**:
```bash
# Si es una query lenta:
# 1. Identificar query
# 2. Crear índice si falta
CREATE INDEX idx_lote ON trazabilidad_lotes_fifo(lote);

# 3. Analizar plan de ejecución
EXPLAIN ANALYZE SELECT ...

# Si es memory:
# Aumentar swappiness o reiniciar
sudo sysctl vm.swappiness=60

# Si es CPU:
# Reducir worker count o distribución de carga
```

---

### Alert: Error Rate Alto (Alta)

**Síntomas**:
- >5% de requests con 500
- Errores en logs
- Usuarios reportan fallas intermitentes

**Investigación**:
```bash
# Contar errores en última hora
grep "500\|ERROR" /var/log/almacen-pinfra/error.log | wc -l

# Ver patrones de error
grep "500" /var/log/nginx/error.log | tail -20

# Ver aplicación logs
tail -100 /var/log/almacen-pinfra/error.log | grep -i error

# Verificar que todos los servicios están UP
sudo supervisorctl status
redis-cli ping
psql -U almacen_user -d almacen_pinfra_prod -c "SELECT 1"
```

**Acciones correctivas**:
```bash
# Restart general
sudo supervisorctl restart almacen-pinfra

# Si son errores de conexión a BD:
sudo systemctl restart postgresql

# Si son timeout de redis:
sudo systemctl restart redis-server

# Check memoria y recursos
free -h
```

---

## 🔴 Problemas Comunes por Módulo

### Módulo Inventario

**Problema**: No carga lista de productos

**Pasos**:
```bash
# 1. Verificar endpoint
curl -H "Authorization: Bearer TOKEN" https://tu-dominio.com/api/inventario/productos

# 2. Ver logs
grep "inventario" /var/log/almacen-pinfra/error.log

# 3. Verificar tabla en BD
psql -U almacen_user -d almacen_pinfra_prod
SELECT COUNT(*) FROM inventario;

# 4. Verificar permisos
SELECT grantee, privilege_type 
FROM information_schema.table_privileges 
WHERE table_name='inventario';
```

**Solución**:
- Si tabla está vacía → Ejecutar `database/init_data.py`
- Si hay error de conexión → Reiniciar PostgreSQL
- Si hay timeout → Revisar performance de query

---

### Módulo Reportes (FASE 3)

**Problema**: No genera reportes / Los gráficos no aparecen

**Pasos**:
```bash
# 1. Verificar endpoint de reportes
curl -H "Authorization: Bearer TOKEN" \
  "https://tu-dominio.com/api/reportes/trazabilidad-fifo?fecha_desde=2025-01-01"

# 2. Verificar datos en BD
psql -U almacen_user -d almacen_pinfra_prod << EOF
SELECT COUNT(*) as total FROM trazabilidad_lotes_fifo;
SELECT COUNT(*) as total FROM v_trazabilidad_completa;
EOF

# 3. Revisar frontend (verificar en navegador console)
# Abrir DevTools → Console → Ver errores JavaScript
```

**Solución**:
- Si no hay datos → Revisar base de datos, ejecutar migrations
- Si hay error JS → Revisar console del navegador
- Si falta Chart.js → Verificar `templates/modules/reportes.html` incluya CDN
- Si export falla → Verificar permisos en `/uploads` directory

---

### Módulo Compras

**Problema**: Error al crear requisición

**Pasos**:
```bash
# 1. Revisar logs
grep "requisiciones" /var/log/almacen-pinfra/error.log | tail -20

# 2. Verificar tabla
psql -U almacen_user -d almacen_pinfra_prod
SELECT * FROM requisiciones ORDER BY id DESC LIMIT 5;

# 3. Verificar permisos
SELECT COUNT(*) FROM proveedores;
```

**Solución**:
- Si hay constraint violation → Revisar datos requeridos
- Si tabla no existe → Ejecutar migrations
- Si proveedor no existe → Crear proveedor primero

---

## 🔐 Problemas de Seguridad

### Alert: Intentos de SQL Injection detectados

**Investigación**:
```bash
# Buscar en logs
grep "DROP\|UNION\|SELECT.*FROM" /var/log/nginx/access.log | tail -20

# Identificar IPs atacantes
grep "DROP\|UNION" /var/log/nginx/access.log | cut -d' ' -f1 | sort | uniq -c
```

**Acción**:
```bash
# Bloquear IP en Nginx
# Editar /etc/nginx/conf.d/blocked_ips.conf
# Agregar: deny <IP_ATACANTE>;

# O agregar a firewall
sudo ufw deny from <IP_ATACANTE>

# Reiniciar Nginx
sudo systemctl reload nginx
```

---

### Alert: Certificado SSL próximo a expirar

**Investigación**:
```bash
# Ver fechas de certificados
openssl x509 -in /etc/letsencrypt/live/tu-dominio.com/fullchain.pem -noout -dates

# Renew
sudo certbot renew --dry-run

# O manual
sudo certbot renew
```

---

## 🔧 Procedimientos de Mantenimiento

### Backup Manual

```bash
# Backup de base de datos
pg_dump -U almacen_user almacen_pinfra_prod | gzip > /backups/db-$(date +%Y%m%d_%H%M%S).sql.gz

# Backup de archivos
tar -czf /backups/app-files-$(date +%Y%m%d_%H%M%S).tar.gz /home/almacen-pinfra/almacen-pinfra

# Backup de logs
tar -czf /backups/logs-$(date +%Y%m%d_%H%M%S).tar.gz /var/log/almacen-pinfra/

# Copiar a almacenamiento remoto
rsync -av /backups/ usuario@backup-server:/mnt/backups/almacen-pinfra/
```

### Limpieza de Logs

```bash
# Ver tamaño de logs
du -sh /var/log/almacen-pinfra/

# Comprimir logs antiguos (>30 días)
find /var/log/almacen-pinfra/ -mtime +30 -type f -exec gzip {} \;

# Eliminar logs muy antiguos (>90 días)
find /var/log/almacen-pinfra/ -mtime +90 -type f -delete
```

### Reinicio Programado

```bash
# Programar reinicio en mantenimiento (ej: domingo 2 AM)
# Crear script /usr/local/bin/app-maintenance.sh
#!/bin/bash
echo "Iniciando mantenimiento..."
sudo supervisorctl restart almacen-pinfra
sleep 10
curl -f https://tu-dominio.com/api/status || exit 1
echo "Mantenimiento completado"

# Agregar a crontab
# 0 2 * * 0 /usr/local/bin/app-maintenance.sh
```

---

## 📊 Monitoreo Continuado

### Métricas a vigilar

```
1. Response Time
   - Target: <500ms
   - Warning: >750ms
   - Critical: >2000ms

2. Error Rate
   - Target: <1%
   - Warning: 1-5%
   - Critical: >5%

3. CPU Usage
   - Target: <40%
   - Warning: 40-70%
   - Critical: >70%

4. Memory Usage
   - Target: <60%
   - Warning: 60-80%
   - Critical: >80%

5. Disk Usage
   - Target: <70%
   - Warning: 70-85%
   - Critical: >85%

6. Database Connections
   - Target: <20
   - Warning: 20-40
   - Critical: >40
```

### Dashboard Recomendado

Si usas Grafana:
```
Panel 1: Response Time (últimas 24h)
Panel 2: Error Rate (últimas 24h)
Panel 3: CPU & Memory (tiempo real)
Panel 4: Disk & Network (tiempo real)
Panel 5: Database Connections (tiempo real)
Panel 6: Top Endpoints by Response Time
```

---

## 🔄 Escalación de Problemas

### Nivel 1: Automation/Self-Healing (24/7)
```
- Auto restart si crash
- Auto cleanup de logs llenos
- Auto rollback en deploy failed
```

### Nivel 2: Support Team On-Call (24/7)
```
Problemas:
- Alert disparado pero auto-healing falló
- Logs llenos
- Disk space bajo
- Memory leak detectado

Acción:
- Investigar con procedimientos arriba
- Ejecutar restart/cleanup
- Si no resuelve → Llamar Level 3
```

### Nivel 3: Development Team (Horario Laboral)
```
Problemas:
- Errores en aplicación (500s)
- Lógica de negocio fallando
- Performance issue complejo
- Security issue

Acción:
- Debug profundo
- Cambios de código
- Database optimization
- Deploy de hotfix
```

### Nivel 4: Infrastructure/DBA (Horario Laboral)
```
Problemas:
- Database inaccessible
- Corrupted data
- Need infrastructure change
- Massive performance issue

Acción:
- Database recovery
- Infrastructure changes
- Capacity planning
- Disaster recovery activation
```

---

## 📝 Logs Importantes

### Ubicaciones de logs
```
App errors: /var/log/almacen-pinfra/error.log
App access: /var/log/almacen-pinfra/access.log
Nginx errors: /var/log/nginx/error.log
Nginx access: /var/log/nginx/access.log
Postgres logs: /var/log/postgresql/postgresql.log
Supervisor logs: /var/log/supervisor/supervisord.log
System logs: /var/log/syslog
```

### Commandos útiles para logs
```bash
# Monitoreo en vivo
tail -f /var/log/almacen-pinfra/error.log

# Filtrar errores
grep "ERROR\|500\|CRITICAL" /var/log/almacen-pinfra/error.log

# Ver últimas N líneas
tail -50 /var/log/almacen-pinfra/error.log

# Buscar patrón específico
grep "requisiciones" /var/log/almacen-pinfra/error.log

# Contar ocurrencias
grep "ERROR" /var/log/almacen-pinfra/error.log | wc -l

# Ver logs en rango de tiempo
awk '/Jan  6 10:00/,/Jan  6 11:00/' /var/log/almacen-pinfra/error.log
```

---

## 🎯 SLA y Objetivos

```
Availability: 99.5% uptime
Response Time: <500ms (p95)
Error Rate: <1%
Recovery Time: <30 minutos para Crítica

Monitoreo:
- Real-time alerts para P1 issues
- Daily reports de health
- Weekly capacity review
- Monthly incident review
```

---

## 📞 Contactos

| Rol | Nombre | Teléfono | Email | Horario |
|-----|--------|----------|-------|---------|
| Support L1 | [Nombre] | [Tel] | [Email] | 24/7 |
| Support L2 | [Nombre] | [Tel] | [Email] | 8-20h |
| Dev Team | [Nombre] | [Tel] | [Email] | 8-18h |
| DBA | [Nombre] | [Tel] | [Email] | 8-18h |
| DevOps | [Nombre] | [Tel] | [Email] | 8-18h |
| Executive | [Nombre] | [Tel] | [Email] | On-call |

---

**Última actualización**: 6 Enero 2026  
**Próxima revisión**: 1 Febrero 2026  
**Status**: En vigor

✅ Runbook completado y listo para uso
