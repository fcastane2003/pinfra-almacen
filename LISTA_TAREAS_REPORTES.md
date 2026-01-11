# 🚀 LISTA DE TAREAS - MÓDULO DE REPORTES

**Proyecto:** Almacén PINFRA v2.0  
**Módulo:** REPORTES  
**Prioridad:** ALTA  
**Fecha:** 08 Enero 2026

---

## ÍNDICE RÁPIDO

### Fase 1: Validación de Datos (Semana 1)
- [ ] 1.1 - Validar Stock vs FIFO
- [ ] 1.2 - Validar Costo Promedio
- [ ] 1.3 - Validar Balance Financiero
- [ ] 1.4 - Auditoría Completa de Integridad

### Fase 2: Branding PREMIUM (Semana 2)
- [ ] 2.1 - Definir Colores Institucionales
- [ ] 2.2 - Procesar Logo PINFRA
- [ ] 2.3 - Mejorar PDF Generator
- [ ] 2.4 - Mejorar Excel Generator
- [ ] 2.5 - Crear Plantillas HTML PREMIUM

### Fase 3: Exportación PDF/Excel (Semana 3)
- [ ] 3.1 - Testear PDF Inventario
- [ ] 3.2 - Testear Excel Inventario
- [ ] 3.3 - Testear PDF Balance
- [ ] 3.4 - Testear Excel Balance
- [ ] 3.5 - Testear PDF FIFO
- [ ] 3.6 - Testear Exportaciones Avanzadas

### Fase 4: Validación de Datos en APIs (Semana 3)
- [ ] 4.1 - Validar /resumen
- [ ] 4.2 - Validar /bajo-stock
- [ ] 4.3 - Validar /balance-financiero
- [ ] 4.4 - Validar /analisis-peps-fifo
- [ ] 4.5 - Validar /kpis-avanzados

### Fase 5: Optimización de Layout (Semana 4)
- [ ] 5.1 - Ajustar Columnas PDF
- [ ] 5.2 - Ajustar Columnas Excel
- [ ] 5.3 - Mejorar Espaciado HTML
- [ ] 5.4 - Crear Estilos PREMIUM

### Fase 6: Documentación y Testing (Semana 4)
- [ ] 6.1 - Guía para Usuarios
- [ ] 6.2 - Guía para Desarrolladores
- [ ] 6.3 - Plan de Testing
- [ ] 6.4 - Crear Test Data

---

## FASE 1: VALIDACIÓN DE DATOS

### TAREA 1.1 - Validar Stock vs FIFO ⭐ CRÍTICO

**Objetivo:** Confirmar que el stock actual = suma de lotes FIFO  
**Prioridad:** 🔴 MÁXIMA  
**Estimación:** 2 horas  

**Contexto:**
- Actualmente hay 25,999 unidades en BD
- Se crearon 61 lotes FIFO correctos
- Necesitamos confirmar que coinciden exactamente

**Subtareas:**
```
1.1.1 - Crear script de validación
        Archivo: audit_fifo_validation.py
        Código:
          - SELECT SUM(stock_actual) FROM Producto
          - SELECT SUM(cantidad_disponible) FROM TrazabilidadLotesFifo
          - Comparar diferencia
          - Identificar discrepancias por producto

1.1.2 - Ejecutar validación
        Comando: python audit_fifo_validation.py
        Registrar resultados

1.1.3 - Analizar discrepancias
        Si diferencia > 0:
          - Identificar cuáles productos tienen discrepancia
          - Verificar si es problema de lotes o stock
          - Documentar

1.1.4 - Generar reporte
        Archivo: REPORTE_VALIDACION_FIFO.txt
        Incluir:
          - Total teórico vs real
          - Productos con discrepancia
          - Análisis de desviaciones
          - Recomendaciones
```

**Archivos Involucrados:**
- `src/models/inventario.py` - Modelo Producto
- `src/models/trazabilidad_fifo.py` - Modelo TrazabilidadLotesFifo
- `src/routes/reportes.py` - Endpoint /analisis-peps-fifo

**Validaciones a Realizar:**
- ✅ SUM(stock_actual) = SUM(cantidad_disponible)
- ✅ No hay productos con stock negativo
- ✅ No hay lotes con cantidad_disponible > cantidad_inicial
- ✅ Todas las distribuciones están registradas

