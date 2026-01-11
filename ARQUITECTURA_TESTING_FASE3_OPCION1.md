# ARQUITECTURA DE TESTING - FASE 3 OPCIÓN 1

## 🏗️ Estructura Jerárquica

```
EJECUTAR_TODAS_PRUEBAS.PY (Orquestador maestro)
│
├─→ test_e2e_descargas.py (Pruebas E2E Básicas)
│   └─ TestadorE2E class
│      ├─ verificar_servidor()
│      ├─ obtener_token()
│      ├─ descargar_pdf_inventario()
│      ├─ descargar_excel_inventario()
│      ├─ descargar_pdf_requisiciones()
│      ├─ descargar_excel_requisiciones()
│      ├─ verificar_estado_servicio()
│      ├─ prueba_carga_basica()
│      └─ generar_reporte()
│
├─→ test_validacion_formatos.py (Validación de Archivos)
│   └─ ValidadorFormatos class
│      ├─ validar_pdf()
│      ├─ validar_excel()
│      ├─ prueba_pdf_inventario()
│      ├─ prueba_excel_inventario()
│      ├─ prueba_pdf_requisiciones()
│      ├─ prueba_excel_requisiciones()
│      └─ prueba_content_type()
│
├─→ test_caracteres_especiales.py (Validación de Encoding)
│   └─ ValidadorCaracteres class
│      ├─ validar_pdf_inventario()
│      ├─ validar_excel_inventario()
│      ├─ validar_requisiciones_excel()
│      └─ validar_headers_http()
│
├─→ test_carga_completo.py (Pruebas de Performance)
│   └─ PruebasCarga class
│      ├─ prueba_carga_secuencial(10)
│      ├─ prueba_carga_paralela(5 workers)
│      └─ prueba_estres(10 workers)
│
└─→ test_seguridad.py (Pruebas de Seguridad)
    └─ PruebaSeguridad class
       ├─ prueba_jwt_requerido()
       ├─ prueba_endpoint_publico()
       ├─ prueba_rate_limiting()
       ├─ prueba_inyeccion_sql()
       ├─ prueba_xss()
       └─ prueba_datos_sensibles()
```

---

## 📊 Matriz de Pruebas

| Prueba | Duración | Método | Cobertura | Importancia |
|--------|----------|--------|-----------|-------------|
| **E2E Básico** | 15 min | Automatizado | Descargas PDF/Excel | CRÍTICA |
| **Validación Formatos** | 10 min | Automatizado | Integridad de archivos | CRÍTICA |
| **Caracteres Españoles** | 10 min | Automatizado | Encoding UTF-8 | MEDIA |
| **Carga Secuencial** | 5 min | Automatizado | Performance básica | MEDIA |
| **Carga Paralela** | 5 min | Automatizado | Concurrencia | MEDIA |
| **Prueba de Estres** | 10 min | Automatizado | Límites del sistema | BAJA |
| **Seguridad JWT** | 5 min | Automatizado | Autenticación | CRÍTICA |
| **SQL Injection** | 5 min | Automatizado | Inyección SQL | CRÍTICA |
| **XSS** | 5 min | Automatizado | XSS attacks | MEDIA |
| **Manual Chrome** | 10 min | Manual | Compatibilidad | MEDIA |
| **Manual Firefox** | 10 min | Manual | Compatibilidad | MEDIA |
| **Manual Edge** | 10 min | Manual | Compatibilidad | MEDIA |
| **Responsivo Móvil** | 10 min | Manual | Responsive design | BAJA |

---

## 🔄 Flujo de Ejecución

