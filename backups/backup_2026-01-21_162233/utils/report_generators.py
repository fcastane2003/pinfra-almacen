"""
Generadores de reportes en PDF y Excel con diseño corporativo premium
"""

from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    PageBreak,
    Image,
    KeepTogether,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
import os


class ColorPalette:
    """Colores corporativos premium azules"""

    DARK_BLUE = colors.HexColor("#1a3a52")
    ACCENT_BLUE = colors.HexColor("#2980b9")
    LIGHT_BLUE = colors.HexColor("#ecf0f1")
    GOLD = colors.HexColor("#d4a574")
    TEXT_DARK = colors.HexColor("#2c3e50")
    WHITE = colors.HexColor("#ffffff")
    GRAY = colors.HexColor("#95a5a6")


class ReportPDFGenerator:
    """Generador de reportes PDF con diseño corporativo"""

    def __init__(self, title="Reporte"):
        self.title = title
        self.margin = 0.5 * inch
        self.palette = ColorPalette()

    def _add_header(self, c, width, height, logo_path="static/images/logo.png"):
        """Agrega encabezado profesional al PDF"""
        # Fondo azul oscuro
        c.setFillColor(self.palette.DARK_BLUE)
        c.rect(0, height - 1.2 * inch, width, 1.2 * inch, fill=1, stroke=0)

        # Línea decorativa dorada
        c.setStrokeColor(self.palette.GOLD)
        c.setLineWidth(3)
        c.line(
            self.margin, height - 1.25 * inch, width - self.margin, height - 1.25 * inch
        )

        # Logo
        try:
            if os.path.exists(logo_path):
                img = ImageReader(logo_path)
                c.drawImage(
                    img,
                    self.margin + 0.2 * inch,
                    height - 1.05 * inch,
                    width=0.7 * inch,
                    height=0.7 * inch,
                )
        except:
            pass

        # Título principal
        c.setFont("Helvetica-Bold", 22)
        c.setFillColor(self.palette.WHITE)
        c.drawString(self.margin + 1.0 * inch, height - 0.65 * inch, self.title)

        # Fecha
        c.setFont("Helvetica", 9)
        c.setFillColor(self.palette.LIGHT_BLUE)
        fecha = datetime.now().strftime("%d/%m/%Y")
        c.drawRightString(width - self.margin, height - 0.55 * inch, f"Fecha: {fecha}")

    def _add_section_header(self, c, y_pos, width, title):
        """Agrega encabezado de sección"""
        c.setFillColor(self.palette.ACCENT_BLUE)
        section_width = width - 2 * self.margin
        c.rect(
            self.margin,
            y_pos - 0.25 * inch,
            section_width,
            0.25 * inch,
            fill=1,
            stroke=0,
        )

        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(self.palette.WHITE)
        c.drawCentredString(width / 2, y_pos - 0.18 * inch, title)

        # Línea decorativa
        c.setStrokeColor(self.palette.GOLD)
        c.setLineWidth(1.5)
        c.line(self.margin, y_pos - 0.3 * inch, width - self.margin, y_pos - 0.3 * inch)

        return y_pos - 0.4 * inch

    def generate_inventory_report(self, productos_data):
        """Genera reporte de inventario en PDF con paginación automática"""
        pdf_buffer = BytesIO()

        elements = []
        styles = getSampleStyleSheet()

        # Título
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=20,
            textColor=self.palette.DARK_BLUE,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("REPORTE DE INVENTARIO", title_style))
        elements.append(Spacer(1, 0.2 * inch))

        # Estadísticas de resumen
        total_productos = len(productos_data)
        total_valor = sum(
            p.get("stock_actual", 0) * p.get("costo_unitario", 0)
            for p in productos_data
        )
        stock_bajo = sum(
            1
            for p in productos_data
            if p.get("stock_actual", 0) <= p.get("stock_minimo", 0)
        )

        summary_style = ParagraphStyle(
            "Summary",
            parent=styles["Normal"],
            fontSize=10,
            textColor=self.palette.TEXT_DARK,
            spaceAfter=4,
        )
        elements.append(
            Paragraph(
                f"<b>Fecha de Generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                summary_style,
            )
        )
        elements.append(
            Paragraph(f"<b>Total de Productos:</b> {total_productos}", summary_style)
        )
        elements.append(
            Paragraph(
                f"<b>Valor Total de Inventario:</b> ${total_valor:,.2f}", summary_style
            )
        )
        elements.append(
            Paragraph(f"<b>Productos en Stock Bajo:</b> {stock_bajo}", summary_style)
        )
        elements.append(Spacer(1, 0.3 * inch))

        # Sección de detalle
        section_style = ParagraphStyle(
            "SectionTitle",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=self.palette.WHITE,
            backColor=self.palette.ACCENT_BLUE,
            spaceAfter=12,
            leftIndent=6,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("DETALLE DE PRODUCTOS", section_style))
        elements.append(Spacer(1, 0.1 * inch))

        # Tabla de productos - SIN LÍMITE, todos los productos
        data = [["SKU", "Producto", "Stock", "Costo Unit.", "Valor Total", "Estado"]]
        for producto in productos_data:
            sku = str(producto.get("sku", "-"))[:12]
            nombre = str(producto.get("nombre", "-"))[:35]
            stock = int(producto.get("stock_actual", 0))
            costo = producto.get("costo_unitario", 0)
            valor_total = stock * costo
            estado = "OK" if stock > producto.get("stock_minimo", 0) else "BAJO"

            data.append(
                [
                    sku,
                    nombre,
                    str(stock),
                    f"${costo:.2f}",
                    f"${valor_total:,.0f}",
                    estado,
                ]
            )

        table = Table(
            data,
            colWidths=[
                0.9 * inch,
                2.4 * inch,
                0.7 * inch,
                0.9 * inch,
                1.0 * inch,
                0.7 * inch,
            ],
            repeatRows=1,
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), self.palette.DARK_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.palette.WHITE),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("ALIGN", (1, 1), (1, -1), "LEFT"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
                    ("TOPPADDING", (0, 0), (-1, 0), 10),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.palette.LIGHT_BLUE, self.palette.WHITE],
                    ),
                    ("GRID", (0, 0), (-1, -1), 0.5, self.palette.ACCENT_BLUE),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                    ("TOPPADDING", (0, 1), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
                ]
            )
        )

        elements.append(table)

        # Generar PDF con paginación automática
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=self.margin,
            leftMargin=self.margin,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
        )
        doc.build(elements)

        pdf_buffer.seek(0)
        return pdf_buffer

    def generate_movement_report(self, movimientos_data):
        """Genera reporte de movimientos en PDF con paginación automática"""
        pdf_buffer = BytesIO()

        elements = []
        styles = getSampleStyleSheet()

        # Título
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=20,
            textColor=self.palette.DARK_BLUE,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("REPORTE DE MOVIMIENTOS", title_style))
        elements.append(Spacer(1, 0.2 * inch))

        # Estadísticas de resumen
        entradas = sum(
            m.get("cantidad", 0) for m in movimientos_data if m.get("tipo") == "ENTRADA"
        )
        salidas = sum(
            m.get("cantidad", 0) for m in movimientos_data if m.get("tipo") == "SALIDA"
        )
        total_movimientos = len(movimientos_data)

        summary_style = ParagraphStyle(
            "Summary",
            parent=styles["Normal"],
            fontSize=10,
            textColor=self.palette.TEXT_DARK,
            spaceAfter=4,
        )
        elements.append(
            Paragraph(
                f"<b>Fecha de Generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                summary_style,
            )
        )
        elements.append(
            Paragraph(
                f"<b>Total de Movimientos:</b> {total_movimientos}", summary_style
            )
        )
        elements.append(
            Paragraph(f"<b>Total Entradas:</b> {entradas} unidades", summary_style)
        )
        elements.append(
            Paragraph(f"<b>Total Salidas:</b> {salidas} unidades", summary_style)
        )
        elements.append(Spacer(1, 0.3 * inch))

        # Sección de detalle
        section_style = ParagraphStyle(
            "SectionTitle",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=self.palette.WHITE,
            backColor=self.palette.ACCENT_BLUE,
            spaceAfter=12,
            leftIndent=6,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("DETALLE DE MOVIMIENTOS", section_style))
        elements.append(Spacer(1, 0.1 * inch))

        # Tabla de movimientos - SIN LÍMITE, todos los movimientos
        data = [["Fecha", "Producto", "Tipo", "Cantidad", "Usuario", "Observaciones"]]
        for movimiento in movimientos_data:
            fecha = str(movimiento.get("fecha_movimiento", "-"))[:10]
            producto = str(movimiento.get("producto_nombre", "-"))[:30]
            tipo = movimiento.get("tipo", "-")
            cantidad = int(movimiento.get("cantidad", 0))
            usuario = str(movimiento.get("usuario_nombre", "-"))[:25]
            obs = str(movimiento.get("observaciones", "-") or "-")[:25]

            data.append([fecha, producto, tipo, str(cantidad), usuario, obs])

        table = Table(
            data,
            colWidths=[
                0.9 * inch,
                2.0 * inch,
                0.8 * inch,
                0.7 * inch,
                1.2 * inch,
                1.0 * inch,
            ],
            repeatRows=1,
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), self.palette.DARK_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.palette.WHITE),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("ALIGN", (1, 1), (1, -1), "LEFT"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
                    ("TOPPADDING", (0, 0), (-1, 0), 10),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.palette.LIGHT_BLUE, self.palette.WHITE],
                    ),
                    ("GRID", (0, 0), (-1, -1), 0.5, self.palette.ACCENT_BLUE),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                    ("TOPPADDING", (0, 1), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
                ]
            )
        )

        elements.append(table)

        # Generar PDF con paginación automática
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=self.margin,
            leftMargin=self.margin,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
        )
        doc.build(elements)

        pdf_buffer.seek(0)
        return pdf_buffer

    def generate_analysis_peps_fifo(self, analisis_data):
        """Genera reporte PDF de análisis PEPS/FIFO con paginación automática"""
        from reportlab.lib.pagesizes import landscape

        pdf_buffer = BytesIO()

        elements = []
        styles = getSampleStyleSheet()

        # Título
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=20,
            textColor=self.palette.DARK_BLUE,
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("ANÁLISIS PEPS/FIFO", title_style))
        elements.append(Spacer(1, 0.2 * inch))

        # Tabla de datos
        data = [
            [
                "Código",
                "Producto",
                "Stock Actual",
                "Stock Mín.",
                "Rotación",
                "Días Inv.",
                "Edad Prom.",
                "Eficiencia",
            ]
        ]
        for item in analisis_data:
            data.append(
                [
                    str(item.get("codigo", "-"))[:8],
                    str(item.get("nombre", "-"))[:15],
                    f"{item.get('stock_actual', 0):.2f}",
                    f"{item.get('stock_minimo', 0):.2f}",
                    f"{item.get('rotacion', 0):.2f}",
                    f"{item.get('dias_inventario', 0):.1f}",
                    f"{item.get('edad_promedio', 0):.1f}",
                    str(item.get("eficiencia", "-")),
                ]
            )

        table = Table(
            data,
            colWidths=[
                1 * inch,
                1.8 * inch,
                1.1 * inch,
                1 * inch,
                0.9 * inch,
                1 * inch,
                1 * inch,
                0.9 * inch,
            ],
            repeatRows=1,
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), self.palette.DARK_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.palette.WHITE),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), self.palette.LIGHT_BLUE),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.palette.LIGHT_BLUE, self.palette.WHITE],
                    ),
                    ("GRID", (0, 0), (-1, -1), 1, self.palette.ACCENT_BLUE),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                ]
            )
        )

        elements.append(table)
        elements.append(Spacer(1, 0.3 * inch))

        # Resumen
        summary_style = ParagraphStyle(
            "Summary",
            parent=styles["Normal"],
            fontSize=9,
            textColor=self.palette.TEXT_DARK,
            spaceAfter=3,
        )
        elements.append(
            Paragraph(
                f"<b>Fecha de Generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                summary_style,
            )
        )
        elements.append(
            Paragraph(
                f"<b>Total de Productos Analizados:</b> {len(analisis_data)}",
                summary_style,
            )
        )

        # Generar PDF
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=landscape(letter),
            rightMargin=self.margin,
            leftMargin=self.margin,
        )
        doc.build(elements)

        pdf_buffer.seek(0)
        return pdf_buffer

    def generate_analysis_ciclo_vida(self, ciclo_vida_data):
        """Genera reporte PDF de ciclo de vida de productos"""
        from reportlab.lib.pagesizes import landscape

        pdf_buffer = BytesIO()

        elements = []
        styles = getSampleStyleSheet()

        # Título
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=20,
            textColor=self.palette.DARK_BLUE,
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("CICLO DE VIDA DE PRODUCTOS", title_style))
        elements.append(Spacer(1, 0.2 * inch))

        # Tabla de datos
        data = [
            [
                "Código",
                "Producto",
                "Fase",
                "Días Almacén",
                "Stock Act.",
                "Stock Mín.",
                "Salidas (1ª)",
                "Salidas (2ª)",
                "Tend.",
            ]
        ]
        for item in ciclo_vida_data:
            salidas_primera = item.get("salidas_primera_mitad", 0)
            salidas_segunda = item.get("salidas_segunda_mitad", 0)
            if salidas_segunda > 0:
                tendencia = (
                    "↓"
                    if salidas_primera > salidas_segunda
                    else (
                        "->"
                        if abs(salidas_primera - salidas_segunda)
                        < salidas_primera * 0.1
                        else "↑"
                    )
                )
            else:
                tendencia = "->"

            data.append(
                [
                    str(item.get("codigo", "-"))[:8],
                    str(item.get("nombre", "-"))[:15],
                    str(item.get("fase", "-"))[:12],
                    str(item.get("dias_almacen", 0)),
                    f"{item.get('stock_actual', 0):.1f}",
                    f"{item.get('stock_minimo', 0):.1f}",
                    f"{salidas_primera:.1f}",
                    f"{salidas_segunda:.1f}",
                    tendencia,
                ]
            )

        table = Table(
            data,
            colWidths=[
                0.9 * inch,
                1.8 * inch,
                1.2 * inch,
                1.1 * inch,
                0.9 * inch,
                0.9 * inch,
                0.9 * inch,
                0.9 * inch,
                0.7 * inch,
            ],
            repeatRows=1,
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), self.palette.DARK_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.palette.WHITE),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), self.palette.LIGHT_BLUE),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.palette.LIGHT_BLUE, self.palette.WHITE],
                    ),
                    ("GRID", (0, 0), (-1, -1), 1, self.palette.ACCENT_BLUE),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                ]
            )
        )

        elements.append(table)
        elements.append(Spacer(1, 0.3 * inch))

        # Resumen
        summary_style = ParagraphStyle(
            "Summary",
            parent=styles["Normal"],
            fontSize=9,
            textColor=self.palette.TEXT_DARK,
            spaceAfter=3,
        )
        elements.append(
            Paragraph(
                f"<b>Fecha de Generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                summary_style,
            )
        )
        elements.append(
            Paragraph(
                f"<b>Total de Productos Analizados:</b> {len(ciclo_vida_data)}",
                summary_style,
            )
        )

        # Generar PDF
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=landscape(letter),
            rightMargin=self.margin,
            leftMargin=self.margin,
        )
        doc.build(elements)

        pdf_buffer.seek(0)
        return pdf_buffer

    def generate_complete_advanced_analysis(self, analisis_peps_data, ciclo_vida_data):
        """Genera reporte PDF completo de análisis avanzados"""
        from reportlab.lib.pagesizes import landscape

        pdf_buffer = BytesIO()

        elements = []
        styles = getSampleStyleSheet()

        # Título principal
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=22,
            textColor=self.palette.DARK_BLUE,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
        )
        elements.append(
            Paragraph("REPORTE COMPLETO DE ANÁLISIS AVANZADOS", title_style)
        )
        elements.append(Spacer(1, 0.3 * inch))

        # Información general
        date_style = ParagraphStyle(
            "DateInfo",
            parent=styles["Normal"],
            fontSize=10,
            textColor=self.palette.TEXT_DARK,
            spaceAfter=6,
            alignment=TA_CENTER,
        )
        elements.append(
            Paragraph(
                f"<b>Fecha de Generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                date_style,
            )
        )
        elements.append(Spacer(1, 0.2 * inch))

        # SECCIÓN 1: ANÁLISIS PEPS/FIFO
        section_title = ParagraphStyle(
            "SectionTitle",
            parent=styles["Heading2"],
            fontSize=14,
            textColor=self.palette.WHITE,
            backColor=self.palette.DARK_BLUE,
            spaceAfter=12,
            leftIndent=6,
            fontName="Helvetica-Bold",
        )
        elements.append(Paragraph("1. ANÁLISIS PEPS/FIFO", section_title))
        elements.append(Spacer(1, 0.1 * inch))

        # Tabla PEPS/FIFO - Sin límite, todos los productos
        peps_data = [
            ["Código", "Producto", "Stock", "Rotación", "Días Inv.", "Eficiencia"]
        ]
        for item in analisis_peps_data:
            peps_data.append(
                [
                    str(item.get("codigo", "-"))[:8],
                    str(item.get("nombre", "-"))[:20],
                    f"{item.get('stock_actual', 0):.1f}",
                    f"{item.get('rotacion', 0):.2f}",
                    f"{item.get('dias_inventario', 0):.1f}",
                    str(item.get("eficiencia", "-")),
                ]
            )

        peps_table = Table(
            peps_data,
            colWidths=[
                0.8 * inch,
                1.8 * inch,
                0.8 * inch,
                0.9 * inch,
                1 * inch,
                0.9 * inch,
            ],
            repeatRows=1,
        )
        peps_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), self.palette.ACCENT_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.palette.WHITE),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("BACKGROUND", (0, 1), (-1, -1), self.palette.LIGHT_BLUE),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.palette.LIGHT_BLUE, self.palette.WHITE],
                    ),
                    ("GRID", (0, 0), (-1, -1), 0.5, self.palette.ACCENT_BLUE),
                    ("FONTSIZE", (0, 1), (-1, -1), 7),
                ]
            )
        )

        elements.append(peps_table)
        elements.append(Spacer(1, 0.2 * inch))

        # SECCIÓN 2: CICLO DE VIDA
        elements.append(Paragraph("2. CICLO DE VIDA DE PRODUCTOS", section_title))
        elements.append(Spacer(1, 0.1 * inch))

        # Tabla Ciclo de Vida - Sin límite, todos los productos
        ciclo_data = [["Código", "Producto", "Fase", "Días en Almacén"]]
        for item in ciclo_vida_data:
            ciclo_data.append(
                [
                    str(item.get("codigo", "-"))[:8],
                    str(item.get("nombre", "-"))[:20],
                    str(item.get("fase", "-"))[:12],
                    str(item.get("dias_almacen", 0)),
                ]
            )

        ciclo_table = Table(
            ciclo_data,
            colWidths=[0.8 * inch, 1.8 * inch, 1.2 * inch, 1.3 * inch],
            repeatRows=1,
        )
        ciclo_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), self.palette.ACCENT_BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), self.palette.WHITE),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("BACKGROUND", (0, 1), (-1, -1), self.palette.LIGHT_BLUE),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [self.palette.LIGHT_BLUE, self.palette.WHITE],
                    ),
                    ("GRID", (0, 0), (-1, -1), 0.5, self.palette.ACCENT_BLUE),
                    ("FONTSIZE", (0, 1), (-1, -1), 7),
                ]
            )
        )

        elements.append(ciclo_table)
        elements.append(Spacer(1, 0.2 * inch))

        # Resumen estadístico
        summary_style = ParagraphStyle(
            "Summary",
            parent=styles["Normal"],
            fontSize=9,
            textColor=self.palette.TEXT_DARK,
            spaceAfter=3,
        )

        resumen_data = [
            f"<b>Total de productos analizados:</b> {len(analisis_peps_data)}",
            f"<b>Productos con ciclo de vida identificado:</b> {len(ciclo_vida_data)}",
            f"<b>Rotación promedio:</b> {sum(item.get('rotacion', 0) for item in analisis_peps_data) / max(len(analisis_peps_data), 1):.2f}",
        ]

        for item in resumen_data:
            elements.append(Paragraph(item, summary_style))

        # Pie
        elements.append(Spacer(1, 0.2 * inch))
        footer_style = ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=8,
            textColor=self.palette.GRAY,
            alignment=TA_CENTER,
        )
        elements.append(
            Paragraph(
                "ALMACÉN PINFRA | Sistema de Gestión de Inventario | Reporte Confidencial",
                footer_style,
            )
        )

        # Generar PDF
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=landscape(letter),
            rightMargin=self.margin,
            leftMargin=self.margin,
        )
        doc.build(elements)

        pdf_buffer.seek(0)
        return pdf_buffer