**Criterios de Aceptación:**
- ✅ Discrepancia = 0 (o < 1 unidad por redondeo)
- ✅ Reporte generado y documentado
- ✅ Si hay problemas, plan de corrección identificado

**Owner:** Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 1.2 - Validar Costo Promedio

**Objetivo:** Verificar que costo_promedio se actualiza desde facturas  
**Prioridad:** 🟠 ALTA  
**Estimación:** 1.5 horas  

**Contexto:**
- El sistema usa `costo_promedio` para calcular valor del inventario
- Si no se actualiza correctamente, todos los reportes financieros son incorrectos
- Fórmula esperada: (suma de costo facturas) / (cantidad total recibida)

**Subtareas:**
```
1.2.1 - Analizar lógica de actualización
        Archivo: src/routes/compras.py
        Buscar: "costo_promedio"
        Verificar:
          - ¿Dónde se actualiza?
          - ¿Cuándo se actualiza?
          - ¿Fórmula correcta?

1.2.2 - Verificar últimas 5 facturas
        Comando:
          SELECT p.nombre, p.costo_promedio, 
                 f.numero_factura, f.total, fd.cantidad
          FROM Factura f
          JOIN FacturaDetalle fd ON f.id = fd.factura_id
          JOIN Producto p ON fd.producto_id = p.id
          WHERE f.estado = 'Completada'
          ORDER BY f.fecha_factura DESC
          LIMIT 5
        
        Para cada producto verificar:
          costo_promedio = (sum(cantidad * precio)) / sum(cantidad)

1.2.3 - Validar cálculo
        Tomar 1 producto
        Calcular manualmente:
          - Obtener todas sus facturas
          - Calcular costo promedio
          - Comparar con costo_promedio en BD
          - Registrar diferencia

1.2.4 - Documentar hallazgos
        Archivo: REPORTE_COSTO_PROMEDIO.txt
        Incluir:
          - Fórmula verificada
          - Ejemplos calculados
          - Desviaciones (si las hay)
          - Recomendaciones
```

**Archivos Involucrados:**
- `src/routes/compras.py` - Lógica de facturas
- `src/models/inventario.py` - Modelo Producto
- Base de datos

**Validaciones a Realizar:**
- ✅ costo_promedio existe para todos los productos
- ✅ Valores son razonables (> 0)
- ✅ Se actualizan después de nueva factura
- ✅ Diferencia con cálculo manual es < 0.01

**Criterios de Aceptación:**
- ✅ Lógica de actualización documentada
- ✅ 5 ejemplos validados
- ✅ Si hay problemas, plan de corrección
- ✅ Reporte completado

**Owner:** Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 1.3 - Validar Balance Financiero

**Objetivo:** Confirmar que Facturas - Requisiciones = Balance correcto  
**Prioridad:** 🟠 ALTA  
**Estimación:** 2 horas  

**Contexto:**
- Balance es indicador crítico del estado financiero
- Fórmula: Total Facturas "Completada" - Total Requisiciones "Entregada"
- Debe ser consistente con realidad operativa

**Subtareas:**
```
1.3.1 - Calcular total de facturas
        Comando:
          SELECT 
            COUNT(*) as cantidad,
            SUM(total) as subtotal,
            SUM(total) * 0.16 as iva,
            SUM(total) * 1.16 as total_con_iva
          FROM Factura
          WHERE estado = 'Completada'
        
        Registrar: cantidad, subtotal, con IVA

1.3.2 - Calcular total de requisiciones
        Comando:
          SELECT 
            r.id, r.numero, r.fecha_entrega,
            SUM(rd.cantidad_entregada * p.costo_promedio) as valor
          FROM Requisicion r
          JOIN RequisicionDetalle rd ON r.id = rd.requisicion_id
          JOIN Producto p ON rd.producto_id = p.id
          WHERE r.estado IN ('Entregada', 'Completada')
          GROUP BY r.id
        
        Verificar:
          - Que cantidad_entregada sea > 0
          - Que costo_promedio sea válido
          - Que suma sea razonable

1.3.3 - Calcular balance
        balance = total_facturas - total_requisiciones
        
        Registrar estado:
          - Si balance > 0: "Entradas > Salidas" ✅
          - Si balance < 0: "Salidas > Entradas" ⚠️
          - Si balance = 0: "En equilibrio" ✅

1.3.4 - Validar con realidad
        Preguntas:
          - ¿El balance tiene sentido?
          - ¿Las requisiciones cubren las facturas?
          - ¿Hay stock excedente o déficit?
          - ¿Es consistente con stock actual?

1.3.5 - Documentar
        Archivo: REPORTE_BALANCE_FINANCIERO.txt
        Incluir:
          - Total facturas
          - Total requisiciones
          - Balance
          - Análisis de consistencia
```

