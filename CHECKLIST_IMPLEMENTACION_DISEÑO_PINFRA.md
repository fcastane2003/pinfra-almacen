# ✅ CHECKLIST EJECUTABLE - IMPLEMENTACIÓN DISEÑO CORPORATIVO PINFRA

**Estado:** Listo para Implementar  
**Fecha:** 10 de enero de 2026  
**Estimación:** 10-15 horas de desarrollo  
**Prioridad:** 🔴 ALTA

---

## 📋 TAREAS INMEDIATAS (HOY - 1-2 horas)

### ✅ Tarea 1.1: Crear archivo CSS corporativo
```bash
# Acción: Copiar contenido de "pinfra-corporate.css" a:
# Ubicación: static/css/pinfra-corporate.css

# Validación:
- El archivo tiene 450+ líneas
- Define 13 variables de color
- Incluye componentes: header, table, card, button, pagination
- Responsive design incluido
```

**Persona responsable:** Frontend Developer  
**Tiempo:** 30 minutos  
**Dependencias:** Ninguna  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 1.2: Crear servicio de exportación corporativa
```bash
# Acción: Copiar contenido de "pinfra_corporate_export.py" a:
# Ubicación: src/services/pinfra_corporate_export.py

# Validación:
- El archivo tiene 400+ líneas
- Define clases: ColorsPINFRA, PINFRAPDFExporter, PINFRAExcelExporter
- Métodos de estilo para tablas, encabezados, KPIs
- Compatible con ReportLab y openpyxl
```

**Persona responsable:** Backend Developer  
**Tiempo:** 30 minutos  
**Dependencias:** Ninguna  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 1.3: Crear estructura de carpetas de imágenes
```bash
# Crear carpeta:
mkdir -p static/images

# Validación:
- Carpeta creada con permisos de lectura/escritura
- Estructura lista para logo y favicon
```

**Persona responsable:** DevOps / Backend Developer  
**Tiempo:** 5 minutos  
**Status:** ⏳ Pendiente

---

## 🎨 TAREAS DE DISEÑO (DÍA 2 - 2-3 horas)

### ✅ Tarea 2.1: Crear logo PINFRA
```bash
# Requisitos del logo:
- Tamaño: 200x200 píxeles
- Formato: PNG con transparencia
- Contenido: Logo PINFRA + nombre de empresa
- Colores: Usar paleta corporativa (azul #1a3a52, oro #d4a574)

# Ubicación:
static/images/logo.png

# Validación:
- Logo visible en navegador (prueba en reportes_mejorado_v2.html)
- Escala correcta en encabezado
- Apariencia profesional
```

**Persona responsable:** Diseñador Gráfico  
**Tiempo:** 1-2 horas (si diseño está disponible)  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 2.2: Crear favicon PINFRA
```bash
# Requisitos:
- Tamaño: 16x16, 32x32, 64x64
- Formato: ICO o PNG multiple
- Contenido: Versión pequeña del logo

# Ubicación:
static/favicon.ico

# Integración en base.html:
<link rel="icon" type="image/x-icon" href="{{ url_for('static', filename='favicon.ico') }}">

# Validación:
- Favicon visible en pestaña del navegador
```

**Persona responsable:** Diseñador Gráfico  
**Tiempo:** 30 minutos  
**Status:** ⏳ Pendiente

---

## 🌐 TAREAS DE FRONTEND (DÍA 2-3 - 3-4 horas)

### ✅ Tarea 3.1: Crear plantilla HTML mejorada
```bash
# Acción: Copiar contenido de "reportes_mejorado_v2.html" a:
# Ubicación: templates/modules/reportes_mejorado_v2.html

# Componentes incluidos:
- Encabezado con logo y nombre
- Subheader con fecha/usuario
- 4 secciones principales:
  1. Balance Financiero
  2. Requisiciones Entregadas
  3. Análisis PEPS/FIFO
  4. KPIs Avanzados
- Botones de descarga
- Footer corporativo

# Validación:
- HTML válido (sin errores de sintaxis)
- Cargar en navegador: http://localhost:5000/templates/modules/reportes_mejorado_v2.html
- Verificar responsividad (mobile, tablet, desktop)
```

**Persona responsable:** Frontend Developer  
**Tiempo:** 1.5-2 horas  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 3.2: Actualizar base.html con CSS corporativo
```html
<!-- Agregar al <head> de templates/base.html -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/pinfra-corporate.css') }}">
<link rel="icon" type="image/x-icon" href="{{ url_for('static', filename='favicon.ico') }}">

# Validación:
- CSS se carga sin errores (verificar en DevTools)
- Colores PINFRA aplicados en elementos
- Sin conflictos con otros CSS
```

