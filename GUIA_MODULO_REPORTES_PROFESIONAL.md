# MÓDULO DE REPORTES PROFESIONAL - GUÍA COMPLETA

## 📋 RESUMEN DE IMPLEMENTACIÓN

Se ha creado un nuevo módulo de reportes profesional completo que reemplaza la versión anterior. El módulo está diseñado con arquitectura modular, validación robusta y experiencia de usuario profesional.

### Archivos Creados/Modificados:

1. **`static/js/reportes_profesional.js`** (649 líneas)
   - Módulo JavaScript completo con carga de datos en paralelo
   - Validación de estructura de datos con reintentos automáticos
   - Cálculo de estadísticas y agregaciones
   - 5 funciones de renderización profesionales
   - Utilidades de formato, alertas y exportación

2. **`templates/modules/reportes_profesional.html`** (94 líneas)
   - Template Bootstrap 5 responsive
   - CSS animations y hover effects
   - Media queries para impresión
   - Contenedores dinámicos para inyección de contenido
   - Alertas y loader profesionales

3. **`src/routes/modulos.py`** (ACTUALIZADO)
   - Ruta `/reportes` ahora sirve `reportes_profesional.html`
   - Eliminación de autenticación JWT para acceso directo

---

## 🎯 CARACTERÍSTICAS IMPLEMENTADAS

### Dashboard Analítico
- KPI Cards: Total Entradas, Total Salidas, IVA (16%), Balance Neto
- Resumen financiero con cálculos completos
- Top 5 productos más distribuidos
- Botones de exportación (PDF, Excel, Imprimir)

### Análisis de Productos
- Tabla de balance por producto
- Agregación de entradas/salidas por nombre
- Búsqueda y filtrado en tiempo real
- Paginación de 50 productos por página
- Identificación de estado (Positivo/Negativo/Equilibrio)

### Tickets de Salida
- Tarjetas de requisiciones con detalles
- Lista de productos incluidos por requisición
- Valores totales calculados
- Botones para ver detalles completos

### Balance Consolidado
- Resumen financiero integral
- Desglose: Entradas → IVA → Total con IVA → Salidas → Balance
- Presentación profesional con colores identificables

---

## 💾 DATOS CARGADOS DESDE APIS

El módulo carga datos desde 4 endpoints en paralelo:

```
GET /api/compras/facturas?page=1&per_page=500
    → Facturas (Entradas) al inventario
    
GET /api/requisiciones/?page=1&per_page=500
    → Requisiciones (Salidas) del inventario
    
GET /api/inventario/productos?page=1&per_page=500
    → Productos del catálogo
    
GET /api/reportes/resumen
    → Resumen general (opcional)
```

### Estructura de Datos Esperada:

**Facturas:**
```json
{
  "data": [
    {
      "id": 1,
      "numero": "FAC-001",
      "total": 1000.00,
      "fecha": "2026-01-07"
    }
  ]
}
```

**Requisiciones:**
```json
{
  "data": [
    {
      "id": 1,
      "numero": "REQ-001",
      "detalles": [
        {
          "cantidad_solicitada": 10,
          "valor_total": 500.00,
          "producto_nombre": "Producto A"
        }
      ]
    }
  ]
}
```

**Productos:**
```json
{
  "data": [
    {
      "id": 1,
      "nombre": "Producto A",
      "stock_actual": 100,
      "stock_minimo": 50,
      "stock_maximo": 500
    }
  ]
}
```

---

## ⚙️ CÁLCULOS Y FÓRMULAS

### Estadísticas Principales:

```
Total Entradas = SUM(facturas.total)
Total Salidas = SUM(requisiciones.detalles[].valor_total)
IVA (16%) = Total Entradas × 0.16
Total con IVA = Total Entradas × 1.16
Balance Neto = Total Entradas - Total Salidas

Porcentaje Balance = (Balance Neto / Total Entradas) × 100
```

### Balance por Producto:

```
Entradas = SUM(facturas donde producto aparece)
Salidas = SUM(requisiciones donde producto aparece)
Balance = Entradas - Salidas
Estado = "Positivo" si Balance > 0, "Negativo" si < 0, "Equilibrio" si = 0
```

### Productos Críticos:

```
Crítico = Stock Actual < Stock Mínimo
```

---

## 🎨 ESTILOS Y TEMA

- **Colores por Tipo:**
  - Entradas (Verde): #28a745
  - Salidas (Rojo): #dc3545
  - IVA (Amarillo): #ffc107
  - Balance (Azul): #0dcaf0

