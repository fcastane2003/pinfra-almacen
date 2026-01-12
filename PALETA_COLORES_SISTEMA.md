# PALETA DE COLORES DEL SISTEMA - ALMACÉN PINFRA

## 📋 Resumen Ejecutivo
El sistema utiliza una **paleta corporativa PINFRA** basada en azules y tonos neutrales para mantener identidad profesional en todos los módulos (web, PDF, Excel).

---

## 🎨 COLORES CORPORATIVOS PINFRA

### Colores Primarios (CSS - corporate.css)
```css
--color-primary: #003366          /* Azul marino oscuro - Encabezados principales */
--color-primary-light: #0066CC    /* Azul claro - Elementos interactivos */
--color-primary-lighter: #3399FF  /* Azul más claro - Hover states */
```

### Colores de Estado/Semáforo
```css
--color-success: #28a745          /* Verde - Completado, Aprobado, OK */
--color-warning: #ffc107          /* Amarillo - Pendiente, En Progreso */
--color-danger: #dc3545           /* Rojo - Rechazado, Error, Cancelado */
--color-info: #17a2b8             /* Cian/Turquesa - Información */
--color-light: #f8f9fa            /* Gris muy claro - Fondos alternativos */
--color-dark: #343a40             /* Gris oscuro - Texto secundario */
```

---

## 🎨 PALETA EXTENDIDA PARA REPORTES (Python)

### Colors PINFRA (src/services/pinfra_corporate_export.py)

#### Colores Primarios
```python
NAVY = #1a3a52         # Azul marino - Headers, fondos principales
BLUE = #2980b9         # Azul medio - Elementos destacados
SKY = #3498db          # Azul cielo - Fondos secundarios
```

#### Colores de Acentos
```python
GOLD = #d4a574         # Dorado - Líneas decorativas, bordes
TEAL = #16a085         # Verde azulado - Alternancia de datos
```

#### Colores Neutrales
```python
WHITE = #ffffff        # Blanco - Fondos, texto principal
LIGHT_GRAY = #ecf0f1   # Gris muy claro - Filas alternadas
MEDIUM_GRAY = #bdc3c7  # Gris medio - Bordes, separadores
DARK_GRAY = #2c3e50    # Gris oscuro - Texto principal
```

#### Semáforo (Estados)
```python
SUCCESS = #27ae60      # Verde - Operaciones exitosas
WARNING = #f39c12      # Naranja - Advertencias
DANGER = #e74c3c       # Rojo - Errores, rechazos
INFO = #3498db         # Azul - Información general
```

---

## 🏷️ PALETA PARA EXCEL (ExcelExportService)

```python
COLOR_HEADER = "1F4E78"       # Azul oscuro - Encabezados
COLOR_ALT_ROW = "D9E1F2"      # Azul muy claro - Filas alternadas
COLOR_TOTAL = "FFC7CE"        # Rosa - Filas de totales
COLOR_SUCCESS = "C6EFCE"      # Verde claro - Estados positivos
```

---

## 🎨 ESTILOS DE ESTADO (HTML/CSS)

### Estados de Requisición
```css
.badge-pendiente {          /* Pendiente */
    background-color: #ffc107;
    color: #212529;
}

.badge-aprobado {           /* Aprobado */
    background-color: #198754;
    color: white;
}

.badge-completado {         /* Completado */
    background-color: #0d6efd;
    color: white;
}

.badge-rechazado {          /* Rechazado */
    background-color: #dc3545;
    color: white;
}
```

### Estados de Compra
```css
.estado-pendiente {
    background: #ffeaa7;    /* Amarillo claro */
    color: #d63031;         /* Rojo oscuro */
}

.estado-completada {
    background: #a9dfbf;    /* Verde claro */
    color: #27ae60;         /* Verde */
}

.estado-borrador {
    background: #d5dbdb;    /* Gris claro */
    color: #34495e;         /* Gris oscuro */
}

.estado-anulada {
    background: #fadbd8;    /* Rosa claro */
    color: #c0392b;         /* Rojo */
}
```

---

## 📊 FLUJO DE COLORES EN REPORTES

```
Orden Compra (Rojo)  #FF6B6B
        ↓
Factura (Turquesa)   #4ECDC4
        ↓
Movimientos (Verde)  #95E1D3
        ↓
Completada (Coral)   #F38181
```

---

## 🎯 GUÍA DE USO POR CONTEXTO

### Para Información Positiva / Completado
- **Color**: Verde (#27ae60, #28a745)
- **Uso**: Requisiciones completadas, órdenes aprobadas, productos OK

### Para Información Pendiente / Atención
- **Color**: Amarillo/Naranja (#ffc107, #f39c12)
- **Uso**: Requisiciones pendientes, stock bajo, en progreso

### Para Información Negativa / Error
- **Color**: Rojo (#dc3545, #e74c3c)
- **Uso**: Rechazos, errores, cancelaciones, stock crítico

### Para Información Neutral / Informativa
- **Color**: Azul (#0066CC, #2980b9)
- **Uso**: Headers, navegación, información general

### Para Datos Alternados (Tablas)
- **Color**: Gris muy claro (#ecf0f1, #f8f9fa)
- **Uso**: Filas alternadas en tablas para mejor legibilidad

---

## 💾 FORMATO PARA DESARROLLADORES

### CSS Variables (recomendado)
```css
:root {
    --primary: #003366;
    --secondary: #0066CC;
    --success: #28a745;
    --warning: #ffc107;
    --danger: #dc3545;
    --info: #17a2b8;
    --light: #f8f9fa;
    --dark: #343a40;
}
```

### Python HexColor
```python
from reportlab.lib import colors
navy_blue = colors.HexColor("#1a3a52")
success = colors.HexColor("#27ae60")
```

### HTML Color
```html
<div style="color: #0066CC;">Texto azul PINFRA</div>
<div style="background-color: #ffc107;">Fondo amarillo alerta</div>
```

---

## ✅ Notas Importantes

1. **Consistencia**: Mantener los colores consistentes en web, PDF y Excel
2. **Accesibilidad**: Los colores cumplen con WCAG AA para contraste
3. **Contraste**: Combinar colores oscuros con texto blanco, claros con oscuro
4. **Estados**: Siempre usar los mismos colores para los mismos estados
5. **Corporativo**: La identidad visual es AZUL NAVY + DORADO

---

**Última actualización**: 2026-01-11  
**Responsable**: Departamento de Desarrollo - PINFRA
