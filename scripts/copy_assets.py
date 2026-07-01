#!/usr/bin/env python
"""
Script para copiar archivos de activos visuales
Copia logo, favicon, fondo de login, etc. desde CARPETA PARA NUEVO PROYECTO
"""
import os
import shutil
from pathlib import Path

def copy_assets():
    """Copiar archivos de activos desde CARPETA PARA NUEVO PROYECTO"""
    
    source_folder = Path('../CARPETA PARA NUEVO PROYECTO')
    target_folder = Path('static/img')
    
    # Archivos a copiar
    files_to_copy = {
        'logo.png': 'logo.png',
        'favicon.png': 'favicon.png',
        'Fondo1.png': 'fondo_login.png',  # Renombrado para claridad
    }
    
    print("\n🎨 Copiando activos visuales...\n")
    
    # Crear carpeta destino si no existe
    target_folder.mkdir(parents=True, exist_ok=True)
    
    copied_count = 0
    for source_file, target_file in files_to_copy.items():
        source_path = source_folder / source_file
        target_path = target_folder / target_file
        
        if source_path.exists():
            try:
                shutil.copy2(source_path, target_path)
                print(f"  ✓ {source_file} → {target_file}")
                copied_count += 1
            except Exception as e:
                print(f"  ✗ Error copiando {source_file}: {e}")
        else:
            print(f"  ⚠ {source_file} no encontrado en {source_folder}")
    
    print(f"\n✅ {copied_count} archivos copiados exitosamente\n")
    
    # Copiar también datos iniciales
    print("📊 Copiando datos iniciales CSV...\n")
    
    csv_files = {
        'usuarios.csv': '../datos_iniciales/',
        'articulos.csv': '../datos_iniciales/',
        'proveedores.csv': '../datos_iniciales/',
    }
    
    Path('datos_iniciales').mkdir(exist_ok=True)
    
    csv_copied = 0
    for csv_file in ['usuarios.csv', 'articulos.csv', 'proveedores.csv']:
        source_path = source_folder / csv_file
        target_path = Path('datos_iniciales') / csv_file
        
        if source_path.exists():
            try:
                shutil.copy2(source_path, target_path)
                print(f"  ✓ {csv_file}")
                csv_copied += 1
            except Exception as e:
                print(f"  ✗ Error copiando {csv_file}: {e}")
        else:
            print(f"  ⚠ {csv_file} no encontrado")
    
    print(f"\n✅ {csv_copied} archivos CSV copiados\n")


if __name__ == '__main__':
    try:
        copy_assets()
        print("🎉 ¡Proceso completado!\n")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
