# 🔗 REFERENCIAS RÁPIDAS - URLs y Comandos

## 🌐 URLs de Acceso

### Aplicación Principal
```
URL de Aplicación:           http://localhost:5000
Página de Reportes:          http://localhost:5000/reportes
Inicio de Sesión:            http://localhost:5000/login
```

### APIs de Reportes (Endpoints)
```
API KPIs Avanzados:          http://localhost:5000/api/reportes/kpis-avanzados
API Balance Financiero:      http://localhost:5000/api/reportes/balance-financiero
API Requisiciones:           http://localhost:5000/api/reportes/requisiciones-desglosadas
```

### Utilidades
```
Health Check:                http://localhost:5000/health
Status API:                  http://localhost:5000/api/health
Metrics:                     http://localhost:5000/metrics
```

---

## 🛠️ Comandos de Terminal

### Iniciar Servidor
```powershell
cd c:\Users\francisco.castaneda\almacen-pinfra
python app.py
```

### Detener Servidor
```powershell
Get-Process python | Stop-Process -Force
```

### Reiniciar Servidor
```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2
python app.py
```

### Verificar Base de Datos
```powershell
python check_data.py
```

### Ejecutar Tests
```powershell
pytest --maxfail=5 --disable-warnings -v tests/
```

---

## 📁 Archivos Importantes

### Archivos Modificados
```
Backend:
  c:\Users\francisco.castaneda\almacen-pinfra\src\routes\reportes.py
  
Frontend:
  c:\Users\francisco.castaneda\almacen-pinfra\static\js\reportes_fifo.js
```

### Documentación
```
COMIENZA_AQUI.md
INDICE_DOCUMENTACION_REPORTES_FIFO.md
GUIA_VERIFICACION_REPORTES.md
SOLUCION_REPORTES_104_PRODUCTOS.md
RESUMEN_VISUAL_CAMBIOS.md
ARQUITECTURA_REPORTES_FINAL.md
REPORTE_FINAL_SOLUCION_COMPLETADA.md
```

### Base de Datos
```
c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db
```

### Logs
```
c:\Users\francisco.castaneda\logs\
```

---

## 🔑 Credenciales de Prueba

### Token JWT (para testing de APIs)
```
Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc2NzczMjk5NywianRpIjoiYTlhZTAzYzktZWRhMS00ZGIzLWFmZTktMmMwN2JlMjgzZjczIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6IjEiLCJuYmYiOjE2Nzc3MzI5OTcsImV4cCI6MTc2Nzc2MTc5N30.stW6MKJ96TmpED0UeoblW5oOmNnBYsDrEzpny3RgRwY
```

### Usuario de Prueba
```
Usuario:     admin
Contraseña:  cambiar_en_produccion
```

---

## 🧪 Testing Rápido con PowerShell

### Test 1: Verificar si el servidor está activo
```powershell
# Simple ping
(Invoke-WebRequest -Uri "http://localhost:5000/health" -UseBasicParsing).StatusCode

# Resultado esperado: 200
```

### Test 2: Obtener datos de KPIs
```powershell
$token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc2NzczMjk5NywianRpIjoiYTlhZTAzYzktZWRhMS00ZGIzLWFmZTktMmMwN2JlMjgzZjczIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6IjEiLCJuYmYiOjE2Nzc3MzI5OTcsImV4cCI6MTc2Nzc2MTc5N30.stW6MKJ96TmpED0UeoblW5oOmNnBYsDrEzpny3RgRwY"

$response = Invoke-RestMethod -Uri "http://localhost:5000/api/reportes/kpis-avanzados" `
  -Headers @{"Authorization" = "Bearer $token"} `
  -Method GET

# Verificar cantidad de productos
$response.productos.Count

# Resultado esperado: 104
```

### Test 3: Obtener datos de Requisiciones
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/reportes/requisiciones-desglosadas" `
  -Headers @{"Authorization" = "Bearer $token"} `
  -Method GET

# Verificar cantidad de requisiciones
$response.requisiciones.Count

# Resultado esperado: 77
```

---

## 🖥️ Atajos del Navegador

### Herramientas de Desarrollo (F12)
```
Abrir Developer Tools:       F12 o Ctrl+Shift+I
Consola:                     F12 → Console tab
Network:                     F12 → Network tab
Elementos:                   F12 → Elements tab
```

### Debugging en el Navegador
```
Ver Consola:                 F12 → Console
Buscar en Consola:           Ctrl+F (dentro de console)
Ejecutar código JS:          En consola, escribir directamente

Ejemplo:
  // Ver cuántos productos se cargaron
  document.querySelectorAll('#tablaDatosKPI tbody tr').length
  
  // Resultado esperado: 104
```

---

## 📊 Datos Esperados

### Conteo de Registros
```
Productos:         104
Requisiciones:      77
Facturas:            9
Órdenes Compra:      9
Proveedores:        10
```

### Totales Financieros Esperados
```
Total Entradas (Facturas):    ~$145,000.00
Total Salidas (Requisiciones): ~$95,000.00
Balance:                       ~$50,000.00
```

---

## 🎯 Checklist de Verificación Rápida

