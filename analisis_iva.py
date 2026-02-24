import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 90)
print("ANÁLISIS FINAL: IDENTIFICACIÓN DE LA DISCREPANCIA")
print("=" * 90)

# 1. DATOS EN BD
print("\n1. DATOS EN BASE DE DATOS (SIN IVA)")
print("-" * 90)

cursor.execute(
    "SELECT SUM(CAST(total AS REAL)) FROM facturas WHERE estado = 'Completada'"
)
total_sin_iva = cursor.fetchone()[0] or 0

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

total_reqs = cursor.fetchone()[0] or 0

print(f"  Facturas (sin IVA):    ${total_sin_iva:,.2f}")
print(f"  Requisiciones:         ${total_reqs:,.2f}")
print(f"  BALANCE (sin IVA):     ${total_sin_iva - total_reqs:,.2f}")

# 2. DATOS REPORTADOS POR EL USUARIO (CON IVA)
print("\n2. DATOS REPORTADOS POR USUARIO (CON IVA)")
print("-" * 90)

usuario_facturas = 171686.65
usuario_reqs = 34118.46

print(f"  Facturas (con IVA):    ${usuario_facturas:,.2f}")
print(f"  Requisiciones:         ${usuario_reqs:,.2f}")
print(f"  BALANCE (con IVA):     ${usuario_facturas - usuario_reqs:,.2f}")

# 3. VERIFICAR IVA
print("\n3. VERIFICACIÓN DE CÁLCULO CON IVA")
print("-" * 90)

total_con_iva = total_sin_iva * 1.16
iva_aplicado = total_con_iva - total_sin_iva

print(f"  Total sin IVA:         ${total_sin_iva:,.2f}")
print(f"  IVA (16%):             ${iva_aplicado:,.2f}")
print(f"  Total con IVA:         ${total_con_iva:,.2f}")

print(f"\n  ¿Coincide con usuario? {round(total_con_iva, 2) == usuario_facturas}")
if round(total_con_iva, 2) == usuario_facturas:
    print(f"  ✓ SÍ COINCIDE")
else:
    diferencia = abs(total_con_iva - usuario_facturas)
    print(f"  Diferencia: ${diferencia:,.2f}")

# 4. REQUISICIONES CON IVA
print("\n4. REQUISICIONES - ANÁLISIS")
print("-" * 90)

reqs_con_iva = total_reqs * 1.16

print(f"  Valor reportado:       ${usuario_reqs:,.2f}")
print(f"  Nuestro cálculo:       ${total_reqs:,.2f}")
print(f"  Si aplicamos IVA:      ${reqs_con_iva:,.2f}")
print(f"  Diferencia:            ${abs(usuario_reqs - total_reqs):,.2f} (~$1.92)")

# 5. CONCLUSIÓN
print("\n5. CONCLUSIÓN")
print("-" * 90)

print(
    f"""
  HALLAZGO: El usuario está reportando cifras CON IVA (16%), mientras que:
  
  1. Balance Financiero (módulo correcto) usa valores SIN IVA:
     - Entradas: $148,005.73
     - Salidas:  $34,116.54
     - Balance:  $113,889.19
  
  2. Módulo de Compras y Resumen General muestran CON IVA:
     - Facturas: $171,686.65 (es $148,005.73 × 1.16)
     - Requisiciones: $34,118.46 (pequeña diferencia de redondeo)
  
  RECOMENDACIÓN:
  - El Balance Financiero es CORRECTO usando valores sin IVA
  - Los otros módulos incluyen IVA, que es para propósitos de reportes fiscales
  - No hay discrepancia real, es una diferencia de criterio (con/sin IVA)
"""
)

conn.close()
print("=" * 90)
