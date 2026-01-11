import shutil
import os
from datetime import datetime
from pathlib import Path

# Rutas
db_path = r"C:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
backup_dir = r"C:\Users\francisco.castaneda\almacen-pinfra\backups"
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_filename = f"almacen_pinfra_COMPLETO_{timestamp}.db"
backup_path = os.path.join(backup_dir, backup_filename)

# Crear directorio de backups si no existe
Path(backup_dir).mkdir(parents=True, exist_ok=True)

try:
    # Copiar base de datos
    shutil.copy2(db_path, backup_path)

    # Verificar que se creó
    if os.path.exists(backup_path):
        size_original = os.path.getsize(db_path)
        size_backup = os.path.getsize(backup_path)

        print(f"\n{'='*60}")
        print(f"RESPALDO COMPLETADO EXITOSAMENTE")
        print(f"{'='*60}")
        print(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Archivo original: almacen_pinfra.db ({size_original:,} bytes)")
        print(f"Respaldo creado: {backup_filename}")
        print(f"Tamaño respaldo: {size_backup:,} bytes")
        print(f"Ubicación: {backup_dir}")
        print(
            f"\nVerificación: {'OK - Tamaños coinciden' if size_original == size_backup else 'ALERTA - Diferencia de tamaño'}"
        )
        print(f"{'='*60}\n")
    else:
        print("ERROR: No se pudo crear el respaldo")
except Exception as e:
    print(f"ERROR: {str(e)}")
