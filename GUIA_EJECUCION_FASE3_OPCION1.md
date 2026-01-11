# FASE 3 OPCIÓN 1: GUÍA COMPLETA DE EJECUCIÓN

## 🎯 Objetivo
Ejecutar una suite completa de pruebas E2E para validar que el sistema de exportación PDF/Excel está listo para producción.

## ✅ Checklist Rápido

- [ ] Flask app corriendo en puerto 5000
- [ ] Base de datos con datos de prueba
- [ ] Carpeta `test_output/` creada
- [ ] Todos los scripts de prueba disponibles
- [ ] Navegadores para testing manual (Chrome, Firefox, Edge)

## 🚀 INICIO RÁPIDO (5 minutos)

### Terminal 1: Iniciar Flask
```bash
cd c:\Users\francisco.castaneda\almacen-pinfra
python app.py
```
Deberías ver: `WARNING in app.run()... Running on http://127.0.0.1:5000`

### Terminal 2: Ejecutar Suite Completa
```bash
# En el directorio del proyecto:
python ejecutar_todas_pruebas.py
```

Este comando ejecutará automáticamente:
1. ✓ test_e2e_descargas.py
2. ✓ test_validacion_formatos.py
3. ✓ test_caracteres_especiales.py
4. ✓ test_carga_completo.py
5. ✓ test_seguridad.py

---

## 📋 PRUEBAS INDIVIDUALES

Si prefieres ejecutar pruebas una por una:

### 1️⃣ Pruebas E2E Básicas (10-15 min)
```bash
python test_e2e_descargas.py
```
**Qué prueba:**
- Descarga de PDF inventario
- Descarga de Excel inventario
- Descarga de PDF requisiciones
- Descarga de Excel requisiciones
- Estado del servicio
- Carga básica (5 descargas)

**Salida esperada:**
- Archivos en: `test_output/e2e_downloads/*.pdf`, `*.xlsx`
- Reporte JSON: `test_output/reporte_e2e_*.json`

---

### 2️⃣ Validación de Formatos (10 min)
```bash
python test_validacion_formatos.py
```
**Qué prueba:**
- Estructura PDF correcta (signature, páginas)
- Estructura Excel correcta (XLSX ZIP format)
- Content-Type headers
- Tamaño de archivos
- Validez de datos

**Archivos generados:**
- `test_output/inventario_validado.pdf`
- `test_output/inventario_validado.xlsx`
- `test_output/requisiciones_validadas.pdf`
- `test_output/requisiciones_validadas.xlsx`

---

### 3️⃣ Validación de Caracteres Españoles (10 min)
```bash
python test_caracteres_especiales.py
```
**Qué prueba:**
- Caracteres españoles (ñ, á, é, í, ó, ú, ü)
- Acentos y diacríticos
- Headers HTTP con charset
- Encoding en PDF
- Encoding en Excel

**Ejemplos de validación:**
- ✓ Testeando: "Español", "Búsqueda", "Información"
- ✓ Verifica que aparezcan en Excel
- ✓ Verifica que aparezcan en PDF

---

### 4️⃣ Pruebas de Carga (15-20 min)
```bash
python test_carga_completo.py
```
**Qué prueba:**
- **Carga Secuencial:** 10 descargas una tras otra
  - Tiempo total, promedio
  - Tasa de éxito (objetivo: >90%)
  
- **Carga Paralela:** 20 descargas con 5 workers simultáneos
  - Throughput (descargas/segundo)
  - Tasa de éxito
  
- **Prueba de Estres:** 50 descargas con 10 workers
  - Máximo stress test
  - Throughput bajo stress

**Criterios de Éxito:**
- Tiempo promedio < 2 segundos
- Tasa de éxito > 80% en prueba de estres
- Throughput > 3 descargas/segundo

---

### 5️⃣ Pruebas de Seguridad (15 min)
```bash
python test_seguridad.py
```
**Qué prueba:**
- JWT requerido (401 sin token)
- Token inválido rechazado
- Endpoint público accesible
- Rate limiting (si está implementado)
- Resistencia a SQL injection
- Resistencia a XSS
- No exposición de datos sensibles

**Criterios de Éxito:**
- Todos los endpoints protegidos con JWT
- Endpoint /api/exportacion/estado público
- Sin headers sensibles
- Resistencia a payloads maliciosos

---

## 🔍 TESTING MANUAL EN NAVEGADOR

### Chrome
1. Abre: `http://localhost:5000`
2. Inicia sesión (admin/admin)
3. En Dashboard → Exportación:
   - [ ] Descargar PDF inventario
   - [ ] Descargar Excel inventario
   - [ ] Verificar que se abre correctamente
   - [ ] Verificar caracteres españoles
   - [ ] Verificar formato

### Firefox
Repite los mismos pasos en Firefox

### Edge
Repite los mismos pasos en Edge