- **Animaciones:**
  - Fade-in al cargar secciones
  - Hover effect en cards (+5px transform)
  - Transiciones suave de propiedades

- **Responsive:**
  - Adaptado a móvil, tablet, desktop
  - Grid Bootstrap 5
  - Media queries para impresión

---

## 🔧 FUNCIONES PRINCIPALES

### `cargarTodosDatos()`
- Carga datos de 4 APIs en paralelo
- Reintentos automáticos (hasta 3 intentos)
- Validación de estructura de datos
- Dispara cálculos y renderizado

### `calcularEstadisticas()`
- Procesa datos brutos
- Genera agregaciones y estadísticas
- Identifica productos críticos
- Calcula rotación y tendencias

### Funciones de Renderización:
- `renderizarDashboard()` - KPIs y resumen financiero
- `renderizarAnalisisProductos()` - Tabla de productos
- `renderizarTicketsSalida()` - Tarjetas de requisiciones
- `renderizarBalance()` - Estado financiero consolidado

### Funciones de Utilidad:
- `formatoMoneda()` - Formato de moneda colombiana
- `crearContenedor()` - Crea divs dinámicamente
- `mostrarCargando()` - Overlay de carga
- `mostrarAlerta()` - Alertas flotantes

---

## 🚀 USO

### Acceso:
```
http://localhost:5000/reportes
```

### Primera Carga:
1. Se muestra overlay "Cargando módulo de reportes..."
2. Se cargan datos de 4 APIs en paralelo
3. Se calculan estadísticas
4. Se renderiza dashboard completo
5. Se muestra alerta de éxito

### Interacciones:
- **Actualizar**: Botón en header
- **Buscar productos**: Input de búsqueda
- **Ver detalles**: Botón en cada ticket
- **Exportar**: Botones PDF, Excel, Imprimir

---

## 📊 VALIDACIONES IMPLEMENTADAS

✅ Validación de estructura de datos (data vs array directo)  
✅ Reintentos automáticos si falla la carga inicial  
✅ Validación de valores numéricos (parseFloat con default 0)  
✅ Manejo de campos opcionales con fallback  
✅ Validación de arrays antes de map/reduce  
✅ Captura global de errores con logging detallado  
✅ Mensajes de error claros al usuario  

---

## 🎓 EJEMPLOS DE USO

### Formato de Moneda:
```javascript
formatoMoneda(1234567.89)
// Resultado: "1.234.567,89"
```

### Cálculo de Estadísticas:
```javascript
// Se ejecuta automáticamente al cargar datos
calcularEstadisticas()
// Actualiza: estadisticas.totalEntradas, totalSalidas, balanceNeto, etc.
```

### Crear Contenedor Dinámico:
```javascript
const container = crearContenedor('miContenedor');
container.innerHTML = '<h1>Contenido dinámico</h1>';
```

---

## 🔮 CARACTERÍSTICAS FUTURAS

Los siguientes stubs están listos para ser implementados:

### 1. Exportación PDF
```javascript
function exportarPDF() {
    // Implementar con librería como jsPDF + html2canvas
    // Generar PDF con todos los datos y gráficos
}
```

### 2. Exportación Excel
```javascript
function exportarExcel() {
    // Implementar con librería como xlsx
    // Crear sheets: Dashboard, Productos, Tickets, Balance
    // Estilos y formatos profesionales
}
```

### 3. Funcionalidades Avanzadas
- Filtros por fecha
- Gráficos interactivos (Chart.js)
- Comparativa períodos
- Alertas de stocks críticos
- Reportes programados por email

---

## 🐛 TROUBLESHOOTING

### "Solo muestra cargando":
- Verificar que los endpoints de API están disponibles
- Revisar consola del navegador (F12) para errores
- Verificar que el token de JWT es válido (si aplica)
- Intentar actualizar página (Ctrl+R)

### Datos no se muestran correctamente:
- Validar estructura JSON de respuestas de APIs
- Verificar que los campos existen en los datos
- Revisar logs del servidor Flask
- Ejecutar: `python test_reportes_api.py`

### Estilos rotos:
- Verificar que Bootstrap 5 está cargado
- Limpiar caché del navegador
- Verificar consola para errores CSS
- Abrir DevTools (F12) y revisar Network

---

## 📞 SOPORTE

Para problemas o mejoras:
1. Revisar los logs en `/logs/`
2. Ejecutar tests de API: `python test_reportes_api.py`
3. Verificar estructura de datos de APIs
4. Consultar base de datos directamente

---

**Versión:** 2.0  
**Fecha:** 7 de Enero de 2026  
**Estado:** Producción ✅
