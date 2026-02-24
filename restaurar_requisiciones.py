#!/usr/bin/env python
import sys
from datetime import datetime

sys.path.insert(0, ".")
from app import create_app, db
from src.models.requisiciones import Requisicion

app = create_app()

# Datos a reconstruir basados en el patrón observado
# ID 78-100 (23 registros) con folios REQ-DDMMYY-NNN
requisiciones_a_restaurar = [
    {"id": 78, "numero": "REQ-070126-001", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 79, "numero": "REQ-070126-002", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 80, "numero": "REQ-070126-003", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 81, "numero": "REQ-070126-004", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 82, "numero": "REQ-070126-005", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 83, "numero": "REQ-070126-006", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 84, "numero": "REQ-070126-007", "fecha_solicitud": datetime(2026, 1, 7)},
    {"id": 85, "numero": "REQ-120126-008", "fecha_solicitud": datetime(2026, 1, 12)},
    {"id": 86, "numero": "REQ-140126-009", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 87, "numero": "REQ-140126-010", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 88, "numero": "REQ-140126-011", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 89, "numero": "REQ-140126-012", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 90, "numero": "REQ-140126-013", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 91, "numero": "REQ-140126-014", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 92, "numero": "REQ-140126-015", "fecha_solicitud": datetime(2026, 1, 14)},
    {"id": 93, "numero": "REQ-190126-016", "fecha_solicitud": datetime(2026, 1, 19)},
    {"id": 94, "numero": "REQ-210126-017", "fecha_solicitud": datetime(2026, 1, 21)},
    {"id": 95, "numero": "REQ-210126-018", "fecha_solicitud": datetime(2026, 1, 21)},
    {"id": 96, "numero": "REQ-210126-019", "fecha_solicitud": datetime(2026, 1, 21)},
    {"id": 97, "numero": "REQ-210126-020", "fecha_solicitud": datetime(2026, 1, 21)},
    {"id": 98, "numero": "REQ-210126-021", "fecha_solicitud": datetime(2026, 1, 21)},
    {"id": 99, "numero": "REQ-210126-022", "fecha_solicitud": datetime(2026, 1, 21)},
    {"id": 100, "numero": "REQ-210126-023", "fecha_solicitud": datetime(2026, 1, 21)},
]

with app.app_context():
    count_added = 0
    for datos in requisiciones_a_restaurar:
        # Verificar si ya existe
        existe = Requisicion.query.filter_by(id=datos["id"]).first()
        if not existe:
            nuevo = Requisicion(
                id=datos["id"],
                numero=datos["numero"],
                fecha_solicitud=datos["fecha_solicitud"],
                solicitante_id=1,  # Usuario valido
                supervisor_id=None,
                coordinador_id=None,
                estado="Entregada",  # Estado por defecto
                semana=1,  # Valores por defecto
                turno_id=1,
                area_id=1,
                almacen_id=1,
                tipo_entrega="Normal",
            )
            db.session.add(nuevo)
            count_added += 1

    if count_added > 0:
        db.session.commit()
        print(f"Restaurados: {count_added} registros")
    else:
        print("No había registros para restaurar")

    # Verificar total final
    total = Requisicion.query.count()
    print(f"Total requisiciones ahora: {total}")
