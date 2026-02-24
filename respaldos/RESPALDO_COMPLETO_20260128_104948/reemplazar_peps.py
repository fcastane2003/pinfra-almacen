#!/usr/bin/env python3
"""Script para reemplazar la función get_analisis_peps_fifo en reportes.py"""

# Leer el archivo
with open("src/routes/reportes.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Encontrar el inicio de la función (línea 706)
inicio = None
fin = None

for i, line in enumerate(lines):
    if "def get_analisis_peps_fifo():" in line:
        inicio = i
    elif (
        inicio is not None
        and line.strip().startswith("def ")
        and "get_analisis_peps_fifo" not in line
    ):
        fin = i
        break

if inicio is not None:
    print(f"Encontrada función en línea {inicio + 1}")

    # Nueva función
    nueva_funcion = '''@reportes_bp.route("/analisis-peps-fifo", methods=["GET"])
@jwt_required_flexible()
def get_analisis_peps_fifo():
    """
    Análisis PEPS/FIFO de los productos en almacén - CON DATOS REALES DE LOTES
    PEPS (Primero en Entrar, Primero en Salir) = FIFO
    """
    try:
        from src.models.inventario import Lote

        # Obtener productos con stock > 0
        productos = Producto.query.filter(Producto.stock_actual > 0).all()
        analisis = []

        for p in productos:
            # Obtener lotes del producto ordenados por fecha de entrada (FIFO)
            lotes = (
                Lote.query.filter_by(producto_id=p.id)
                .order_by(Lote.fecha_entrada.asc())
                .all()
            )

            # Construir lista de lotes con datos reales
            lotes_data = []
            fecha_entrada_mas_antigua = None

            for lote in lotes:
                if lote.cantidad_disponible > 0:
                    lotes_data.append(
                        {
                            "lote_id": lote.id,
                            "codigo_lote": lote.codigo_lote,
                            "cantidad": float(lote.cantidad_disponible),
                            "costo_unitario": float(lote.costo_unitario),
                            "fecha_entrada": (
                                lote.fecha_entrada.isoformat()
                                if lote.fecha_entrada
                                else None
                            ),
                            "fecha_vencimiento": (
                                lote.fecha_vencimiento.isoformat()
                                if lote.fecha_vencimiento
                                else None
                            ),
                            "valor_lote": float(lote.cantidad_disponible)
                            * float(lote.costo_unitario),
                        }
                    )
                    if fecha_entrada_mas_antigua is None:
                        fecha_entrada_mas_antigua = lote.fecha_entrada

            # Si no hay lotes, usar stock actual
            if not lotes_data and float(p.stock_actual) > 0:
                lotes_data.append(
                    {
                        "lote_id": None,
                        "codigo_lote": "SIN-LOTE-ASIGNADO",
                        "cantidad": float(p.stock_actual),
                        "costo_unitario": float(
                            p.costo_promedio or p.costo_unitario or 0
                        ),
                        "fecha_entrada": None,
                        "fecha_vencimiento": None,
                        "valor_lote": float(p.stock_actual)
                        * float(p.costo_promedio or p.costo_unitario or 0),
                    }
                )

            stock_actual = float(p.stock_actual) or 0
            costo_unitario = float(p.costo_promedio or p.costo_unitario or 0)

            analisis.append(
                {
                    "producto_id": p.id,
                    "sku": p.sku,
                    "nombre": p.nombre,
                    "stock_actual": stock_actual,
                    "costo_unitario": costo_unitario,
                    "valor_total_inventario": stock_actual * costo_unitario,
                    "fecha_entrada_mas_antigua": (
                        fecha_entrada_mas_antigua.isoformat()
                        if fecha_entrada_mas_antigua
                        else None
                    ),
                    "lotes": lotes_data,
                }
            )

        return (
            jsonify(
                {
                    "success": True,
                    "data": analisis,
                    "resumen": {
                        "productos_analizados": len(analisis),
                    },
                }
            ),
            200,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


'''

    # Reemplazar las líneas
    if fin is None:
        fin = len(lines)

    nuevas_lineas = lines[:inicio] + [nueva_funcion] + lines[fin:]

    # Guardar
    with open("src/routes/reportes.py", "w", encoding="utf-8") as f:
        f.writelines(nuevas_lineas)

    print(f"✅ Función reemplazada exitosamente")
    print(f"   Antes: líneas {inicio + 1}-{fin}")
    print(f"   Después: nueva función de {len(nueva_funcion.splitlines())} líneas")
else:
    print("❌ No se encontró la función get_analisis_peps_fifo")
