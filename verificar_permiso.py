import sys

sys.stdout.reconfigure(encoding="utf-8")

from app import app, db
from src.models.usuarios import RolPrivilegio

with app.app_context():
    # Verificar que fue agregado
    rol_id = 4
    verificar = RolPrivilegio.query.filter_by(
        rol_id=rol_id, modulo="requisiciones", accion="registrar_entrega"
    ).first()

    if verificar:
        print(f"OK - Permiso registrar_entrega agregado: {verificar.permitido}")
    else:
        print("ERROR - Permiso no encontrado")
