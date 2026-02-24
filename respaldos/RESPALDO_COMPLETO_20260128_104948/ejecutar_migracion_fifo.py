#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para ejecutar la migración FIFO sin activar el servidor Flask
"""
import os
import sys
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Asegurarse de que el contexto de Flask no se inicia
os.environ["FLASK_ENV"] = "development"

# Importar solo lo necesario de la app
from app import create_app, db


def crear_tabla_requisicion_detalle_lote():
    """Crea la tabla requisiciones_detalle_lotes"""
    logger.info("PASO 1: Creando tabla requisiciones_detalle_lotes...")

    # SQL para crear la tabla
    sql_crear_tabla = """
    CREATE TABLE IF NOT EXISTS requisiciones_detalle_lotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        requisicion_id INTEGER NOT NULL,
        requisicion_detalle_id INTEGER NOT NULL,
        lote_id INTEGER NOT NULL,
        cantidad_consumida NUMERIC(10, 2) NOT NULL,
        costo_unitario NUMERIC(10, 2) NOT NULL,
        costo_total NUMERIC(12, 2) NOT NULL,
        orden_consumo INTEGER NOT NULL DEFAULT 1,
        fecha_consumo DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        actualizado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        
        FOREIGN KEY (requisicion_id) REFERENCES requisiciones(id),
        FOREIGN KEY (requisicion_detalle_id) REFERENCES requisiciones_detalle(id),
        FOREIGN KEY (lote_id) REFERENCES lotes(id)
    );
    """

    try:
        db.session.execute(sql_crear_tabla)
        logger.info("✓ Tabla requisiciones_detalle_lotes creada exitosamente")
    except Exception as e:
        logger.error(f"✗ Error al crear tabla: {e}")
        return False

    return True


def agregar_columnas_lotes():
    """Agrega las columnas necesarias a la tabla lotes"""
    logger.info("PASO 2: Agregando columnas a tabla lotes...")

    columnas_a_agregar = [
        ("orden_compra_id", "INTEGER"),
        ("factura_id", "INTEGER"),
        ("numero_oc", "VARCHAR(50)"),
        ("numero_factura", "VARCHAR(50)"),
    ]

    for nombre_col, tipo in columnas_a_agregar:
        try:
            sql = f"ALTER TABLE lotes ADD COLUMN {nombre_col} {tipo};"
            db.session.execute(sql)
            logger.info(f"✓ Columna {nombre_col} agregada")
        except Exception as e:
            if "duplicate column" in str(e).lower():
                logger.info(f"⚠ Columna {nombre_col} ya existe, omitiendo")
            else:
                logger.error(f"✗ Error al agregar {nombre_col}: {e}")
                return False

    return True


def crear_indices():
    """Crea índices para mejorar performance"""
    logger.info("PASO 3: Creando índices...")

    indices = [
        (
            "idx_req_detalle_lote",
            "requisiciones_detalle_lotes",
            "(requisicion_id, lote_id)",
        ),
        ("idx_lote_consumo", "requisiciones_detalle_lotes", "(lote_id, orden_consumo)"),
        ("idx_lote_entrada", "lotes", "(fecha_entrada)"),
        ("idx_lote_disponible", "lotes", "(cantidad_disponible)"),
    ]

    for nombre_idx, tabla, columnas in indices:
        try:
            sql = f"CREATE INDEX IF NOT EXISTS {nombre_idx} ON {tabla} {columnas};"
            db.session.execute(sql)
            logger.info(f"✓ Índice {nombre_idx} creado")
        except Exception as e:
            logger.warning(f"⚠ Índice {nombre_idx}: {e}")

    return True


def verificar_migracion():
    """Verifica que la migración se completó correctamente"""
    logger.info("PASO 4: Verificando migración...")

    try:
        # Verificar tabla requisiciones_detalle_lotes
        resultado = db.session.execute(
            "SELECT COUNT(*) as count FROM sqlite_master WHERE type='table' AND name='requisiciones_detalle_lotes'"
        ).fetchone()

        if resultado[0] > 0:
            logger.info("✓ Tabla requisiciones_detalle_lotes existe")
        else:
            logger.error("✗ Tabla requisiciones_detalle_lotes NO encontrada")
            return False

        # Verificar columnas en lotes
        cursor = db.session.execute("PRAGMA table_info(lotes)")
        columnas = [row[1] for row in cursor.fetchall()]

        requeridas = ["orden_compra_id", "factura_id", "numero_oc", "numero_factura"]
        para_verificar = [col for col in requeridas if col in columnas]

        logger.info(
            f"✓ Columnas en lotes: {len(para_verificar)}/{len(requeridas)} agregadas"
        )

        return True

    except Exception as e:
        logger.error(f"✗ Error en verificación: {e}")
        return False


def main():
    """Función principal"""
    logger.info("=" * 60)
    logger.info("INICIANDO MIGRACIÓN FIFO")
    logger.info("=" * 60)

    try:
        # Crear contexto de aplicación
        app = create_app()

        with app.app_context():
            # Ejecutar pasos de migración
            if not agregar_columnas_lotes():
                logger.error("Error en PASO 2, abortando")
                return 1

            if not crear_tabla_requisicion_detalle_lote():
                logger.error("Error en PASO 1, abortando")
                return 1

            if not crear_indices():
                logger.warning("Advertencia en PASO 3, continuando...")

            # Commit de cambios
            db.session.commit()
            logger.info("✓ Cambios commiteados a la base de datos")

            # Verificar
            if not verificar_migracion():
                logger.error("Verificación fallida")
                return 1

            logger.info("=" * 60)
            logger.info("✓ MIGRACIÓN COMPLETADA EXITOSAMENTE")
            logger.info("=" * 60)
            logger.info("\nPróximos pasos:")
            logger.info("1. Actualizar endpoint de entrega de requisiciones")
            logger.info("2. Llamar a ServicioFIFO.procesar_consumo_fifo()")
            logger.info("3. Agregar endpoint para consultar consumo FIFO")

            return 0

    except Exception as e:
        logger.error(f"Error fatal: {e}", exc_info=True)
        try:
            db.session.rollback()
        except:
            pass
        return 1


if __name__ == "__main__":
    sys.exit(main())
