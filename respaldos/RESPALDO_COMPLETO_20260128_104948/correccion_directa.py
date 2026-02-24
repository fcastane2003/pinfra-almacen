"""
CORRECCIÓN DIRECTA DE STOCKS EN BD SQLITE
Sin depender del servidor Flask
"""

import sqlite3
import openpyxl
from datetime import datetime

# Rutas
BD_PATH = "pinfra.db"
EXCEL_PATH = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"

print("\n" + "=" * 100)
print("CORRECCIÓN DIRECTA DE STOCKS - SQLITE")
print("=" * 100)

# Paso 1: Leer Excel
print("\n[1/3] Leyendo REPORTE_DISCREPANCIAS.xlsx...")
try:
    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb.active
    print(f"✓ Archivo encontrado")
except Exception as e:
    print(f"✗ Error: {e}")
    exit(1)

datos_excel = {}
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    real = ws.cell(row=row_idx, column=7).value

    if real == "PENDIENTE":
        datos_excel[sku] = ("PENDIENTE", nombre)
    else:
        datos_excel[sku] = (real or 0, nombre)

print(f"✓ {len(datos_excel)} productos leídos")

# Paso 2: Conectar a BD y actualizar
print("\n[2/3] Conectando a base de datos...")
try:
    conn = sqlite3.connect(BD_PATH)
    cursor = conn.cursor()
    print(f"✓ Conectado a {BD_PATH}")
except Exception as e:
    print(f"✗ Error de conexión: {e}")
    exit(1)

# Paso 3: Actualizar stocks
print("\n[3/3] Actualizando stocks...\n")

actualizados = 0
pendientes = 0
no_encontrados = 0
cambios = []

for sku, (valor, nombre) in datos_excel.items():
    # Obtener producto actual
    cursor.execute("SELECT id, stock_actual FROM productos WHERE sku = ?", (sku,))
    resultado = cursor.fetchone()

    if not resultado:
        no_encontrados += 1
        continue

    prod_id, stock_anterior = resultado
    stock_anterior = float(stock_anterior) if stock_anterior else 0

    if valor == "PENDIENTE":
        pendientes += 1
    else:
        valor = float(valor)

        if abs(stock_anterior - valor) > 0.001:
            # Actualizar stock
            cursor.execute(
                "UPDATE productos SET stock_actual = ? WHERE id = ?", (valor, prod_id)
            )

            # Registrar movimiento
            cursor.execute(
                """
                INSERT INTO movimientos_inventario 
                (producto_id, tipo, cantidad, referencia_id, referencia_tipo, observaciones, usuario_id, fecha)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    prod_id,
                    "AJUSTE_INVENTARIO",
                    abs(valor - stock_anterior),
                    None,
                    "CORRECCION_EXCEL",
                    f"Ajuste desde REPORTE_DISCREPANCIAS.xlsx: {stock_anterior} → {valor}",
                    1,  # usuario admin (id = 1)
                    datetime.now(),
                ),
            )

            cambios.append(
                {
                    "sku": sku,
                    "nombre": nombre,
                    "anterior": stock_anterior,
                    "actual": valor,
                    "diferencia": valor - stock_anterior,
                }
            )

            actualizados += 1

# Commit
try:
    conn.commit()
    print(f"✓ Cambios guardados exitosamente\n")
except Exception as e:
    print(f"✗ Error al guardar: {e}")
    conn.rollback()
    exit(1)

# Resumen
print("=" * 100)
print("RESUMEN DE CORRECCIÓN")
print("=" * 100)

print(f"\n✓ Productos actualizados: {actualizados}")
print(f"⏳ Productos PENDIENTE (no actualizar): {pendientes}")

if no_encontrados:
    print(f"⚠️  Productos no encontrados: {no_encontrados}")

if cambios:
    print(f"\n📊 Principales cambios de stock:\n")
    cambios.sort(key=lambda x: abs(x["diferencia"]), reverse=True)

    for idx, item in enumerate(cambios[:10], 1):
        print(f"   {idx}. {item['sku']}: {item['nombre']}")
        print(
            f"      {item['anterior']:.2f} → {item['actual']:.2f} (Δ {item['diferencia']:+.2f})"
        )

    if len(cambios) > 10:
        print(f"\n   ... y {len(cambios) - 10} más")

print("\n" + "=" * 100)
print("[✓] CORRECCIÓN COMPLETADA EXITOSAMENTE")
print("=" * 100)

print(
    """
PRÓXIMOS PASOS:

1. Revisar cambios principales (ver arriba)

2. Investigar requisiciones bloqueadas:
   - REQ-230126-025: Escoba plástico grande (PROD-027)
   - REQ-230126-035: Pino del Bosque (PROD-068)
   - REQ-230126-039: Pino del Bosque (PROD-068)

3. Marcar 4 productos como PENDIENTE en el sistema:
   - PROD-086, PROD-087, PROD-098, PROD-099

4. Ejecutar verificación:
   python verificar_correccion_completa.py
"""
)

conn.close()
print("\n")
