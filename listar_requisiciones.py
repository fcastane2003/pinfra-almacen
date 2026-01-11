from app import app, db
from src.models.requisiciones import Requisicion

with app.app_context():
    # Buscar requisiciones en estado Aprobada
    requisiciones = Requisicion.query.filter_by(estado="Aprobada").all()

    print(f"Total requisiciones en estado APROBADA: {len(requisiciones)}\n")

    for req in requisiciones[:7]:  # Primeras 7
        print(f"ID: {req.id} | Numero: {req.numero} | Estado: {req.estado}")
