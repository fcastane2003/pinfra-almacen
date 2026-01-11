"""
GENERADOR DE PDF - INVENTARIO ACTUAL
Crea un reporte PDF con todos los productos del inventario
"""

from app import app, db
from src.models.inventario import Producto, CategoriaProducto
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    PageBreak,
)
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import os
import sys


def generar_pdf_inventario():
    """Genera PDF con el inventario actual"""

    with app.app_context():
        # Obtener datos
        productos = Producto.query.filter_by(activo=True).order_by(Producto.sku).all()

        if not productos:
            print("No hay productos activos para generar reporte")
            return

        # Crear carpeta de reportes si no existe
        reporte_dir = os.path.join(os.getcwd(), "reportes")
        if not os.path.exists(reporte_dir):
            os.makedirs(reporte_dir)

        # Nombre del archivo
        fecha_hora = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"INVENTARIO_{fecha_hora}.pdf"
        ruta_pdf = os.path.join(reporte_dir, nombre_archivo)

        # Crear documento PDF (página horizontal para más espacio)
        doc = SimpleDocTemplate(
            ruta_pdf,
            pagesize=landscape(A4),
            rightMargin=20,
            leftMargin=20,
            topMargin=30,
            bottomMargin=30,
        )

        # Contenido del PDF
        contenido = []
        estilos = getSampleStyleSheet()

        # Titulo
        titulo = ParagraphStyle(
            "Titulo",
            parent=estilos["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#1a1a1a"),
            spaceAfter=10,
            alignment=1,  # Center
        )
        contenido.append(Paragraph("REPORTE DE INVENTARIO ACTUAL", titulo))

        # Fecha y hora
        fecha_texto = datetime.now().strftime("%d de %B de %Y - %H:%M:%S")
        contenido.append(Paragraph(f"Generado: {fecha_texto}", estilos["Normal"]))
        contenido.append(Spacer(1, 0.3 * inch))

        # Resumen
        total_productos = len(productos)
        total_unidades = sum(p.stock_actual for p in productos)
        total_valor = sum(
            (p.stock_actual or 0) * (p.costo_unitario or 0) for p in productos
        )

        resumen_data = [
            ["TOTAL PRODUCTOS", str(total_productos)],
            ["TOTAL UNIDADES EN STOCK", f"{total_unidades:,.2f}"],
            ["VALOR TOTAL INVENTARIO", f"${total_valor:,.2f}"],
        ]

        tabla_resumen = Table(
            resumen_data,
            colWidths=[3.5 * inch, 2 * inch],
        )
        tabla_resumen.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (1, -1), colors.HexColor("#e8f4f8")),
                    ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 11),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                    ("TOPPADDING", (0, 0), (-1, -1), 12),
                    ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ]
            )
        )
        contenido.append(tabla_resumen)
        contenido.append(Spacer(1, 0.3 * inch))

        # Tabla de productos
        datos = [
            [
                "SKU",
                "PRODUCTO",
                "CATEGORÍA",
                "STOCK",
                "UM",
                "COSTO UNIT.",
                "VALOR TOTAL",
            ],
        ]

        for producto in productos:
            sku = str(producto.sku or "")
            nombre = str(producto.nombre or "")[:30]
            categoria = str(producto.categoria.nombre if producto.categoria else "")[
                :15
            ]
            stock = f"{producto.stock_actual:,.2f}" if producto.stock_actual else "0.00"
            unidad = str(
                producto.unidad_medida.codigo if producto.unidad_medida else ""
            )
            costo_unit = (
                f"${producto.costo_unitario:,.2f}"
                if producto.costo_unitario
                else "$0.00"
            )
            valor_total = (
                f"${(producto.stock_actual or 0) * (producto.costo_unitario or 0):,.2f}"
            )

            datos.append(
                [sku, nombre, categoria, stock, unidad, costo_unit, valor_total]
            )

        # Crear tabla
        tabla = Table(
            datos,
            colWidths=[
                1 * inch,
                2.2 * inch,
                1.2 * inch,
                0.9 * inch,
                0.6 * inch,
                1.1 * inch,
                1.3 * inch,
            ],
        )

        tabla.setStyle(
            TableStyle(
                [
                    # Encabezado
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("TOPPADDING", (0, 0), (-1, 0), 8),
                    # Datos
                    ("ALIGN", (0, 1), (-1, -1), "LEFT"),
                    ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#f0f0f0")],
                    ),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
                    ("TOPPADDING", (0, 1), (-1, -1), 6),
                ]
            )
        )

        contenido.append(tabla)

        # Pie de página
        contenido.append(Spacer(1, 0.2 * inch))
        contenido.append(
            Paragraph(
                f"<i>Reporte generado automáticamente el {datetime.now().strftime('%d/%m/%Y a las %H:%M:%S')}</i>",
                estilos["Normal"],
            )
        )

        # Generar PDF
        doc.build(contenido)

        print(f"[+] PDF generado exitosamente")
        print(f"[+] Ubicación: {ruta_pdf}")
        print(f"[+] Productos incluidos: {total_productos}")
        print(f"[+] Total unidades: {total_unidades:,.2f}")
        print(f"[+] Valor total: ${total_valor:,.2f}")

        return ruta_pdf


if __name__ == "__main__":
    try:
        ruta = generar_pdf_inventario()
        if ruta:
            print(f"\nArchivo disponible en: {ruta}")
    except Exception as e:
        print(f"Error al generar PDF: {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
