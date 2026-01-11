#!/usr/bin/env python3
"""
Iniciar servidor y validar módulo de REPORTES
"""
import subprocess
import time
import requests
import os
import signal


def main():
    print("\n" + "=" * 70)
    print("  VALIDACIÓN DEL MÓDULO DE REPORTES")
    print("=" * 70)

    # Detener procesos Python previos
    print("\n[1/4] Deteniendo procesos Python previos...")
    os.system("taskkill /F /IM python.exe /T 2>nul")
    time.sleep(2)

    # Iniciar servidor
    print("\n[2/4] Iniciando servidor Flask...")
    print("      Ejecutando: python app.py")

    process = subprocess.Popen(
        ["python", "app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.getcwd(),
    )

    # Esperar a que servidor se inicie
    print("      Esperando 6 segundos...")
    time.sleep(6)

    # Validar que servidor está escuchando
    print("\n[3/4] Validando que servidor está escuchando...")
    max_intentos = 3
    for intento in range(max_intentos):
        try:
            r = requests.get("http://127.0.0.1:5000/health", timeout=2)
            print(f"      Status /health: {r.status_code}")
            break
        except:
            if intento < max_intentos - 1:
                print(f"      Intento {intento + 1} fallido, reintentando...")
                time.sleep(2)
            else:
                print("      ERROR: Servidor no responde")

    # Validar módulo de REPORTES
    print("\n[4/4] Validando módulo de REPORTES...")
    try:
        r = requests.get("http://127.0.0.1:5000/reportes", timeout=5)

        print("\n" + "-" * 70)
        print("RESULTADOS:")
        print("-" * 70)
        print(f"  Status HTTP:          {r.status_code}")
        print(f"  Tamaño HTML:          {len(r.text)} bytes")
        print(
            f"  reportes_nuevo.js:    {'SI' if 'reportes_nuevo.js' in r.text else 'NO'}"
        )
        print(f"  kpiTotalLotes:        {'SI' if 'kpiTotalLotes' in r.text else 'NO'}")
        print(
            f"  cargarDatosReales:    {'SI' if 'cargarDatosReales' in r.text else 'NO'}"
        )
        print(
            f"  Bootstrap CSS:        {'SI' if 'bootstrap' in r.text.lower() else 'NO'}"
        )
        print(f"  Chart.js:             {'SI' if 'chart' in r.text.lower() else 'NO'}")
        print("-" * 70)

        if r.status_code == 200 and "reportes_nuevo.js" in r.text:
            print("\n✓ MODULO DE REPORTES: OPERATIVO")
            print("\nAcceso:")
            print("  URL: http://localhost:5000/reportes")
            print("  Usuario: admin")
            print("  Contraseña: admin123")
            print("\n" + "=" * 70)
            print("El servidor seguirá ejecutándose. Presiona Ctrl+C para salir.")
            print("=" * 70 + "\n")

            # Mantener servidor ejecutándose
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n[SALIDA] Deteniendo servidor...")
                process.terminate()
                time.sleep(1)
                if process.poll() is None:
                    process.kill()
                print("[OK] Servidor detenido")
        else:
            print("\n✗ ERROR: Módulo no cargó correctamente")
            print("  Revisar consola del servidor para errores")

    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: No se pudo conectar al servidor")
        print("  El servidor puede estar bloqueado o no inició")
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
    finally:
        try:
            process.terminate()
        except:
            pass


if __name__ == "__main__":
    main()
