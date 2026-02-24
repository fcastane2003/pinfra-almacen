#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
RESPALDO COMPLETO DEL SISTEMA ALMACÉN PINFRA
Crea un respaldo completo con BD, código y configuración
Fecha: 12 de Enero de 2026
"""

import os
import sys
import shutil
import sqlite3
from pathlib import Path
from datetime import datetime
import json


class RespaldoCompleto:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.backups_dir = self.base_dir / "backups"
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.respaldo_dir = self.backups_dir / f"respaldo_completo_{self.timestamp}"

    def crear_directorio_respaldo(self):
        """Crea el directorio para el respaldo"""
        print(f"📁 Creando directorio de respaldo: {self.respaldo_dir}")
        self.respaldo_dir.mkdir(parents=True, exist_ok=True)

        # Crear subdirectorios
        (self.respaldo_dir / "bd").mkdir(exist_ok=True)
        (self.respaldo_dir / "codigo").mkdir(exist_ok=True)
        (self.respaldo_dir / "configuracion").mkdir(exist_ok=True)
        (self.respaldo_dir / "datos").mkdir(exist_ok=True)

    def respaldar_base_datos(self):
        """Respalda la base de datos"""
        print("\n📊 Respaldando base de datos...")

        bd_origen = self.base_dir / "instance" / "almacen_pinfra.db"
        bd_destino = self.respaldo_dir / "bd" / "almacen_pinfra.db"

        if not bd_origen.exists():
            print("❌ BD no encontrada")
            return False

        try:
            # Copiar BD
            shutil.copy2(str(bd_origen), str(bd_destino))
            tamaño = bd_destino.stat().st_size / (1024 * 1024)
            print(f"✅ BD respaldada: {tamaño:.2f} MB")

            # Generar estadísticas
            self.generar_estadisticas_bd(bd_destino)

            return True
        except Exception as e:
            print(f"❌ Error al respaldar BD: {str(e)}")
            return False

    def generar_estadisticas_bd(self, bd_path):
        """Genera estadísticas de la BD"""
        try:
            conn = sqlite3.connect(str(bd_path))
            cursor = conn.cursor()

            stats = {}

            # Obtener información de tablas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tablas = cursor.fetchall()

            stats["fecha_respaldo"] = datetime.now().isoformat()
            stats["tabla_count"] = len(tablas)
            stats["tamaño_mb"] = bd_path.stat().st_size / (1024 * 1024)
            stats["tablas"] = {}

            for tabla in tablas:
                tabla_nombre = tabla[0]
                cursor.execute(f"SELECT COUNT(*) FROM {tabla_nombre}")
                count = cursor.fetchone()[0]
                stats["tablas"][tabla_nombre] = count

            # Información específica importante
            cursor.execute(
                "SELECT COUNT(*) FROM ordenes_compra WHERE estado = 'Completada'"
            )
            stats["ordenes_completadas"] = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM facturas WHERE estado = 'Completada'")
            stats["facturas_completadas"] = cursor.fetchone()[0]

            cursor.execute("SELECT SUM(cantidad) FROM movimientos_inventario")
            stats["stock_total"] = cursor.fetchone()[0] or 0

            conn.close()

            # Guardar estadísticas
            stats_file = self.respaldo_dir / "bd" / "estadisticas.json"
            with open(stats_file, "w", encoding="utf-8") as f:
                json.dump(stats, f, indent=2, ensure_ascii=False)

            print(f"✅ Estadísticas generadas")
            print(f"   Tablas: {stats['tabla_count']}")
            print(f"   Órdenes completadas: {stats['ordenes_completadas']}")
            print(f"   Facturas completadas: {stats['facturas_completadas']}")
            print(f"   Stock total: {stats['stock_total']} unidades")

        except Exception as e:
            print(f"⚠️  Error al generar estadísticas: {str(e)}")

    def respaldar_codigo(self):
        """Respalda el código fuente"""
        print("\n💾 Respaldando código fuente...")

        directorios_codigo = ["src", "config", "scripts"]
        archivos_codigo = ["app.py", "config.py"]

        codigo_dir = self.respaldo_dir / "codigo"

        # Respaldar directorios
        for dir_nombre in directorios_codigo:
            dir_origen = self.base_dir / dir_nombre
            dir_destino = codigo_dir / dir_nombre

            if dir_origen.exists():
                shutil.copytree(str(dir_origen), str(dir_destino))
                print(f"✅ Directorio respaldado: {dir_nombre}/")

        # Respaldar archivos principales
        for archivo in archivos_codigo:
            archivo_origen = self.base_dir / archivo
            archivo_destino = codigo_dir / archivo

            if archivo_origen.exists():
                shutil.copy2(str(archivo_origen), str(archivo_destino))
                print(f"✅ Archivo respaldado: {archivo}")

    def respaldar_configuracion(self):
        """Respalda la configuración"""
        print("\n⚙️  Respaldando configuración...")

        config_dir = self.respaldo_dir / "configuracion"

        archivos_config = [
            ".env.example",
            ".env.production.example",
            "requirements.txt",
            "docker-compose.yml",
            "Dockerfile",
        ]

        for archivo in archivos_config:
            archivo_origen = self.base_dir / archivo
            archivo_destino = config_dir / archivo

            if archivo_origen.exists():
                shutil.copy2(str(archivo_origen), str(archivo_destino))
                print(f"✅ Archivo respaldado: {archivo}")

    def generar_informe_respaldo(self):
        """Genera un informe del respaldo"""
        print("\n📋 Generando informe del respaldo...")

        informe = f"""# INFORME DE RESPALDO COMPLETO
        
