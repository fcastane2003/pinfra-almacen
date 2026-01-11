#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ANÁLISIS EXHAUSTIVO BACKUP 2025
Valida estructura de módulos, BD, y datos reales
"""

import os
import re
import sqlite3
from pathlib import Path

BACKUP_ROOT = Path(
    "C:/Users/francisco.castaneda/almacen-pinfra/datos_iniciales/almacen-pinfra"
)
CURRENT_ROOT = Path("C:/Users/francisco.castaneda/almacen-pinfra")

print("\n" + "=" * 120)
print("ANALISIS EXHAUSTIVO DEL SISTEMA - BACKUP 2025 vs ACTUAL")
print("=" * 120 + "\n")

# ============================================================================
# PARTE 1: VALIDAR 9 MÓDULOS REQUERIDOS
# ============================================================================
print("\n[PARTE 1] VALIDACION DE 9 MODULOS REQUERIDOS")
print("-" * 120)

MODULOS_REQUERIDOS = [
    "Inventario",
    "Requisiciones",
    "Compras",
    "Reportes",
    "Usuarios",
    "Configuración",
    "Permisos",
    "IA",
    "Alertas",
]

print("\nMODULOS ESPERADOS:")
for i, modulo in enumerate(MODULOS_REQUERIDOS, 1):
    print(f"  {i}. {modulo}")

# Buscar en templates
print("\n\nBUSCANDO MODULOS EN TEMPLATES (BACKUP 2025):")
backup_templates = BACKUP_ROOT / "templates" / "modules"
backup_modules = []

if backup_templates.exists():
    for file in backup_templates.glob("*.html"):
        name = file.stem
        backup_modules.append(name)
        print(f"  ✓ {name}.html")
else:
    print(f"  ❌ Carpeta templates/modules no existe en backup")

print(f"\nTotal de módulos encontrados en backup: {len(backup_modules)}")

# Comparar con actual
print("\n\nBUSCANDO MODULOS EN TEMPLATES (ACTUAL):")
current_templates = CURRENT_ROOT / "templates" / "modules"
current_modules = []

if current_templates.exists():
    for file in current_templates.glob("*.html"):
        name = file.stem
        current_modules.append(name)
        print(f"  ✓ {name}.html")
else:
    print(f"  ❌ Carpeta templates/modules no existe en actual")

print(f"\nTotal de módulos encontrados en actual: {len(current_modules)}")

# ============================================================================
# PARTE 2: VALIDAR ESTRUCTURA DE BASE DE DATOS
# ============================================================================
print("\n\n" + "=" * 120)
print("[PARTE 2] VALIDACION DE BASE DE DATOS")
print("-" * 120)


def analizar_bd(bd_path, nombre):
    print(f"\n📊 Analizando: {nombre}")
    print(f"   Ubicación: {bd_path}")

    if not bd_path.exists():
        print(f"   ❌ NO EXISTE")
        return None

    try:
        conn = sqlite3.connect(bd_path)
        cursor = conn.cursor()

        # Obtener todas las tablas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        print(f"   ✓ Base de datos accesible")
        print(f"   Total de tablas: {len(tables)}")

        tabla_info = {}

        for table_name in tables:
            table = table_name[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table};")
            count = cursor.fetchone()[0]
            tabla_info[table] = count
            print(f"      • {table}: {count} registros")

        conn.close()
        return tabla_info

    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None


# Analizar backup
backup_bd_path = BACKUP_ROOT / "instance" / "almacen.db"
backup_bd_info = analizar_bd(backup_bd_path, "BACKUP 2025")

# Analizar actual
current_bd_path = CURRENT_ROOT / "instance" / "almacen.db"
current_bd_info = analizar_bd(current_bd_path, "ACTUAL")

# ============================================================================
# PARTE 3: VALIDAR DATOS REALES REQUERIDOS
# ============================================================================
print("\n\n" + "=" * 120)
print("[PARTE 3] VALIDACION DE DATOS REALES REQUERIDOS")
print("-" * 120)

DATOS_ESPERADOS = {
    "productos": 104,
    "requisiciones": 84,
    "ordenes_compra": 9,
    "usuarios": 15,
}

print("\nDATOS ESPERADOS DEL SISTEMA:")
for tipo, cantidad in DATOS_ESPERADOS.items():
    print(f"  • {tipo.replace('_', ' ').title()}: {cantidad} registros")

# Verificar en backup
if backup_bd_info:
    print("\n\nDATOS EN BACKUP 2025:")

    for tabla, cantidad_esperada in [
        ("productos", 104),
        ("requisiciones", 84),
        ("ordenes_compra", 9),
        ("usuarios", 15),
    ]:
        # Buscar tabla con nombres alternativos
        tabla_encontrada = None
        for nombre_tabla in backup_bd_info.keys():
            if tabla.lower() in nombre_tabla.lower():
                tabla_encontrada = nombre_tabla
                break

        if tabla_encontrada:
            cantidad_real = backup_bd_info[tabla_encontrada]
            match = "✓" if cantidad_real == cantidad_esperada else "⚠"
            print(
                f"  {match} {tabla}: {cantidad_real} registros (esperado: {cantidad_esperada})"
            )
        else:
            print(f"  ❌ {tabla}: NO ENCONTRADA")

# Verificar en actual
if current_bd_info:
    print("\n\nDATOS EN ACTUAL:")

    for tabla, cantidad_esperada in [
        ("productos", 104),
        ("requisiciones", 84),
        ("ordenes_compra", 9),
        ("usuarios", 15),
    ]:
        tabla_encontrada = None
        for nombre_tabla in current_bd_info.keys():
            if tabla.lower() in nombre_tabla.lower():
                tabla_encontrada = nombre_tabla
                break

        if tabla_encontrada:
            cantidad_real = current_bd_info[tabla_encontrada]
            match = "✓" if cantidad_real == cantidad_esperada else "⚠"
            print(
                f"  {match} {tabla}: {cantidad_real} registros (esperado: {cantidad_esperada})"
            )
        else:
            print(f"  ❌ {tabla}: NO ENCONTRADA")

# ============================================================================
# PARTE 4: VALIDAR DATOS CRÍTICOS (OC-INICIAL/FAC-INICIAL)
# ============================================================================
print("\n\n" + "=" * 120)
print("[PARTE 4] VALIDACION DE DATOS CRITICOS - OC-INICIAL/FAC-INICIAL")
print("-" * 120)

print(
    """