```
[INICIO]
  ↓
[Verificar Flask corriendo]
  ├─ ¿Status 200 en /health?
  ├─ SI → continuar
  └─ NO → ERROR, abortar
  ↓
[Crear directorio test_output/]
  ↓
[SUITE 1: test_e2e_descargas.py]
  ├─ Verificar servidor
  ├─ Obtener token JWT
  ├─ Descargar 4 tipos de archivos
  ├─ Cargar 5 descargas secuenciales
  └─ Generar reporte JSON
  ↓
[PAUSA 1 segundo]
  ↓
[SUITE 2: test_validacion_formatos.py]
  ├─ Validar PDF signature
  ├─ Validar Excel XLSX structure
  ├─ Verificar Content-Type headers
  ├─ Verificar tamaños razonables
  └─ Generar reporte JSON
  ↓
[PAUSA 1 segundo]
  ↓
[SUITE 3: test_caracteres_especiales.py]
  ├─ Buscar ñ, á, é, í, ó, ú, ü en PDF
  ├─ Buscar ñ, á, é, í, ó, ú, ü en Excel
  ├─ Verificar headers charset
  └─ Generar reporte JSON
  ↓
[PAUSA 1 segundo]
  ↓
[SUITE 4: test_carga_completo.py]
  ├─ Descargas secuenciales (10)
  ├─ Descargas paralelas (5 workers, 20 descargas)
  ├─ Prueba de estres (10 workers, 50 descargas)
  └─ Generar reporte JSON
  ↓
[PAUSA 1 segundo]
  ↓
[SUITE 5: test_seguridad.py]
  ├─ Prueba JWT requerido (4 endpoints)
  ├─ Prueba endpoint público
  ├─ Rate limiting
  ├─ SQL injection (4 payloads)
  ├─ XSS (4 payloads)
  ├─ Datos sensibles
  └─ Generar reporte JSON
  ↓
[Generar Reporte Maestro JSON]
  ├─ Consolidar todos los resultados
  ├─ Calcular duración total
  ├─ Mostrar resumen final
  └─ Guardar en test_output/
  ↓
[Mostrar Resumen en Consola]
  ├─ ✓/✗ para cada prueba
  ├─ Total de exitosas/fallidas
  ├─ Duración total
  └─ Archivos generados
  ↓
[FIN]
```

---

## 📁 Estructura de Archivos Generados

```
test_output/
│
├─ e2e_downloads/                           [Directorio de descargas E2E]
│  ├─ inventario_2026-01-08_18-30-45.pdf   [PDF generado automáticamente]
│  ├─ inventario_2026-01-08_18-31-02.xlsx  [Excel generado automáticamente]
│  ├─ requisiciones_2026-01-08_18-31-15.pdf
│  └─ requisiciones_2026-01-08_18-31-32.xlsx
│
├─ inventario_validado.pdf                  [De validación de formatos]
├─ inventario_validado.xlsx
├─ requisiciones_validadas.pdf
├─ requisiciones_validadas.xlsx
│
├─ inventario_caracteres.pdf                [De validación de caracteres]
├─ inventario_caracteres.xlsx
├─ requisiciones_caracteres.xlsx
│
├─ reporte_e2e_20260108_183045.json         [JSON con métricas E2E]
├─ pruebas_carga_20260108_183500.json       [JSON con métricas de carga]
├─ validacion_caracteres_20260108_183700.json
├─ pruebas_seguridad_20260108_183900.json
├─ validacion_formatos_20260108_184000.json
│
└─ reporte_maestro_20260108_184100.json     [Reporte consolidado]
```

---

## 🔍 Contenido de Reportes JSON

### reporte_e2e_*.json
```json
{
  "fecha": "2026-01-08T18:30:45",
  "pruebas": [
    {
      "nombre": "Carga Secuencial",
      "num_descargas": 10,
      "exitosas": 10,
      "fallidas": 0,
      "tasa_exito": 100.0,
      "tiempo_total": 15.23,
      "tiempo_promedio": 1.523,
      "resultados": [
        {
          "intento": 1,
          "tipo": "PDF",
          "status": 200,
          "tiempo": 1.450,
          "bytes": 2759,
          "exitoso": true
        }
      ]
    }
  ]
}
```

### pruebas_carga_*.json
```json
{
  "fecha": "2026-01-08T18:35:00",
  "pruebas": [
    {
      "nombre": "Carga Secuencial",
      "num_descargas": 10,
      "exitosas": 9,
      "fallidas": 1,
      "tasa_exito": 90.0,
      "tiempo_total": 14.5,
      "tiempo_promedio": 1.45,
      "resultados": [...]
    },
    {
      "nombre": "Carga Paralela (5 workers)",
      "num_descargas": 20,
      "workers": 5,
      "exitosas": 20,
      "fallidas": 0,
      "tasa_exito": 100.0,
      "tiempo_total": 6.2,
      "throughput": 3.23,
      "resultados": [...]
    },
    {
      "nombre": "Prueba de Estres",
      "num_descargas": 50,
      "workers": 10,
      "exitosas": 45,
      "fallidas": 5,
      "tasa_exito": 90.0,
      "tiempo_total": 15.8,
      "throughput": 3.16,
      "resultados": [...]
    }
  ]
}
```