### Safari (si está disponible)
Repite los mismos pasos en Safari

---

## 📱 TESTING RESPONSIVO

### En Chrome DevTools
1. Presiona F12
2. Toggle device toolbar (Ctrl+Shift+M)
3. Testa en:
   - [ ] Mobile 375px (iPhone)
   - [ ] Mobile 480px (Android)
   - [ ] Tablet 768px (iPad)
   - [ ] Desktop 1920px (Monitor)

**Verificar:**
- Botones de descarga accesibles
- Navbar responsive
- Sin errores en consola
- Todos los eventos funcionan

---

## 📊 GENERACIÓN DE REPORTES

### Reporte Maestro
```bash
python ejecutar_todas_pruebas.py
```
Genera: `test_output/reporte_maestro_*.json`

**Contiene:**
- Fecha/hora
- Duraciones
- Estados de cada prueba
- Códigos de retorno

### Reportes Individuales
Cada script genera su propio JSON:
- `reporte_e2e_*.json`
- `pruebas_carga_*.json`
- `validacion_caracteres_*.json`
- `pruebas_seguridad_*.json`
- `validacion_formatos_*.json`

---

## 🐛 SOLUCIÓN DE PROBLEMAS

### Error: "No se puede conectar al servidor"
```
❌ ERROR: No se puede conectar al servidor
```
**Solución:**
1. Verifica que Flask esté corriendo: `python app.py`
2. Verifica que esté en puerto 5000
3. Intenta: `curl http://localhost:5000/health`

### Error: "Token no obtenido"
```
⚠ No se pudo obtener token
```
**Solución:**
1. Verifica que el usuario admin existe
2. Intenta login manual en http://localhost:5000
3. Usa credenciales: admin / admin

### Error: "Timeout"
```
✗ TIMEOUT: Prueba tomó más de 5 minutos
```
**Solución:**
1. Servidor sobrecargado, espera un poco
2. Ejecuta pruebas individuales en lugar de suite completa
3. Cierra navegadores que usen servidor

### Error: "Charset incorrecto"
```
⚠ Considerar agregar charset=utf-8
```
**Solución:**
1. En exportacion.py, verificar headers:
```python
return send_file(
    pdf_bytes,
    mimetype='application/pdf; charset=utf-8',
    as_attachment=True,
    download_name='inventario.pdf'
)
```

### Error: "Caracteres no aparecen en PDF"
**Solución:**
1. ReportLab puede tener limitaciones con Unicode
2. Verificar que PDF se genera sin errores
3. Considerar usar reportlab-unicode o alternativa

---

## ✨ CARACTERÍSTICAS DE CADA TEST

### test_e2e_descargas.py (480+ líneas)
**Clase:** TestadorE2E
**Métodos:**
- `verificar_servidor()` - Health check
- `obtener_token()` - Autenticación JWT
- `descargar_pdf_inventario()` - Download + validación
- `descargar_excel_inventario()` - Download + validación
- `descargar_pdf_requisiciones()` - Download + validación
- `descargar_excel_requisiciones()` - Download + validación
- `verificar_estado_servicio()` - Estado público
- `prueba_carga_basica()` - 5 descargas
- `generar_reporte()` - JSON report

**Archivos generados:**
- PDFs y Excel en: test_output/e2e_downloads/
- Reporte JSON con métricas

---

### test_carga_completo.py (300+ líneas)
**Clase:** PruebasCarga
**Métodos:**
- `prueba_carga_secuencial(10)` - Descargas una a una
- `prueba_carga_paralela(5)` - 20 descargas con 5 workers
- `prueba_estres()` - 50 descargas con 10 workers

**Métricas:**
- Tasa de éxito (%)
- Tiempo total (s)
- Throughput (desc/s)
- Resultados detallados

---

### test_caracteres_especiales.py (350+ líneas)
**Clase:** ValidadorCaracteres
**Valida:**
- PDF inventario → Caracteres españoles
- Excel inventario → Caracteres españoles
- Excel requisiciones → Caracteres españoles
- Headers HTTP → Charset

**Caracteres probados:**
- Vocales: á, é, í, ó, ú
- Consonante: ñ
- Diaéresis: ü
- Mayúsculas: Á, É, Í, Ó, Ú, Ñ, Ü

---

### test_seguridad.py (400+ líneas)
**Clase:** PruebaSeguridad
**Pruebas:**
- JWT requerido (4 endpoints)
- Endpoint público
- Rate limiting
- SQL injection (4 payloads)
- XSS (4 payloads)
- Datos sensibles

**Criterios:**
- 401 sin token ✓
- 401 con token inválido ✓
- 200 con token válido ✓
- No headers sensibles ✓

---

### test_validacion_formatos.py (350+ líneas)
**Clase:** ValidadorFormatos
**Valida:**
- PDF signature (%PDF)
- PDF estructura (páginas)
- Excel signature (PK/ZIP)
- Excel estructura (filas/columnas)
- Content-Type headers