**Archivos Involucrados:**
- `src/routes/reportes.py` - Endpoint /balance-financiero
- `src/models/compras.py` - Modelo Factura
- `src/models/requisiciones.py` - Modelo Requisicion
- Base de datos

**Validaciones a Realizar:**
- ✅ Facturas tienen estado "Completada"
- ✅ Requisiciones tienen estado "Entregada" o "Completada"
- ✅ Precios son consistentes
- ✅ Balance es razonable

**Criterios de Aceptación:**
- ✅ Cálculo manual verificado
- ✅ Balance documentado
- ✅ Consistencia con stock validada
- ✅ Si hay inconsistencias, documentadas

**Owner:** Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 1.4 - Auditoría Completa de Integridad ⭐ CRÍTICO

**Objetivo:** Ejecutar auditoría exhaustiva de datos  
**Prioridad:** 🔴 MÁXIMA  
**Estimación:** 3 horas  

**Contexto:**
- Necesitamos alta confianza en que los datos son correctos
- Esta auditoría detectará problemas antes de exportar

**Subtareas:**
```
1.4.1 - Crear script de auditoría
        Archivo: audit_complete_validation.py
        Validaciones:
          a) Integridad referencial
             - Productos sin movimientos
             - Movimientos sin producto
             - Facturas sin orden de compra
             - Requisiciones sin detalles
          
          b) Rango de valores
             - Stock negativo
             - Precios negativos
             - Cantidades cero
             - Fechas futuras
          
          c) Coherencia
             - Fecha factura < fecha requisición
             - Stock inicial > 0
             - Total líneas = total factura
          
          d) Duplicados
             - Movimientos duplicados
             - Lotes FIFO duplicados
             - Requisiciones duplicadas

1.4.2 - Ejecutar auditoría
        Comando: python audit_complete_validation.py
        Capturar output:
          - Errores encontrados
          - Advertencias
          - Items huérfanos

1.4.3 - Analizar resultados
        Crear matriz:
          Tipo Error | Cantidad | Severidad | Acción
          ---
          Stock neg  | 0        | CRÍTICO   | N/A
          Ref perdida| 2        | ALTA      | Investigar
          ...

1.4.4 - Generar reporte ejecutivo
        Archivo: AUDITORIA_INTEGRIDAD_DATOS.md
        Incluir:
          - Resumen ejecutivo
          - Errores por categoría
          - Items afectados
          - Plan de remediación
          - Declaración de calidad

1.4.5 - Correcciones si es necesario
        Si errores < 5:
          - Ejecutar correcciones manuales
          - Documentar cada cambio
        Si errores > 5:
          - Involucrar al usuario
          - Discutir estrategia de remediación
```

**Archivos Involucrados:**
- `src/models/inventario.py`
- `src/models/compras.py`
- `src/models/requisiciones.py`
- `src/models/trazabilidad_fifo.py`
- Base de datos

**Validaciones a Realizar:**
- ✅ No hay registros huérfanos
- ✅ Rangos de valores válidos
- ✅ Fechas coherentes
- ✅ Totales cuadran
- ✅ Cálculos son correctos

**Criterios de Aceptación:**
- ✅ Auditoría completada
- ✅ Reporte generado
- ✅ Errores < 5 o plan de corrección
- ✅ Aprobación del usuario

**Owner:** Dev  
**Status:** ⏳ NO INICIADO

---

## FASE 2: BRANDING PREMIUM

### TAREA 2.1 - Definir Colores Institucionales

**Objetivo:** Crear paleta de colores PINFRA  
**Prioridad:** 🟠 ALTA  
**Estimación:** 1 hora  

