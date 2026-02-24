"""
Script para archivar logs de auditoría antiguos.
Marca como archivados los registros con timestamp anterior a la fecha indicada.
"""

import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import db
from src.models.auditoria import AuditoriaLog


def archivar_logs(fecha_limite):
    logs = AuditoriaLog.query.filter(
        AuditoriaLog.timestamp < fecha_limite, AuditoriaLog.archivado == False
    ).all()
    for log in logs:
        log.archivado = True
    db.session.commit()
    print(f"Logs archivados hasta {fecha_limite}: {len(logs)}")


if __name__ == "__main__":
    # Por defecto, archiva logs de más de 1 año
    fecha_limite = datetime.utcnow() - timedelta(days=365)
    archivar_logs(fecha_limite)