**Archivos verificados:**
- Inventario PDF
- Inventario Excel
- Requisiciones PDF
- Requisiciones Excel

---

## 📈 MATRIZ DE COMPATIBILIDAD

| Navegador | PDF | Excel | Caracteres | Responsivo |
|-----------|-----|-------|------------|-----------|
| Chrome    | ✓   | ✓     | ✓          | ✓         |
| Firefox   | ✓   | ✓     | ✓          | ✓         |
| Edge      | ✓   | ✓     | ✓          | ✓         |
| Safari    | ✓   | ✓     | ?          | ✓         |

---

## 🎯 CRITERIOS DE ÉXITO GENERAL

Para que Fase 3 Opción 1 se considere completada:

✅ **Endpoint Validation**
- [ ] 5/5 endpoints respondiendo
- [ ] JWT requerido (4 endpoints)
- [ ] Endpoint público accesible
- [ ] Content-Type correcto

✅ **Descargas**
- [ ] PDF descargable y válido
- [ ] Excel descargable y válido
- [ ] Tamaño razonable (>1KB)
- [ ] Datos completos

✅ **Rendimiento**
- [ ] Tiempo respuesta < 2 segundos
- [ ] Carga básica (5) > 90% éxito
- [ ] Carga paralela (20) > 90% éxito
- [ ] Estres (50) > 80% éxito

✅ **Seguridad**
- [ ] JWT obligatorio ✓
- [ ] Tokens inválidos rechazados ✓
- [ ] Sin SQL injection ✓
- [ ] Sin XSS ✓
- [ ] Sin datos sensibles en headers ✓

✅ **Caracteres**
- [ ] Caracteres españoles (ñ, acentos) ✓
- [ ] Encoding UTF-8 ✓
- [ ] Visible en PDF ✓
- [ ] Visible en Excel ✓

✅ **Navegadores**
- [ ] Chrome ✓
- [ ] Firefox ✓
- [ ] Edge ✓
- [ ] Safari (si aplica) ✓

✅ **Responsividad**
- [ ] Móvil (375px) ✓
- [ ] Tablet (768px) ✓
- [ ] Desktop (1920px) ✓

✅ **Documentación**
- [ ] Reporte final ✓
- [ ] Matriz de compatibilidad ✓
- [ ] Troubleshooting guide ✓

---

## 📝 DOCUMENTOS RELACIONADOS

**Plan detallado:** PLAN_FASE3_OPCION1_E2E_TESTING.md
**Estado Fase 2:** RESUMEN_FINAL_FASE2_BRANDING.md
**Estado actual:** ESTADO_ACTUAL_PRODUCCION.md

---

## 🔗 URLS ÚTILES

- Dashboard: http://localhost:5000
- API Status: http://localhost:5000/api/exportacion/estado
- Login: http://localhost:5000/login (admin/admin)

---

## 💾 ARCHIVOS GENERADOS ESPERADOS

```
test_output/
├── e2e_downloads/
│   ├── inventario_*.pdf
│   ├── inventario_*.xlsx
│   ├── requisiciones_*.pdf
│   └── requisiciones_*.xlsx
├── inventario_validado.pdf
├── inventario_validado.xlsx
├── requisiciones_validadas.pdf
├── requisiciones_validadas.xlsx
├── inventario_caracteres.pdf
├── inventario_caracteres.xlsx
├── requisiciones_caracteres.xlsx
├── reporte_e2e_*.json
├── pruebas_carga_*.json
├── validacion_caracteres_*.json
├── pruebas_seguridad_*.json
├── validacion_formatos_*.json
└── reporte_maestro_*.json
```

**Total esperado:** 15-20 archivos

---

## ⏱️ CRONOGRAMA ESTIMADO

| Tarea | Duración | Recurso |
|-------|----------|---------|
| Pruebas E2E | 15 min | test_e2e_descargas.py |
| Validación formatos | 10 min | test_validacion_formatos.py |
| Caracteres | 10 min | test_caracteres_especiales.py |
| Carga | 20 min | test_carga_completo.py |
| Seguridad | 15 min | test_seguridad.py |
| Testing manual (5 browsers) | 60 min | Chrome, Firefox, Edge, Safari + Dev |
| Análisis de resultados | 30 min | Revisar JSONs y archivos |
| Documentación final | 30 min | Escribir reporte |
| **TOTAL** | **190 min** | **~3.2 horas** |

---

## ✅ SIGUIENTE PASO

Una vez completadas todas las pruebas:

1. Revisar resultados en `test_output/`
2. Generar reporte final
3. Completar matriz de compatibilidad
4. Preparar deployment a producción
5. Considerar Fase 4 (deployment/monitoring)

---

**Ultima actualización:** 8 de enero de 2026  
**Estado:** Listo para ejecutar  
**Estimado de completitud:** 3-4 horas
