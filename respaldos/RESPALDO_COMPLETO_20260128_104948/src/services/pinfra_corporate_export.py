# ===========================================
# SERVICIOS DE EXPORTACIÓN CORPORATIVA PINFRA
# Módulo de Reportes - Premium Design
# ===========================================

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image,
    PageBreak,
)
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from datetime import datetime
import io

# ===========================================
# PALETA DE COLORES PINFRA
# ===========================================


class ColorsPINFRA:
    """Colores corporativos PINFRA"""

    # Primarios
    NAVY = colors.HexColor("#1a3a52")
    BLUE = colors.HexColor("#2980b9")
    SKY = colors.HexColor("#3498db")

    # Acentos
    GOLD = colors.HexColor("#d4a574")
    TEAL = colors.HexColor("#16a085")

    # Neutrales
    WHITE = colors.HexColor("#ffffff")
    LIGHT_GRAY = colors.HexColor("#ecf0f1")
    MEDIUM_GRAY = colors.HexColor("#bdc3c7")
    DARK_GRAY = colors.HexColor("#2c3e50")

    # Semáforo
    SUCCESS = colors.HexColor("#27ae60")
    WARNING = colors.HexColor("#f39c12")
    DANGER = colors.HexColor("#e74c3c")
    INFO = colors.HexColor("#3498db")


