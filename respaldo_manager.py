#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de Respaldo de Base de Datos - Almacén PINFRA
Crea respaldos automáticos de la base de datos con compresión opcional
"""

import os
import shutil
import sqlite3
import gzip
import json
from datetime import datetime
from pathlib import Path


class RespaldoManager:
    def __init__(self, project_path=None):
        self.project_path = project_path or Path(__file__).parent
        self.backup_path = self.project_path / "backups"
        self.db_path = self.project_path / "instance" / "almacen_pinfra.db"

        # Crear carpeta de respaldos si no existe
        self.backup_path.mkdir(parents=True, exist_ok=True)

    def crear_respaldo_bd(self, comprimir=False, descripcion=""):
        """Crear respaldo de la base de datos"""
        if not self.db_path.exists():
            print(f"❌ Error: Base de datos no encontrada en {self.db_path}")
            return None

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"almacen_pinfra_{timestamp}.db"

        if comprimir:
            filename += ".gz"
            backup_file = self.backup_path / filename

            try:
                with open(self.db_path, "rb") as f_in:
                    with gzip.open(backup_file, "wb") as f_out:
                        shutil.copyfileobj(f_in, f_out)
                print(f"✅ Base de datos respaldada (comprimida): {filename}")
            except Exception as e:
                print(f"❌ Error al comprimir: {e}")
                return None
        else:
            backup_file = self.backup_path / filename
            try:
                shutil.copy2(self.db_path, backup_file)
                print(f"✅ Base de datos respaldada: {filename}")
            except Exception as e:
                print(f"❌ Error al copiar: {e}")
                return None

        # Obtener tamaño
        size_mb = backup_file.stat().st_size / (1024 * 1024)
        print(f"   📊 Tamaño: {size_mb:.2f} MB")

        # Guardar metadatos
        self._guardar_metadatos(filename, descripcion, size_mb, comprimir)

        return backup_file

    def crear_respaldo_completo(self, comprimir=True):
        """Crear respaldo comprimido del proyecto completo"""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"almacen-pinfra_completo_{timestamp}"

        if comprimir:
            filename += ".zip"
            backup_file = self.backup_path / filename

            # Archivos/carpetas a excluir
            exclude = {
                "__pycache__",
                ".venv",
                ".git",
                ".pytest_cache",
                "node_modules",
                ".DS_Store",
                "backups",
                "*.pyc",
            }

            def should_exclude(path):
                for excl in exclude:
                    if excl in path.parts or path.name.endswith(".pyc"):
                        return True
                return False

            try:
                # Comprimir recursivamente
                shutil.make_archive(
                    str(backup_file.with_suffix("")), "zip", self.project_path
                )

                size_mb = backup_file.stat().st_size / (1024 * 1024)
                print(f"✅ Respaldo completo creado: {filename}")
                print(f"   📊 Tamaño: {size_mb:.2f} MB")

                self._guardar_metadatos(filename, "respaldo completo", size_mb, True)
                return backup_file

            except Exception as e:
                print(f"❌ Error al crear respaldo completo: {e}")
                return None
        else:
            print("❌ Se requiere compresión para respaldos completos")
            return None

    def _guardar_metadatos(self, filename, descripcion, size_mb, comprimido):
        """Guardar metadatos del respaldo"""
        metadata_file = self.backup_path / "respaldos.json"

        try:
            if metadata_file.exists():
                with open(metadata_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
            else:
                data = {"respaldos": []}

            data["respaldos"].append(
                {
                    "nombre": filename,
                    "fecha": datetime.now().isoformat(),
                    "descripcion": descripcion,
                    "tamaño_mb": size_mb,
                    "comprimido": comprimido,
                }
            )

            with open(metadata_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️  Error al guardar metadatos: {e}")

    def listar_respaldos(self, limite=10):
        """Listar respaldos disponibles"""
        print("\n📋 Respaldos Disponibles:")
        print("=" * 70)

        archivos = sorted(
            self.backup_path.glob("*"), key=lambda x: x.stat().st_mtime, reverse=True
        )[:limite]

        if not archivos:
            print("   ⚠️  No hay respaldos disponibles")
            return

        for archivo in archivos:
            size_mb = archivo.stat().st_size / (1024 * 1024)
            fecha = datetime.fromtimestamp(archivo.stat().st_mtime)
            fecha_str = fecha.strftime("%d/%m/%Y %H:%M:%S")

            print(f"\n   📄 {archivo.name}")
            print(f"      Tamaño: {size_mb:.2f} MB")
            print(f"      Fecha: {fecha_str}")

    def restaurar_respaldo(self, nombre_respaldo):
        """Restaurar una base de datos desde un respaldo"""
        backup_file = self.backup_path / nombre_respaldo

        if not backup_file.exists():
            print(f"❌ Error: Respaldo no encontrado: {nombre_respaldo}")
            return False

        try:
            # Crear backup de la BD actual antes de restaurar
            self.crear_respaldo_bd(descripcion="backup antes de restaurar")

            # Restaurar
            if nombre_respaldo.endswith(".gz"):
                with gzip.open(backup_file, "rb") as f_in:
                    with open(self.db_path, "wb") as f_out:
                        shutil.copyfileobj(f_in, f_out)
            else:
                shutil.copy2(backup_file, self.db_path)

            print(f"✅ Base de datos restaurada desde: {nombre_respaldo}")
            return True

        except Exception as e:
            print(f"❌ Error al restaurar: {e}")
            return False


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Gestor de respaldos para Almacén PINFRA"
    )
    parser.add_argument(
        "accion", choices=["crear", "listar", "restaurar"], help="Acción a realizar"
    )
    parser.add_argument(
        "--tipo",
        choices=["db", "completo"],
        default="db",
        help="Tipo de respaldo (por defecto: db)",
    )
    parser.add_argument(
        "--comprimir", action="store_true", help="Comprimir respaldo de BD"
    )
    parser.add_argument("--desc", type=str, default="", help="Descripción del respaldo")
    parser.add_argument("--archivo", type=str, help="Nombre del archivo a restaurar")

    args = parser.parse_args()

    manager = RespaldoManager()

    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║     GESTOR DE RESPALDOS - ALMACÉN PINFRA                  ║")
    print("╚════════════════════════════════════════════════════════════╝\n")

    if args.accion == "crear":
        if args.tipo == "db":
            manager.crear_respaldo_bd(comprimir=args.comprimir, descripcion=args.desc)
        elif args.tipo == "completo":
            manager.crear_respaldo_completo(comprimir=True)

    elif args.accion == "listar":
        manager.listar_respaldos()

    elif args.accion == "restaurar":
        if not args.archivo:
            print("❌ Error: Se requiere --archivo para restaurar")
            return
        manager.restaurar_respaldo(args.archivo)

    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
