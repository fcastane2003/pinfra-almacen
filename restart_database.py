import os
import sys
import subprocess
import time

# Ruta de la base de datos
db_path = r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"

print("=" * 60)
print("Reiniciar Base de Datos del Almacén PINFRA")
print("=" * 60)

# 1. Detener todos los procesos de Python
print("\n1. Deteniendo procesos existentes...")
os.system("taskkill /F /IM python.exe 2>nul")
time.sleep(2)

# 2. Eliminar la base de datos antigua
print("2. Eliminando base de datos antigua...")
if os.path.exists(db_path):
    try:
        os.remove(db_path)
        print(f"   ✓ Base de datos eliminada: {db_path}")
    except Exception as e:
        print(f"   ✗ Error al eliminar: {e}")
else:
    print(f"   ℹ Base de datos no existe: {db_path}")

# 3. Recrear directorio instance si es necesario
instance_dir = r"c:\Users\francisco.castaneda\almacen-pinfra\instance"
if not os.path.exists(instance_dir):
    os.makedirs(instance_dir)
    print(f"   ✓ Directorio creado: {instance_dir}")

# 4. Iniciar servidor Flask
print("\n3. Iniciando servidor Flask...")
os.chdir(r"c:\Users\francisco.castaneda\almacen-pinfra")

# Iniciar en background usando subprocess
process = subprocess.Popen(
    [sys.executable, "app.py"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0,
)

print(f"   ✓ Servidor iniciado (PID: {process.pid})")

# 5. Esperar a que se inicialice
print("\n4. Esperando inicialización (5 segundos)...")
time.sleep(5)

# 6. Verificar que la base de datos se creó
if os.path.exists(db_path):
    file_size = os.path.getsize(db_path)
    file_time = time.ctime(os.path.getmtime(db_path))
    print(f"   ✓ Base de datos creada")
    print(f"     - Tamaño: {file_size} bytes")
    print(f"     - Fecha: {file_time}")
else:
    print(f"   ✗ Base de datos NO fue creada!")

print("\n" + "=" * 60)
print("Proceso completado. El servidor está ejecutándose.")
print("Presiona Ctrl+C para detener.")
print("=" * 60)

# Mantener el script corriendo
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n\nDeteniendo servidor...")
    process.terminate()
