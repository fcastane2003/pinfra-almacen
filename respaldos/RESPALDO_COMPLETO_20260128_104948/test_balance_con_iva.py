import sqlite3
import sys

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 90)
print("TEST: BALANCE FINANCIERO CON IVA (16%)")
print("=" * 90)

# 1. Facturas sin IVA
cursor.execute(
    "SELECT SUM(CAST(total AS REAL)) FROM facturas WHERE estado = 'Completada'"
)
total_facturas_sin_iva = cursor.fetchone()[0] or 0

# 2. Requisiciones sin IVA
cursor.execute(
    """
SELECT SUM(CAST(COALESCE(rd.cantidad_entregada, rd.cantidad_solicitada, 0) * 
                COALESCE(p.costo_promedio, p.costo_unitario, 0) AS REAL))
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
WHERE r.estado IN ("Recibida", "recibida")
"""
)
total_requisiciones_sin_iva = cursor.fetchone()[0] or 0

# 3. Aplicar IVA
total_facturas_con_iva = total_facturas_sin_iva * 1.16
total_requisiciones_con_iva = total_requisiciones_sin_iva * 1.16

# 4. Calcular balance
balance_sin_iva = total_facturas_sin_iva - total_requisiciones_sin_iva
balance_con_iva = total_facturas_con_iva - total_requisiciones_con_iva

print("\n📊 DATOS SIN IVA (Base de datos)")
print("-" * 90)
print(f"  Facturas:        ${total_facturas_sin_iva:,.2f}")
print(f"  Requisiciones:   ${total_requisiciones_sin_iva:,.2f}")
print(f"  Balance:         ${balance_sin_iva:,.2f}")

print("\n📊 DATOS CON IVA (16%) - NUEVO FORMATO")
print("-" * 90)
print(f"  Facturas:        ${total_facturas_con_iva:,.2f}")
print(f"  Requisiciones:   ${total_requisiciones_con_iva:,.2f}")
print(f"  Balance:         ${balance_con_iva:,.2f}")

print("\n✅ VALIDACIÓN CONTRA DATOS DEL USUARIO")
print("-" * 90)
usuario_facturas = 171686.65
usuario_requisiciones = 34118.46
usuario_balance = usuario_facturas - usuario_requisiciones

print(f"  Facturas (usuario):        ${usuario_facturas:,.2f}")
print(f"  Nuestro cálculo:           ${total_facturas_con_iva:,.2f}")
print(
    f"  ¿Coinciden? {abs(round(total_facturas_con_iva, 2) - usuario_facturas) < 0.01}"
)

print(f"\n  Requisiciones (usuario):   ${usuario_requisiciones:,.2f}")
print(f"  Nuestro cálculo:           ${total_requisiciones_con_iva:,.2f}")
print(
    f"  Diferencia:                ${abs(total_requisiciones_con_iva - usuario_requisiciones):,.2f}"
)

print(f"\n  Balance (usuario):         ${usuario_balance:,.2f}")
print(f"  Nuestro cálculo:           ${balance_con_iva:,.2f}")
print(f"  ¿Coinciden? {abs(round(balance_con_iva, 2) - usuario_balance) < 0.01}")

print("\n" + "=" * 90)
print("✅ CAMBIOS REALIZADOS EN REPORTES.PY:")
print("=" * 90)
print(
    """
1. get_balance_financiero():
   - Multiplicar total_facturas × 1.16
   - Multiplicar total_requisiciones × 1.16

2. get_requisiciones_desglosadas():
   - Multiplicar subtotal_req × 1.16 (cada requisición)
   - Multiplicar total_general × 1.16

3. exportar_balance_excel():
   - Multiplicar total_facturas × 1.16
   - Multiplicar total_requisiciones × 1.16

4. exportar_balance_pdf():
   - Multiplicar total_facturas × 1.16
   - Multiplicar subtotal_req × 1.16 (cada requisición)
   - Multiplicar total_requisiciones × 1.16

✨ RESULTADO: Todas las cifras ahora incluyen IVA (16%)
"""
)

conn.close()
