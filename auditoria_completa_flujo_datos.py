import sqlite3
from collections import defaultdict

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

print("=== AUDITORÍA COMPLETA DEL FLUJO DE DATOS DE INVENTARIO ===")
print("=" * 80)

# Obtener todos los productos
c.execute("SELECT id, nombre FROM productos ORDER BY nombre")
productos = c.fetchall()

print(f"Analizando {len(productos)} productos...")
print()

# Estructura para almacenar datos de auditoría
auditoria_productos = []

for producto_id, nombre in productos:
    # 1. INVENTARIO INICIAL
    c.execute(
        """
        SELECT SUM(cantidad) as total_inicial
        FROM movimientos_inventario
        WHERE producto_id = ? AND tipo = 'INVENTARIO_INICIAL'
    """,
        (producto_id,),
    )
    inicial_result = c.fetchone()
    inventario_inicial = inicial_result[0] if inicial_result[0] else 0

    # 2. ENTRADAS POR FACTURAS
    c.execute(
        """
        SELECT SUM(mi.cantidad) as total_entradas
        FROM movimientos_inventario mi
        JOIN facturas f ON mi.referencia_id = f.id
        WHERE mi.producto_id = ?
        AND mi.referencia_tipo = 'factura'
        AND mi.tipo = 'ENTRADA'
        AND f.estado = 'Completada'
    """,
        (producto_id,),
    )
    entradas_result = c.fetchone()
    entradas_facturas = entradas_result[0] if entradas_result[0] else 0

    # 3. SALIDAS POR REQUISICIONES ENTREGADAS
    c.execute(
        """
        SELECT SUM(mi.cantidad) as total_salidas
        FROM movimientos_inventario mi
        JOIN requisiciones r ON mi.referencia_id = r.id
        WHERE mi.producto_id = ?
        AND mi.referencia_tipo = 'requisicion'
        AND mi.tipo = 'SALIDA'
        AND r.estado = 'Entregada'
    """,
        (producto_id,),
    )
    salidas_result = c.fetchone()
    salidas_requisiciones = salidas_result[0] if salidas_result[0] else 0

    # 4. AJUSTES (si existen)
    c.execute(
        """
        SELECT SUM(cantidad) as total_ajustes
        FROM movimientos_inventario
        WHERE producto_id = ? AND tipo = 'AJUSTE'
    """,
        (producto_id,),
    )
    ajustes_result = c.fetchone()
    ajustes = ajustes_result[0] if ajustes_result[0] else 0

    # 5. INVENTARIO FINAL CALCULADO
    inventario_final_calculado = (
        inventario_inicial + entradas_facturas - salidas_requisiciones + ajustes
    )

    # 6. INVENTARIO FINAL ACTUAL (según el sistema)
    c.execute(
        """
        SELECT stock_actual
        FROM productos
        WHERE id = ?
    """,
        (producto_id,),
    )
    final_actual_result = c.fetchone()
    inventario_final_actual = final_actual_result[0] if final_actual_result[0] else 0

    # 7. DIFERENCIA
    diferencia = inventario_final_actual - inventario_final_calculado

    # Almacenar datos para análisis
    auditoria_productos.append(
        {
            "id": producto_id,
            "nombre": nombre,
            "inicial": inventario_inicial,
            "entradas": entradas_facturas,
            "salidas": salidas_requisiciones,
            "ajustes": ajustes,
            "final_calculado": inventario_final_calculado,
            "final_actual": inventario_final_actual,
            "diferencia": diferencia,
        }
    )

conn.close()

# ANÁLISIS DE RESULTADOS
print("RESUMEN DE AUDITORÍA:")
print("=" * 80)

productos_correctos = [p for p in auditoria_productos if abs(p["diferencia"]) < 0.01]
productos_incorrectos = [p for p in auditoria_productos if abs(p["diferencia"]) >= 0.01]

print(f"✅ Productos con balances correctos: {len(productos_correctos)}")
print(f"❌ Productos con balances incorrectos: {len(productos_incorrectos)}")
porcentaje_correctos = (
    (len(productos_correctos) / len(auditoria_productos)) * 100
    if auditoria_productos
    else 0
)
print(".1f")
print()

if productos_incorrectos:
    print("PRODUCTOS CON PROBLEMAS:")
    print("-" * 100)
    print(
        "Producto               | Inicial | Entradas | Salidas | Ajustes | Calc | Actual | Dif"
    )
    print("-" * 100)

    for prod in sorted(
        productos_incorrectos, key=lambda x: abs(x["diferencia"]), reverse=True
    )[:20]:
        print("15")

    if len(productos_incorrectos) > 20:
        print(f"... y {len(productos_incorrectos) - 20} productos más")
    print()

# ANÁLISIS DETALLADO POR CATEGORÍA
print("ANÁLISIS POR CATEGORÍA DE PROBLEMAS:")
print("=" * 40)

