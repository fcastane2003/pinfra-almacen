#!/usr/bin/env python3
"""
Script simple para extraer datos reales de la BD
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Inicializar la aplicación
from app import create_app
from src.models import db
from src.models.inventario import Producto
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

        # Productos
        try:
            productos = Producto.query.limit(15).all()
            for p in productos:
                try:
                    datos["productos"].append(
                        {
                            "id": p.id,
                            "sku": p.sku,
                            "nombre": p.nombre,
                            "stock": p.stock_actual,
                            "precio": float(p.precio) if p.precio else 0,
                            "categoria": p.categoria,
                        }
                    )
                except Exception as e:
                    print(f"Error en producto {p.id}: {e}")
                    pass
            print(f"   {len(datos['productos'])} productos")
        except Exception as e:
            print(f"✗ Error con productos: {e}")

        # Requisiciones
        try:
            requisiciones = Requisicion.query.limit(10).all()
            for r in requisiciones:
                try:
                    datos["requisiciones"].append(
                        {
                            "id": r.id,
                            "numero": (
                                r.numero_requisicion
                                if hasattr(r, "numero_requisicion")
                                else f"REQ-{r.id}"
                            ),
                            "usuario": (
                                r.usuario_id if hasattr(r, "usuario_id") else "Usuario"
                            ),
                            "estado": r.estado if hasattr(r, "estado") else "Pendiente",
                        }
                    )
                except Exception as e:
                    pass
            print(f"✓ {len(datos['requisiciones'])} requisiciones")
        except Exception as e:
            print(f"✗ Error con requisiciones: {e}")

        # Órdenes de Compra
        try:
            compras = OrdenCompra.query.limit(10).all()
            for c in compras:
                try:
                    datos["compras"].append(
                        {
                            "id": c.id,
                            "numero": (
                                c.numero_orden
                                if hasattr(c, "numero_orden")
                                else f"OC-{c.id}"
                            ),
                            "proveedor": (
                                c.proveedor_id
                                if hasattr(c, "proveedor_id")
                                else "Proveedor"
                            ),
                            "estado": c.estado if hasattr(c, "estado") else "Pendiente",
                        }
                    )
                except Exception as e:
                    pass
            print(f"✓ {len(datos['compras'])} órdenes de compra")
        except Exception as e:
            print(f"✗ Error con compras: {e}")

        # Usuarios
        try:
            usuarios = Usuario.query.limit(10).all()
            for u in usuarios:
                try:
                    datos["usuarios"].append(
                        {
                            "id": u.id,
                            "nombre": u.nombre,
                            "email": u.email,
                            "rol": (
                                u.rol.nombre
                                if hasattr(u, "rol") and u.rol
                                else "Usuario"
                            ),
                        }
                    )
                except Exception as e:
                    pass
            print(f"✓ {len(datos['usuarios'])} usuarios")
        except Exception as e:
            print(f"✗ Error con usuarios: {e}")

        return datos


def main():
    """Función principal"""
    print("\n[*] Extrayendo datos reales del sistema...\n")

    try:
        datos = extraer_datos()

        # Guardar JSON
        json_file = Path(__file__).parent / "datos_prototipo.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        print(f"\n✓ JSON guardado: {json_file}")

        # Generar JavaScript
        js_content = f"// DATOS REALES DEL SISTEMA ALMACÉN PINFRA\n// Extraído: {Path().cwd()}\n\n"
        js_content += f"const DATOS_SISTEMA = {json.dumps(datos, ensure_ascii=False, indent=2)};\n"

        js_file = Path(__file__).parent / "datos_prototipo.js"
        with open(js_file, "w", encoding="utf-8") as f:
            f.write(js_content)
        print(f"✓ JavaScript guardado: {js_file}")

        print(f"\nResumen:")
        print(f"  • Productos: {len(datos['productos'])}")
        print(f"  • Requisiciones: {len(datos['requisiciones'])}")
        print(f"  • Órdenes de Compra: {len(datos['compras'])}")
        print(f"  • Usuarios: {len(datos['usuarios'])}")
        print(f"\n[✓] Extracción completada\n")

        return datos

    except Exception as e:
        print(f"\n[✗] Error general: {str(e)}\n")
        import traceback

        traceback.print_exc()
        return None


if __name__ == "__main__":
    main()
