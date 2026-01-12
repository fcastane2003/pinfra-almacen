#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para extraer datos reales de la BD al prototipo
"""

import json
import sys
from pathlib import Path
from decimal import Decimal

sys.path.insert(0, str(Path(__file__).parent))

from app import create_app
from src.models import db
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra
from src.models.usuarios import Usuario


def extraer_datos():
    """Extrae datos reales de la BD"""

    app = create_app("development")

    with app.app_context():
        datos = {
            "productos": [],
            "requisiciones": [],
            "compras": [],
            "usuarios": [],
        }

        # Productos
        try:
            productos = Producto.query.limit(20).all()
            for p in productos:
                try:
                    datos["productos"].append(
                        {
                            "id": p.id,
                            "sku": p.sku,
                            "nombre": p.nombre,
                            "stock": p.stock_actual,
                            "categoria": getattr(p, "categoria", "General"),
                        }
                    )
                except:
                    pass
            print(f"[OK] {len(datos['productos'])} productos")
        except Exception as e:
            print(f"[ERROR] Productos: {e}")

        # Requisiciones
        try:
            requisiciones = Requisicion.query.limit(10).all()
            for r in requisiciones:
                try:
                    datos["requisiciones"].append(
                        {
                            "id": r.id,
                            "numero": getattr(r, "numero_requisicion", f"REQ-{r.id}"),
                            "usuario": getattr(r, "usuario_id", 1),
                            "estado": getattr(r, "estado", "Pendiente"),
                        }
                    )
                except:
                    pass
            print(f"[OK] {len(datos['requisiciones'])} requisiciones")
        except Exception as e:
            print(f"[ERROR] Requisiciones: {e}")

        # Ordenes Compra
        try:
            compras = OrdenCompra.query.limit(10).all()
            for c in compras:
                try:
                    datos["compras"].append(
                        {
                            "id": c.id,
                            "numero": getattr(c, "numero_orden", f"OC-{c.id}"),
                            "proveedor": getattr(c, "proveedor_id", 1),
                            "estado": getattr(c, "estado", "Pendiente"),
                        }
                    )
                except:
                    pass
            print(f"[OK] {len(datos['compras'])} ordenes de compra")
        except Exception as e:
            print(f"[ERROR] Compras: {e}")

        # Usuarios
        try:
            usuarios = Usuario.query.limit(10).all()
            for u in usuarios:
                try:
                    rol_nombre = "Usuario"
                    if hasattr(u, "rol") and u.rol:
                        rol_nombre = u.rol.nombre

                    datos["usuarios"].append(
                        {
                            "id": u.id,
                            "nombre": u.nombre,
                            "email": u.email,
                            "rol": rol_nombre,
                        }
                    )
                except:
                    pass
            print(f"[OK] {len(datos['usuarios'])} usuarios")
        except Exception as e:
            print(f"[ERROR] Usuarios: {e}")

        return datos


def main():
    """Funcion principal"""
    print("\n[*] Extrayendo datos del sistema...\n")

    try:
        datos = extraer_datos()

        # Guardar JSON (convertir Decimal a string)
        json_file = Path(__file__).parent / "datos_prototipo.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2, default=str)
        print(f"\n[OK] Guardado: datos_prototipo.json")

        # Generar JavaScript
        js_content = (
            "// DATOS REALES DEL SISTEMA ALMACEN PINFRA\n// Extraido de la BD\n\n"
        )
        js_content += f"const DATOS_SISTEMA = {json.dumps(datos, ensure_ascii=False, indent=2, default=str)};\n"

        js_file = Path(__file__).parent / "datos_prototipo.js"
        with open(js_file, "w", encoding="utf-8") as f:
            f.write(js_content)
        print(f"[OK] Guardado: datos_prototipo.js")

        print(f"\nResumen:")
        print(f"  - Productos: {len(datos['productos'])}")
        print(f"  - Requisiciones: {len(datos['requisiciones'])}")
        print(f"  - Ordenes: {len(datos['compras'])}")
        print(f"  - Usuarios: {len(datos['usuarios'])}")
        print(f"\n[LISTO] Datos extrayidos correctamente\n")

        return datos

    except Exception as e:
        print(f"\n[ERROR] {str(e)}\n")
        import traceback

        traceback.print_exc()
        return None


if __name__ == "__main__":
    main()
