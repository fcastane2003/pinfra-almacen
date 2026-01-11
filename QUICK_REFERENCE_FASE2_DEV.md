# 🔍 QUICK REFERENCE - FASE 2: DESARROLLO Y DEBUGGING

**Para**: Desarrolladores que necesitan entender/modificar FASE 2  
**Tipo**: Referencia rápida  
**Actualización**: Enero 6, 2026  

---

## 📁 Archivos Clave

### Frontend
```
templates/modules/inventario.html    ← HTML con pestañas
static/js/inventario.js             ← JavaScript base
static/js/trazabilidad_fifo.js      ← Nueva clase TrazabilidadFIFO ⭐
```

### Backend (FASE 1 - para referencia)
```
src/models/trazabilidad_fifo.py     ← Modelos ORM
src/services/trazabilidad_fifo.py   ← Servicios FIFO
src/routes/inventario.py            ← Endpoint trazabilidad
```

---

## 🔗 Flujo de Datos

```
verProducto(id)
  ├─ GET /api/inventario/productos/{id}
  ├─ Guarda ID en #productoId
  ├─ Abre modal
  └─ Usuario clickea "Trazabilidad FIFO"
      └─ shown.bs.tab event
          └─ TrazabilidadFIFO.cargarTrazabilidad(id)
              ├─ GET /api/inventario/trazabilidad/resumen/{id}
              └─ mostrarTrazabilidad(data)
                  ├─ mostrarResumenStock()
                  ├─ mostrarLotesFIFO()
                  ├─ mostrarEntradas()
                  └─ mostrarSalidas()
```

---

## 🎯 Métodos de TrazabilidadFIFO

### 1. `cargarTrazabilidad(productoId)`
**Qué hace**: Obtiene datos de la API
**API**: `GET /api/inventario/trazabilidad/resumen/{productoId}`
**Retorna**: JSON con lotes, entradas, salidas
**Errores**: Maneja respuestas vacías y errores HTTP

### 2. `mostrarTrazabilidad(datos)`
**Qué hace**: Distribuye datos a otros métodos
**Entrada**: Objeto con stock, lotes, entradas, salidas
**Llamadas**: Llama a mostrar* para cada tipo de dato

### 3. `mostrarResumenStock(datos)`
**Qué hace**: Actualiza tarjetas de stock
**HTML**: `#trazStockActual`, `#trazTotalLotes`
**Formato**: Números con separadores de miles

### 4. `mostrarLotesFIFO(lotes)`
**Qué hace**: Renderiza tabla de lotes
**HTML**: `#trazBodyLotes`
**Ordenamiento**: Ordena por fecha entrada (FIFO)
**Columnas**: Lote #, Cantidad, Distribuida, Disponible, Fecha, Estado

### 5. `mostrarEntradas(entradas)`
**Qué hace**: Renderiza tabla de últimas entradas
**HTML**: `#trazBodyEntradas`
**Límite**: Máximo 5 entradas
**Columnas**: Fecha, OC, Proveedor, Cantidad

### 6. `mostrarSalidas(salidas)`
**Qué hace**: Renderiza tabla de últimas salidas
**HTML**: `#trazBodySalidas`
**Límite**: Máximo 5 salidas
**Columnas**: Fecha, Requisición, Usuario, Cantidad, Lote

### 7. `formatearFecha(fechaString)`
**Qué hace**: Convierte fecha a formato local
**Entrada**: String ISO (2026-01-06T10:30:00)
**Salida**: DD/MM/YYYY HH:MM
**Locale**: es-MX

---

## 💾 HTML Elements

### Campos Ocultos
```html
<input type="hidden" id="productoId">
```
Almacena ID del producto actual

### Pestañas
```html
<ul class="nav nav-tabs" id="detallesTab">
    <button id="tab-informacion" data-bs-target="#detalles-informacion">
    <button id="tab-trazabilidad" data-bs-target="#detalles-trazabilidad">
</ul>
```

### Contenedores de Datos
```html
<div id="trazStockActual">        ← Stock actual
<div id="trazTotalLotes">         ← Total lotes
<tbody id="trazBodyLotes">        ← Tabla lotes
<tbody id="trazBodyEntradas">     ← Tabla entradas
<tbody id="trazBodySalidas">      ← Tabla salidas
```

---

## 🔌 API Endpoints

### GET `/api/inventario/trazabilidad/resumen/{producto_id}`

