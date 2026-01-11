# INVENTARIO DE MODELOS Y TABLAS - REFERENCIA PARA MEJORAS

**Generado:** 7 Enero 2026  
**Propósito:** Guía de referencia para desarrollar mejoras en MODULO REPORTES

---

## MODELOS DISPONIBLES EN src/models/

### 1. INVENTARIO (src/models/inventario.py)

**Clases disponibles:**
- `Marca` - Tabla: `marcas` (30 registros)
- `CategoriaProducto` - Tabla: `categorias_productos` (15 registros)
- `UnidadMedida` - Tabla: `unidades_medida` (10 registros)
- `Producto` - Tabla: `productos` (104 registros) ⭐ PRINCIPAL
- `Ubicacion` - Para gestión de ubicaciones en almacén
- `Lote` - Para trazabilidad de lotes
- `MovimientoInventario` - Para auditoría de cambios

**Casos de uso reportes:**
- Inventario actual por categoría
- Productos por marca
- Movimientos de inventario (auditoría)
- Lotes y trazabilidad

---

### 2. REQUISICIONES (src/models/requisiciones.py)

**Clases disponibles:**
- `Requisicion` - Tabla: `requisiciones` (77 registros) ⭐ PRINCIPAL
- `RequisicionDetalle` - Detalles de items solicitados
- `RequisicionEstado` - Historial de cambios de estado
- `Entrega` - Registro de entregas realizadas

**Estados posibles en requisiciones:**
- Solicitada
- Pendiente de Supervisor
- Aprobada por Supervisor
- Pendiente de Coordinador
- Aprobada por Coordinador
- Rechazada
- Entregada
- Cancelada

**Campos clave:**
- numero: REQ/AAMMDD-NNN
- estado: Uno de los anteriores
- solicitante_id, supervisor_id, coordinador_id, almacen_id
- fecha_solicitud, fecha_entrega

**Casos de uso reportes:**
- Requisiciones por estado
- Requisiciones por período
- Análisis de aprobaciones/rechazos
- Tiempos promedio de procesamiento
- Requisiciones pendientes

---

### 3. COMPRAS (src/models/compras.py)

**Clases disponibles:**
- `Proveedor` - Tabla: `proveedores` (4 registros) ⭐
- `OrdenCompra` - Tabla: `ordenes_compra` (9 registros) ⭐
- `Factura` - Tabla: `facturas` (9 registros) ⭐

**Campos en OrdenCompra:**
- numero: OC/AAMMDD-NNN
- proveedor_id
- estado: "Pendiente", "Recibida", "Cancelada"
- fecha_orden, fecha_vencimiento
- total_estimado

**Campos en Factura:**
- numero: FACT/AAMMDD-NNN
- orden_compra_id
- estado: "Pendiente", "Pagada", "Anulada"
- fecha_factura, fecha_vencimiento
- monto_total

**Campos en Proveedor:**
- codigo, nombre, contacto, email, telefono
- terminos_pago, dias_entrega

**Casos de uso reportes:**
- Órdenes de compra pendientes
- Análisis de proveedores (frecuencia, confiabilidad)
- Facturas por pagar
- Comparativa de precios por proveedor
- Tiempos de entrega promedio

---

### 4. USUARIOS (src/models/usuarios.py)

**Clases disponibles:**
- `Usuario` - Tabla: `usuarios` (15 registros) ⭐ PRINCIPAL
- `Rol` - Tabla: `roles` (9 registros)
- `Area` - Departamentos/áreas
- `Turno` - Turnos de trabajo
- `RolPrivilegio` - Matriz de permisos
- `AuditoriaPermiso` - Historial de cambios de permisos
- `Sesion` - Sesiones activas

**Roles existentes:**
- Administrador
- Supervisor
- Coordinador
- Almacén
- Usuario General
- Proveedor
- Reportes (probablemente)
- Y 2 más

**Campos en Usuario:**
- nombre, email, telefono
- rol_id, area_id, turno_id
- activo: booleano
- ultimo_acceso, fecha_creacion

**Casos de uso reportes:**
- Usuarios por rol
- Actividad de usuarios
- Cambios de permisos (auditoría)
- Sesiones activas
- Última actividad por usuario

---

### 5. TRAZABILIDAD FIFO (src/models/trazabilidad_fifo.py)

**Clases disponibles:**
- `TrazabilidadLotesFifo` - Implementación FIFO
- `DistribucionSalidasLote` - Distribución de salidas

