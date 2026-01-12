#!/usr/bin/env python3
"""
Script para extraer datos reales del sistema y generar código JavaScript
para el prototipo que refleje el sistema real
"""

import json
import sys
import os
from pathlib import Path

# Agregar el directorio al path
sys.path.insert(0, str(Path(__file__).parent))

# Inicializar la aplicación
from app import create_app
from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra
from src.models.usuarios import Usuario


def extraer_datos():
    """Extrae datos reales de la BD para el prototipo"""

    app = create_app("development")

    with app.app_context():
        datos = {
            "productos": [],
            "requisiciones": [],
            "compras": [],
            "usuarios": [],
            "estadisticas": {},
        }

        print("[*] Extrayendo Productos...")
        productos = Producto.query.limit(10).all()
        for p in productos:
            datos["productos"].append(
                {
                    "id": p.id,
                    "sku": p.sku,
                    "nombre": p.nombre,
                    "descripcion": p.descripcion,
                    "stock_actual": p.stock_actual,
                    "stock_minimo": p.stock_minimo,
                    "precio": float(p.precio) if p.precio else 0,
                    "categoria": p.categoria,
                    "proveedor": p.proveedor_predeterminado,
                }
            )
        print(f"   [OK] {len(datos['productos'])} productos extraídos")

        print("[*] Extrayendo Requisiciones...")
        requisiciones = Requisicion.query.limit(10).all()
        for r in requisiciones:
            datos["requisiciones"].append(
                {
                    "id": r.id,
                    "numero": r.numero_requisicion,
                    "fecha": r.fecha_creacion.isoformat() if r.fecha_creacion else "",
                    "solicitante": (
                        r.solicitante if hasattr(r, "solicitante") else "Usuario"
                    ),
                    "estado": r.estado if hasattr(r, "estado") else "Pendiente",
                    "departamento": (
                        r.departamento if hasattr(r, "departamento") else "General"
                    ),
                }
            )
        print(f"   [OK] {len(datos['requisiciones'])} requisiciones extraídas")

        print("[*] Extrayendo Compras...")
        compras = OrdenCompra.query.limit(10).all()
        for c in compras:
            datos["compras"].append(
                {
                    "id": c.id,
                    "numero": (
                        c.numero_orden if hasattr(c, "numero_orden") else f"OC-{c.id}"
                    ),
                    "proveedor": (
                        c.proveedor if hasattr(c, "proveedor") else "Proveedor"
                    ),
                    "monto": (
                        float(c.monto_total)
                        if hasattr(c, "monto_total") and c.monto_total
                        else 0
                    ),
                    "estado": c.estado if hasattr(c, "estado") else "Pendiente",
                    "fecha": (
                        c.fecha_creacion.isoformat()
                        if hasattr(c, "fecha_creacion") and c.fecha_creacion
                        else ""
                    ),
                }
            )
        print(f"   [OK] {len(datos['compras'])} compras extraídas")

        print("[*] Extrayendo Usuarios...")
        usuarios = Usuario.query.limit(10).all()
        for u in usuarios:
            datos["usuarios"].append(
                {
                    "id": u.id,
                    "nombre": u.nombre,
                    "email": u.email,
                    "rol": u.rol if hasattr(u, "rol") else "Usuario",
                    "departamento": (
                        u.departamento if hasattr(u, "departamento") else "General"
                    ),
                    "activo": u.activo if hasattr(u, "activo") else True,
                }
            )
        print(f"   [OK] {len(datos['usuarios'])} usuarios extraídos")

        # Estadísticas
        print("[*] Calculando estadísticas...")
        datos["estadisticas"] = {
            "total_productos": Producto.query.count(),
            "total_requisiciones": Requisicion.query.count(),
            "total_compras": Compra.query.count(),
            "total_usuarios": Usuario.query.count(),
            "stock_bajo": Producto.query.filter(
                Producto.stock_actual < Producto.stock_minimo
            ).count(),
            "stock_cero": Producto.query.filter(Producto.stock_actual == 0).count(),
        }

        return datos


def generar_javascript(datos):
    """Genera el código JavaScript con los datos extraídos"""

    js_code = (
        """
// DATOS REALES DEL SISTEMA ALMACÉN PINFRA
// Extraído de la base de datos en tiempo real

const PRODUCTOS = """
        + json.dumps(datos["productos"], ensure_ascii=False, indent=2)
        + """;

const REQUISICIONES = """
        + json.dumps(datos["requisiciones"], ensure_ascii=False, indent=2)
        + """;

const COMPRAS = """
        + json.dumps(datos["compras"], ensure_ascii=False, indent=2)
        + """;

const USUARIOS = """
        + json.dumps(datos["usuarios"], ensure_ascii=False, indent=2)
        + """;

const ESTADISTICAS = """
        + json.dumps(datos["estadisticas"], ensure_ascii=False, indent=2)
        + """;
"""
    )

    return js_code


def main():
    """Función principal"""
    print("\n" + "=" * 60)
    print("EXTRAYENDO DATOS REALES DEL SISTEMA ALMACÉN PINFRA")
    print("=" * 60 + "\n")

    try:
        datos = extraer_datos()

        print("\n[*] Generando código JavaScript...")
        js_code = generar_javascript(datos)

        # Guardar en archivo
        output_file = Path(__file__).parent / "datos_prototipo.js"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(js_code)

        print(f"   [OK] Datos guardados en: {output_file}")

        # Mostrar resumen
        print("\n" + "=" * 60)
        print("RESUMEN DE DATOS EXTRAÍDOS")
        print("=" * 60)
        print(f"✓ Productos: {len(datos['productos'])} registros")
        print(f"✓ Requisiciones: {len(datos['requisiciones'])} registros")
        print(f"✓ Compras: {len(datos['compras'])} registros")
        print(f"✓ Usuarios: {len(datos['usuarios'])} registros")
        print(f"\nEstadísticas:")
        print(f"  • Total productos: {datos['estadisticas']['total_productos']}")
        print(f"  • Stock bajo: {datos['estadisticas']['stock_bajo']}")
        print(f"  • Sin stock: {datos['estadisticas']['stock_cero']}")
        print(
            f"  • Total requisiciones: {datos['estadisticas']['total_requisiciones']}"
        )
        print(f"  • Total compras: {datos['estadisticas']['total_compras']}")
        print(f"  • Total usuarios: {datos['estadisticas']['total_usuarios']}")
        print("\n[✓] Proceso completado exitosamente\n")

        return datos

    except Exception as e:
        print(f"\n[✗] Error: {str(e)}")
        import traceback

        traceback.print_exc()
        return None


if __name__ == "__main__":
    main()