**Persona responsable:** Frontend Developer  
**Tiempo:** 15 minutos  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 3.3: Crear página de reportes mejorada
```python
# En src/routes/reportes.py, agregar nueva ruta:

@reportes_bp.route('/reportes-premium', methods=['GET'])
def reportes_premium():
    """Página de reportes con diseño corporativo PINFRA"""
    return render_template('modules/reportes_mejorado_v2.html')

# Validación:
- Accesible en: http://localhost:5000/reportes-premium
- Carga todos los datos correctamente
- Botones de descarga funcionan
```

**Persona responsable:** Backend Developer  
**Tiempo:** 30 minutos  
**Status:** ⏳ Pendiente

---

## 🔧 TAREAS DE BACKEND (DÍA 3 - 3-4 horas)

### ✅ Tarea 4.1: Actualizar ExcelExportService con colores PINFRA
```python
# Archivo: src/services/excel_export_service.py

# Cambios requeridos:
1. Importar PINFRAExcelExporter
2. Reemplazar colores genéricos con colores PINFRA
3. Actualizar métodos de estilo:
   - aplicar_estilo_encabezado() → Usar colores PINFRA
   - aplicar_estilo_datos() → Usar paleta corporativa
4. Agregar método para encabezado con logo

# Antes (ACTUAL):
HEADER_COLOR = 'FF1F4E78'  # Azul genérico

# Después (PINFRA):
HEADER_COLOR = '1A3A52'     # Azul PINFRA navy
DATA_ALT_COLOR = 'ECF0F1'   # Gris claro PINFRA
ACCENT_COLOR = 'D4A574'     # Oro PINFRA

# Validación:
- Descargar Excel de cualquier reporte
- Verificar que encabezados tengan color azul PINFRA
- Filas alternas con gris claro
- Bordes en oro corporativo
```

**Persona responsable:** Backend Developer  
**Tiempo:** 1.5-2 horas  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 4.2: Crear servicio de PDF premium
```python
# Archivo: src/services/reportes_service.py (modificar método existente)

# Cambio necesario:
from src.services.pinfra_corporate_export import PINFRAPDFExporter

# Método ejemplo para Balance:
def generar_pdf_balance_premium(datos_balance, logo_path=None):
    """Genera PDF de balance con diseño PINFRA"""
    
    exporter = PINFRAPDFExporter(
        titulo="Reporte de Balance Financiero",
        subtitulo="Almacén PINFRA - Sistema de Gestión"
    )
    
    # Crear documento
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        topMargin=1*inch,
        bottomMargin=1*inch
    )
    
    # Elementos del documento
    elements = []
    
    # Agregar elementos con estilos corporativos
    # ...
    
    doc.build(elements)
    return buffer.getvalue()

# Validación:
- Descargar PDF de balance
- Verificar encabezado con logo PINFRA
- Colores corporativos aplicados
- Tabla con formato profesional
```

**Persona responsable:** Backend Developer  
**Tiempo:** 2 horas  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 4.3: Actualizar rutas de exportación
```python
# En src/routes/reportes.py, actualizar endpoints:

# ANTES: /descargar-pdf/balance
# DESPUÉS: /descargar-pdf/balance-premium

# Cambios:
1. Usar nuevo PINFRAPDFExporter
2. Incluir logo en ruta
3. Aplicar estilos corporativos
4. Retornar PDF con mime-type correcto

# Validación:
- Todos los endpoints de descarga funcionan
- PDFs se abren sin errores
- Excel con colores PINFRA
- Logo visible en exportaciones
```

**Persona responsable:** Backend Developer  
**Tiempo:** 1.5 horas  
**Status:** ⏳ Pendiente

---

## 🧪 TAREAS DE TESTING (DÍA 4 - 2-3 horas)

### ✅ Tarea 5.1: Test funcional - Cargar reportes
```python
# Archivo: tests/test_reportes_pinfra.py

test_cases = [
    ("GET", "/reportes-premium", 200),
    ("GET", "/api/reportes/balance-financiero", 200),
    ("GET", "/api/reportes/requisiciones-desglosadas", 200),
    ("GET", "/api/reportes/analisis-peps-fifo", 200),
    ("GET", "/api/reportes/kpis-avanzados", 200),
]

for method, endpoint, expected_status in test_cases:
    response = client.get(endpoint)
    assert response.status_code == expected_status

print("✅ Todos los endpoints funcionales")

# Persona responsable: QA / Backend Developer
# Tiempo: 30 minutos
```

**Status:** ⏳ Pendiente

---

### ✅ Tarea 5.2: Test visual - Responsividad
```javascript
// Test en navegador (Chrome DevTools)

// 1. Desktop (1920x1080)
// - Tabla visible completa
// - Logo centrado
// - Buttons alineados

// 2. Tablet (768x1024)
// - Elementos redimensionan
// - Tabla scrolleable
// - Logo ajusta tamaño

// 3. Mobile (375x667)
// - Interfaz usable
// - Tabla responsiva
// - Botones apilados

// Validación: ✅ Si se ve bien en los 3 tamaños
```

