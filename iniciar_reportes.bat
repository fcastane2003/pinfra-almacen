@echo off
REM Script para iniciar servidor y validar reportes
cd /d C:\Users\francisco.castaneda\almacen-pinfra

echo [INICIO] Deteniendo procesos Python previos...
taskkill /F /IM python.exe /T 2>nul
timeout /t 2 /nobreak

echo [INICIO] Iniciando servidor Flask...
start /min python app.py

echo [ESPERA] Esperando a que servidor se inicie...
timeout /t 5 /nobreak

echo [TEST] Validando acceso a modulo REPORTES...
python -c "
import requests
import sys

try:
    r = requests.get('http://127.0.0.1:5000/reportes', timeout=5)
    print('=== RESULTADO ===')
    print('Status:', r.status_code)
    print('Tamano:', len(r.text), 'bytes')
    print('reportes_nuevo.js:', 'SI' if 'reportes_nuevo.js' in r.text else 'NO')
    print('kpiTotalLotes:', 'SI' if 'kpiTotalLotes' in r.text else 'NO')
    print('cargarDatosReales:', 'SI' if 'cargarDatosReales' in r.text else 'NO')
    print('')
    print('Acceso: http://localhost:5000/reportes')
except Exception as e:
    print('ERROR:', str(e))
    sys.exit(1)
"

pause