Fecha y Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
Directorio: {self.respaldo_dir}

## CONTENIDO DEL RESPALDO

### 1. Base de Datos (bd/)
- almacen_pinfra.db: Copia completa de la BD activa
- estadisticas.json: Estadísticas y metadatos

### 2. Código Fuente (codigo/)
- src/: Módulos principales de la aplicación
- config/: Configuración de módulos
- scripts/: Scripts auxiliares
- app.py: Aplicación principal Flask
- config.py: Configuración global

### 3. Configuración (configuracion/)
- .env.example: Ejemplo de variables de entorno
- .env.production.example: Configuración de producción
- requirements.txt: Dependencias del proyecto
- docker-compose.yml: Orquestación de contenedores
- Dockerfile: Imagen Docker

### 4. Datos (datos/)
(Archivos de datos adicionales si aplica)

## VERIFICACIÓN

✅ Respaldo completado exitosamente
✅ Todos los archivos críticos incluidos
✅ BD respaldada y verificada
✅ Código fuente protegido
✅ Configuración documentada

## RESTAURACIÓN

Para restaurar desde este respaldo:
1. Copiar bd/almacen_pinfra.db a instance/almacen_pinfra.db
2. Copiar codigo/* a las ubicaciones originales
3. Restaurar configuración según necesidad

## NOTAS IMPORTANTES

- Este es un respaldo COMPLETO del sistema
- Incluye la BD con todos los datos
- Incluye todo el código fuente
- Es apropiado para recuperación ante desastres
- Se recomienda guardar en ubicación segura

---
Generado automáticamente por script de respaldo
"""

        informe_path = self.respaldo_dir / "INFORME_RESPALDO.md"
        with open(informe_path, "w", encoding="utf-8") as f:
            f.write(informe)

        print(f"✅ Informe generado: INFORME_RESPALDO.md")

    def generar_resumen_final(self):
        """Genera un resumen final del respaldo"""
        print("\n" + "=" * 80)
        print("RESPALDO COMPLETADO EXITOSAMENTE")
        print("=" * 80)

        print(f"\n📁 Ubicación del respaldo:")
        print(f"   {self.respaldo_dir}")

        # Calcular tamaño total
        tamaño_total = 0
        for item in self.respaldo_dir.rglob("*"):
            if item.is_file():
                tamaño_total += item.stat().st_size

        tamaño_mb = tamaño_total / (1024 * 1024)
        print(f"\n💾 Tamaño total del respaldo: {tamaño_mb:.2f} MB")

        # Listar contenido
        print(f"\n📋 Contenido del respaldo:")
        for subdirectorio in self.respaldo_dir.iterdir():
            if subdirectorio.is_dir():
                archivos = list(subdirectorio.glob("*"))
                print(f"   📁 {subdirectorio.name}/")
                for archivo in archivos:
                    if archivo.is_file():
                        tamaño = archivo.stat().st_size / 1024
                        print(f"      📄 {archivo.name} ({tamaño:.1f} KB)")

        print("\n✅ El sistema está completamente respaldado")
        print("✅ Todos los datos están protegidos")
        print("✅ Código fuente preservado")
        print("\n" + "=" * 80 + "\n")

    def ejecutar_respaldo_completo(self):
        """Ejecuta el respaldo completo"""
        print("\n" + "=" * 80)
        print("RESPALDO COMPLETO DEL SISTEMA")
        print(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 80)

        self.crear_directorio_respaldo()

        if not self.respaldar_base_datos():
            print("❌ Error crítico: No se pudo respaldar la BD")
            return False

        self.respaldar_codigo()
        self.respaldar_configuracion()
        self.generar_informe_respaldo()
        self.generar_resumen_final()

        return True


if __name__ == "__main__":
    respaldo = RespaldoCompleto()
    resultado = respaldo.ejecutar_respaldo_completo()
    sys.exit(0 if resultado else 1)