**Casos de uso reportes:**
- Validación de FIFO
- Trazabilidad de lotes
- Salidas según FIFO

---

### 6. AUDITORÍA (src/models/auditoria.py)

**Clases disponibles:**
- Registros de cambios en datos
- Historial de operaciones
- Auditoría de permisos

---

### 7. ALERTAS (src/models/alertas.py)

**Funcionalidad:**
- Sistema de alertas y notificaciones
- Histórico de alertas

---

## TABLAS EN BD POR MODULO

### INVENTARIO (5 tablas principales + soporte)
```
productos (104)              ← PRINCIPAL
inventario_lotes            
categorias_productos (15)    
marcas (30)                 
unidades_medida (10)        
ubicaciones                 
lotes                       
movimientos_inventario      
```

### REQUISICIONES (4 tablas)
```
requisiciones (77)          ← PRINCIPAL
requisicion_estados        
requisicion_detalles       
entregas                    
```

### COMPRAS (5 tablas)
```
ordenes_compra (9)         ← PRINCIPAL
detalles_orden_compra      
facturas (9)               ← PRINCIPAL
detalles_factura           
proveedores (4)            ← PRINCIPAL
```

### USUARIOS (6 tablas)
```
usuarios (15)              ← PRINCIPAL
roles (9)                  
areas                      
turnos                     
rol_privilegios            
sesiones                   
auditoria_permisos         
```

### AUDITORÍA Y COMPLIANCE (4 tablas)
```
auditoria_logs             
auditoria_permisos         
alertas                    
trazabilidad_lotes_fifo    
```

---

## QUERIES ÚTILES PARA REPORTES

### Productos sin movimiento (últimos 30 días)
```sql
SELECT p.id, p.nombre, p.codigo 
FROM productos p
LEFT JOIN movimientos_inventario m ON p.id = m.producto_id 
  AND m.fecha >= DATE('now', '-30 days')
WHERE m.id IS NULL;
```

### Requisiciones por estado
```sql
SELECT estado, COUNT(*) as total
FROM requisiciones
GROUP BY estado;
```

### Facturas pendientes de pago
```sql
SELECT * FROM facturas 
WHERE estado = 'Pendiente' 
ORDER BY fecha_vencimiento;
```

### Proveedores más frecuentes
```sql
SELECT p.nombre, COUNT(oc.id) as ordenes_total
FROM proveedores p
LEFT JOIN ordenes_compra oc ON p.id = oc.proveedor_id
GROUP BY p.id, p.nombre
ORDER BY ordenes_total DESC;
```

### Usuarios por rol
```sql
SELECT r.nombre, COUNT(u.id) as cantidad
FROM roles r
LEFT JOIN usuarios u ON r.id = u.rol_id
GROUP BY r.id, r.nombre;
```

---

## CAMPOS COMUNES EN TODAS LAS CLASES

Todas las clases heredan de `BaseModel`:
```python
class BaseModel(db.Model):
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
```

---

## ENDPOINTS EXISTENTES EN reportes_bp

Para verificar qué reportes ya existen, revisar:
```
src/routes/reportes.py
```

Probablemente incluya:
- GET /api/reportes/inventario
- GET /api/reportes/requisiciones
- GET /api/reportes/compras
- GET /api/reportes/usuarios
- POST /api/reportes/exportar (a Excel/PDF)

---

## SUGERENCIAS DE NUEVOS REPORTES

**Basados en los datos disponibles:**

1. **Dashboard de KPIs:**
   - Requisiciones pendientes
   - Órdenes de compra vencidas
   - Facturas sin pagar
   - Productos con bajo inventario

2. **Reportes de Análisis:**
   - Análisis FIFO por lote
   - Proveedores: tiempos de entrega, confiabilidad
   - Usuarios: actividad, permisos
   - Requisiciones: tiempos de aprobación

3. **Reportes de Auditoría:**
   - Cambios de permisos
   - Movimientos de inventario
   - Accesos a usuarios

4. **Reportes Operacionales:**
   - Picking list por requisición
   - Recepción de órdenes
   - Facturación pendiente

---

## PASOS PARA MEJORAR MODULO REPORTES

1. **Identificar** qué reportes nuevos necesitas
2. **Verificar** qué blueprints/rutas existen
3. **Diseñar** la estructura de datos necesaria
4. **Implementar** nuevas rutas/endpoints
5. **Testar** con pytest
6. **Documentar** en Swagger
7. **Exportar** como parte de backup

---

**Este documento se actualizará a medida que se implementen mejoras.**
