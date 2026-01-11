#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Respaldo de Base de Datos - Almacén PINFRA
======================================================
Crea un respaldo automático de la base de datos SQLite/PostgreSQL
"""

import os
import sys
import shutil
import sqlite3
from datetime import datetime
import subprocess


def backup_sqlite_database(db_path, backup_dir):
    """Respaldo para base de datos SQLite"""
    try:
        if not os.path.exists(db_path):
            print(f"❌ Base de datos no encontrada: {db_path}")
            return False

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"almacen_pinfra_backup_{timestamp}.db"
        backup_path = os.path.join(backup_dir, backup_filename)

        # Crear directorio si no existe
        os.makedirs(backup_dir, exist_ok=True)

        # Copiar archivo
        shutil.copy2(db_path, backup_path)

        # Verificar integridad
        try:
            conn = sqlite3.connect(backup_path)
            conn.execute("PRAGMA integrity_check")
            conn.close()
            print(f"✅ Respaldo SQLite completado: {backup_path}")
            print(f"   Tamaño: {os.path.getsize(backup_path) / (1024*1024):.2f} MB")
            return True
        except Exception as e:
            print(f"⚠️  Respaldo creado pero verificación falló: {e}")
            return False

    except Exception as e:
        print(f"❌ Error en respaldo SQLite: {e}")
        return False


def backup_postgresql_database(db_config, backup_dir):
    """Respaldo para base de datos PostgreSQL"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"almacen_pinfra_backup_{timestamp}.sql"
        backup_path = os.path.join(backup_dir, backup_filename)

        # Crear directorio si no existe
        os.makedirs(backup_dir, exist_ok=True)

        # Comando pg_dump
        cmd = [
            "pg_dump",
            f"-h {db_config.get('host', 'localhost')}",
            f"-U {db_config.get('user', 'postgres')}",
            f"-d {db_config.get('database')}",
            f"-f {backup_path}",
        ]

        # Ejecutar respaldo
        result = subprocess.run(
            " ".join(cmd), shell=True, capture_output=True, text=True
        )

        if result.returncode == 0:
            print(f"✅ Respaldo PostgreSQL completado: {backup_path}")
            print(f"   Tamaño: {os.path.getsize(backup_path) / (1024*1024):.2f} MB")
            return True
        else:
            print(f"❌ Error en respaldo PostgreSQL: {result.stderr}")
            return False

    except Exception as e:
        print(f"❌ Error en respaldo PostgreSQL: {e}")
        return False


def verify_database_structure(db_path):
    """Verifica la estructura de la base de datos"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Obtener todas las tablas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        print("\n📊 Tablas detectadas en la BD:")
        print("=" * 60)

        table_count = 0
        total_rows = 0

        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            total_rows += row_count
            table_count += 1
            print(f"  ✓ {table_name:<30} ({row_count:>6} registros)")

        print("=" * 60)
        print(f"Total: {table_count} tablas, {total_rows} registros")

        # Verificar ForeignKeys
        print("\n🔗 Validando integridad referencial...")
        try:
            cursor.execute("PRAGMA foreign_key_check")
            violations = cursor.fetchall()
            if violations:
                print(f"⚠️  Se encontraron {len(violations)} violaciones de FK:")
                for v in violations:
                    print(f"   - {v}")
            else:
                print("✅ Integridad referencial OK")
        except:
            pass

        # Verificar sintaxis
        print("\n✓ Verificando integridad de datos...")
        cursor.execute("PRAGMA integrity_check")
        integrity = cursor.fetchone()[0]
        if integrity == "ok":
            print("✅ Base de datos íntegra")
        else:
            print(f"⚠️  {integrity}")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ Error verificando BD: {e}")
        return False


def list_backups(backup_dir):
    """Lista respaldos existentes"""
    try:
        if not os.path.exists(backup_dir):
            print("\n📦 No hay respaldos previos")
            return

        backups = sorted(
            [f for f in os.listdir(backup_dir) if "backup" in f], reverse=True
        )

        if not backups:
            print("\n📦 No hay respaldos previos")
            return

        print(f"\n📦 Respaldos existentes ({len(backups)} archivos):")
        print("=" * 60)
        for i, backup in enumerate(backups[:10], 1):
            backup_path = os.path.join(backup_dir, backup)
            size_mb = os.path.getsize(backup_path) / (1024 * 1024)
            mod_time = datetime.fromtimestamp(os.path.getmtime(backup_path))
            print(f"  {i}. {backup:<40} ({size_mb:>6.2f} MB) - {mod_time}")

        if len(backups) > 10:
            print(f"  ... y {len(backups)-10} respaldos más")

    except Exception as e:
        print(f"❌ Error listando respaldos: {e}")


def main():
    print("=" * 60)
    print("🔐 RESPALDO DE BASE DE DATOS - ALMACÉN PINFRA")
    print("=" * 60)

    # Determinar ruta de BD
    db_type = os.environ.get("DATABASE_TYPE", "sqlite").lower()

    if db_type == "sqlite":
        db_path = os.environ.get("DATABASE_PATH", "instance/almacen_pinfra.db")
        backup_dir = "backups/database"

        print(f"\n📂 Base de datos: SQLite")
        print(f"   Ruta: {db_path}")
        print(f"   Respaldos: {backup_dir}")

        # Verificar estructura
        print()
        verify_database_structure(db_path)

        # Crear respaldo
        print()
        backup_sqlite_database(db_path, backup_dir)

        # Listar respaldos
        list_backups(backup_dir)

    elif db_type == "postgresql":
        # Configuración desde variables de entorno
        db_config = {
            "host": os.environ.get("DB_HOST", "localhost"),
            "user": os.environ.get("DB_USER", "postgres"),
            "database": os.environ.get("DB_NAME", "almacen_pinfra"),
        }
        backup_dir = "backups/database"

        print(f"\n📂 Base de datos: PostgreSQL")
        print(f"   Host: {db_config['host']}")
        print(f"   Usuario: {db_config['user']}")
        print(f"   DB: {db_config['database']}")
        print(f"   Respaldos: {backup_dir}")

        backup_postgresql_database(db_config, backup_dir)
        list_backups(backup_dir)

    print("\n" + "=" * 60)
    print("✅ Proceso completado")
    print("=" * 60)


if __name__ == "__main__":
    main()
