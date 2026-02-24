import shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(r"c:\Users\francisco.castaneda\almacen-pinfra")
SRC = Path(
    r"c:\Users\francisco.castaneda\almacen-pinfra\respaldos\respaldo 19 de febrero\almacen_pinfra.db"
)
DST = ROOT / "almacen_pinfra.db"
RESPALDOS_DIR = ROOT / "respaldos"
if not SRC.exists():
    print(f"ERROR: respaldo no encontrado: {SRC}")
    raise SystemExit(1)
if not DST.exists():
    print(f"Aviso: destino actual {DST} no existe; se creará copia desde respaldo")

# Crear backup del DB actual
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_name = f"almacen_pinfra_pre_import_{timestamp}.db"
backup_path = RESPALDOS_DIR / backup_name
try:
    if DST.exists():
        shutil.copy2(DST, backup_path)
        print(f"Backup creado: {backup_path}")
    else:
        print("No había DB actual para respaldar.")
    shutil.copy2(SRC, DST)
    print(f"Reemplazado {DST} con respaldo {SRC}")
except Exception as e:
    print(f"ERROR durante copia: {e}")
    raise