**Persona responsable:** QA  
**Tiempo:** 30 minutos  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 5.3: Test de exportación - PDF/Excel
```python
# Pruebas de descarga

test_exports = [
    ("/api/reportes/exportar-balance-pdf", "pdf"),
    ("/api/reportes/exportar-balance-excel", "xlsx"),
    ("/api/reportes/descargar-pdf/analisis-peps-fifo", "pdf"),
]

for endpoint, file_type in test_exports:
    response = client.get(endpoint)
    
    # Verificar MIME type correcto
    if file_type == "pdf":
        assert response.content_type == "application/pdf"
    elif file_type == "xlsx":
        assert response.content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    
    # Verificar que no está vacío
    assert len(response.data) > 1000

print("✅ Todas las exportaciones válidas")
```

**Persona responsable:** QA / Backend Developer  
**Tiempo:** 45 minutos  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 5.4: Test de colores PINFRA
```python
# Verificar que colores corporativos se aplicaron

# En Excel
from openpyxl import load_workbook
wb = load_workbook('reporte.xlsx')
ws = wb.active

# Verificar color de encabezado
header_fill = ws['A1'].fill
assert header_fill.start_color.index == '1A3A52'  # Navy PINFRA

print("✅ Colores PINFRA aplicados correctamente")
```

**Persona responsable:** QA  
**Tiempo:** 30 minutos  
**Status:** ⏳ Pendiente

---

## 📚 TAREAS DE DOCUMENTACIÓN (DÍA 5 - 1-2 horas)

### ✅ Tarea 6.1: Crear guía de uso
```markdown
# Guía de Uso - Reportes Premium PINFRA

## Acceso
- URL: http://localhost:5000/reportes-premium
- Autenticación: JWT requerido
- Permisos: reportes_view

## Secciones disponibles

### 1. Balance Financiero
- Muestra entradas (facturas) y salidas (requisiciones)
- Período: Configurable
- Exportación: PDF, Excel

### 2. Requisiciones Entregadas
- Lista completa de requisiciones
- Filtrable por fecha, solicitante
- Paginación: 20 por página

### 3. Análisis PEPS/FIFO
- Rotación de inventario
- Días de cobertura
- Clasificación de eficiencia

### 4. KPIs Avanzados
- Valor total de inventario
- Stock crítico
- Precisión de inventario
- Tasa de cumplimiento

## Descargas Disponibles
- Balance PDF: Reporte completo en PDF
- Balance Excel: Datos detallados en Excel
- PEPS/FIFO PDF: Análisis de rotación
- PEPS/FIFO Excel: Datos de eficiencia

## Características de Diseño
- Colores corporativos PINFRA
- Logo en encabezado
- Responsive para todos los dispositivos
- Imprimible directamente
```

**Persona responsable:** Technical Writer  
**Tiempo:** 45 minutos  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 6.2: Documentación de estilos CSS
```markdown
# Referencia de Estilos CSS - PINFRA

## Paleta de Colores

| Nombre | Código | Uso |
|--------|--------|-----|
| Navy | #1a3a52 | Encabezados, texto principal |
| Blue | #2980b9 | Botones, subheader |
| Sky | #3498db | Información, alertas |
| Gold | #d4a574 | Acentos, bordes |
| Teal | #16a085 | Datos positivos |
| Success | #27ae60 | Operaciones exitosas |
| Warning | #f39c12 | Precauciones |
| Danger | #e74c3c | Errores, alertas críticas |

## Clases Principales

### Header
- `.pinfra-header`: Encabezado principal
- `.pinfra-header-logo`: Logo container
- `.pinfra-header-title`: Título y subtítulo

### Tablas
- `.pinfra-table`: Tabla principal
- `.pinfra-table thead`: Encabezado de tabla
- `.currency`: Celdas con moneda (alineación derecha)

### Tarjetas
- `.pinfra-card`: Tarjeta general
- `.pinfra-card.success/danger/warning`: Variantes

### Botones
- `.pinfra-btn`: Botón base
- `.pinfra-btn-primary`: Botón principal
- `.pinfra-btn-secondary`: Botón secundario
- `.pinfra-btn-success/danger`: Variantes de color

## Utilidades

- `.pinfra-text-center`: Centrar texto
- `.pinfra-text-bold`: Texto bold
- `.pinfra-mt-1/2`: Margen superior
- `.pinfra-mb-1/2`: Margen inferior
- `.pinfra-p-1/2`: Padding
```

**Persona responsable:** Technical Writer  
**Tiempo:** 30 minutos  
**Status:** ⏳ Pendiente

---

