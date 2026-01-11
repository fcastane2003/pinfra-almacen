#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para probar el endpoint de trazabilidad FIFO
"""
import sys
import json
from app import app, db
from src.models.inventario import Producto, LoteInventario, MovimientoInventario


def test_trazabilidad():
    """Probar si hay datos de trazabilidad en la BD"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("DIAGNÓSTICO DE TRAZABILIDAD FIFO")
        print("=" * 80)

        # 1. Verificar productos
        print("\n1. PRODUCTOS EN BD:")
        productos = db.session.query(Producto).all()
        print(f"   Total productos: {len(productos)}")

        if productos:
            for p in productos[:3]:
                print(f"   - ID: {p.id}, Nombre: {p.nombre}, SKU: {p.sku}")
        else:
            print("   ⚠️ NO HAY PRODUCTOS EN BD")
            return

        # 2. Verificar lotes por producto
        print("\n2. LOTES DISPONIBLES:")
        for producto in productos[:3]:
            lotes = (
                db.session.query(LoteInventario)
                .filter_by(producto_id=producto.id)
                .all()
            )
            print(f"\n   Producto {producto.nombre} (ID: {producto.id}):")
            print(f"   - Total lotes: {len(lotes)}")
            if lotes:
                for lote in lotes[:3]:
                    print(
                        f"     * Lote {lote.numero_lote}: qty={lote.cantidad}, disponible={lote.cantidad_disponible}"
                    )
            else:
                print(f"     ⚠️ SIN LOTES PARA ESTE PRODUCTO")

        # 3. Verificar movimientos
        print("\n3. MOVIMIENTOS DE INVENTARIO:")
        movimientos = db.session.query(MovimientoInventario).all()
        print(f"   Total movimientos: {len(movimientos)}")
        if movimientos:
            for mov in movimientos[:5]:
                print(
                    f"   - Tipo: {mov.tipo}, Producto: {mov.producto_id}, Qty: {mov.cantidad}"
                )

        # 4. Simular llamada al endpoint
        print("\n4. SIMULANDO ENDPOINT:")
        if productos:
            producto_id = productos[0].id
            print(f"   Probando con producto ID: {producto_id}")

            with app.test_client() as client:
                # Obtener token
                response = client.post(
                    "/api/auth/login",
                    json={"username": "admin", "password": "admin123"},
                    content_type="application/json",
                )

                if response.status_code == 200:
                    token = response.get_json().get("token")
                    print(f"   ✅ Token obtenido")

                    # Llamar endpoint trazabilidad
                    response = client.get(
                        f"/api/inventario/trazabilidad/resumen/{producto_id}",
                        headers={"Authorization": f"Bearer {token}"},
                    )

                    print(f"   Status: {response.status_code}")
                    data = response.get_json()
                    print(
                        f"   Respuesta: {json.dumps(data, indent=2, ensure_ascii=False)}"
                    )
                else:
                    print(f"   ❌ Error en login: {response.status_code}")


if __name__ == "__main__":
    test_trazabilidad()
