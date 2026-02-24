"""
Script para actualizar la base de datos con la estructura FIFO completa
- Agregar campos a tabla lotes
- Crear tabla requisiciones_detalle_lotes
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "almacen_pinfra.db")

if not os.path.exists(DB_PATH):
    print(f"❌ Base de datos no encontrada: {DB_PATH}")
    exit(1)

print(f"📊 Actualizando BD para FIFO completo: {DB_PATH}\n")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ============================================================================
# PARTE 1: AGREGAR CAMPOS A TABLA LOTES
# ============================================================================

print("=" * 70)
print("PARTE 1: Actualizando tabla LOTES")
print("=" * 70)

# Revisar estructura actual
cursor.execute("PRAGMA table_info(lotes)")
columns = cursor.fetchall()
existing_columns = {col[1] for col in columns}

new_columns = [
    ("orden_compra_id", "INTEGER"),
    ("factura_id", "INTEGER"),
    ("numero_oc", "VARCHAR(50)"),
    ("numero_factura", "VARCHAR(50)"),
]

for col_name, col_type in new_columns:
    if col_name not in existing_columns:
        print(f"  ➕ Agregando columna '{col_name}' de tipo '{col_type}'")
        try:
            cursor.execute(f"ALTER TABLE lotes ADD COLUMN {col_name} {col_type}")
            print(f"     ✅ Columna '{col_name}' agregada")
        except sqlite3.OperationalError as e:
            print(f"     ⚠️  Error: {e}")
    else:
        print(f"  ✓ Columna '{col_name}' ya existe")

conn.commit()

# ============================================================================
# PARTE 2: CREAR TABLA REQUISICIONES_DETALLE_LOTES
# ============================================================================

print("\n" + "=" * 70)
print("PARTE 2: Creando tabla REQUISICIONES_DETALLE_LOTES")
print("=" * 70)

# Verificar si la tabla ya existe
cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='requisiciones_detalle_lotes'"
)
table_exists = cursor.fetchone()

if table_exists:
    print("  ✓ Tabla 'requisiciones_detalle_lotes' ya existe")
else:
    print("  ➕ Creando tabla 'requisiciones_detalle_lotes'...")

    create_table_sql = """
    CREATE TABLE requisiciones_detalle_lotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        
        -- Links a requisición
        requisicion_id INTEGER NOT NULL,
        requisicion_detalle_id INTEGER NOT NULL,
        
        -- Links a inventario
        producto_id INTEGER NOT NULL,
        lote_id INTEGER NOT NULL,
        
        -- Cantidades y costos
        cantidad_consumida NUMERIC(10, 2) NOT NULL,
        costo_unitario NUMERIC(10, 2) NOT NULL,
        costo_total NUMERIC(12, 2) NOT NULL,
        
        -- Orden FIFO (1=primero, 2=segundo, etc)
        orden_consumo INTEGER NOT NULL,
        
        -- Timestamps
        fecha_consumo DATETIME DEFAULT CURRENT_TIMESTAMP,
        creado_en DATETIME DEFAULT CURRENT_TIMESTAMP,
        actualizado_en DATETIME DEFAULT CURRENT_TIMESTAMP,
        
        -- Foreign keys
        FOREIGN KEY (requisicion_id) REFERENCES requisiciones(id),
        FOREIGN KEY (requisicion_detalle_id) REFERENCES requisiciones_detalle(id),
        FOREIGN KEY (producto_id) REFERENCES productos(id),
        FOREIGN KEY (lote_id) REFERENCES lotes(id)
    )
    """

    try:
        cursor.execute(create_table_sql)
        conn.commit()
        print("     ✅ Tabla 'requisiciones_detalle_lotes' creada")

        # Crear índices
        cursor.execute(
            """
            CREATE INDEX idx_requisicion_detalle_lote 
            ON requisiciones_detalle_lotes(requisicion_id, lote_id)
        """
        )
        cursor.execute(
            """
            CREATE INDEX idx_lote_consumo 
            ON requisiciones_detalle_lotes(lote_id, orden_consumo)
        """
        )
        conn.commit()
        print("     ✅ Índices creados")

    except Exception as e:
        print(f"     ❌ Error creando tabla: {e}")

# ============================================================================
# PARTE 3: VERIFICACIÓN FINAL
# ============================================================================

print("\n" + "=" * 70)
print("PARTE 3: Verificación Final")
print("=" * 70)

# Verificar estructura de lotes
print("\n📋 Estructura actualizada de tabla 'lotes':")
cursor.execute("PRAGMA table_info(lotes)")
columns = cursor.fetchall()
for col in columns:
    print(f"  - {col[1]:<25} ({col[2]})")

# Verificar tabla requisiciones_detalle_lotes
print("\n📋 Estructura de tabla 'requisiciones_detalle_lotes':")
try:
    cursor.execute("PRAGMA table_info(requisiciones_detalle_lotes)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  - {col[1]:<25} ({col[2]})")
except:
    print("  ❌ Tabla no existe")

# Estadísticas
cursor.execute("SELECT COUNT(*) FROM lotes")
count_lotes = cursor.fetchone()[0]
print(f"\n📦 Estadísticas:")
print(f"  - Total de lotes: {count_lotes}")

cursor.execute("SELECT COUNT(*) FROM requisiciones")
count_req = cursor.fetchone()[0]
print(f"  - Total de requisiciones: {count_req}")

try:
    cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle_lotes")
    count_consumos = cursor.fetchone()[0]
    print(f"  - Registros de consumo FIFO: {count_consumos}")
except:
    print(f"  - Registros de consumo FIFO: N/A (tabla nueva)")

conn.close()

print("\n" + "=" * 70)
print("✅ BASE DE DATOS ACTUALIZADA CORRECTAMENTE")
print("=" * 70)
print(
    """
Próximos pasos:
1. Reiniciar el servidor Flask para cargar los nuevos modelos
2. Probar el endpoint FIFO con una requisición
3. Verificar que los consumos se registren correctamente en BD

Para procesar FIFO en una requisición:
  - Marcar requisición como Entregada
  - El sistema procesa automáticamente el consumo FIFO
  - Los registros se guardan en requisiciones_detalle_lotes
"""
)