class PINFRAPDFExporter:
    """Generador de reportes PDF con diseño corporativo PINFRA"""

    def __init__(self, titulo, subtitulo="Sistema de Gestión Integral"):
        """
        Inicializa el exportador PDF

        Args:
            titulo: Título del reporte
            subtitulo: Subtítulo del reporte
        """
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.colors = ColorsPINFRA
        self.buffer = io.BytesIO()

    def crear_estilos(self):
        """Crea estilos de párrafo personalizados para PINFRA"""
        styles = getSampleStyleSheet()

        # Estilo para títulos principales
        styles.add(
            ParagraphStyle(
                name="TituloPrincipal",
                parent=styles["Heading1"],
                fontSize=28,
                textColor=self.colors.NAVY,
                spaceAfter=6,
                fontName="Helvetica-Bold",
                borderColor=self.colors.GOLD,
                borderWidth=3,
                borderPadding=8,
                borderRadius=4,
            )
        )

        # Estilo para subtítulos
        styles.add(
            ParagraphStyle(
                name="Subtitulo",
                parent=styles["Normal"],
                fontSize=12,
                textColor=self.colors.MEDIUM_GRAY,
                spaceAfter=20,
                fontName="Helvetica",
            )
        )

        # Estilo para secciones
        styles.add(
            ParagraphStyle(
                name="SeccionTitulo",
                parent=styles["Heading2"],
                fontSize=16,
                textColor=self.colors.BLUE,
                spaceAfter=12,
                spaceBefore=12,
                fontName="Helvetica-Bold",
                borderColor=self.colors.GOLD,
                borderWidth=2,
                borderPadding=6,
            )
        )

        # Estilo para texto normal
        styles.add(
            ParagraphStyle(
                name="Normal",
                fontSize=10,
                textColor=self.colors.DARK_GRAY,
                fontName="Helvetica",
            )
        )

        # Estilo para datos resaltados
        styles.add(
            ParagraphStyle(
                name="DatoResaltado",
                fontSize=14,
                textColor=self.colors.NAVY,
                fontName="Helvetica-Bold",
            )
        )

        return styles

    def crear_encabezado(self, pdf, width, height, logo_path=None):
        """
        Crea encabezado profesional con logo PINFRA

        Args:
            pdf: Canvas del PDF
            width: Ancho de la página
            height: Alto de la página
            logo_path: Ruta del logo (opcional)
        """
        # Fondo gradiente azul
        pdf.setFillColor(self.colors.NAVY)
        pdf.rect(0, height - 1.2 * inch, width, 1.2 * inch, fill=1)

        # Línea dorada inferior
        pdf.setStrokeColor(self.colors.GOLD)
        pdf.setLineWidth(3)
        pdf.line(0, height - 1.2 * inch, width, height - 1.2 * inch)

        # Logo (si existe)
        if logo_path:
            try:
                pdf.drawImage(
                    logo_path,
                    0.5 * inch,
                    height - 1.1 * inch,
                    width=0.9 * inch,
                    height=0.9 * inch,
                    preserveAspectRatio=True,
                )
            except:
                pass

        # Texto del encabezado
        pdf.setFillColor(self.colors.WHITE)
        pdf.setFont("Helvetica-Bold", 24)
        pdf.drawString(1.6 * inch, height - 0.65 * inch, self.titulo)

        pdf.setFont("Helvetica", 10)
        pdf.drawString(1.6 * inch, height - 0.95 * inch, self.subtitulo)

        # Info de generación
        pdf.setFont("Helvetica", 8)
        pdf.setFillColor(colors.lightgrey)
        pdf.drawString(
            width - 2 * inch,
            height - 0.9 * inch,
            f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        )

    def crear_tabla_balance(self, datos):
        """
        Crea tabla de balance financiero con estilo PINFRA

        Args:
            datos: Lista de diccionarios con información del balance

        Returns:
            Tabla formateada para ReportLab
        """
        # Encabezados
        encabezados = ["Concepto", "Cantidad", "Monto Total"]
        datos_tabla = [encabezados] + datos

        tabla = Table(datos_tabla, colWidths=[3.5 * inch, 1.5 * inch, 2 * inch])

        # Estilos de tabla
        tabla.setStyle(
            TableStyle(
                [
                    # Encabezado
                    ("BACKGROUND", (0, 0), (-1, 0), self.colors.NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.colors.WHITE),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 11),
                    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                    ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    # Filas alternas
                    ("BACKGROUND", (0, 1), (-1, -1), self.colors.WHITE),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.colors.WHITE, self.colors.LIGHT_GRAY],
                    ),
                    # Bordes
                    ("GRID", (0, 0), (-1, -1), 0.5, self.colors.MEDIUM_GRAY),
                    ("LINEBEFORE", (0, 0), (0, -1), 2, self.colors.GOLD),
                    ("LINEAFTER", (-1, 0), (-1, -1), 2, self.colors.GOLD),
                    # Texto
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 1), (-1, -1), 10),
                    ("ALIGN", (0, 1), (0, -1), "LEFT"),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    # Padding
                    ("PADDING", (0, 0), (-1, -1), 8),
                    # Bordes especiales
                    ("LINEABOVE", (0, 1), (-1, 1), 1, self.colors.BLUE),
                    ("LINEBELOW", (0, -1), (-1, -1), 2, self.colors.GOLD),
                ]
            )
        )

        return tabla

    def crear_tabla_requisiciones(self, requisiciones):
        """
        Crea tabla de requisiciones con estilo PINFRA

        Args:
            requisiciones: Lista de diccionarios con datos de requisiciones

        Returns:
            Tabla formateada para ReportLab
        """
        encabezados = ["No. Req.", "Fecha", "Solicitante", "Destino", "Items", "Valor"]
        datos_tabla = [encabezados]

        for req in requisiciones[:20]:  # Limitar a 20 filas
            datos_tabla.append(
                [
                    req.get("numero", "-"),
                    req.get("fecha", "-"),
                    req.get("solicitante", "-"),
                    req.get("destino", "-"),
                    str(req.get("items", 0)),
                    f"${req.get('valor', 0):.2f}",
                ]
            )

        tabla = Table(
            datos_tabla,
            colWidths=[
                0.8 * inch,
                1 * inch,
                1.3 * inch,
                1.3 * inch,
                0.7 * inch,
                1 * inch,
            ],
        )

        tabla.setStyle(
            TableStyle(
                [
                    # Encabezado
                    ("BACKGROUND", (0, 0), (-1, 0), self.colors.BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.colors.WHITE),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                    # Filas
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.colors.WHITE, self.colors.LIGHT_GRAY],
                    ),
                    ("GRID", (0, 0), (-1, -1), 0.5, self.colors.MEDIUM_GRAY),
                    # Alineación
                    ("ALIGN", (0, 1), (3, -1), "LEFT"),
                    ("ALIGN", (4, 1), (-1, -1), "RIGHT"),
                    # Padding
                    ("PADDING", (0, 0), (-1, -1), 6),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                ]
            )
        )

        return tabla

    def crear_tarjeta_kpi(self, titulo, valor, unidad=""):
        """
        Crea una tarjeta KPI con estilo PINFRA

        Args:
            titulo: Título del KPI
            valor: Valor a mostrar
            unidad: Unidad de medida (opcional)

        Returns:
            Tabla formateada como tarjeta
        """
        datos = [
            [
                Paragraph(
                    f"<b>{titulo}</b>",
                    ParagraphStyle(
                        name="KPITitulo", fontSize=9, textColor=self.colors.NAVY
                    ),
                )
            ],
            [
                Paragraph(
                    f"<font size=16 color='#{self.colors.NAVY.hexValue()}'><b>{valor}</b></font> {unidad}",
                    ParagraphStyle(name="KPIValor", fontSize=14),
                )
            ],
        ]

        tabla = Table(datos, colWidths=[1.8 * inch])
        tabla.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), self.colors.LIGHT_GRAY),
                    ("BORDER", (0, 0), (-1, -1), 1, self.colors.GOLD),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 10),
                ]
            )
        )

        return tabla

    def crear_pie_pagina(self, pdf, width, height):
        """
        Crea pie de página profesional

        Args:
            pdf: Canvas del PDF
            width: Ancho de la página
            height: Alto de la página
        """
        pdf.setFont("Helvetica", 8)
        pdf.setFillColor(self.colors.DARK_GRAY)

        # Línea divisoria
        pdf.setStrokeColor(self.colors.GOLD)
        pdf.line(0.5 * inch, 0.5 * inch, width - 0.5 * inch, 0.5 * inch)

        # Texto de pie
        pdf.drawString(
            0.5 * inch,
            0.3 * inch,
            "Almacén PINFRA © 2026 | Sistema de Gestión Integral | Confidencial",
        )

        # Número de página
        pdf.drawRightString(width - 0.5 * inch, 0.3 * inch, f"Página 1")