productos_sin_movimientos = [
    p
    for p in auditoria_productos
    if p["inicial"] == 0 and p["entradas"] == 0 and p["salidas"] == 0
]
productos_solo_inicial = [
    p
    for p in auditoria_productos
    if p["inicial"] > 0 and p["entradas"] == 0 and p["salidas"] == 0
]
productos_con_entradas = [p for p in auditoria_productos if p["entradas"] > 0]
productos_con_salidas = [p for p in auditoria_productos if p["salidas"] > 0]

print(f"📦 Productos sin movimientos: {len(productos_sin_movimientos)}")
print(f"🏭 Productos solo con inventario inicial: {len(productos_solo_inicial)}")
print(f"📥 Productos con entradas por facturas: {len(productos_con_entradas)}")
print(f"📤 Productos con salidas por requisiciones: {len(productos_con_salidas)}")
print()

# VALIDACIÓN DE CONSISTENCIA
print("VALIDACIÓN DE CONSISTENCIA DE DATOS:")
print("=" * 40)

# Verificar que no hay movimientos huérfanos
c = sqlite3.connect("instance/almacen_pinfra.db").cursor()

# Movimientos de entrada sin factura correspondiente
c.execute(
    """
    SELECT COUNT(*) FROM movimientos_inventario mi
    LEFT JOIN facturas f ON mi.referencia_id = f.id AND mi.referencia_tipo = 'factura'
    WHERE mi.tipo = 'ENTRADA' AND mi.referencia_tipo = 'factura' AND f.id IS NULL
"""
)
movimientos_entrada_huerfanos = c.fetchone()[0]

# Movimientos de salida sin requisición correspondiente
c.execute(
    """
    SELECT COUNT(*) FROM movimientos_inventario mi
    LEFT JOIN requisiciones r ON mi.referencia_id = r.id AND mi.referencia_tipo = 'requisicion'
    WHERE mi.tipo = 'SALIDA' AND mi.referencia_tipo = 'requisicion' AND r.id IS NULL
"""
)
movimientos_salida_huerfanos = c.fetchone()[0]

print(f"🔍 Movimientos de entrada huérfanos: {movimientos_entrada_huerfanos}")
print(f"🔍 Movimientos de salida huérfanos: {movimientos_salida_huerfanos}")

# Verificar facturas completadas sin movimientos
c.execute(
    """
    SELECT COUNT(*) FROM facturas f
    WHERE f.estado = 'Completada'
    AND NOT EXISTS (
        SELECT 1 FROM movimientos_inventario mi
        WHERE mi.referencia_id = f.id AND mi.referencia_tipo = 'factura'
    )
"""
)
facturas_sin_movimientos = c.fetchone()[0]

# Verificar requisiciones entregadas sin movimientos
c.execute(
    """
    SELECT COUNT(*) FROM requisiciones r
    WHERE r.estado = 'Entregada'
    AND NOT EXISTS (
        SELECT 1 FROM movimientos_inventario mi
        WHERE mi.referencia_id = r.id AND mi.referencia_tipo = 'requisicion'
    )
"""
)
requisiciones_sin_movimientos = c.fetchone()[0]

print(f"📄 Facturas completadas sin movimientos: {facturas_sin_movimientos}")
print(f"📋 Requisiciones entregadas sin movimientos: {requisiciones_sin_movimientos}")
print()

# ANÁLISIS DE FLUJO POR PRODUCTO
print("ANÁLISIS DE FLUJO DE DATOS POR PRODUCTO:")
print("=" * 45)

total_inicial_sistema = sum(p["inicial"] for p in auditoria_productos)
total_entradas_sistema = sum(p["entradas"] for p in auditoria_productos)
total_salidas_sistema = sum(p["salidas"] for p in auditoria_productos)
total_ajustes_sistema = sum(p["ajustes"] for p in auditoria_productos)
total_final_calculado = sum(p["final_calculado"] for p in auditoria_productos)
total_final_actual = sum(p["final_actual"] for p in auditoria_productos)

print()
print("RESUMEN GLOBAL:")
print(f"  Inventario Inicial Total: {total_inicial_sistema}")
print(f"  Entradas por Facturas: {total_entradas_sistema}")
print(f"  Salidas por Requisiciones: {total_salidas_sistema}")
print(f"  Ajustes: {total_ajustes_sistema}")
print(f"  Inventario Final Calculado: {total_final_calculado}")
print(f"  Inventario Final Actual: {total_final_actual}")
print(f"  Diferencia Global: {total_final_actual - total_final_calculado}")
print()

# VALIDACIÓN FINAL
print("VALIDACIÓN FINAL:")
print("=" * 20)
if abs(total_final_actual - total_final_calculado) < 0.01:
    print("✅ LOS TOTALES GLOBALES COINCIDEN - El sistema está balanceado")
else:
    print("❌ LOS TOTALES GLOBALES NO COINCIDEN - Hay inconsistencias globales")

if len(productos_incorrectos) == 0:
    print("✅ TODOS los productos tienen balances correctos")
else:
    print(f"❌ {len(productos_incorrectos)} productos tienen balances incorrectos")

print("\n" + "=" * 80)
print("AUDITORÍA COMPLETA FINALIZADA")
print("=" * 80)