### ✅ Tarea 6.3: Capacitación de usuarios
```
## Sesión de Capacitación

**Duración:** 30 minutos  
**Participantes:** Equipo de Reportes, Usuarios finales  
**Formato:** Demostración en vivo

### Agenda

1. Introducción (5 min)
   - Objetivo: Nuevos reportes con diseño corporativo
   - Beneficios: Presentación profesional, mejor visualización

2. Demostración (15 min)
   - Acceso a reportes premium
   - Visualización de datos
   - Descargar PDF/Excel
   - Características de diseño PINFRA

3. Práctica (8 min)
   - Usuarios exploran reportes
   - Realizan descargas
   - Hacen preguntas

4. Cierre (2 min)
   - Preguntas finales
   - Contacto para soporte
```

**Persona responsable:** Product Manager / Training  
**Tiempo:** 1 hora (30 min demo + 30 min práctica)  
**Status:** ⏳ Pendiente

---

## 📊 MATRIX DE RESPONSABILIDADES

| Tarea | Responsable | Dependencias | Tiempo | Status |
|-------|-------------|--------------|--------|--------|
| 1.1 - CSS | Frontend Dev | - | 30 min | ⏳ |
| 1.2 - Export Service | Backend Dev | - | 30 min | ⏳ |
| 1.3 - Carpetas | DevOps | - | 5 min | ⏳ |
| 2.1 - Logo | Designer | - | 1-2 h | ⏳ |
| 2.2 - Favicon | Designer | 2.1 | 30 min | ⏳ |
| 3.1 - HTML Template | Frontend Dev | 1.1 | 1.5-2 h | ⏳ |
| 3.2 - base.html | Frontend Dev | 1.1 | 15 min | ⏳ |
| 3.3 - Nueva ruta | Backend Dev | 3.1 | 30 min | ⏳ |
| 4.1 - Excel Update | Backend Dev | 1.2 | 1.5-2 h | ⏳ |
| 4.2 - PDF Service | Backend Dev | 1.2 | 2 h | ⏳ |
| 4.3 - API Routes | Backend Dev | 4.2 | 1.5 h | ⏳ |
| 5.1 - Test Funcional | QA | 3.3, 4.3 | 30 min | ⏳ |
| 5.2 - Test Visual | QA | 3.1 | 30 min | ⏳ |
| 5.3 - Test Export | QA | 4.3 | 45 min | ⏳ |
| 5.4 - Test Color | QA | 4.1 | 30 min | ⏳ |
| 6.1 - Guía Uso | Writer | 3.1 | 45 min | ⏳ |
| 6.2 - CSS Docs | Writer | 1.1 | 30 min | ⏳ |
| 6.3 - Capacitación | Training | 5.4 | 1 h | ⏳ |

---

## 📈 CRONOGRAMA

```
DÍA 1 (Hoy)
├─ Tarea 1.1 ✓ CSS (30 min)
├─ Tarea 1.2 ✓ Export Service (30 min)
└─ Tarea 1.3 ✓ Carpetas (5 min)

DÍA 2
├─ Tarea 2.1 ✓ Logo (1-2 h)
├─ Tarea 2.2 ✓ Favicon (30 min)
├─ Tarea 3.1 ✓ HTML Template (1.5-2 h)
└─ Tarea 3.2 ✓ base.html (15 min)

DÍA 3
├─ Tarea 3.3 ✓ Nueva ruta (30 min)
├─ Tarea 4.1 ✓ Excel Update (1.5-2 h)
├─ Tarea 4.2 ✓ PDF Service (2 h)
└─ Tarea 4.3 ✓ API Routes (1.5 h)

DÍA 4
├─ Tarea 5.1 ✓ Test Funcional (30 min)
├─ Tarea 5.2 ✓ Test Visual (30 min)
├─ Tarea 5.3 ✓ Test Export (45 min)
└─ Tarea 5.4 ✓ Test Color (30 min)

DÍA 5
├─ Tarea 6.1 ✓ Guía Uso (45 min)
├─ Tarea 6.2 ✓ CSS Docs (30 min)
└─ Tarea 6.3 ✓ Capacitación (1 h)
```

**Total Tiempo:** 10-16 horas de desarrollo

---

## ✨ RESULTADO FINAL

### ✅ Antes de implementar
- Reportes con diseño genérico
- Colores no corporativos
- Sin logo PINFRA
- Apariencia poco profesional

### ✅ Después de implementar
- 🎨 Diseño corporativo PINFRA
- 🎯 Paleta de colores profesional
- 🏢 Logo en todos los reportes
- 📊 Presentación premium
- 📱 Responsive en todos los dispositivos
- 💾 PDF y Excel con estilo
- 📈 Mayor confianza en datos

---

**Documento Finalizado:** 10 de enero de 2026  
**Próximas Acciones:** Comenzar con Tarea 1.1  
**Contacto:** Team Lead - Proyecto PINFRA