**Subtareas:**
```
2.1.1 - Crear archivo de configuración
        Archivo: src/config/branding.py
        Contenido:
        
        class BrandingConfig:
            # Colores principales
            PRIMARY = "#1a3a52"      # Azul oscuro corporativo
            SECONDARY = "#2980b9"    # Azul claro
            ACCENT = "#d4a574"       # Dorado
            
            # Colores de estado
            SUCCESS = "#27ae60"      # Verde
            DANGER = "#e74c3c"       # Rojo
            WARNING = "#f39c12"      # Naranja
            INFO = "#3498db"         # Azul info
            
            # Colores neutros
            LIGHT = "#ecf0f1"        # Gris muy claro
            DARK = "#2c3e50"         # Gris oscuro
            
            # Degradados
            GRADIENT_PRIMARY = "linear-gradient(135deg, #1a3a52 0%, #2980b9 100%)"
            
            # Tipografía
            FONT_PRIMARY = "Helvetica, Arial, sans-serif"
            FONT_SECONDARY = "Georgia, serif"
            
            # Empresa
            NOMBRE_EMPRESA = "PINFRA"
            SLOGAN = "Almacén PINFRA"
            DIRECCION = "[Dirección a completar]"
            TELEFONO = "[Teléfono a completar]"
            EMAIL = "[Email a completar]"

2.1.2 - Validar contraste
        Verificar que colores cumplan WCAG AA:
          - Azul oscuro sobre blanco: ✅ 11.5:1
          - Texto blanco sobre azul: ✅ 11.5:1
          - Dorado sobre blanco: ✅ 4.5:1
        
        Herramienta: https://webaim.org/resources/contrastchecker/

2.1.3 - Crear CSS de colores
        Archivo: static/css/branding.css
        Contenido:
        
        :root {
            --color-primary: #1a3a52;
            --color-secondary: #2980b9;
            --color-accent: #d4a574;
            --color-success: #27ae60;
            --color-danger: #e74c3c;
            --color-warning: #f39c12;
            --color-info: #3498db;
            --color-light: #ecf0f1;
            --color-dark: #2c3e50;
        }
        
        .primary-bg { background-color: var(--color-primary); }
        .primary-text { color: var(--color-primary); }
        ...etc

2.1.4 - Documentar uso
        Archivo: docs/GUIA_COLORES_PINFRA.md
        Incluir:
          - Paleta completa con nombres
          - HEX codes
          - RGB values
          - Casos de uso
          - Ejemplos
```

**Archivos a Crear:**
- `src/config/branding.py`
- `static/css/branding.css`
- `docs/GUIA_COLORES_PINFRA.md`

**Criterios de Aceptación:**
- ✅ Configuración centralizada
- ✅ Colores documentados
- ✅ Contraste WCAG AA cumplido
- ✅ CSS variables disponibles

**Owner:** Design + Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 2.2 - Procesar Logo PINFRA

**Objetivo:** Obtener y optimizar logo  
**Prioridad:** 🟠 ALTA  
**Estimación:** 1.5 horas  

**Subtareas:**
```
2.2.1 - Verificar logo actual
        Archivo: static/images/logo.png (si existe)
        Si NO existe:
          - ❓ Preguntar al usuario por logo
          - Usar placeholder temporalmente
        
        Si existe:
          - Verificar resolución
          - Verificar formato (PNG con transparencia)

2.2.2 - Crear versiones del logo
        Si la resolución no es suficiente:
          a) Versión color (original)
             Nombre: logo-color.png
             Tamaño: 1000x1000px (300dpi)
          
          b) Versión blanco
             Nombre: logo-white.png
             Tamaño: 1000x1000px
          
          c) Versión gris
             Nombre: logo-gray.png
             Tamaño: 1000x1000px
          
          d) Favicon
             Nombre: favicon.ico
             Tamaño: 32x32px

2.2.3 - Optimizar para web
        Para PDF (300dpi):
          - Tamaño: 100x100px mínimo
          - Formato: PNG o SVG
          - Transparencia: Sí
        
        Para HTML (72dpi):
          - Tamaño: 50x50px
          - Formato: PNG, JPG o SVG
          - Compresión: Media

2.2.4 - Incorporar en PDFs
        Archivo: src/utils/report_generators.py
        Código:
        
        from reportlab.lib.utils import ImageReader
        
        def agregar_logo_pdf(canvas, x, y, width=100):
            try:
                img = ImageReader("static/images/logo-color.png")
                canvas.drawImage(img, x, y, width=width, height=width)
            except:
                pass  # Logo no disponible

2.2.5 - Incorporar en HTML
        Templates: Todas las páginas de reportes
        Código:
        
        <img src="/static/images/logo-color.png" 
             class="logo-header" 
             alt="PINFRA Logo">
        
        CSS:
        .logo-header {
            height: 50px;
            margin: 10px 0;
        }

2.2.6 - Incorporar en Excel
        Archivo: src/utils/report_generators.py
        Código:
        
        from openpyxl.drawing.image import Image as XLImage
        
        def agregar_logo_excel(ws, row, col):
            try:
                img = XLImage("static/images/logo-color.png")
                img.width = 100
                img.height = 100
                ws.add_image(img, f'{col}{row}')
            except:
                pass  # Logo no disponible
```