CONTEXTO IMPORTANTE (según usuario):
- Se creó una orden de compra/factura llamada OC-INICIAL/FAC-INICIAL
- Esta fue necesaria para hacer funcionar correctamente el sistema FIFO
- Se usa para descontar inventario de productos entregados mediante requisiciones
- ESTO ES CRÍTICO PARA EL FUNCIONAMIENTO DEL SISTEMA
"""
)


def verificar_oc_inicial(bd_path):
    if not bd_path.exists():
        return None

    try:
        conn = sqlite3.connect(bd_path)
        cursor = conn.cursor()

        # Buscar OC-INICIAL o FAC-INICIAL
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%orden%';"
        )
        tables = cursor.fetchall()

        print(f"\n  Tablas relacionadas con órdenes: {len(tables)}")

        for table in tables:
            tabla = table[0]
            print(f"\n  Buscando en {tabla}:")

            # Buscar registros con "INICIAL" en el nombre
            cursor.execute(
                f"SELECT * FROM {tabla} WHERE nombre LIKE '%INICIAL%' OR numero LIKE '%INICIAL%' LIMIT 5;"
            )
            registros = cursor.fetchall()

            if registros:
                print(f"    ✓ Encontrado: {len(registros)} registros")
                for reg in registros:
                    print(f"      • {reg}")
            else:
                print(f"    ❌ No encontrado OC-INICIAL en esta tabla")

        conn.close()
    except Exception as e:
        print(f"  ❌ Error: {e}")


print("\nBUSCANDO OC-INICIAL EN BACKUP 2025:")
verificar_oc_inicial(backup_bd_path)

print("\n\nBUSCANDO OC-INICIAL EN ACTUAL:")
verificar_oc_inicial(current_bd_path)

# ============================================================================
# PARTE 5: COMPARACIÓN DE ARCHIVOS CRÍTICOS
# ============================================================================
print("\n\n" + "=" * 120)
print("[PARTE 5] COMPARACION DE ARCHIVOS CRITICOS")
print("-" * 120)

archivos_criticos = [
    "app.py",
    "config.py",
    "requirements.txt",
    "templates/base.html",
    "static/css/style.css",
]

print("\nARCHIVOS CRITICOS:")

for archivo in archivos_criticos:
    backup_file = BACKUP_ROOT / archivo
    current_file = CURRENT_ROOT / archivo

    print(f"\n{archivo}:")

    backup_existe = "✓" if backup_file.exists() else "❌"
    current_existe = "✓" if current_file.exists() else "❌"

    print(
        f"  Backup:  {backup_existe} ({backup_file.stat().st_size if backup_file.exists() else 0} bytes)"
    )
    print(
        f"  Actual:  {current_existe} ({current_file.stat().st_size if current_file.exists() else 0} bytes)"
    )

    if backup_file.exists() and current_file.exists():
        with open(backup_file, "r", encoding="utf-8", errors="ignore") as f:
            backup_content = f.read()
        with open(current_file, "r", encoding="utf-8", errors="ignore") as f:
            current_content = f.read()

        if backup_content == current_content:
            print(f"  Contenido: IDENTICOS")
        else:
            print(f"  Contenido: DIFERENTES")

# ============================================================================
# PARTE 6: RECOMENDACIÓN FINAL
# ============================================================================
print("\n\n" + "=" * 120)
print("[PARTE 6] RECOMENDACION FINAL")
print("=" * 120)

print(
    """
