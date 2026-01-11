#!/usr/bin/env python3
"""
Diagnóstico Rápido del Sistema
Verifica que todo esté en orden
"""

from pathlib import Path
from datetime import datetime
import sqlite3


def print_header(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def check_database():
    """Verifica el estado de la BD"""
    print_header("🔍 BASE DE DATOS")

    db_file = Path("instance/almacen_pinfra.db")

    if not db_file.exists():
        print("❌ BD no encontrada")
        return False

    print(f"✓ Archivo encontrado: {db_file}")

    try:
        # Obtener info del archivo
        size_mb = db_file.stat().st_size / (1024 * 1024)
        print(f"✓ Tamaño: {size_mb:.2f} MB")

        # Conectar y verificar
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()

        # Contar tablas
        cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
        table_count = cursor.fetchone()[0]
        print(f"✓ Tablas: {table_count}")

        # Contar registros principales
        tables = {
            "requisiciones": "requisiciones",
            "órdenes compra": "ordenes_compra",
            "facturas": "facturas",
            "productos": "productos",
            "usuarios": "usuarios",
        }

        print("\n  Registros por tabla:")
        for label, table in tables.items():
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"    • {label:20} {count:5}")
            except:
                print(f"    • {label:20} [tabla no encontrada]")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def check_backups():
    """Verifica respaldos disponibles"""
    print_header("📦 RESPALDOS")

    backup_dir = Path("backups")

    if not backup_dir.exists():
        print("⚠️  Carpeta de respaldos no existe")
        return False

    backups = list(backup_dir.glob("almacen_pinfra_*.db"))

    if not backups:
        print("❌ No hay respaldos disponibles")
        return False

    print(f"✓ Respaldos encontrados: {len(backups)}\n")

    for backup in sorted(backups, reverse=True)[:5]:
        size_kb = backup.stat().st_size / 1024
        stat = backup.stat()
        mod_time = datetime.fromtimestamp(stat.st_mtime)

        print(f"  • {backup.name}")
        print(
            f"    Tamaño: {size_kb:.0f} KB | Fecha: {mod_time.strftime('%Y-%m-%d %H:%M')}"
        )

    return True


def check_scripts():
    """Verifica scripts de utilidad"""
    print_header("⚙️  SCRIPTS DISPONIBLES")

    scripts = [
        ("restore_backup.ps1", "Restaurar desde respaldo"),
        ("backup_database.py", "Crear nuevo respaldo"),
        ("RESPALDO_INFO.md", "Información de respaldos"),
        ("GUIA_RESPALDOS_RAPIDA.md", "Guía rápida"),
    ]

    all_ok = True
    for script, description in scripts:
        exists = Path(script).exists()
        status = "✓" if exists else "❌"
        print(f"  {status} {script:30} - {description}")
        if not exists:
            all_ok = False

    return all_ok


def check_server():
    """Verifica si el servidor está corriendo"""
    print_header("🚀 SERVIDOR")

    try:
        import requests

        try:
            response = requests.get("http://localhost:5000/health", timeout=2)
            if response.status_code == 200:
                print("✓ Servidor está operacional")
                print(f"  URL: http://localhost:5000")
                return True
        except:
            pass
    except:
        pass

    print("⚠️  Servidor no está respondiendo")
    print("  Inicia con: python app.py")
    return False


def main():
    print("\n")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║          DIAGNÓSTICO RÁPIDO DEL SISTEMA                  ║")
    print("║          Almacén - Inventario PINFRA                     ║")
    print("╚══════════════════════════════════════════════════════════╝")

    results = {
        "Base de Datos": check_database(),
        "Respaldos": check_backups(),
        "Scripts": check_scripts(),
        "Servidor": check_server(),
    }

    # Resumen
    print_header("📊 RESUMEN")

    for name, status in results.items():
        icon = "✓" if status else "⚠️ "
        print(f"  {icon} {name}")

    all_ok = all(results.values())

    print("\n" + "=" * 60)
    if all_ok:
        print("  ✅ SISTEMA COMPLETAMENTE OPERACIONAL")
    else:
        print("  ⚠️  Algunos componentes requieren atención")
    print("=" * 60 + "\n")

    return 0 if all_ok else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