**Archivos Involucrados:**
- `static/images/` (directorio)
- `src/utils/report_generators.py`
- Todos los templates HTML

**Criterios de Aceptación:**
- ✅ Logo disponible en múltiples formatos
- ✅ Optimizado para PDF
- ✅ Optimizado para Excel
- ✅ Optimizado para HTML
- ✅ Integrado en generadores

**Owner:** Design + Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 2.3 - Mejorar PDF Generator ⭐ CRÍTICO

**Objetivo:** Implementar ReportLab con branding profesional  
**Prioridad:** 🔴 MÁXIMA  
**Estimación:** 4 horas  

**Contexto:**
- ReportLab ya está instalado
- Necesitamos aprovechar al máximo sus capacidades
- PDFs deben ser profesionales y reutilizables

**Subtareas:**
```
2.3.1 - Crear clase base ReportGenerator
        Archivo: src/utils/report_generators.py
        
        class ReportPDFGenerator:
            def __init__(self, title, orientation='portrait'):
                self.title = title
                self.pagesize = letter
                if orientation == 'landscape':
                    self.pagesize = landscape(letter)
                self.story = []
                self.styles = getSampleStyleSheet()
                self._crear_estilos_personalizados()
            
            def _crear_estilos_personalizados(self):
                # Crear estilos con colores PINFRA
                self.title_style = ParagraphStyle(...)
                self.table_header_style = ParagraphStyle(...)
                # etc...
            
            def agregar_encabezado(self, empresa="PINFRA"):
                # Logo + Título + Fecha
                pass
            
            def agregar_titulo(self, titulo):
                # Título con color y línea decorativa
                pass
            
            def agregar_tabla(self, datos, encabezados, titulo=None):
                # Tabla con estilos profesionales
                pass
            
            def agregar_pie_pagina(self):
                # Información de empresa
                pass
            
            def generar(self):
                # Retorna buffer con PDF
                return pdf_buffer

2.3.2 - Implementar encabezado profesional
        Elementos:
          a) Logo (izquierda)
          b) Nombre empresa (centro-arriba)
          c) Título del reporte (centro)
          d) Fecha/Hora (derecha)
          e) Línea decorativa (dorada)
        
        Código base en report_generators.py

2.3.3 - Implementar tablas con estilos
        Características:
          a) Header
             - Fondo azul oscuro (#1a3a52)
             - Texto blanco
             - Bold
             - Padding: 10px
          
          b) Filas alternadas
             - Fila par: Blanco
             - Fila impar: Gris claro (#ecf0f1)
             - Bordes: Gris medio
          
          c) Totales
             - Fondo gris medio
             - Bold
             - Borde superior dorado
        
        Implementar:
          from reportlab.platypus import Table, TableStyle
          from reportlab.lib import colors

2.3.4 - Implementar números y moneda
        Funciones:
          
          def formato_moneda(valor):
              return f"${valor:,.2f}"
          
          def formato_cantidad(valor):
              return f"{valor:,.0f}"
          
          def formato_porcentaje(valor):
              return f"{valor:.2f}%"
        
        Aplicar en:
          - Columnas de precio
          - Columnas de total
          - Celdas de porcentaje

2.3.5 - Implementar saltos de página
        Cuando tabla > altura de página:
          - Romper tabla en múltiples páginas
          - Repetir encabezados en cada página
          - Información de página (x/y)

2.3.6 - Crear plantillas para reportes comunes
        
        def generar_inventario_pdf(productos):
            gen = ReportPDFGenerator("Reporte de Inventario")
            gen.agregar_encabezado()
            gen.agregar_titulo("Inventario General")
            
            datos = [[p.sku, p.nombre, p.stock, p.precio, ...] 
                     for p in productos]
            gen.agregar_tabla(datos, 
                            ["SKU", "Producto", "Stock", ...])
            
            gen.agregar_pie_pagina()
            return gen.generar()

2.3.7 - Testing
        Generar PDFs de prueba:
          - python generar_pdfs_test.py
          - Verificar en Acrobat Reader
          - Verificar en navegador
          - Verificar print preview
```