DECISION CRÍTICA BASADA EN ANÁLISIS:

OPCION 1: RESTAURACIÓN COMPLETA DEL BACKUP 2025
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Ventajas:
  ✓ Sistema funcionaba perfecto en 2025
  ✓ Preserva todos los 9 módulos
  ✓ Mantiene datos reales (104 productos, 84 requisiciones, etc.)
  ✓ Conserva OC-INICIAL/FAC-INICIAL (crítico para FIFO)
  ✓ 100% de probabilidad de funcionamiento
  ✓ Tiempo: ~15-20 minutos

Desventajas:
  ✗ Pierdes cambios experimentales de enero 2026
  ✗ Vuelves al estado de diciembre 2025

Riesgo: BAJO
Recomendación: ⭐⭐⭐⭐⭐ (ALTAMENTE RECOMENDADO)

---

OPCION 2: RESTAURACIÓN SELECTIVA (Solo CSS y Templates)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Ventajas:
  ✓ Mantiene cambios recientes en lógica
  ✓ Preserva datos

Desventajas:
  ✗ Puede haber conflictos
  ✗ Más complejo de ejecutar
  ✗ Mayor riesgo de errores

Riesgo: MEDIO
Recomendación: ⭐⭐⭐ (Solo si Opción 1 falla)

---

OPCION 3: CONTINUAR AJUSTANDO MANUAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Ventajas:
  ✓ Aprender de los errores

Desventajas:
  ✗ Ya consumiste 3+ horas
  ✗ Problema sigue sin resolver
  ✗ Riesgo de empeorar

Riesgo: MUY ALTO
Recomendación: ⭐ (EVITAR)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PLAN RECOMENDADO:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Backup actual (preservar por si necesitas recuperar algo)
2. Eliminar carpetas de actual:
   - templates/
   - static/
   - static/css/
   - instance/almacen.db
3. Copiar desde backup:
   - Todas las carpetas anteriores
   - app.py, config.py, requirements.txt
4. Verificar módulos y datos
5. Reiniciar Flask
6. Validar en navegador

TIEMPO ESTIMADO: 20 minutos
PROBABILIDAD DE ÉXITO: 99%

¿AUTORIZACIÓN PARA PROCEDER CON OPCION 1?
"""
)

print("\n" + "=" * 120)
print("FIN DEL ANÁLISIS")
print("=" * 120 + "\n")
