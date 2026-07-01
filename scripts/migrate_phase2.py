"""
Migración idempotente de Fase 2:
- Nuevas columnas para ordenes_compra y proveedores
- Nuevas tablas solicitudes_compra y pagos_proveedor
- Normalización de estados de requisiciones
- Alta de roles y privilegios base del proceso de compra
"""

import os
from flask import Flask
from sqlalchemy import inspect, text
from src.models import db
from src.models.usuarios import Rol, RolPrivilegio
from src.config import config


def create_migration_app() -> Flask:
    app = Flask(__name__)
    env = os.getenv("FLASK_ENV", "development")
    app.config.from_object(config.get(env, config["default"]))
    app.config["SQLALCHEMY_ECHO"] = False
    db.init_app(app)
    return app


def column_exists(table_name: str, column_name: str) -> bool:
    inspector = inspect(db.engine)
    columns = [col["name"] for col in inspector.get_columns(table_name)]
    return column_name in columns


def table_exists(table_name: str) -> bool:
    inspector = inspect(db.engine)
    return table_name in inspector.get_table_names()


def add_column_if_missing(table_name: str, column_name: str, column_sql: str) -> None:
    if not column_exists(table_name, column_name):
        db.session.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_sql}"))
        print(f"  [OK] Columna agregada: {table_name}.{column_name}")
    else:
        print(f"  [OK] Columna existente: {table_name}.{column_name}")


def create_table_solicitudes_compra() -> None:
    if table_exists("solicitudes_compra"):
        print("  [OK] Tabla existente: solicitudes_compra")
        return

    db.session.execute(
        text(
            """
            CREATE TABLE solicitudes_compra (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requisicion_id INTEGER NOT NULL,
                orden_compra_id INTEGER,
                estado VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
                observaciones TEXT,
                fecha_envio_compras DATETIME,
                fecha_aprobacion_compras DATETIME,
                creado_por_id INTEGER,
                actualizado_por_id INTEGER,
                creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                actualizado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (requisicion_id) REFERENCES requisiciones(id),
                FOREIGN KEY (orden_compra_id) REFERENCES ordenes_compra(id),
                FOREIGN KEY (creado_por_id) REFERENCES usuarios(id),
                FOREIGN KEY (actualizado_por_id) REFERENCES usuarios(id)
            )
            """
        )
    )
    db.session.execute(
        text(
            "CREATE INDEX IF NOT EXISTS idx_solicitudes_compra_estado "
            "ON solicitudes_compra(estado)"
        )
    )
    db.session.execute(
        text(
            "CREATE INDEX IF NOT EXISTS idx_solicitudes_compra_requisicion "
            "ON solicitudes_compra(requisicion_id)"
        )
    )
    print("  [OK] Tabla creada: solicitudes_compra")


def create_table_pagos_proveedor() -> None:
    if table_exists("pagos_proveedor"):
        print("  [OK] Tabla existente: pagos_proveedor")
        return

    db.session.execute(
        text(
            """
            CREATE TABLE pagos_proveedor (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                factura_id INTEGER NOT NULL,
                proveedor_id INTEGER NOT NULL,
                monto_pagado NUMERIC(12,2) NOT NULL,
                fecha_pago DATE NOT NULL,
                metodo_pago VARCHAR(50),
                referencia_pago VARCHAR(100),
                comprobante_ruta VARCHAR(500),
                estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente',
                registrado_por_id INTEGER,
                creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                actualizado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (factura_id) REFERENCES facturas(id),
                FOREIGN KEY (proveedor_id) REFERENCES proveedores(id),
                FOREIGN KEY (registrado_por_id) REFERENCES usuarios(id)
            )
            """
        )
    )
    db.session.execute(
        text(
            "CREATE INDEX IF NOT EXISTS idx_pagos_proveedor_estado "
            "ON pagos_proveedor(estado)"
        )
    )
    db.session.execute(
        text(
            "CREATE INDEX IF NOT EXISTS idx_pagos_proveedor_factura "
            "ON pagos_proveedor(factura_id)"
        )
    )
    print("  [OK] Tabla creada: pagos_proveedor")