**Archivos a Crear/Modificar:**
- `src/utils/report_generators.py` (ampliar)
- `tests/test_pdf_generation.py`

**Requisitos:**
- ReportLab installado ✅
- PIL/Pillow para imágenes
- Logo disponible
- Colores definidos (Tarea 2.1)

**Criterios de Aceptación:**
- ✅ Clase base creada
- ✅ Encabezado implementado
- ✅ Tablas con estilos
- ✅ Números formateados
- ✅ Saltos de página funcionan
- ✅ PDFs de prueba generados
- ✅ Visualización correcta en diferentes lectores

**Owner:** Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 2.4 - Mejorar Excel Generator

**Objetivo:** Implementar openpyxl con branding profesional  
**Prioridad:** 🟠 ALTA  
**Estimación:** 3 horas  

**Subtareas:**
```
2.4.1 - Crear clase base ExcelGenerator
        Archivo: src/utils/report_generators.py
        
        class ReportExcelGenerator:
            def __init__(self, title):
                self.title = title
                self.wb = Workbook()
                self.ws = self.wb.active
                self.ws.title = "Reporte"
                self._crear_estilos()
            
            def _crear_estilos(self):
                # Estilos con colores PINFRA
                self.header_fill = PatternFill(start_color="1a3a52", ...)
                self.header_font = Font(color="FFFFFF", bold=True)
                # etc...
            
            def agregar_encabezado(self, empresa="PINFRA"):
                # Título + Fecha
                pass
            
            def agregar_tabla(self, datos, encabezados):
                # Tabla con estilos
                pass
            
            def agregar_pie_pagina(self):
                # Información de empresa
                pass
            
            def generar(self):
                # Retorna workbook
                return self.wb

2.4.2 - Implementar estilos
        a) Headers
           - Fondo: #1a3a52 (azul oscuro)
           - Texto: Blanco, Bold, 11pt
           - Alineación: Centro
           - Bordes: Gris
        
        b) Datos
           - Fuente: Calibri, 10pt
           - Alineación: Izquierda/Centro/Derecha (según columna)
           - Bordes: Gris claro
        
        c) Alternancia de filas
           - Fila par: Blanco
           - Fila impar: #ecf0f1 (gris muy claro)
        
        d) Totales
           - Fondo: #2980b9 (azul claro)
           - Texto: Bold
           - Borde superior: Dorado

2.4.3 - Ajustar anchos de columna
        Función:
        
        def ajustar_anchos(datos, encabezados):
            for col, header in enumerate(encabezados):
                max_width = len(str(header))
                for row in datos:
                    max_width = max(max_width, len(str(row[col])))
                columna = chr(65 + col)  # A, B, C...
                ws.column_dimensions[columna].width = max_width + 2

2.4.4 - Implementar formato de números
        
        # Moneda
        for row in range(data_start, data_end):
            ws[f'F{row}'].number_format = '$#,##0.00'
        
        # Porcentaje
        for row in range(data_start, data_end):
            ws[f'G{row}'].number_format = '0.00%'
        
        # Miles
        for row in range(data_start, data_end):
            ws[f'E{row}'].number_format = '#,##0'

2.4.5 - Crear plantillas para reportes comunes
        
        def generar_inventario_excel(productos):
            gen = ReportExcelGenerator("Inventario")
            gen.agregar_encabezado()
            
            datos = [[p.sku, p.nombre, p.stock, p.precio, ...] 
                     for p in productos]
            gen.agregar_tabla(datos, 
                            ["SKU", "Producto", "Stock", ...])
            
            return gen.generar()

2.4.6 - Agregar gráficos
        
        from openpyxl.chart import BarChart, PieChart
        
        # Gráfico de barras
        chart = BarChart()
        chart.type = "col"  # Column
        chart.title = "Inventario por Categoría"
        
        # Agregar datos
        # Posicionar en sheet

2.4.7 - Testing
        Generar excels de prueba:
          - python generar_excels_test.py
          - Verificar en Excel
          - Verificar en LibreOffice
          - Verificar en Google Sheets
```

