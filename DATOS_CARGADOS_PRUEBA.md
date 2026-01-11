# 📊 Sistema Cargado con Datos de Prueba

## ✅ Estado Actual

El sistema **almacen-pinfra** ahora tiene datos completos y operacionales:

### Datos Cargados

- **Marcas:** 10 marcas de productos
- **Proveedores:** 5 proveedores
- **Productos:** 18 productos reales
- **Movimientos:** 18 movimientos de inventario (entrada inicial)

### Categorías de Productos

1. **Limpieza** (5 productos)
   - Desinfectantes, detergentes, papel higiénico, servilletas, bolsas

2. **Mantenimiento** (4 productos)
   - Aceites, grasas, filtros, correas de transmisión

3. **Oficina** (3 productos)
   - Papel, bolígrafos, cuadernos

4. **Seguridad** (3 productos)
   - Guantes, mascarillas, lentes de seguridad

5. **Herramientas** (3 productos)
   - Destornilladores, llaves, martillos

### Proveedores

```
PROV-001: Distribuidora Nacional S.A. (Santiago) - 3 días
PROV-002: Importadora Comercial Ltda. (Valparaíso) - 5 días
PROV-003: Equipos Industriales S.A. (Concepción) - 7 días
PROV-004: Suministros de Mantenimiento (Santiago) - 2 días
PROV-005: Soluciones de Limpieza Express (Santiago) - 1 día
```

## 🚀 Acceso al Sistema

### Credenciales
```
Usuario: admin
Contraseña: admin123
```

### URL
```
http://localhost:5000
```

### API Endpoints Disponibles

**Obtener productos:**
```bash
GET /api/inventario/productos?page=1&per_page=10
```

**Obtener proveedores:**
```bash
GET /api/compras/proveedores
```

**Obtener movimientos:**
```bash
GET /api/inventario/movimientos
```

## 📋 Detalles de Carga de Datos

### Método 1: Desde Cero (Completo)
```bash
python init_db.py         # Crea BD y datos básicos
python load_data_simple.py # Carga productos, proveedores, marcas
```

### Método 2: Rápido (Solo datos de prueba)
```bash
python load_data_simple.py
```

## 📊 Ejemplo de Producto Cargado

```json
{
  "id": 1,
  "sku": "LIMP-001",
  "nombre": "Desinfectante Multipropósito 1L",
  "marca": "SC Johnson",
  "categoria": "Limpieza",
  "stock_actual": 150.0,
  "stock_minimo": 20.0,
  "costo_unitario": 3.50,
  "unidad_medida": "Lt"
}
```

## ⚙️ Configuración del Sistema

### Base de Datos
- **Archivo:** `instance/almacen_pinfra.db`
- **Engine:** SQLite
- **Tablas:** 25+ tablas
- **Registros iniciales:** ~65 registros (roles, áreas, turnos, usuarios, etc.)

### Usuarios del Sistema
- **admin** (Administrador) - Acceso total
- 7 roles adicionales configurados

### Permisos
- Todos los roles tienen permiso de lectura en requisiciones
- Sistema de control de acceso por rol

## 🔄 Flujos Disponibles

1. **Gestión de Inventario**
   - Ver productos
   - Consultar stock
   - Registrar movimientos

2. **Compras**
   - Ver proveedores
   - Crear órdenes de compra
   - Registrar facturas

3. **Requisiciones**
   - Crear requisiciones
   - Aprobar requisiciones
   - Ver historial

4. **Reportes**
   - Reportes de inventario
   - Reportes de compras
   - Reportes de requisiciones

## 📝 Scripts de Mantenimiento

### Reinicializar BD completamente
```bash
python init_db.py
```

### Cargar datos de prueba
```bash
python load_data_simple.py
```

### Reiniciar servidor
```bash
python app.py
```

## ✨ Próximos Pasos

1. ✅ Sistema con datos cargados
2. ✅ Login funcional
3. ✅ API operacional
4. → Crear requisiciones de prueba
5. → Generar reportes
6. → Cargar datos de producción (opcional)

---

**Estado:** 🟢 Sistema operativo con datos de prueba
**Última actualización:** 2026-01-07
**Productos:** 18 | Proveedores: 5 | Marcas: 10
