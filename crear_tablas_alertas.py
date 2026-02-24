#!/usr/bin/env python3
"""
Script para crear las tablas faltantes del módulo de Alertas
Almacén PINFRA
"""

import sqlite3
import json


def crear_tablas_alertas():
    """Crear todas las tablas faltantes del módulo de alertas"""

    conn = sqlite3.connect("almacen_pinfra.db")
    cursor = conn.cursor()

    print("🔧 Creando tablas faltantes del módulo de alertas...")

    # Tabla de tipos de alertas
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS alertas_tipos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo VARCHAR(50) UNIQUE NOT NULL,
        descripcion TEXT,
        prioridad_default VARCHAR(20) DEFAULT 'MEDIA',
        activa BOOLEAN DEFAULT 1,
        icono VARCHAR(50),
        color VARCHAR(20),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """
    )

    # Tabla de configuración de alertas
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS alertas_configuracion (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo_alerta VARCHAR(50) NOT NULL,
        nombre VARCHAR(100) NOT NULL,
        descripcion TEXT,
        activa BOOLEAN DEFAULT 1,
        umbral_minimo DECIMAL(10,2),
        umbral_maximo DECIMAL(10,2),
        condicion VARCHAR(100),
        frecuencia VARCHAR(50) DEFAULT 'INMEDIATA',
        canales_notificacion TEXT, -- JSON array
        usuarios_destino TEXT, -- JSON array
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (tipo_alerta) REFERENCES alertas_tipos(tipo)
    )
    """
    )

    # Tabla de historial de notificaciones
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS alertas_historial (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alerta_id INTEGER,
        tipo_notificacion VARCHAR(50),
        destinatario VARCHAR(255),
        canal VARCHAR(50), -- email, sms, push, etc.
        estado VARCHAR(20) DEFAULT 'PENDIENTE', -- PENDIENTE, ENVIADA, FALLIDA
        mensaje TEXT,
        fecha_envio DATETIME,
        fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
        respuesta TEXT,
        FOREIGN KEY (alerta_id) REFERENCES alertas(id)
    )
    """
    )

    # Tabla de notificaciones activas
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS alertas_notificaciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alerta_id INTEGER NOT NULL,
        usuario_id INTEGER NOT NULL,
        leida BOOLEAN DEFAULT 0,
        fecha_lectura DATETIME,
        fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (alerta_id) REFERENCES alertas(id),
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
    )
    """
    )

    print("✅ Tablas creadas exitosamente")

    # Insertar tipos de alertas por defecto
    tipos_alertas = [
        (
            "STOCK_BAJO",
            "Producto con stock por debajo del mínimo",
            "ALTA",
            1,
            "warning",
            "orange",
        ),
        (
            "STOCK_CRITICO",
            "Producto sin stock disponible",
            "CRITICA",
            1,
            "error",
            "red",
        ),
        (
            "CADUCIDAD_PROXIMA",
            "Producto próximo a caducar",
            "MEDIA",
            1,
            "clock",
            "yellow",
        ),
        (
            "MOVIMIENTO_INUSUAL",
            "Movimiento inusual detectado",
            "MEDIA",
            1,
            "activity",
            "blue",
        ),
        ("EXCESO_ENTREGA", "Entrega excesiva detectada", "ALTA", 1, "plus", "purple"),
        (
            "DEVOLUCION_PENDIENTE",
            "Devolución pendiente de procesar",
            "BAJA",
            1,
            "refresh",
            "green",
        ),
        (
            "INVENTARIO_DESACTUALIZADO",
            "Inventario desactualizado",
            "MEDIA",
            1,
            "database",
            "gray",
        ),
        (
            "PROVEEDOR_INACTIVO",
            "Proveedor inactivo detectado",
            "BAJA",
            1,
            "user-x",
            "red",
        ),
    ]

    cursor.executemany(
        """
    INSERT OR IGNORE INTO alertas_tipos (tipo, descripcion, prioridad_default, activa, icono, color)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
        tipos_alertas,
    )

    print("✅ Tipos de alertas insertados")

    # Insertar configuraciones por defecto
    configuraciones = [
        (
            "STOCK_BAJO",
            "Alerta Stock Bajo",
            "Notificar cuando stock < 10% del mínimo",
            1,
            None,
            10,
            "stock_actual < stock_minimo * 0.1",
            "DIARIA",
            '["email","dashboard"]',
            '["admin","almacen"]',
        ),
        (
            "STOCK_CRITICO",
            "Alerta Stock Crítico",
            "Notificar cuando stock = 0",
            1,
            0,
            0,
            "stock_actual <= 0",
            "INMEDIATA",
            '["email","sms","dashboard"]',
            '["admin","almacen"]',
        ),
        (
            "CADUCIDAD_PROXIMA",
            "Alerta Caducidad",
            "Notificar 30 días antes de caducidad",
            1,
            None,
            30,
            'fecha_caducidad <= date("now", "+30 days")',
            "DIARIA",
            '["email","dashboard"]',
            '["admin","almacen"]',
        ),
    ]

    cursor.executemany(
        """
    INSERT OR IGNORE INTO alertas_configuracion (tipo_alerta, nombre, descripcion, activa, umbral_minimo, umbral_maximo, condicion, frecuencia, canales_notificacion, usuarios_destino)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        configuraciones,
    )

    print("✅ Configuraciones de alertas insertadas")

    # Verificar que las tablas se crearon correctamente
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'alertas%'"
    )
    tablas = cursor.fetchall()
    print(f"📊 Tablas de alertas encontradas: {[t[0] for t in tablas]}")

    conn.commit()
    conn.close()

    print("🎉 Módulo de alertas - Base de datos completada exitosamente!")


if __name__ == "__main__":
    crear_tablas_alertas()