**Archivos a Crear/Modificar:**
- `src/utils/report_generators.py` (ampliar)
- `tests/test_excel_generation.py`

**Requisitos:**
- openpyxl installado ✅
- Colores definidos (Tarea 2.1)

**Criterios de Aceptación:**
- ✅ Clase base creada
- ✅ Estilos implementados
- ✅ Anchos de columna ajustados
- ✅ Números formateados
- ✅ Excels de prueba generados
- ✅ Compatible con Excel, LibreOffice, Google Sheets

**Owner:** Dev  
**Status:** ⏳ NO INICIADO

---

### TAREA 2.5 - Crear Plantillas HTML PREMIUM

**Objetivo:** Layouts PREMIUM para cada reporte HTML  
**Prioridad:** 🟠 ALTA  
**Estimación:** 5 horas  

**Subtareas:**
```
2.5.1 - Crear estructura base
        Archivo: templates/reportes/base-reporte.html
        
        <!DOCTYPE html>
        <html>
        <head>
            <title>{{ titulo_reporte }}</title>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width">
            <link rel="stylesheet" href="/static/css/bootstrap.min.css">
            <link rel="stylesheet" href="/static/css/branding.css">
            <link rel="stylesheet" href="/static/css/reportes-premium.css">
        </head>
        <body>
            {% include 'reportes/header.html' %}
            
            <div class="reporte-container">
                {% block contenido %}{% endblock %}
            </div>
            
            {% include 'reportes/footer.html' %}
            
            <script src="/static/js/api-client.js"></script>
            {% block scripts %}{% endblock %}
        </body>
        </html>

2.5.2 - Crear header reutilizable
        Archivo: templates/reportes/header.html
        
        <header class="reporte-header">
            <div class="header-logo">
                <img src="/static/images/logo-color.png" alt="PINFRA">
            </div>
            <div class="header-titulo">
                <h1>{{ titulo_reporte }}</h1>
                <p class="subtitulo">Almacén PINFRA</p>
            </div>
            <div class="header-info">
                <p>Generado: {{ fecha_generacion }}</p>
                <p>Usuario: {{ usuario_actual }}</p>
            </div>
        </header>

2.5.3 - Crear footer reutilizable
        Archivo: templates/reportes/footer.html
        
        <footer class="reporte-footer">
            <div class="footer-left">
                <p>Almacén PINFRA</p>
                <p>{{ direccion }} | {{ telefono }}</p>
            </div>
            <div class="footer-center">
                <p>© 2026 PINFRA - Todos los derechos reservados</p>
            </div>
            <div class="footer-right">
                <button onclick="window.print()" class="btn-print">
                    Imprimir
                </button>
                <button onclick="exportarPDF()" class="btn-export">
                    Descargar PDF
                </button>
            </div>
        </footer>

2.5.4 - Crear CSS premium
        Archivo: static/css/reportes-premium.css
        
        .reporte-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: white;
        }
        
        .reporte-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px;
            background: linear-gradient(135deg, #1a3a52 0%, #2980b9 100%);
            color: white;
            border-bottom: 3px solid #d4a574;
            margin-bottom: 20px;
        }
        
        .tabla-premium {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        
        .tabla-premium thead {
            background-color: #1a3a52;
            color: white;
            font-weight: bold;
        }
        
        .tabla-premium tbody tr:nth-child(odd) {
            background-color: white;
        }
        
        .tabla-premium tbody tr:nth-child(even) {
            background-color: #ecf0f1;
        }
        
        .tabla-premium td, .tabla-premium th {
            padding: 12px;
            border: 1px solid #ccc;
        }
        
        .numero {
            text-align: right;
            font-family: 'Courier New', monospace;
        }
        
        .moneda {
            text-align: right;
            font-weight: bold;
            color: #27ae60;
        }

2.5.5 - Crear plantilla inventario
        Archivo: templates/reportes/inventario.html
        {% extends "reportes/base-reporte.html" %}
        
        {% block contenido %}
        <div class="reporte-filtros">
            <input type="text" placeholder="Buscar producto">
            <select>
                <option>Todas las categorías</option>
                {% for cat in categorias %}
                <option>{{ cat }}</option>
                {% endfor %}
            </select>
            <button onclick="aplicarFiltros()">Filtrar</button>
        </div>
        
        <table class="tabla-premium">
            <thead>
                <tr>
                    <th>SKU</th>
                    <th>Producto</th>
                    <th>Categoría</th>
                    <th class="numero">Stock Actual</th>
                    <th class="numero">Stock Mínimo</th>
                    <th class="numero">Precio Unitario</th>
                    <th class="numero">Valor Total</th>
                </tr>
            </thead>
            <tbody>
                {% for prod in productos %}
                <tr>
                    <td>{{ prod.sku }}</td>
                    <td>{{ prod.nombre }}</td>
                    <td>{{ prod.categoria }}</td>
                    <td class="numero">{{ prod.stock }}</td>
                    <td class="numero">{{ prod.stock_minimo }}</td>
                    <td class="numero">{{ prod.precio }}</td>
                    <td class="moneda">${{ prod.valor_total }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endblock %}

2.5.6 - Crear plantilla balance financiero
        Archivo: templates/reportes/balance.html
        
        Similar a inventario pero con:
        - Tarjetas de resumen (entradas/salidas/balance)
        - Gráfico de flujo
        - Tabla de desglose

2.5.7 - Crear plantilla FIFO
        Archivo: templates/reportes/fifo.html
        
        Con:
        - Tabla de lotes
        - Gráficos de rotación
        - Timeline de distribuciones

2.5.8 - Crear plantilla KPIs
        Archivo: templates/reportes/kpis.html
        
        Con:
        - Tarjetas de KPI
        - Gráficos de tendencia
        - Alertas en rojo

2.5.9 - Crear estilos de impresión
        Archivo: static/css/reportes-print.css
        
        @media print {
            .reporte-footer { display: block; }
            .btn-export { display: none; }
            body { margin: 0; }
            .tabla-premium { page-break-inside: auto; }
        }

2.5.10 - Testing
         - Abrir cada plantilla en navegador
         - Verificar estilos
         - Imprimir a PDF
         - Verificar responsive
```