class ReportExcelGenerator:
    """Generador de reportes Excel con diseño corporativo"""

    def __init__(self):
        self.palette = ColorPalette()
        self.header_font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
        self.header_fill = PatternFill(
            start_color="1a3a52", end_color="1a3a52", fill_type="solid"
        )
        self.subheader_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        self.subheader_fill = PatternFill(
            start_color="2980b9", end_color="2980b9", fill_type="solid"
        )
        self.border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

    def generate_inventory_report(self, productos_data):
        """Genera reporte de inventario en Excel"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Inventario"

        # Encabezado
        ws.merge_cells("A1:F1")
        ws["A1"] = "REPORTE DE INVENTARIO - ALMACÉN PINFRA"
        ws["A1"].font = self.header_font
        ws["A1"].fill = self.header_fill
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 25

        # Fecha
        ws.merge_cells("A2:F2")
        ws["A2"] = f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
        ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="666666")
        ws["A2"].alignment = Alignment(horizontal="right")

        # Estadísticas
        ws.merge_cells("A4:B4")
        ws["A4"] = "Resumen General"
        ws["A4"].font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        ws["A4"].fill = self.subheader_fill

        total_productos = len(productos_data)
        total_valor = sum(
            p.get("stock_actual", 0) * p.get("costo_unitario", 0)
            for p in productos_data
        )
        stock_bajo = sum(
            1
            for p in productos_data
            if p.get("stock_actual", 0) <= p.get("stock_minimo", 0)
        )

        ws["A5"] = "Total de Productos:"
        ws["B5"] = total_productos
        ws["A6"] = "Valor Total:"
        ws["B6"] = total_valor
        ws["B6"].number_format = "$#,##0.00"
        ws["A7"] = "Stock Bajo:"
        ws["B7"] = stock_bajo

        # Encabezados de tabla
        headers = [
            "SKU",
            "Producto",
            "Categoría",
            "Stock Actual",
            "Stock Mínimo",
            "Costo Unit.",
            "Valor Total",
            "Estado",
        ]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=9, column=col_num)
            cell.value = header
            cell.font = self.subheader_font
            cell.fill = self.subheader_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.border

        # Datos
        row_num = 10
        for producto in productos_data:
            ws.cell(row=row_num, column=1, value=producto.get("sku", "-"))
            ws.cell(row=row_num, column=2, value=producto.get("nombre", "-"))
            ws.cell(row=row_num, column=3, value=producto.get("categoria", "-"))

            stock_actual = producto.get("stock_actual", 0)
            ws.cell(row=row_num, column=4, value=stock_actual)

            stock_minimo = producto.get("stock_minimo", 0)
            ws.cell(row=row_num, column=5, value=stock_minimo)

            costo = producto.get("costo_unitario", 0)
            cell_costo = ws.cell(row=row_num, column=6, value=costo)
            cell_costo.number_format = "$#,##0.00"

            valor_total = stock_actual * costo
            cell_valor = ws.cell(row=row_num, column=7, value=valor_total)
            cell_valor.number_format = "$#,##0.00"

            estado = "OK" if stock_actual > stock_minimo else "BAJO"
            cell_estado = ws.cell(row=row_num, column=8, value=estado)
            cell_estado.alignment = Alignment(horizontal="center")

            # Colores de fila
            for col in range(1, 9):
                cell = ws.cell(row=row_num, column=col)
                cell.border = self.border
                if row_num % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="ecf0f1", end_color="ecf0f1", fill_type="solid"
                    )

            row_num += 1

        # Ajustar ancho de columnas
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 14
        ws.column_dimensions["E"].width = 14
        ws.column_dimensions["F"].width = 14
        ws.column_dimensions["G"].width = 14
        ws.column_dimensions["H"].width = 12

        return wb

    def generate_movement_report(self, movimientos_data):
        """Genera reporte de movimientos en Excel"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Movimientos"

        # Encabezado
        ws.merge_cells("A1:F1")
        ws["A1"] = "REPORTE DE MOVIMIENTOS - ALMACÉN PINFRA"
        ws["A1"].font = self.header_font
        ws["A1"].fill = self.header_fill
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 25

        # Fecha
        ws.merge_cells("A2:F2")
        ws["A2"] = f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
        ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="666666")
        ws["A2"].alignment = Alignment(horizontal="right")

        # Estadísticas
        entradas = sum(
            m.get("cantidad", 0) for m in movimientos_data if m.get("tipo") == "ENTRADA"
        )
        salidas = sum(
            m.get("cantidad", 0) for m in movimientos_data if m.get("tipo") == "SALIDA"
        )

        ws["A4"] = "Total Movimientos:"
        ws["B4"] = len(movimientos_data)
        ws["A5"] = "Total Entradas:"
        ws["B5"] = entradas
        ws["A6"] = "Total Salidas:"
        ws["B6"] = salidas

        # Encabezados
        headers = ["Fecha", "Producto", "Tipo", "Cantidad", "Usuario", "Observaciones"]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=8, column=col_num)
            cell.value = header
            cell.font = self.subheader_font
            cell.fill = self.subheader_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.border

        # Datos
        row_num = 9
        for movimiento in movimientos_data:
            ws.cell(
                row=row_num, column=1, value=movimiento.get("fecha_movimiento", "-")
            )
            ws.cell(row=row_num, column=2, value=movimiento.get("producto_nombre", "-"))
            ws.cell(row=row_num, column=3, value=movimiento.get("tipo", "-"))
            ws.cell(row=row_num, column=4, value=movimiento.get("cantidad", 0))
            ws.cell(row=row_num, column=5, value=movimiento.get("usuario_nombre", "-"))
            ws.cell(row=row_num, column=6, value=movimiento.get("observaciones", "-"))

            for col in range(1, 7):
                cell = ws.cell(row=row_num, column=col)
                cell.border = self.border
                if row_num % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="ecf0f1", end_color="ecf0f1", fill_type="solid"
                    )

            row_num += 1

        # Ajustar ancho
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 10
        ws.column_dimensions["D"].width = 12
        ws.column_dimensions["E"].width = 15
        ws.column_dimensions["F"].width = 25

        return wb

    def generate_analysis_peps_fifo(self, analisis_data):
        """Genera reporte Excel de análisis PEPS/FIFO"""
        wb = Workbook()
        ws = wb.active
        ws.title = "PEPS FIFO"

        # Encabezado
        ws["A1"] = "ANÁLISIS PEPS/FIFO"
        ws["A1"].font = Font(bold=True, size=14, color="FFFFFF")
        ws["A1"].fill = PatternFill(
            start_color="1a3a52", end_color="1a3a52", fill_type="solid"
        )
        ws.merge_cells("A1:H1")

        # Encabezados de columnas
        headers = [
            "Código",
            "Producto",
            "Stock Actual",
            "Stock Mínimo",
            "Rotación",
            "Días Inventario",
            "Edad Promedio",
            "Eficiencia",
        ]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="2980b9", end_color="2980b9", fill_type="solid"
            )
            cell.border = self.border
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )

        # Datos
        row = 4
        for item in analisis_data:
            ws.cell(row=row, column=1).value = item.get("codigo", "-")
            ws.cell(row=row, column=2).value = item.get("nombre", "-")
            ws.cell(row=row, column=3).value = item.get("stock_actual", 0)
            ws.cell(row=row, column=4).value = item.get("stock_minimo", 0)
            ws.cell(row=row, column=5).value = item.get("rotacion", 0)
            ws.cell(row=row, column=6).value = item.get("dias_inventario", 0)
            ws.cell(row=row, column=7).value = item.get("edad_promedio", 0)
            ws.cell(row=row, column=8).value = item.get("eficiencia", "-")

            for col in range(1, 9):
                cell = ws.cell(row=row, column=col)
                cell.border = self.border
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if row % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="ecf0f1", end_color="ecf0f1", fill_type="solid"
                    )
            row += 1

        # Ajustar ancho de columnas
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 13
        ws.column_dimensions["D"].width = 13
        ws.column_dimensions["E"].width = 10
        ws.column_dimensions["F"].width = 15
        ws.column_dimensions["G"].width = 14
        ws.column_dimensions["H"].width = 12

        return wb

    def generate_complete_advanced_analysis(self, analisis_peps_data, ciclo_vida_data):
        """Genera reporte Excel completo de análisis avanzados"""
        wb = Workbook()

        # Hoja 1: Resumen General
        ws_resumen = wb.active
        ws_resumen.title = "Resumen"

        # Encabezado
        ws_resumen["A1"] = "REPORTE COMPLETO DE ANÁLISIS AVANZADOS"
        ws_resumen["A1"].font = Font(bold=True, size=16, color="FFFFFF")
        ws_resumen["A1"].fill = PatternFill(
            start_color="1a3a52", end_color="1a3a52", fill_type="solid"
        )
        ws_resumen.merge_cells("A1:D1")

        # Información general
        ws_resumen["A3"] = "Fecha de Generación:"
        ws_resumen["B3"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        ws_resumen["A4"] = "Total de Productos:"
        ws_resumen["B4"] = len(analisis_peps_data)
        ws_resumen["A5"] = "Productos con Ciclo de Vida:"
        ws_resumen["B5"] = len(ciclo_vida_data)

        rotacion_promedio = sum(
            item.get("rotacion", 0) for item in analisis_peps_data
        ) / max(len(analisis_peps_data), 1)
        ws_resumen["A6"] = "Rotación Promedio:"
        ws_resumen["B6"] = round(rotacion_promedio, 2)

        # Hoja 2: Análisis PEPS/FIFO
        ws_peps = wb.create_sheet("PEPS FIFO")

        ws_peps["A1"] = "ANÁLISIS PEPS/FIFO"
        ws_peps["A1"].font = Font(bold=True, size=14, color="FFFFFF")
        ws_peps["A1"].fill = PatternFill(
            start_color="1a3a52", end_color="1a3a52", fill_type="solid"
        )
        ws_peps.merge_cells("A1:F1")

        # Encabezados
        headers = [
            "Código",
            "Producto",
            "Stock Actual",
            "Rotación",
            "Días Inv.",
            "Eficiencia",
        ]
        for col, header in enumerate(headers, 1):
            cell = ws_peps.cell(row=3, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="2980b9", end_color="2980b9", fill_type="solid"
            )
            cell.border = self.border
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )

        # Datos
        row = 4
        for item in analisis_peps_data:
            ws_peps.cell(row=row, column=1).value = item.get("codigo", "-")
            ws_peps.cell(row=row, column=2).value = item.get("nombre", "-")
            ws_peps.cell(row=row, column=3).value = item.get("stock_actual", 0)
            ws_peps.cell(row=row, column=4).value = item.get("rotacion", 0)
            ws_peps.cell(row=row, column=5).value = item.get("dias_inventario", 0)
            ws_peps.cell(row=row, column=6).value = item.get("eficiencia", "-")

            for col in range(1, 7):
                cell = ws_peps.cell(row=row, column=col)
                cell.border = self.border
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if row % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="ecf0f1", end_color="ecf0f1", fill_type="solid"
                    )
            row += 1

        # Ancho de columnas
        ws_peps.column_dimensions["A"].width = 12
        ws_peps.column_dimensions["B"].width = 25
        ws_peps.column_dimensions["C"].width = 13
        ws_peps.column_dimensions["D"].width = 12
        ws_peps.column_dimensions["E"].width = 12
        ws_peps.column_dimensions["F"].width = 12

        # Hoja 3: Ciclo de Vida
        ws_ciclo = wb.create_sheet("Ciclo Vida")

        ws_ciclo["A1"] = "CICLO DE VIDA DE PRODUCTOS"
        ws_ciclo["A1"].font = Font(bold=True, size=14, color="FFFFFF")
        ws_ciclo["A1"].fill = PatternFill(
            start_color="1a3a52", end_color="1a3a52", fill_type="solid"
        )
        ws_ciclo.merge_cells("A1:D1")

        # Encabezados
        headers_ciclo = ["Código", "Producto", "Fase", "Días en Almacén"]
        for col, header in enumerate(headers_ciclo, 1):
            cell = ws_ciclo.cell(row=3, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="2980b9", end_color="2980b9", fill_type="solid"
            )
            cell.border = self.border
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )

        # Datos
        row = 4
        for item in ciclo_vida_data:
            ws_ciclo.cell(row=row, column=1).value = item.get("codigo", "-")
            ws_ciclo.cell(row=row, column=2).value = item.get("nombre", "-")
            ws_ciclo.cell(row=row, column=3).value = item.get("fase", "-")
            ws_ciclo.cell(row=row, column=4).value = item.get("dias_almacen", 0)

            for col in range(1, 5):
                cell = ws_ciclo.cell(row=row, column=col)
                cell.border = self.border
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if row % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="ecf0f1", end_color="ecf0f1", fill_type="solid"
                    )
            row += 1

        # Ancho de columnas
        ws_ciclo.column_dimensions["A"].width = 12
        ws_ciclo.column_dimensions["B"].width = 25
        ws_ciclo.column_dimensions["C"].width = 14
        ws_ciclo.column_dimensions["D"].width = 15

        return wb

    def generate_analysis_ciclo_vida(self, ciclo_vida_data):
        """Genera reporte Excel de ciclo de vida de productos"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Ciclo Vida"

        # Encabezado
        ws["A1"] = "CICLO DE VIDA DE PRODUCTOS"
        ws["A1"].font = Font(bold=True, size=14, color="FFFFFF")
        ws["A1"].fill = PatternFill(
            start_color="1a3a52", end_color="1a3a52", fill_type="solid"
        )
        ws.merge_cells("A1:I1")

        # Encabezados de columnas
        headers = [
            "Código",
            "Producto",
            "Fase",
            "Días en Almacén",
            "Stock Actual",
            "Stock Mínimo",
            "Salidas (1ª mitad)",
            "Salidas (2ª mitad)",
            "Tendencia",
        ]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="2980b9", end_color="2980b9", fill_type="solid"
            )
            cell.border = self.border
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )

        # Datos
        row = 4
        for item in ciclo_vida_data:
            salidas_primera = item.get("salidas_primera_mitad", 0)
            salidas_segunda = item.get("salidas_segunda_mitad", 0)
            if salidas_segunda > 0:
                tendencia = (
                    "↓"
                    if salidas_primera > salidas_segunda
                    else (
                        "->"
                        if abs(salidas_primera - salidas_segunda)
                        < salidas_primera * 0.1
                        else "↑"
                    )
                )
            else:
                tendencia = "->"

            ws.cell(row=row, column=1).value = item.get("codigo", "-")
            ws.cell(row=row, column=2).value = item.get("nombre", "-")
            ws.cell(row=row, column=3).value = item.get("fase", "-")
            ws.cell(row=row, column=4).value = item.get("dias_almacen", 0)
            ws.cell(row=row, column=5).value = item.get("stock_actual", 0)
            ws.cell(row=row, column=6).value = item.get("stock_minimo", 0)
            ws.cell(row=row, column=7).value = item.get("salidas_primera_mitad", 0)
            ws.cell(row=row, column=8).value = item.get("salidas_segunda_mitad", 0)
            ws.cell(row=row, column=9).value = tendencia

            for col in range(1, 10):
                cell = ws.cell(row=row, column=col)
                cell.border = self.border
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if row % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="ecf0f1", end_color="ecf0f1", fill_type="solid"
                    )
            row += 1

        # Ajustar ancho de columnas
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 14
        ws.column_dimensions["D"].width = 15
        ws.column_dimensions["E"].width = 13
        ws.column_dimensions["F"].width = 13
        ws.column_dimensions["G"].width = 14
        ws.column_dimensions["H"].width = 14
        ws.column_dimensions["I"].width = 10

        return wb