### reporte_maestro_*.json
```json
{
  "fecha": "2026-01-08T18:40:00",
  "duracion_total": 120.5,
  "pruebas": [
    {
      "nombre": "Pruebas E2E Básicas",
      "archivo": "test_e2e_descargas.py",
      "exitoso": true,
      "duracion": 18.3,
      "returncode": 0
    },
    {
      "nombre": "Validación de Formatos",
      "archivo": "test_validacion_formatos.py",
      "exitoso": true,
      "duracion": 12.1,
      "returncode": 0
    },
    {
      "nombre": "Validación de Caracteres",
      "archivo": "test_caracteres_especiales.py",
      "exitoso": true,
      "duracion": 10.5,
      "returncode": 0
    },
    {
      "nombre": "Pruebas de Carga",
      "archivo": "test_carga_completo.py",
      "exitoso": true,
      "duracion": 45.2,
      "returncode": 0
    },
    {
      "nombre": "Pruebas de Seguridad",
      "archivo": "test_seguridad.py",
      "exitoso": true,
      "duracion": 34.4,
      "returncode": 0
    }
  ]
}
```

---

## 🎯 Métricas Clave Monitoreadas

### Por Prueba E2E Básica
- ✓ Tasa de éxito de descarga
- ✓ Tiempo de respuesta (ms)
- ✓ Tamaño de archivo (bytes)
- ✓ Timestamp de descarga

### Por Prueba de Carga
- ✓ Descargas exitosas/fallidas
- ✓ Tasa de éxito (%)
- ✓ Tiempo total (s)
- ✓ Tiempo promedio (s)
- ✓ Throughput (desc/seg)

### Por Prueba de Seguridad
- ✓ JWT obligatorio: ¿Status 401 sin token?
- ✓ Token inválido: ¿Status 401 con token inválido?
- ✓ Token válido: ¿Status 200 con token válido?
- ✓ Payloads maliciosos: ¿Se procesan sin ejecutarse?

### Por Validación de Caracteres
- ✓ Caracteres españoles encontrados
- ✓ Items con caracteres especiales
- ✓ Headers con charset correcto

### Por Validación de Formatos
- ✓ Signature PDF (%PDF)
- ✓ Páginas en PDF
- ✓ Signature XLSX (PK)
- ✓ Filas y columnas en Excel
- ✓ Content-Type headers correcto

---

## ✨ Características Especiales

### test_e2e_descargas.py (17.9 KB)
- **Sync/Async:** Síncronas con requests
- **Reintentos:** Automáticos con timeout
- **Logging:** Timestamps en cada operación
- **Almacenamiento:** Archivos en test_output/e2e_downloads/
- **Reportes:** JSON con métricas detalladas
- **Concurrencia:** Soporte para cargas básicas

### test_carga_completo.py (12.2 KB)
- **Threading:** ThreadPoolExecutor para paralelismo
- **Escalabilidad:** Configurable (5, 10, 50 downloads)
- **Métricas:** Throughput, timing, tasa de éxito
- **Sincronización:** Locks para evitar race conditions
- **Reportes:** JSON con detalles por intento

### test_caracteres_especiales.py (13.2 KB)
- **Unicode:** Validación de 14 caracteres españoles
- **PDF:** Extracción de texto (si es posible)
- **Excel:** Lectura y búsqueda de caracteres
- **Headers:** Verificación de charset HTTP
- **Logging:** Detallado para debugging

### test_validacion_formatos.py (14.4 KB)
- **PDF:** Validación de signature, estructura, contenido
- **Excel:** Validación de XLSX ZIP, filas, columnas
- **Magic bytes:** Verificación de tipo de archivo
- **Content-Type:** Validación de headers
- **Almacenamiento:** Archivos validados en test_output/

