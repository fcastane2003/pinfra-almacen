# 🏭 ALMACÉN PINFRA - Sistema de Gestión de Inventario

## 📋 Descripción General

Sistema integral de gestión de almacén con control FIFO/PEPS, requisiciones, órdenes de compra y ahora con **reportes de valuación de inventario (PEPS/LIFO/Promedio)** totalmente integrado.

## 🚀 Fases Completadas

| Fase | Descripción | Estado |
|------|-------------|--------|
| **Phase 1-5** | IVA, PEPS, FIFO, Login, Reportes base | ✅ COMPLETADO |
| **Phase 6** | Reportes PEPS/LIFO/Promedio + Alertas | ✅ **COMPLETADO** |

## 🎯 Funcionalidades Principales

### 📦 Gestión de Inventario
- **FIFO/PEPS**: Consumo automático de lotes ordenados por fecha
- **Lotes**: Seguimiento detallado por número OC, factura, fecha
- **Productos**: Control de SKUs, códigos y descripciones
- **Stock**: Actualización automática con cada movimiento

### 📝 Requisiciones
- **Creación**: Solicitud de artículos por usuario
- **Estados**: Pendiente → Enviada → Entregada
- **FIFO Automático**: Al marcar como entregada, FIFO procesa los consumos
- **Auditoría**: Registro completo de quién, cuándo y qué

### 🛒 Órdenes de Compra
- **Creación**: Requisiciones se convierten a órdenes
- **Recepción**: Ingreso de lotes a inventario
- **Trazabilidad**: Vinculación completa requisición → OC → lote

### 📊 **NUEVO - Reportes de Valuación**
- **PEPS**: Primeras Entradas, Primeras Salidas
- **LIFO**: Últimas Entradas, Primeras Salidas
- **Promedio Ponderado**: Costo promedio de todos los lotes
- **Comparativo**: Análisis de diferencias entre métodos
- **Historial**: Auditoría completa de consumos por lote
- **Alertas**: Stock bajo, próximo vencimiento, stock agotado

### 🚨 **NUEVO - Sistema de Alertas Inteligente**
- Stock bajo (configurable por producto)
- Vencimiento próximo (30 días por defecto)
- Stock crítico
- Severidades: BAJA, MEDIA, ALTA, CRÍTICA
- Resolución manual con timestamp

## 📡 API REST (Endpoints)

### Autenticación
```bash
POST /api/auth/login
Body: {"username": "admin", "password": "admin123"}
Response: {"access_token": "...", "refresh_token": "...", "usuario": {...}}
```

### Reportes PEPS (NUEVO)
```bash
# Análisis PEPS general
GET /api/reportes-peps/analisis-peps?producto_id=1
Header: Authorization: Bearer {token}

# Inventario completo
GET /api/reportes-peps/inventario-completo

# Comparación PEPS vs LIFO vs Promedio
GET /api/reportes-peps/valuacion-comparativa/1

# Historial de consumo de un lote
GET /api/reportes-peps/historial-lote/1

# Alertas activas
GET /api/reportes-peps/alertas?tipo=stock_bajo&severity=CRÍTICA

# Resolver alerta
POST /api/reportes-peps/alertas/1/resolver

# Verificar alertas de producto
POST /api/reportes-peps/verificar-alertas/1
```

## 🗄️ Base de Datos

### Tablas Principales
- `productos` - Catálogo de artículos
- `lotes` - Inventario por lote
- `requisiciones` - Solicitudes internas
- `ordenes_compra` - Compras a proveedores
- `requisicion_detalle_lotes` - Registro FIFO

### Tablas de Reportes (Phase 6)
- `reportes_valuacion_inventario` - Snapshots PEPS/LIFO/Promedio
- `historial_consumo_lotes` - Auditoría de consumos
- `alertas_inventario` - Alertas dinámicas
- `configuracion_alertas` - Umbrales por producto

## 🛠️ Stack Técnico

### Backend
- **Framework**: Flask 2.x
- **ORM**: SQLAlchemy
- **Base de datos**: SQLite (desarrollo) / SQL Server (producción)
- **Autenticación**: JWT (Flask-JWT-Extended)
- **Rate Limiting**: Flask-Limiter
- **Validación**: Marshmallow

### Frontend
- **API Client**: JavaScript fetch/axios
- **Documentación**: Swagger/OpenAPI

## 📥 Instalación

### Requisitos
- Python 3.8+
- pip
- virtualenv (recomendado)

### Setup
```bash
# Clonar repositorio
git clone <repo>
cd almacen-pinfra

# Crear entorno virtual
python -m venv .venv
source .venv/Scripts/activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Crear base de datos e inicializar
python cargar_datos_reales.py

# Iniciar servidor
python app.py
```

## 🧪 Testing

### Prueba rápida del sistema
```bash
# Script de demostración
python demo_integracion_fifo_reportes.py

# Tests unitarios
pytest tests/ -v
```

## 📚 Documentación

- **[FASE_6_COMPLETADA.md](FASE_6_COMPLETADA.md)** - Detalles técnicos de Phase 6
- **Swagger UI**: `http://localhost:5000/api/docs`

## 🔐 Seguridad

- ✅ JWT para autenticación
- ✅ Rate limiting en endpoints críticos
- ✅ Validación de entrada
- ✅ Hash de contraseñas
- ✅ Auditoría completa de movimientos

## 📊 Métricas (Estado Actual)

- **Productos**: 30+
- **Lotes**: 91
- **Stock total**: 16,529 unidades
- **Valor inventario**: $41,640.70
- **Costo promedio**: $2.52/unidad

## 🎯 Próximas Mejoras

### Phase 7 (Planeado)
- [ ] Dashboard visual en tiempo real
- [ ] Gráficos de tendencias de stock
- [ ] Exportación a PDF/Excel
- [ ] Email para alertas CRÍTICA
- [ ] Predicción de rotación

### Phase 8+
- [ ] Machine learning para optimización
- [ ] Integración con contabilidad
- [ ] Mobile app
- [ ] Sincronización con ERP

## 👥 Contribuidores

- Francisco Castañeda (Lead Developer)

## 📝 Notas Importantes

### Integración Automática FIFO + Reportes
Cuando una requisición se marca como "Entregada":
1. ✅ FIFO procesa consumo de lotes automáticamente
2. ✅ Se registra en `HistorialConsumoLote` (auditoría)
3. ✅ Se generan alertas si aplica
4. ✅ Reportes quedan inmediatamente disponibles

### Configuración de Alertas
Por cada producto, se puede configurar:
- Stock mínimo para alerta MEDIA
- Stock crítico para alerta CRÍTICA
- Días de anticipación para vencimiento
- Habilitar/deshabilitar alertas

## 📞 Soporte

Para preguntas o reportar bugs:
1. Revisar logs en `/logs/`
2. Ejecutar tests: `pytest tests/`
3. Consultar documentación

---

**Última actualización**: 15 de enero de 2026
**Status**: ✅ Producción-Ready
**Version**: 6.0.0