class PINFRAExcelExporter:
    """Generador de reportes Excel con diseño corporativo PINFRA"""

    def __init__(self):
        """Inicializa el exportador Excel"""
        self.colors = ColorsPINFRA

    def obtener_colores_pinfra(self):
        """
        Retorna diccionario de colores PINFRA para Excel

        Returns:
            Diccionario con colores en formato hex
        """
        return {
            "navy": "1A3A52",
            "blue": "2980B9",
            "sky": "3498DB",
            "gold": "D4A574",
            "teal": "16A085",
            "white": "FFFFFF",
            "light_gray": "ECF0F1",
            "medium_gray": "BDC3C7",
            "dark_gray": "2C3E50",
            "success": "27AE60",
            "warning": "F39C12",
            "danger": "E74C3C",
        }

    def aplicar_estilo_encabezado(self, ws, row):
        """
        Aplica estilo de encabezado PINFRA a una fila

        Args:
            ws: Worksheet de openpyxl
            row: Número de fila
        """
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        colores = self.obtener_colores_pinfra()

        # Fuente blanca, bold, 11pt
        font = Font(bold=True, size=11, color="FFFFFF")

        # Fondo azul marino
        fill = PatternFill(
            start_color=colores["navy"], end_color=colores["navy"], fill_type="solid"
        )

        # Alineación centrada
        alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # Bordes
        border = Border(
            left=Side(style="thin", color="D4A574"),
            right=Side(style="thin", color="D4A574"),
            top=Side(style="thin", color="D4A574"),
            bottom=Side(style="thin", color="D4A574"),
        )

        for col in ws.iter_cols(
            min_row=row, max_row=row, min_col=1, max_col=ws.max_column
        ):
            for cell in col:
                cell.font = font
                cell.fill = fill
                cell.alignment = alignment
                cell.border = border

    def aplicar_estilo_datos(self, ws, inicio_row, fin_row):
        """
        Aplica estilos de datos a filas

        Args:
            ws: Worksheet de openpyxl
            inicio_row: Fila de inicio
            fin_row: Fila de fin
        """
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        colores = self.obtener_colores_pinfra()

        # Bordes grises
        border = Border(
            left=Side(style="thin", color="BDC3C7"),
            right=Side(style="thin", color="BDC3C7"),
            top=Side(style="thin", color="BDC3C7"),
            bottom=Side(style="thin", color="BDC3C7"),
        )

        for row_idx, row in enumerate(
            ws.iter_rows(min_row=inicio_row, max_row=fin_row), start=inicio_row
        ):
            for cell in row:
                # Alternar colores de fondo
                if (row_idx - inicio_row) % 2 == 0:
                    fill = PatternFill(
                        start_color=colores["white"],
                        end_color=colores["white"],
                        fill_type="solid",
                    )
                else:
                    fill = PatternFill(
                        start_color=colores["light_gray"],
                        end_color=colores["light_gray"],
                        fill_type="solid",
                    )

                cell.fill = fill
                cell.border = border
                cell.font = Font(size=10)

                # Alineación derecha para números
                if cell.data_type in ("n", "d"):
                    cell.alignment = Alignment(horizontal="right")

    def agregar_titulo(self, ws, titulo, subtitulo=""):
        """
        Agrega título y subtítulo al inicio de la hoja

        Args:
            ws: Worksheet de openpyxl
            titulo: Título del reporte
            subtitulo: Subtítulo (opcional)
        """
        from openpyxl.styles import Font, Alignment
        from openpyxl.utils import get_column_letter

        # Título
        ws["A1"] = titulo
        ws["A1"].font = Font(bold=True, size=16, color="1A3A52")
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[1].height = 25

        # Subtítulo
        if subtitulo:
            ws["A2"] = subtitulo
            ws["A2"].font = Font(size=11, color="2980B9")
            ws.row_dimensions[2].height = 18

        # Fecha de generación
        fecha_gen = f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        max_col = get_column_letter(ws.max_column)
        ws[f"{max_col}1"] = fecha_gen
        ws[f"{max_col}1"].font = Font(size=8, italic=True)
        ws[f"{max_col}1"].alignment = Alignment(horizontal="right")


# ===========================================
# EJEMPLO DE USO
# ===========================================

if __name__ == "__main__":
    # Ejemplo: Crear PDF de balance
    pdf_exporter = PINFRAPDFExporter(
        titulo="Reporte de Balance Financiero",
        subtitulo="Almacén PINFRA - Sistema de Gestión Integral",
    )

    print("✅ Exportadores corporativos PINFRA listos para usar")
    print("   - PINFRAPDFExporter: Para generación de PDF")
    print("   - PINFRAExcelExporter: Para generación de Excel")
    print("   - ColorsPINFRA: Paleta de colores corporativos")
