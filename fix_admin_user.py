from app import app
from src.models import db, Usuario

with app.app_context():
    admins = Usuario.query.filter(
        (Usuario.email.like("%admin%")) | (Usuario.username.like("%admin%"))
    ).all()
    if admins:
        for admin in admins:
            print(
                f"Antes: id={admin.id}, username={admin.username}, email={admin.email}, activo={admin.activo}, rol_id={admin.rol_id}, area_id={admin.area_id}, turno_id={admin.turno_id}"
            )
            admin.activo = True
            if not admin.rol_id:
                admin.rol_id = 1
            if not admin.area_id:
                admin.area_id = 1
            if not admin.turno_id:
                admin.turno_id = 1
        db.session.commit()
        for admin in admins:
            print(
                f"Después: id={admin.id}, username={admin.username}, email={admin.email}, activo={admin.activo}, rol_id={admin.rol_id}, area_id={admin.area_id}, turno_id={admin.turno_id}"
            )
    else:
        print("No se encontró usuario admin.")
