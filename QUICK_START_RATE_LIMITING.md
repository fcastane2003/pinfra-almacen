# ⚡ QUICK START: Advanced Rate Limiting

## 🎯 En 5 minutos

### 1. Ver estado del gateway
```bash
curl http://localhost:5000/api/gateway/health
```

### 2. Ver IPs bloqueadas
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:5000/api/gateway/ddos/blocked-ips
```

### 3. Ver estadísticas de tráfico
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:5000/api/gateway/traffic/stats?endpoint=/api/requisiciones"
```

### 4. Cambiar límite de endpoint
```bash
curl -X POST http://localhost:5000/api/gateway/rate-limit/configure \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "endpoint": "/api/requisiciones",
    "max_requests": 100,
    "window_seconds": 60
  }'
```

### 5. Desbloquear IP manualmente
```bash
curl -X POST http://localhost:5000/api/gateway/ddos/unblock-ip \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ip": "192.168.1.100"}'
```

---

## 🔍 Headers de Respuesta

Cada respuesta incluye:
```
X-RateLimit-Limit: 60          # Máximo de requests
X-RateLimit-Remaining: 45      # Requests disponibles
X-RateLimit-Reset: 1609459200  # Unix timestamp del reset
```

---

## ❌ Códigos de Error

| Código | Significado |
|--------|---|
| 429 | Rate limit excedido (intenta en X segundos) |
| 429 | DDoS detectado (bloqueo temporal) |
| 403 | IP bloqueada por DDoS |

---

## 🔧 Configuración

### Modificar límites por endpoint

En `src/middleware/advanced_rate_limiter.py`:

```python
# En la clase APIGateway.__init__()
self._setup_default_limits()  # Reemplazar

# Agregar:
self.limiter.configure_endpoint(
    endpoint="/api/custom",
    max_requests=50,
    window_seconds=3600
)
```

### Ajustar umbral DDoS

En `src/middleware/ddos_protection.py`:

```python
# En la clase DDoSProtection.__init__()
self.FLOOD_THRESHOLD = 100        # requests/s
self.SCANNING_THRESHOLD = 20      # endpoints/10s
self.PAYLOAD_THRESHOLD = 100 * 1024 * 1024  # bytes
```

---

## 📊 Monitoreo

### Ver amenaza por IP
```bash
curl "http://localhost:5000/api/gateway/threat/level?ip=192.168.1.1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Respuesta:**
```json
{
  "ip": "192.168.1.1",
  "threat_level": "medium",
  "factors": {
    "request_rate": 45,
    "unique_endpoints": 5,
    "error_rate": 8.5
  }
}
```

### Ver anomalías detectadas
```bash
curl "http://localhost:5000/api/gateway/traffic/anomalies" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🚀 Escalabilidad

**Actual:** Memory backend (bueno hasta ~1000 RPS)

**Futuro:** Redis backend
```python
# Próximamente:
api_gateway = APIGateway(backend='redis')
```

---

## ✅ Checklist de Verificación

- [ ] Correr: `pytest tests/test_advanced_rate_limiting.py -v`
- [ ] Verificar que 14/14 tests pasen
- [ ] Revisar headers en respuesta (`curl -v`)
- [ ] Probar bloqueo con `ab -n 100 -c 10`
- [ ] Revisar logs en `/api/gateway/status`

---

## 🆘 Troubleshooting

**P: Recibo 429 pero no excedí el límite**
R: Verifica X-RateLimit-Reset en headers. Espera a que expire.

**P: Una IP está bloqueada correctamente**
R: Usa POST /api/gateway/ddos/unblock-ip para desbloquear.

**P: No veo headers X-RateLimit-***
R: Asegúrate que middleware esté registrado en app.py.

**P: Los límites no cambian**
R: Cambios se aplican inmediatamente al próximo request.

---

**Más info:** Ver FASE3_ADVANCED_RATE_LIMITING.md