**Parámetros**:
```
producto_id: number (ID del producto)
```

**Headers**:
```
Authorization: Bearer {token}
```

**Respuesta exitosa** (200 OK):
```json
{
  "success": true,
  "data": {
    "stock_actual": 500,
    "lotes_disponibles": [
      {
        "id": 1,
        "numero_lote": "LOTE-PROD_001-20260102-001",
        "cantidad_registrada": 150,
        "cantidad_distribuida": 50,
        "fecha_entrada": "2026-01-02T10:30:00",
        "estado": "Disponible"
      }
    ],
    "entradas_recientes": [
      {
        "fecha_entrada": "2026-01-02",
        "numero_oc": "OC-001",
        "proveedor": "SUPPLIER",
        "cantidad": 150
      }
    ],
    "salidas_recientes": [
      {
        "fecha": "2026-01-02",
        "numero_requisicion": "REQ-001",
        "usuario": "JUAN",
        "cantidad": 50,
        "numero_lote": "LOTE-PROD_001-20260102-001"
      }
    ]
  }
}
```

**Respuesta error** (400/401/500):
```json
{
  "success": false,
  "message": "Error message"
}
```

---

## 🧪 Testing

### Ejecutar Tests
```bash
# Todos los tests
pytest tests/ -v

# Solo tests FIFO
pytest tests/test_fifo_phase2.py -v

# Con cobertura
pytest tests/ --cov=src/

# Tests específicos
pytest tests/test_fifo_phase2.py::TestTrazabilidadFIFO -v
```

### Prueba Manual (5 minutos)
Ver: `GUIA_RAPIDA_FASE2_TESTING.md`

---

## 🐛 Debugging

### Verificar que datos cargan
```javascript
// En consola (F12 → Console)
const id = document.getElementById('productoId').value;
fetch(`/api/inventario/trazabilidad/resumen/${id}`)
  .then(r => r.json())
  .then(d => console.log(d))
```

### Ver el objeto de datos
```javascript
// Agregar en mostrarTrazabilidad()
console.log('Datos trazabilidad:', data);
console.log('Lotes:', data.lotes_disponibles);
console.log('Entradas:', data.entradas_recientes);
console.log('Salidas:', data.salidas_recientes);
```

### Verificar HTML renderizado
```javascript
// En consola
document.getElementById('trazBodyLotes').innerHTML
document.getElementById('trazBodyEntradas').innerHTML
document.getElementById('trazBodySalidas').innerHTML
```

### Errores comunes y soluciones

| Error | Causa | Solución |
|-------|-------|----------|
| `productoId is undefined` | ID no guardado | Llamar `verProducto()` primero |
| `fetch 401` | Token expirado | Relogin |
| `fetch 500` | Error en backend | Revisar logs del servidor |
| `Tabla vacía` | Sin datos FIFO | Verificar BD tiene datos |
| `Cargando...` no desaparece | API no responde | Ver logs, verificar URL |

---

## 🎨 CSS Classes

### Existentes (Bootstrap)
```css
.nav-tabs              /* Pestañas */
.table-hover           /* Tabla hover */
.badge bg-success      /* Badge verde */
.text-muted            /* Texto gris */
.table-sm              /* Tabla pequeña */
```

### Nuevas (si las agrega)
```css
/* Ninguna nueva en FASE 2 */
/* Se usa bootstrap estándar */
```

---

## 📝 Modificaciones Comunes

### Cambiar número de entradas/salidas mostradas
```javascript
// En mostrarEntradas() y mostrarSalidas()
// Cambiar este número:
entradas.slice(0, 5)  ← Cambiar 5 por otro número
salidas.slice(0, 5)   ← Cambiar 5 por otro número
```

### Cambiar orden de lotes FIFO
```javascript
// En mostrarLotesFIFO()
// FIFO es más antiguos primero (actual)
return fechaA - fechaB;

// Para cambiar a LIFO (más nuevos primero):
// return fechaB - fechaA;
```

### Agregar más columnas a tabla
```html
<!-- En templates/modules/inventario.html -->
<!-- Agregar <th> en header de tabla -->
<tr>
    <th>Nueva Columna</th>
</tr>

<!-- Agregar dato en mostrarLotesFIFO() -->
<td>${lote.nuevo_campo}</td>
```

---

## 📊 Estructura de Datos API