def normalize_requisition_states() -> None:
    updated_aprobada = db.session.execute(
        text("UPDATE requisiciones SET estado = 'Aprobada' WHERE estado = 'Aprobado'")
    ).rowcount
    updated_rechazada = db.session.execute(
        text("UPDATE requisiciones SET estado = 'Rechazada' WHERE estado = 'Rechazado'")
    ).rowcount
    print(f"  [OK] Estados normalizados: Aprobado->Aprobada ({updated_aprobada})")
    print(f"  [OK] Estados normalizados: Rechazado->Rechazada ({updated_rechazada})")


def ensure_roles_and_permissions() -> None:
    roles_data = [
        ("SERV_GEN", "Servicios Generales", "Crea requisiciones y selecciona cotizaciones", 3),
        ("JEFE_COMPRAS", "Jefe de Compras", "Gestiona órdenes de compra y proveedores", 2),
        ("CXP", "Cuentas por Pagar", "Aprueba compras y ejecuta pagos", 2),
    ]

    for codigo, nombre, descripcion, nivel in roles_data:
        role = Rol.query.filter_by(codigo=codigo).first()
        if role:
            print(f"  [OK] Rol existente: {codigo}")
            continue
        db.session.add(
            Rol(
                codigo=codigo,
                nombre=nombre,
                descripcion=descripcion,
                nivel_jerarquia=nivel,
                activo=True,
            )
        )
        print(f"  [OK] Rol creado: {codigo}")
    db.session.flush()

    privilegios_por_rol = {
        "SERV_GEN": [
            ("requisiciones", "leer"),
            ("requisiciones", "crear"),
            ("requisiciones", "actualizar"),
            ("compras", "leer"),
            ("proveedores", "leer"),
            ("proceso_compra", "leer"),
            ("proceso_compra", "crear"),
            ("proceso_compra", "actualizar"),
        ],
        "JEFE_COMPRAS": [
            ("compras", "leer"),
            ("compras", "crear"),
            ("compras", "actualizar"),
            ("proveedores", "leer"),
            ("proveedores", "crear"),
            ("proveedores", "actualizar"),
            ("facturas", "leer"),
            ("facturas", "crear"),
            ("proceso_compra", "leer"),
            ("proceso_compra", "actualizar"),
        ],
        "CXP": [
            ("compras", "leer"),
            ("facturas", "leer"),
            ("facturas", "actualizar"),
            ("pagos", "leer"),
            ("pagos", "crear"),
            ("pagos", "actualizar"),
            ("proceso_compra", "leer"),
            ("proceso_compra", "actualizar"),
        ],
    }

    created = 0
    for rol_codigo, permisos in privilegios_por_rol.items():
        role = Rol.query.filter_by(codigo=rol_codigo).first()
        if not role:
            continue
        for modulo, accion in permisos:
            existe = RolPrivilegio.query.filter_by(
                rol_id=role.id, modulo=modulo, accion=accion
            ).first()
            if not existe:
                db.session.add(
                    RolPrivilegio(
                        rol_id=role.id,
                        modulo=modulo,
                        accion=accion,
                        permitido=True,
                    )
                )
                created += 1
    print(f"  [OK] Privilegios creados: {created}")


def run() -> None:
    app = create_migration_app()
    with app.app_context():
        print("=== Ejecutando migración Fase 2 ===")

        add_column_if_missing(
            "ordenes_compra",
            "requisicion_id",
            "requisicion_id INTEGER REFERENCES requisiciones(id)",
        )
        add_column_if_missing(
            "ordenes_compra",
            "estado_pago",
            "estado_pago VARCHAR(20) DEFAULT 'Pendiente'",
        )
        add_column_if_missing(
            "ordenes_compra",
            "fecha_pago",
            "fecha_pago DATETIME",
        )
        add_column_if_missing(
            "ordenes_compra",
            "comprobante_pago_ruta",
            "comprobante_pago_ruta VARCHAR(500)",
        )

        add_column_if_missing(
            "proveedores",
            "rfc",
            "rfc VARCHAR(13)",
        )
        add_column_if_missing(
            "proveedores",
            "clabe",
            "clabe VARCHAR(18)",
        )
        add_column_if_missing(
            "proveedores",
            "banco",
            "banco VARCHAR(100)",
        )

        create_table_solicitudes_compra()
        create_table_pagos_proveedor()
        normalize_requisition_states()
        ensure_roles_and_permissions()

        db.session.commit()
        print("=== Migración Fase 2 completada ===")


if __name__ == "__main__":
    run()