```
☑ Servidor está activo         http://localhost:5000/health → 200
☑ Página de reportes carga     http://localhost:5000/reportes
☑ Balance Financiero funciona  Ver 104 productos
☑ Requisiciones funcionan      Ver 77 requisiciones
☑ KPIs Avanzados funciona      Ver 104 productos + 4 KPIs
☑ Consola sin errores          F12 → Console (sin rojo)
☑ APIs responden               Ver status 200 en Network tab
☑ Datos consistentes           BD = API = UI
```

---

## 🔧 Archivos Clave del Proyecto

```
app.py                                    # Aplicación Flask principal
config.py                                 # Configuración
requirements.txt                          # Dependencias Python

src/
├─ routes/
│  ├─ reportes.py                        # Endpoints de reportes ⭐ MODIFICADO
│  ├─ inventario.py
│  ├─ requisiciones.py
│  └─ ... (otros blueprints)
├─ models/
│  ├─ producto.py
│  ├─ requisicion.py
│  └─ ... (modelos de BD)
└─ middleware/
   └─ ... (middleware de autenticación, etc)

static/
├─ css/
│  └─ reportes_fifo.css
├─ js/
│  └─ reportes_fifo.js                   # Funciones FIFO ⭐ MODIFICADO
└─ html/
   └─ reportes_fifo.html                 # Template de reportes

templates/
└─ ... (plantillas Jinja2)

tests/
└─ ... (tests unitarios y de integración)
```

---

## 📝 Logs y Debugging

### Ubicación de Logs
```
Logs de Aplicación:   c:\Users\francisco.castaneda\logs\
Logs del Servidor:    Terminal (salida de python app.py)
```

### Buscar Errores
```
En logs:    grep -r "ERROR" c:\Users\francisco.castaneda\logs\
En consola: Buscar "[ReportesFIFO] ERROR"
```

---

## 🚀 Próximos Comandos Útiles

### Limpiar caché del navegador
```
Ctrl+Shift+Delete
Seleccionar "Cookies y otros datos de sitios"
Borrar
```

### Recargar página sin caché
```
Ctrl+F5 (Windows)
Cmd+Shift+R (Mac)
```

### Abrir en navegador privado/incógnito
```
Ctrl+Shift+N (Chrome)
Ctrl+Shift+P (Firefox)
Ctrl+Shift+I (Edge)
```

---

## 📞 Soporte Rápido

### Si el servidor no responde
```powershell
# 1. Verifica que esté corriendo
Get-Process python

# 2. Si no está corriendo, inícialo
cd c:\Users\francisco.castaneda\almacen-pinfra
python app.py

# 3. Si hay error, revisa los logs
Get-Content c:\Users\francisco.castaneda\logs\*.log -Tail 50
```

### Si los reportes están vacíos
```
1. Abre F12 → Console
2. Busca errores rojos
3. Si hay error 404: Verifica que la API está disponible
4. Si hay error 500: Revisa los logs del servidor
5. Si hay JSON error: Revisa la estructura en Network tab
```

### Si solo se muestran 10 productos
```
1. Recarga la página (Ctrl+F5)
2. Limpia caché (Ctrl+Shift+Delete)
3. Reinicia el servidor
4. Verifica que el código fue actualizado
```

---

## ⏱️ Tiempos de Referencia

```
Carga de página:            ~1.5 segundos
Carga de pestaña (API):     ~250-500ms
Renderizado de tabla:       <1 segundo
Respuesta total:            ~2-3 segundos

Si toma más, revisar:
- Red (Network tab)
- Console del navegador
- Logs del servidor
```

---

## 🎓 Guía de Referencia Rápida

```
¿Quiero verificar que funciona?
└─→ Ve a: http://localhost:5000/reportes

¿Quiero testear una API?
└─→ Abre en navegador: http://localhost:5000/api/reportes/kpis-avanzados

¿Tengo un error?
└─→ 1. Abre F12 (consola)
   2. Recarga (Ctrl+F5)
   3. Lee el error
   4. Reinicia servidor si es necesario

¿Quiero restaurar datos?
└─→ cd almacen-pinfra
   python restore_database.py

¿Quiero correr los tests?
└─→ pytest tests/

¿Quiero leer la documentación?
└─→ Comienza con: COMIENZA_AQUI.md
```

---

## 📋 Resumen de URLs

| Uso | URL | Método | Auth Requerida |
|-----|-----|--------|----------------|
| Ver reportes | http://localhost:5000/reportes | GET | Sí (GUI) |
| KPIs API | http://localhost:5000/api/reportes/kpis-avanzados | GET | Sí (JWT) |
| Balance API | http://localhost:5000/api/reportes/balance-financiero | GET | Sí (JWT) |
| Requisic. API | http://localhost:5000/api/reportes/requisiciones-desglosadas | GET | Sí (JWT) |
| Health Check | http://localhost:5000/health | GET | No |
| API Health | http://localhost:5000/api/health | GET | No |

---

## 🎯 Checklist Final

Antes de reportar que todo está bien:

```
☑ El servidor está corriendo
☑ La página http://localhost:5000/reportes carga
☑ Las 3 pestañas cargan datos
☑ Se muestran 104 productos
☑ Se muestran 77 requisiciones
☑ Los totales son correctos
☑ No hay errores rojos en consola (F12)
☑ El navegador es compatible (Chrome, Firefox, Edge, Safari)
```

Si todos están marcados: ✅ **¡SISTEMA LISTO!**

---

**Última actualización**: 6 de Enero, 2026  
**Versión**: 1.0  
**Status**: ✅ Todos los enlaces funcionando