```javascript
// Respuesta completa de /api/inventario/trazabilidad/resumen/{id}

{
  success: true,
  data: {
    stock_actual: 500,              // numero
    
    lotes_disponibles: [            // array de objetos
      {
        id: 1,                      // numero
        numero_lote: "LOTE-...",   // string
        cantidad_registrada: 150,   // numero
        cantidad_distribuida: 50,   // numero
        fecha_entrada: "2026-...",  // datetime string
        estado: "Disponible"        // string
      }
    ],
    
    entradas_recientes: [           // array de objetos
      {
        fecha_entrada: "2026-01-02", // date string
        numero_oc: "OC-001",        // string
        proveedor: "SUPPLIER",       // string
        cantidad: 150                // numero
      }
    ],
    
    salidas_recientes: [            // array de objetos
      {
        fecha: "2026-01-02",        // date string
        numero_requisicion: "REQ-001", // string
        usuario: "JUAN",            // string
        cantidad: 50,               // numero
        numero_lote: "LOTE-..."    // string
      }
    ]
  }
}
```

---

## 🔒 Seguridad

### Token JWT
```javascript
// Obtener token
const token = localStorage.getItem('token');

// Usar en fetch
fetch(url, {
  headers: {
    'Authorization': `Bearer ${token}`
  }
})
```

### Validaciones Frontend
```javascript
// Verificar que tenemos ID
if (!productoId) {
  console.error('No hay ID de producto');
  return;
}

// Verificar que API retornó success
if (!resultado.success) {
  console.error('API error:', resultado.message);
  return;
}
```

---

## ⚡ Optimizaciones Implementadas

### Carga Lazy
```javascript
// Los datos se cargan solo cuando se abre la pestaña
tabTrazabilidad.addEventListener('shown.bs.tab', () => {
  TrazabilidadFIFO.cargarTrazabilidad(productoId);
});
```
**Beneficio**: No consume recursos si el usuario no abre pestaña

### Formateo Local
```javascript
// Usa zona horaria del usuario
fecha.toLocaleDateString('es-MX', {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit'
})
```
**Beneficio**: Displays correctas en cualquier zona horaria

### Rendimiento
```javascript
// Máximo 5 entradas/salidas
entradas.slice(0, 5)
salidas.slice(0, 5)
```
**Beneficio**: No renderiza datos innecesarios

---

## 📋 Checklist de Desarrollo

Si quiere modificar FASE 2:

- [ ] Entender el flujo completo
- [ ] Revisar archivos involucrados
- [ ] Hacer cambios en rama feature
- [ ] Ejecutar tests: `pytest tests/ -v`
- [ ] Verificar en navegador (F12 → Console)
- [ ] Sin errores en consola
- [ ] Documentar cambios
- [ ] Crear PR
- [ ] Code review
- [ ] Merge a main

---

## 🚀 Próximas Mejoras (FASE 3+)

### Filtros
```javascript
// Agregar en Frontend Reportes
filtrar por fecha
filtrar por producto
filtrar por lote
filtrar por usuario
```

### Gráficos
```javascript
// Agregar usando Chart.js
Gráfico de tendencias
Gráfico de distribución
Gráfico de lotes
```

### Exportación
```javascript
// Agregar en Frontend Reportes
Exportar a Excel
Exportar a PDF
Enviar por email
```

---

## 📞 Soporte Rápido

| Pregunta | Respuesta |
|----------|-----------|
| ¿Dónde se cargan los datos? | `TrazabilidadFIFO.cargarTrazabilidad()` |
| ¿Qué API se usa? | `GET /api/inventario/trazabilidad/resumen/{id}` |
| ¿Cómo se renderiza? | `mostrarTrazabilidad()` distribuye a 4 métodos |
| ¿Dónde están los datos? | En `#trazBodyLotes`, `#trazBodyEntradas`, `#trazBodySalidas` |
| ¿Cómo debuggear? | F12 → Console, ver logs, ejecutar tests |

---

## 📚 Documentación Relacionada

- [FASE2_FRONTEND_INVENTARIO_COMPLETADO.md](FASE2_FRONTEND_INVENTARIO_COMPLETADO.md) - Doc completa
- [FASE2_INTERFAZ_VISUAL.md](FASE2_INTERFAZ_VISUAL.md) - Visualización
- [GUIA_RAPIDA_FASE2_TESTING.md](GUIA_RAPIDA_FASE2_TESTING.md) - Testing manual

---

**Generado**: Enero 6, 2026  
**Versión**: 1.0  
**Para**: Desarrolladores  