**Archivos a Crear:**
- `templates/reportes/base-reporte.html`
- `templates/reportes/header.html`
- `templates/reportes/footer.html`
- `templates/reportes/inventario.html`
- `templates/reportes/balance.html`
- `templates/reportes/fifo.html`
- `templates/reportes/kpis.html`
- `static/css/reportes-premium.css`
- `static/css/reportes-print.css`

**Criterios de Aceptación:**
- ✅ Plantillas creadas
- ✅ CSS aplicado correctamente
- ✅ Responsive en móvil
- ✅ Impresión a PDF funciona
- ✅ Colores corporativos aplicados
- ✅ Logo visible

**Owner:** Design + Dev  
**Status:** ⏳ NO INICIADO

---

## RESUMEN DE TAREAS

**Total de Tareas:** 26  
**Estimación Total:** 45 horas  
**Duración Estimada:** 4 semanas (full-time)

### Distribución por Fase
- Fase 1: 8 horas (Validación)
- Fase 2: 14 horas (Branding)
- Fase 3: 7 horas (Exportación)
- Fase 4: 5 horas (Validación APIs)
- Fase 5: 4 horas (Layout)
- Fase 6: 7 horas (Documentación)

**PRÓXIMA REUNIÓN:** Revisar este documento y confirmar prioridades.

---

**Versión:** 1.0  
**Estado:** LISTO PARA EJECUTAR  
**Última actualización:** 08 Enero 2026

