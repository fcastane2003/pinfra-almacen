"""
Script para verificar e instalar dependencias necesarias para exportación Excel
"""

import subprocess
import sys


def verificar_dependencias():
    """Verifica y instala las dependencias necesarias"""
    dependencias = {
        "openpyxl": "openpyxl",  # Para Excel
        "requests": "requests",  # Para pruebas HTTP
    }

    print("Verificando dependencias...")
    print("-" * 60)

    no_instaladas = []

    for nombre, paquete in dependencias.items():
        try:
            __import__(nombre)
            print(f"✓ {nombre} está instalado")
        except ImportError:
            print(f"✗ {nombre} NO está instalado")
            no_instaladas.append(paquete)

    if no_instaladas:
        print(f"\nInstalando paquetes faltantes: {', '.join(no_instaladas)}")
        print("-" * 60)

        for paquete in no_instaladas:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", paquete])
                print(f"✓ {paquete} instalado exitosamente\n")
            except subprocess.CalledProcessError as e:
                print(f"✗ Error instalando {paquete}: {e}\n")
                return False
    else:
        print("\n✓ Todas las dependencias están instaladas")

    return True


if __name__ == "__main__":
    éxito = verificar_dependencias()

    if éxito:
        print("\n" + "=" * 60)
        print("✓ DEPENDENCIAS LISTAS")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("✗ ALGUNAS DEPENDENCIAS NO SE PUDIERON INSTALAR")
        print("=" * 60)
        sys.exit(1)
