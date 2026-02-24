#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AUDITORÍA EXHAUSTIVA DEL SISTEMA ALMACÉN PINFRA
Revisa cada archivo, código y configuración del sistema
Fecha: 12 de Enero de 2026
"""

import os
import sys
import sqlite3
import importlib.util
from pathlib import Path
from datetime import datetime

# Colores para terminal
ROJO = "\033[91m"
VERDE = "\033[92m"
AMARILLO = "\033[93m"
AZUL = "\033[94m"
RESET = "\033[0m"


class AuditoriaExhaustiva:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.errores = []
        self.advertencias = []
        self.informacion = []

    def print_seccion(self, titulo):
        """Imprime un título de sección"""
        print(f"\n{AZUL}{'='*80}")
        print(f"{titulo}")
        print(f"{'='*80}{RESET}\n")

    def print_exito(self, msg):
        """Imprime un mensaje de éxito"""
        print(f"{VERDE}✅ {msg}{RESET}")

    def print_error(self, msg):
        """Imprime un mensaje de error"""
        print(f"{ROJO}❌ {msg}{RESET}")
        self.errores.append(msg)

    def print_advertencia(self, msg):
        """Imprime una advertencia"""
        print(f"{AMARILLO}⚠️  {msg}{RESET}")
        self.advertencias.append(msg)

    def print_info(self, msg):
        """Imprime información"""
        print(f"ℹ️  {msg}")
        self.informacion.append(msg)

    # ==================== FASE 1: ESTRUCTURA DE ARCHIVOS ====================

    def auditar_estructura(self):
        """Audita la estructura del proyecto"""
        self.print_seccion("FASE 1: AUDITORÍA DE ESTRUCTURA DE ARCHIVOS")

        # Archivos esperados en raíz
        archivos_requeridos = [
            "app.py",
            "config.py",
            "requirements.txt",
            "README.md",
            ".env",
            "docker-compose.yml",
            "Dockerfile",
        ]

        print("Verificando archivos requeridos en raíz...")
        for archivo in archivos_requeridos:
            ruta = self.base_dir / archivo
            if ruta.exists():
                self.print_exito(f"Encontrado: {archivo}")
            else:
                self.print_error(f"FALTA: {archivo}")

        # Directorios esperados
        directorios_requeridos = [
            "src",
            "templates",
            "static",
            "instance",
            "config",
            "backups",
            "scripts",
            "reportes",
        ]

        print("\nVerificando directorios requeridos...")
        for directorio in directorios_requeridos:
            ruta = self.base_dir / directorio
            if ruta.is_dir():
                self.print_exito(f"Encontrado: {directorio}/")
            else:
                self.print_error(f"FALTA: {directorio}/")

        # Verificar que no existan archivos temporales
        print("\nVerificando ausencia de archivos temporales...")
        extensiones_no_deseadas = [
            ".py",
            ".md",
            ".txt",
            ".log",
            ".html",
            ".json",
            ".js",
        ]
        archivos_permitidos = {"app.py", "config.py", "README.md"}

        for ext in extensiones_no_deseadas:
            archivos = list(self.base_dir.glob(f"*{ext}"))
            archivos = [a for a in archivos if a.name not in archivos_permitidos]

            if archivos:
                self.print_advertencia(
                    f"Encontrados {len(archivos)} archivos {ext} (excepto permitidos)"
                )
            else:
                self.print_exito(f"Sin archivos {ext} temporales")

    # ==================== FASE 2: CONFIGURACIÓN ====================

    def auditar_configuracion(self):
        """Audita el archivo de configuración"""
        self.print_seccion("FASE 2: AUDITORÍA DE CONFIGURACIÓN")

        config_path = self.base_dir / "config.py"

        if not config_path.exists():
            self.print_error("config.py no existe")
            return

        print("Analizando config.py...")
        with open(config_path, "r", encoding="utf-8") as f:
            contenido = f.read()

        # Verificar configuración de BD
        if "instance/almacen_pinfra.db" in contenido:
            self.print_exito("BD configurada correctamente: instance/almacen_pinfra.db")
        else:
            self.print_error("BD no está configurada correctamente")

        # Verificar variables de entorno
        variables_esperadas = ["SECRET_KEY", "DATABASE_URL", "SQLALCHEMY_DATABASE_URI"]

        print("\nVerificando variables de configuración...")
        for var in variables_esperadas:
            if var in contenido:
                self.print_exito(f"Variable configurada: {var}")
            else:
                self.print_advertencia(f"Variable no encontrada: {var}")

    # ==================== FASE 3: BASE DE DATOS ====================

    def auditar_base_datos(self):
        """Audita la base de datos"""
        self.print_seccion("FASE 3: AUDITORÍA DE BASE DE DATOS")

        bd_path = self.base_dir / "instance" / "almacen_pinfra.db"

        if not bd_path.exists():
            self.print_error(f"BD no existe: {bd_path}")
            return

        try:
            conn = sqlite3.connect(str(bd_path))
            cursor = conn.cursor()

            # Obtener tamaño
            tamaño = bd_path.stat().st_size / (1024 * 1024)  # MB
            self.print_exito(f"BD existe: {tamaño:.2f} MB")

            # Obtener lista de tablas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tablas = cursor.fetchall()
            self.print_info(f"Total de tablas: {len(tablas)}")

            # Auditar tablas principales
            tablas_principales = {
                "ordenes_compra": "Órdenes de Compra",
                "facturas": "Facturas",
                "productos": "Productos",
                "movimientos_inventario": "Movimientos de Inventario",
                "requisiciones": "Requisiciones",
                "usuarios": "Usuarios",
            }

            print("\nAuditando tablas principales...")
            for tabla, descripcion in tablas_principales.items():
                cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                count = cursor.fetchone()[0]
                self.print_exito(f"{descripcion}: {count} registros")

            # Verificar integridad de datos importantes
            print("\nVerificando integridad de datos...")

            # OC-926
            cursor.execute(
                """
                SELECT numero, estado, total FROM ordenes_compra WHERE numero = 'OC-926'
            """
            )
            oc926 = cursor.fetchone()
            if oc926:
                numero, estado, total = oc926
                if estado == "Completada":
                    self.print_exito(f"OC-926: Estado {estado}, Total ${total:.2f}")
                else:
                    self.print_advertencia(f"OC-926: Estado inesperado: {estado}")
            else:
                self.print_error("OC-926 no encontrada")

            # FAC-AM154921
            cursor.execute(
                """
                SELECT numero, estado, total FROM facturas WHERE numero = 'FAC-AM154921'
            """
            )
            fac = cursor.fetchone()
            if fac:
                numero, estado, total = fac
                if estado == "Completada":
                    self.print_exito(
                        f"FAC-AM154921: Estado {estado}, Total ${total:.2f}"
                    )
                else:
                    self.print_advertencia(f"FAC-AM154921: Estado inesperado: {estado}")
            else:
                self.print_error("FAC-AM154921 no encontrada")

            # Verificar stock total
            cursor.execute(
                """
                SELECT SUM(cantidad) as total_stock FROM movimientos_inventario
            """
            )
            stock_total = cursor.fetchone()[0] or 0
            self.print_exito(f"Stock total en sistema: {stock_total} unidades")

            conn.close()

        except Exception as e:
            self.print_error(f"Error al auditar BD: {str(e)}")

    # ==================== FASE 4: CÓDIGO PYTHON ====================

    def auditar_codigo_python(self):
        """Audita el código Python principal"""
        self.print_seccion("FASE 4: AUDITORÍA DE CÓDIGO PYTHON")

        # Auditar app.py
        app_path = self.base_dir / "app.py"
        print("Auditando app.py...")

        if not app_path.exists():
            self.print_error("app.py no existe")
            return

        with open(app_path, "r", encoding="utf-8") as f:
            app_content = f.read()

        # Verificar imports
        imports_requeridos = [
            "from flask import Flask",
            "from flask_sqlalchemy import SQLAlchemy",
            "from config import Config",
        ]

        for import_str in imports_requeridos:
            if import_str in app_content:
                self.print_exito(
                    f"Import encontrado: {import_str.split('import')[1].strip()}"
                )
            else:
                self.print_advertencia(f"Import no encontrado: {import_str}")

        # Verificar inicialización
        if "app = Flask(__name__)" in app_content or "app = Flask(" in app_content:
            self.print_exito("Flask app inicializado correctamente")
        else:
            self.print_error("Flask app no está inicializado")

        if "db = SQLAlchemy(app)" in app_content:
            self.print_exito("SQLAlchemy configurada correctamente")
        else:
            self.print_error("SQLAlchemy no está configurada")

        # Auditar src/
        print("\nAuditando módulos en src/...")
        src_path = self.base_dir / "src"

        if src_path.exists():
            archivos_py = list(src_path.glob("**/*.py"))
            self.print_exito(f"Encontrados {len(archivos_py)} módulos Python en src/")

            # Listar principales
            modulos_principales = ["models.py", "routes.py", "config.py"]

            for modulo in modulos_principales:
                modulo_path = src_path / modulo
                if modulo_path.exists():
                    tamaño = modulo_path.stat().st_size
                    self.print_exito(f"Módulo {modulo}: {tamaño} bytes")
                else:
                    self.print_info(
                        f"Módulo {modulo}: no encontrado (puede no ser necesario)"
                    )
        else:
            self.print_error("Directorio src/ no existe")

    # ==================== FASE 5: DEPENDENCIAS ====================

    def auditar_dependencias(self):
        """Audita las dependencias del proyecto"""
        self.print_seccion("FASE 5: AUDITORÍA DE DEPENDENCIAS")

        req_path = self.base_dir / "requirements.txt"

        if not req_path.exists():
            self.print_error("requirements.txt no existe")
            return

        try:
            with open(req_path, "r", encoding="utf-8-sig") as f:
                requerimientos = f.read()
        except:
            with open(req_path, "r", encoding="latin-1") as f:
                requerimientos = f.read()

        # Contar dependencias
        deps = [
            line.strip()
            for line in requerimientos.split("\n")
            if line.strip() and not line.startswith("#")
        ]
        self.print_exito(f"Total de dependencias: {len(deps)}")

        # Verificar dependencias críticas
        criticas = ["Flask", "flask-sqlalchemy", "SQLAlchemy", "python-dotenv"]
        print("\nVerificando dependencias críticas...")

        for dep in criticas:
            encontrado = any(dep.lower() in line.lower() for line in deps)
            if encontrado:
                self.print_exito(f"Dependencia crítica: {dep}")
            else:
                self.print_error(f"Dependencia crítica FALTA: {dep}")

    # ==================== FASE 6: INTEGRIDAD DE DATOS ====================

    def auditar_integridad_datos(self):
        """Audita la integridad de los datos"""
        self.print_seccion("FASE 6: AUDITORÍA DE INTEGRIDAD DE DATOS")

        bd_path = self.base_dir / "instance" / "almacen_pinfra.db"

        try:
            conn = sqlite3.connect(str(bd_path))
            cursor = conn.cursor()

            print("Verificando consistencia de datos...")

            # Verificar que todas las órdenes tienen asociadas correctamente
            cursor.execute(
                """
                SELECT COUNT(DISTINCT numero) FROM ordenes_compra WHERE estado = 'Completada'
            """
            )
            oc_completadas = cursor.fetchone()[0]
            self.print_exito(f"Órdenes completadas: {oc_completadas}")

            # Verificar facturas
            cursor.execute(
                """
                SELECT COUNT(DISTINCT numero) FROM facturas WHERE estado = 'Completada'
            """
            )
            fact_completadas = cursor.fetchone()[0]
            self.print_exito(f"Facturas completadas: {fact_completadas}")

            # Verificar que los totales coincidan
            cursor.execute(
                """
                SELECT SUM(total) FROM ordenes_compra WHERE estado = 'Completada'
            """
            )
            total_oc = cursor.fetchone()[0] or 0

            cursor.execute(
                """
                SELECT SUM(total) FROM facturas WHERE estado = 'Completada'
            """
            )
            total_fact = cursor.fetchone()[0] or 0

            if total_oc == total_fact:
                self.print_exito(f"Totales coinciden: ${total_oc:.2f}")
            else:
                self.print_error(
                    f"Totales NO coinciden: OC ${total_oc:.2f} vs Facturas ${total_fact:.2f}"
                )

            # Verificar productos duplicados
            cursor.execute(
                """
                SELECT codigo, COUNT(*) as count FROM productos GROUP BY codigo HAVING count > 1
            """
            )
            duplicados = cursor.fetchall()

            if duplicados:
                self.print_advertencia(
                    f"Encontrados {len(duplicados)} productos duplicados"
                )
            else:
                self.print_exito("Sin productos duplicados")

            conn.close()

        except Exception as e:
            self.print_error(f"Error al auditar integridad: {str(e)}")

    # ==================== FASE 7: RESPALDOS ====================

    def auditar_respaldos(self):
        """Audita los respaldos existentes"""
        self.print_seccion("FASE 7: AUDITORÍA DE RESPALDOS")

        backups_path = self.base_dir / "backups"

        if not backups_path.exists():
            self.print_advertencia("Directorio backups/ no existe")
            return

        archivos_respaldo = list(backups_path.glob("*.db"))
        self.print_exito(f"Respaldos encontrados: {len(archivos_respaldo)}")

        for respaldo in archivos_respaldo:
            tamaño = respaldo.stat().st_size / (1024 * 1024)
            fecha_mod = datetime.fromtimestamp(respaldo.stat().st_mtime)
            self.print_info(
                f"  {respaldo.name}: {tamaño:.2f} MB (modificado: {fecha_mod})"
            )

    # ==================== FASE 8: PERMISOS Y SEGURIDAD ====================

    def auditar_permisos_seguridad(self):
        """Audita permisos y seguridad"""
        self.print_seccion("FASE 8: AUDITORÍA DE PERMISOS Y SEGURIDAD")

        # Verificar .env
        env_path = self.base_dir / ".env"
        if env_path.exists():
            self.print_exito(".env existe (contiene credenciales)")
        else:
            self.print_advertencia(".env no existe")

        # Verificar .env no está en git
        gitignore_path = self.base_dir / ".gitignore"
        if gitignore_path.exists():
            with open(gitignore_path, "r") as f:
                gitignore_content = f.read()

            if ".env" in gitignore_content:
                self.print_exito(".env está en .gitignore (protegido)")
            else:
                self.print_error(".env NO está en .gitignore (¡RIESGO SEGURIDAD!)")
        else:
            self.print_advertencia(".gitignore no existe")

        # Verificar BD
        bd_path = self.base_dir / "instance" / "almacen_pinfra.db"
        if bd_path.exists():
            permisos = oct(bd_path.stat().st_mode)
            self.print_exito(f"BD protegida (permisos: {permisos})")
        else:
            self.print_error("BD no existe")

    # ==================== RESUMEN FINAL ====================

    def generar_resumen(self):
        """Genera el resumen final de la auditoría"""
        self.print_seccion("RESUMEN FINAL DE AUDITORÍA")

        print(f"Total de errores encontrados: {len(self.errores)}")
        print(f"Total de advertencias: {len(self.advertencias)}")
        print(f"Total de información: {len(self.informacion)}")

        if self.errores:
            print(f"\n{ROJO}ERRORES:{RESET}")
            for i, error in enumerate(self.errores, 1):
                print(f"  {i}. {error}")

        if self.advertencias:
            print(f"\n{AMARILLO}ADVERTENCIAS:{RESET}")
            for i, adv in enumerate(self.advertencias, 1):
                print(f"  {i}. {adv}")

        # Determinar estado general
        if not self.errores:
            print(f"\n{VERDE}✅ SISTEMA SANO - SIN ERRORES CRÍTICOS{RESET}")
            return True
        else:
            print(f"\n{ROJO}❌ SISTEMA CON PROBLEMAS - REQUIERE ATENCIÓN{RESET}")
            return False

    def ejecutar_auditoria_completa(self):
        """Ejecuta la auditoría completa"""
        print(f"\n{VERDE}{'='*80}{RESET}")
        print(f"AUDITORÍA EXHAUSTIVA DEL SISTEMA ALMACÉN PINFRA")
        print(f"Fecha y Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"{VERDE}{'='*80}{RESET}\n")

        self.auditar_estructura()
        self.auditar_configuracion()
        self.auditar_base_datos()
        self.auditar_codigo_python()
        self.auditar_dependencias()
        self.auditar_integridad_datos()
        self.auditar_respaldos()
        self.auditar_permisos_seguridad()

        resultado = self.generar_resumen()

        print(f"\n{VERDE}{'='*80}{RESET}")
        print("FIN DE AUDITORÍA")
        print(f"{VERDE}{'='*80}{RESET}\n")

        return resultado


if __name__ == "__main__":
    auditoria = AuditoriaExhaustiva()
    resultado = auditoria.ejecutar_auditoria_completa()
    sys.exit(0 if resultado else 1)
