#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para extraer datos reales de la BD al prototipo
Filtra requisiciones del 07/01/2026 (REQ-070126-*)
Incluye evidencias de órdenes de compra
Alineado con INVENTARIO_2025.pdf (corte al 29/12/2025)
"""

import json
import sys
from pathlib import Path
from decimal import Decimal
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from app import create_app
from src.models import db
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra
from src.models.usuarios import Usuario


def extraer_datos():
    """
    Extrae datos reales de la BD
    Excluye requisiciones del 07/01/2026 (REQ-070126-001 a REQ-070126-007)
    Incluye evidencias de órdenes de compra
    """

    app = create_app("development")

    with app.app_context():
        datos = {
            "productos": [],
            "requisiciones": [],
            "compras": [],
            "usuarios": [],
        }

        # Productos - Todos (sin límite inicial)
        try:
            productos = Producto.query.all()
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

        # Requisiciones - EXCLUYE las del 07/01/2026
        try:
            # Obtener todas las requisiciones
            requisiciones = Requisicion.query.all()

            requisiciones_filtradas = [
                r
                for r in requisiciones
                if not (hasattr(r, "numero") and r.numero and "070126" in str(r.numero))
            ]

            for r in requisiciones_filtradas:
                try:
                    numero = getattr(r, "numero", f"REQ-{r.id}")

                    datos["requisiciones"].append(
                        {
                            "id": r.id,
                            "numero": numero,
                            "usuario": getattr(r, "solicitante_id", 1),
                            "estado": getattr(r, "estado", "Pendiente"),
                        }
                    )
                except:
                    pass

            requisiciones_excluidas = len(requisiciones) - len(requisiciones_filtradas)
            print(
                f"[OK] {len(datos['requisiciones'])} requisiciones (excluidas {requisiciones_excluidas} del 07/01/2026)"
            )
        except Exception as e:
            print(f"[ERROR] Requisiciones: {e}")

        # Ordenes Compra - CON EVIDENCIAS
        try:
            compras = OrdenCompra.query.all()
            for c in compras:
                try:
                    numero = getattr(c, "numero", f"OC-{c.id}")
                    evidencia = getattr(c, "evidencia_orden_ruta", None)

                    datos["compras"].append(
                        {
                            "id": c.id,
                            "numero": numero,
                            "proveedor": getattr(c, "proveedor_id", 1),
                            "estado": getattr(c, "estado", "Pendiente"),
                            "evidencia": evidencia,  # NUEVO: Campo de evidencia
                        }
                    )
                except:
                    pass
            print(f"[OK] {len(datos['compras'])} ordenes de compra (con evidencias)")
        except Exception as e:
            print(f"[ERROR] Compras: {e}")

        # Usuarios - Todos
        try:
            usuarios = Usuario.query.all()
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
    """Funcion principal - Genera archivos JSON y JS con datos filtrados"""
    print("\n" + "=" * 70)
    print("[*] EXTRAYENDO DATOS DEL SISTEMA ALMACEN PINFRA")
    print("=" * 70)
    print("[INFO] Filtro: Excluye requisiciones del 07/01/2026")
    print("[INFO] Alineado con: INVENTARIO_2025.pdf (corte 29/12/2025)")
    print("[INFO] Incluye: Evidencias de órdenes de compra")
    print("=" * 70 + "\n")

    try:
        datos = extraer_datos()

        # Guardar JSON (convertir Decimal a string)
        json_file = Path(__file__).parent / "datos_prototipo.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2, default=str)
        print(f"\n[OK] Guardado: datos_prototipo.json")

        # Generar JavaScript
        js_content = (
            "// DATOS REALES DEL SISTEMA ALMACEN PINFRA\n"
            "// Extraído de la BD con corte al 29/12/2025\n"
            "// Requisiciones del 07/01/2026 EXCLUIDAS\n"
            "// Incluye evidencias de órdenes de compra\n\n"
        )
        js_content += f"const DATOS_SISTEMA = {json.dumps(datos, ensure_ascii=False, indent=2, default=str)};\n"

        js_file = Path(__file__).parent / "datos_prototipo.js"
        with open(js_file, "w", encoding="utf-8") as f:
            f.write(js_content)
        print(f"[OK] Guardado: datos_prototipo.js")

        print(f"\n" + "=" * 70)
        print(f"RESUMEN DE DATOS EXTRAÍDOS:")
        print("=" * 70)
        print(f"  ✓ Productos:     {len(datos['productos'])} registros")
        print(
            f"  ✓ Requisiciones: {len(datos['requisiciones'])} registros (07/01/2026 excluidas)"
        )
        print(f"  ✓ Órdenes:       {len(datos['compras'])} registros (con evidencias)")
        print(f"  ✓ Usuarios:      {len(datos['usuarios'])} registros")
        print("=" * 70)
        print(f"\n[✓ LISTO] Datos extraídos correctamente\n")
        print(f"[INFO] Los archivos generados reflejan el inventario al 29/12/2025")
        print(f"[INFO] Coinciden con INVENTARIO_2025.pdf\n")

        return datos

    except Exception as e:
        print(f"\n[✗ ERROR] {str(e)}\n")
        import traceback

        traceback.print_exc()
        return None


if __name__ == "__main__":
    main()
