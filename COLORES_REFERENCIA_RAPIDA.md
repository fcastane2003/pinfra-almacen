# REFERENCIA RÁPIDA - CÓDIGOS DE COLOR

## 🎨 Tabla de Colores PINFRA

| Uso | Código HEX | RGB | CSS Variable | Descripción |
|-----|-----------|-----|--------------|-------------|
| **PRIMARIOS** |
| Azul Marino (Headers) | #003366 | 0, 51, 102 | --color-primary | Encabezados principales, fondos |
| Azul Claro (Links) | #0066CC | 0, 102, 204 | --color-primary-light | Enlaces, botones activos |
| Azul Cielo | #3399FF | 51, 153, 255 | --color-primary-lighter | Hover, efectos hover |
| Azul Marino Oscuro (PDF) | #1a3a52 | 26, 58, 82 | NAVY | Headers PDF/Excel |
| **ESTADOS** |
| ✅ Exitoso/OK | #27ae60 | 39, 174, 96 | --color-success | Completado, aprobado |
| ⚠️ Pendiente/Atención | #ffc107 | 255, 193, 7 | --color-warning | En progreso, alerta |
| ❌ Error/Rechazado | #dc3545 | 220, 53, 69 | --color-danger | Rechazado, error |
| ℹ️ Información | #17a2b8 | 23, 162, 184 | --color-info | Info, turquesa |
| **ACENTOS** |
| Dorado (Líneas) | #d4a574 | 212, 165, 116 | GOLD | Decoración, bordes |
| Verde Azulado | #16a085 | 22, 160, 133 | TEAL | Alternancia datos |
| **NEUTRALES** |
| Blanco | #ffffff | 255, 255, 255 | WHITE | Fondos, texto |
| Gris Muy Claro | #ecf0f1 | 236, 240, 241 | --color-light | Filas alternadas |
| Gris Claro | #f8f9fa | 248, 249, 250 | Fondos alternativos |
| Gris Medio | #bdc3c7 | 189, 195, 199 | MEDIUM_GRAY | Bordes |
| Gris Oscuro | #2c3e50 | 44, 62, 80 | --color-dark / DARK_GRAY | Texto |

---

## 🎯 Matriz de Uso por Módulo

### Web (HTML/CSS/Bootstrap)
```
Encabezados         → #003366 (primary)
Botones OK          → #28a745 (success)
Botones Acción      → #0066CC (primary-light)
Botones Peligro     → #dc3545 (danger)
Alertas Pendiente   → #ffc107 (warning)
Filas Alternadas    → #f8f9fa (light)
Bordes/Separadores  → #bdc3c7 (medium-gray)
```

### PDF (ReportLab)
```
Headers             → #1a3a52 (NAVY)
Líneas Doradas      → #d4a574 (GOLD)
Fondos Claros       → #ecf0f1 (LIGHT_GRAY)
Texto Principal     → #2c3e50 (DARK_GRAY)
Éxito               → #27ae60 (SUCCESS)
Alerta              → #f39c12 (WARNING)
Error               → #e74c3c (DANGER)
```

### Excel (OpenPyXL)
```
Encabezados         → 1F4E78 (Azul oscuro)
Filas Alternadas    → D9E1F2 (Azul muy claro)
Totales             → FFC7CE (Rosa)
Estados Positivos   → C6EFCE (Verde claro)
```

---

## 📋 Mapeo de Estados → Colores

### Requisiciones
| Estado | Color | Código |
|--------|-------|--------|
| Pendiente | Amarillo | #ffc107 |
| Aprobada | Verde | #198754 |
| Completada | Azul | #0d6efd |
| Rechazada | Gris | #6c757d |

### Compras / Órdenes
| Estado | Color | Código |
|--------|-------|--------|
| Borrador | Gris | #d5dbdb |
| Pendiente | Amarillo | #ffeaa7 |
| Completada | Verde | #a9dfbf |
| Anulada | Rosa | #fadbd8 |

### Inventario
| Condición | Color | Código |
|-----------|-------|--------|
| Stock OK | Verde | #27ae60 |
| Stock Bajo | Amarillo | #f39c12 |
| Sin Stock | Rojo | #dc3545 |

---

## 🎨 Combinaciones Recomendadas

### Fondos Oscuros
- Fondo: #003366 (Navy) + Texto: #ffffff (White)
- Fondo: #1a3a52 (Navy oscuro) + Texto: #ffffff (White)

### Fondos Claros
- Fondo: #f8f9fa (Light) + Texto: #2c3e50 (Dark Gray)
- Fondo: #ecf0f1 (Light Gray) + Texto: #2c3e50 (Dark Gray)

### Alertas
- Éxito: Fondo #d4edda + Texto #155724
- Alerta: Fondo #fff3cd + Texto #856404
- Error: Fondo #f8d7da + Texto #721c24

---

## 💡 Snippets Útiles

### CSS
```css
/* Clase rápida para success */
.text-success { color: #27ae60; }

/* Botón primario */
.btn-primary { background-color: #0066CC; }

/* Alerta */
.alert-warning { background-color: #ffc107; color: #212529; }
```

### HTML
```html
<!-- Badge estado -->
<span class="badge" style="background-color: #27ae60;">Completado</span>

<!-- Card header -->
<div style="background-color: #003366; color: white; padding: 15px;">
    Título Módulo
</div>
```

### Python
```python
# PDF
from reportlab.lib import colors
header_color = colors.HexColor("#1a3a52")
success_color = colors.HexColor("#27ae60")

# Excel
from openpyxl.styles import PatternFill
fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
```

---

## ✨ Regla de Oro

> **Usa azul (#0066CC o #003366) para acciones principales**  
> **Usa verde (#27ae60) para éxito/aprobado**  
> **Usa amarillo (#ffc107) para pendiente/atención**  
> **Usa rojo (#dc3545) para error/rechazado**

---

*Documento de referencia rápida - Actualizado: 2026-01-11*