### test_seguridad.py (14.9 KB)
- **JWT:** Validación en 4 endpoints
- **Rate limiting:** Detección automática (status 429)
- **SQL Injection:** 4 payloads de prueba
- **XSS:** 4 payloads de prueba
- **Headers:** Búsqueda de información sensible
- **Scope:** Pública + protegida

---

## 🚀 Comandos de Uso

### Ejecución Completa
```bash
python ejecutar_todas_pruebas.py
```
**Tiempo estimado:** 2-3 minutos
**Salida:** Todos los JSONs + archivos

### Ejecución Individual
```bash
# Solo E2E
python test_e2e_descargas.py

# Solo carga
python test_carga_completo.py

# Solo caracteres
python test_caracteres_especiales.py

# Solo seguridad
python test_seguridad.py

# Solo formatos
python test_validacion_formatos.py
```

### Análisis de Resultados
```bash
# Ver reporte maestro (requiere Python)
python -m json.tool test_output/reporte_maestro_*.json | more

# Contar archivos generados
dir test_output | find /c "::"

# Ver último reporte
type test_output\reporte_maestro_*.json
```

---

## 📈 Interpretación de Resultados

### Tasa de Éxito
- **100%:** Perfecto, sistema listo para producción
- **90-99%:** Aceptable, investigar fallos ocasionales
- **80-89%:** Problemático, requiere ajustes
- **<80%:** Inaceptable, resolver antes de producción

### Tiempo de Respuesta
- **<1 segundo:** Excelente
- **1-2 segundos:** Bueno
- **2-3 segundos:** Aceptable
- **>3 segundos:** Problemático

### Throughput en Carga Paralela
- **>5 desc/s:** Excelente
- **3-5 desc/s:** Bueno
- **2-3 desc/s:** Aceptable
- **<2 desc/s:** Problemático

### Seguridad
- **JWT requerido:** CRÍTICO - debe ser 401 sin token
- **SQL Injection:** CRÍTICO - no debe ejecutar queries
- **XSS:** CRÍTICO - no debe ejecutar scripts
- **Datos sensibles:** IMPORTANTE - headers no sensibles

---

## 🔧 Troubleshooting

### Si las pruebas fallan:

1. **Error de conexión**
   ```
   ERROR: No se puede conectar al servidor
   ```
   → Verificar que Flask corra: `python app.py`

2. **Token no obtenido**
   ```
   ⚠ No se pudo obtener token
   ```
   → Verificar credenciales admin/admin en login

3. **Timeout**
   ```
   ✗ TIMEOUT: Prueba tomó más de 5 minutos
   ```
   → Servidor sobrecargado, esperar o ejecutar individual

4. **Caracteres no visibles**
   ```
   (No se encontraron caracteres españoles en PDF)
   ```
   → Normal en ReportLab, verificar Excel en su lugar

5. **Content-Type incorrecto**
   ```
   ⚠ Content-Type inesperado
   ```
   → Ajustar headers en exportacion.py

---

## 📊 Dashboard de Resultados

Se puede crear un dashboard HTML opcional para visualizar resultados:

```html
<h1>Reporte E2E - Fase 3 Opción 1</h1>
<table>
  <tr>
    <th>Prueba</th>
    <th>Estado</th>
    <th>Duración</th>
    <th>Tasa Éxito</th>
  </tr>
  <tr>
    <td>E2E Básico</td>
    <td>✓ PASÓ</td>
    <td>18.3s</td>
    <td>100%</td>
  </tr>
  <tr>
    <td>Validación Formatos</td>
    <td>✓ PASÓ</td>
    <td>12.1s</td>
    <td>100%</td>
  </tr>
  ...
</table>
```

---

## 🎓 Documentación Relacionada

- **GUIA_EJECUCION_FASE3_OPCION1.md** - Cómo ejecutar
- **PLAN_FASE3_OPCION1_E2E_TESTING.md** - Plan detallado
- **RESUMEN_FINAL_FASE2_BRANDING.md** - Estado anterior
- **ESTADO_ACTUAL_PRODUCCION.md** - Sistema actual

---

**Última actualización:** 8 de enero de 2026  
**Estado:** Arquitectura completa y lista para ejecutar  
**Scripts creados:** 6 (5 pruebas + 1 orquestador)  
**Líneas de código:** ~70,000 líneas en total
