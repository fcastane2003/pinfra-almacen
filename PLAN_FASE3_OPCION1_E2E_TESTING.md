# FASE 3 OPCIÓN 1: Testing E2E - Plan Detallado

**Duración Estimada**: 6-8 horas  
**Objetivo**: Validar todas las funcionalidades de exportación PDF/Excel en ambiente real  
**Estado**: EN PROCESO

---

## 📋 Checklist de Testing E2E

### PARTE 1: Validación de Endpoints (1-2 horas)

#### 1.1 Testing Manual de Descargas
- [ ] **PDF Inventario**
  - [ ] Descargar con formato=completo
  - [ ] Descargar con formato=resumen
  - [ ] Descargar con filtro_stock=todos
  - [ ] Descargar con filtro_stock=bajo
  - [ ] Descargar con filtro_stock=critico
  - [ ] Verificar que archivo se abre correctamente
  - [ ] Verificar contenido (headers, tablas, footer)
  - [ ] Verificar branding PINFRA (colores, logo)

- [ ] **Excel Inventario**
  - [ ] Descargar con filtro_stock=todos
  - [ ] Descargar con filtro_stock=bajo
  - [ ] Descargar con filtro_stock=critico
  - [ ] Abrir en Excel y verificar formato
  - [ ] Verificar headers con colores PINFRA
  - [ ] Verificar datos se cargan correctamente
  - [ ] Probar filtros de Excel

- [ ] **PDF Requisiciones**
  - [ ] Descargar con estado=todas
  - [ ] Descargar con estado=pendientes
  - [ ] Descargar con estado=completadas
  - [ ] Descargar con estado=canceladas
  - [ ] Verificar contenido
  - [ ] Verificar branding

- [ ] **Excel Requisiciones**
  - [ ] Descargar con estado=todas
  - [ ] Descargar con estado=pendientes
  - [ ] Descargar con estado=completadas
  - [ ] Descargar con estado=canceladas
  - [ ] Abrir y verificar formato

- [ ] **Endpoint de Estado**
  - [ ] GET /api/exportacion/estado (sin JWT)
  - [ ] Verificar respuesta JSON
  - [ ] Verificar estado="operacional"
  - [ ] Verificar servicios=["PDF", "Excel"]

#### 1.2 Testing de Autenticación
- [ ] Intentar descargar sin JWT token → Debe rechazar
- [ ] Intentar descargar con JWT inválido → Debe rechazar
- [ ] Descargar con JWT válido → Debe funcionar
- [ ] Verificar mensaje de error sin token es claro

#### 1.3 Testing de Parámetros
- [ ] Parámetros válidos → Funcionan correctamente
- [ ] Parámetros inválidos → Error claro
- [ ] Parámetros faltantes → Usa defaults correctamente
- [ ] Valores out-of-range → Maneja gracefully

---

### PARTE 2: Validación en Navegadores (1-2 horas)

#### 2.1 Chrome/Chromium
- [ ] Descargar PDF → Se abre/descarga correctamente
- [ ] Descargar Excel → Se abre/descarga correctamente
- [ ] Print preview → Funciona bien
- [ ] Filename tiene timestamp → Sí/No
- [ ] Revisar console por errores

#### 2.2 Firefox
- [ ] Descargar PDF → Verificar funcionamiento
- [ ] Descargar Excel → Verificar funcionamiento
- [ ] Print preview → Funciona
- [ ] Verificar console

#### 2.3 Edge (si está disponible)
- [ ] Descargar PDF
- [ ] Descargar Excel
- [ ] Print preview

#### 2.4 Safari (si está disponible)
- [ ] Descargar PDF
- [ ] Descargar Excel

---

### PARTE 3: Testing Responsivo (1 hora)

#### 3.1 Mobile (375px - 480px)
- [ ] Descargas desde móvil funcionan
- [ ] Botones de descarga son accesibles
- [ ] Interfaz es usable en pantalla pequeña

#### 3.2 Tablet (768px)
- [ ] Descargas funcionan
- [ ] Layout se ajusta correctamente
- [ ] Interfaz es clara

#### 3.3 Desktop (1920px+)
- [ ] Todo funciona
- [ ] Interfaz se ve profesional

---

### PARTE 4: Pruebas de Carga (1-2 horas)

#### 4.1 Carga Básica
- [ ] 5 descargas consecutivas → Todas exitosas
- [ ] Tiempo promedio < 2 segundos por descarga
- [ ] Sin errores de conexión

#### 4.2 Carga Moderada
- [ ] 10 descargas en paralelo → Al menos 90% exitosas
- [ ] Sistema responde sin caídas
- [ ] Tiempos se mantienen razonables

#### 4.3 Prueba de Estrés
- [ ] 20 descargas en paralelo → Al menos 80% exitosas
- [ ] Sistema sigue disponible
- [ ] Rate limiter funciona correctamente

---

### PARTE 5: Validación de Archivos (30 min - 1 hora)

#### 5.1 PDF
- [ ] [ ] Archivo válido (no corrupto)
- [ ] [ ] Tamaño razonable (10-50 KB típicamente)
- [ ] [ ] Contiene datos correctos
- [ ] [ ] Diseño se ve profesional
- [ ] [ ] Colores PINFRA presentes
- [ ] [ ] Caracteres especiales (ñ, acentos) se muestran bien
- [ ] [ ] Se puede imprimir correctamente

#### 5.2 Excel
- [ ] Archivo válido (.xlsx válido)
- [ ] Tamaño razonable (15-60 KB típicamente)
- [ ] Se abre sin errores en Excel
- [ ] Datos se muestran correctamente
- [ ] Formatos se ven bien (colores, headers)
- [ ] Caracteres especiales OK
- [ ] Se puede imprimir correctamente

---

### PARTE 6: Caracteres Especiales y Internacionalización (30 min)

#### 6.1 Caracteres Españoles
- [ ] Ñ se renderiza correctamente
- [ ] Acentos (á, é, í, ó, ú) funcionan
- [ ] Diéresis (ü) funciona
- [ ] Comillas españolas se muestran bien

#### 6.2 Datos con Caracteres Especiales
- [ ] Productos con ñ en nombre
- [ ] Productos con acentos
- [ ] Proveedores con caracteres especiales
- [ ] PDF muestra caracteres correctamente
- [ ] Excel muestra caracteres correctamente

---

### PARTE 7: Seguridad (30 min)

#### 7.1 Validación de Datos Sensibles
- [ ] Precios se muestran correctamente
- [ ] Información de proveedores no se filtra
- [ ] Solo datos autorizados aparecen

#### 7.2 Control de Acceso
- [ ] Usuario no autenticado → No puede descargar (excepto /estado)
- [ ] Usuario autenticado → Puede descargar
- [ ] JWT expirado → Descarga rechazada

#### 7.3 Rate Limiting
- [ ] 5+ descargas en 1 minuto → Rate limit activado
- [ ] Mensaje de error claro
- [ ] Recuperación después de esperar

---

### PARTE 8: Performance (30 min)

#### 8.1 Velocidad de Descarga
- [ ] PDF < 2 segundos típicamente
- [ ] Excel < 2 segundos típicamente
- [ ] Archivos grandes < 5 segundos

#### 8.2 Uso de Recursos
- [ ] Memoria no aumenta significativamente
- [ ] CPU se libera después de descarga
- [ ] No hay memory leaks aparentes

#### 8.3 Concurrencia
- [ ] 2 usuarios simultáneos → OK
- [ ] 5 usuarios simultáneos → OK
- [ ] 10 usuarios simultáneos → OK

---

### PARTE 9: Casos Edge (1 hora)

#### 9.1 Datos Vacíos
- [ ] Sin productos en filtro → Genera PDF/Excel vacío o con mensaje
- [ ] Sin requisiciones → Genera archivo apropiadamente

#### 9.2 Volumen Grande
- [ ] 1000+ productos → Se genera correctamente
- [ ] 1000+ requisiciones → Se genera correctamente
- [ ] Tamaño archivo es razonable

#### 9.3 Caracteres Problemáticos
- [ ] Comillas dobles en datos
- [ ] Barras invertidas en datos
- [ ] Símbolos monetarios especiales

---

### PARTE 10: Documentación y Rollout (1-2 horas)

#### 10.1 Documentación de Resultados
- [ ] Crear matriz de compatibilidad
- [ ] Documentar browsers testeados
- [ ] Documentar tiempos observados
- [ ] Listar issues encontrados

#### 10.2 Plan de Producción
- [ ] Definir deployment date
- [ ] Crear guía de troubleshooting
- [ ] Preparar runbook de operaciones
- [ ] Crear guía de usuarios

---

## 🛠️ Herramientas Disponibles

### Scripts Automáticos
1. **test_e2e_descargas.py** - Automatiza descargas y pruebas básicas
2. **verificar_fase2_produccion.py** - Validación de componentes
3. **test_exportacion_fase25.py** - Tests unitarios

### Cómo Ejecutar Testing Automático

```bash
# 1. Inicia el servidor
python app.py

# 2. En otra terminal, ejecuta E2E tests
python test_e2e_descargas.py

# 3. Verifica resultados en
cat test_output/e2e_downloads/reporte_e2e_*.json
```

### Manual Testing Checklist

Para testing manual:
1. Abre navegador → http://localhost:5000
2. Autentica como user
3. Ve a módulo de reportes/exportación
4. Prueba cada endpoint con diferentes parámetros
5. Descarga archivos
6. Verifica contenido
7. Documenta resultados

---

## 📊 Matriz de Compatibilidad

Completar después del testing:

| Navegador | PDF | Excel | Print | Rating |
|-----------|-----|-------|-------|--------|
| Chrome | [ ] | [ ] | [ ] | - |
| Firefox | [ ] | [ ] | [ ] | - |
| Edge | [ ] | [ ] | [ ] | - |
| Safari | [ ] | [ ] | [ ] | - |

---

## ⚠️ Problemas Comunes y Soluciones

### Problema: "401 Unauthorized"
**Solución**: Asegúrate que estés usando token JWT válido

### Problema: "ContentType incorrecto"
**Solución**: Verifica que servidor esté sirviendo MIME type correcto

### Problema: Timeout
**Solución**: Aumenta timeout en CONFIG si archivo es muy grande

### Problema: Caracteres rotos
**Solución**: Verifica encoding UTF-8 en generadores

---

## 📈 Criterios de Éxito

- ✅ 100% de endpoints funcionales
- ✅ Descargas sin errores
- ✅ Archivos válidos y contenido correcto
- ✅ Compatible con navegadores principales
- ✅ Responde en < 2 segundos
- ✅ Rate limiting funciona
- ✅ Caracteres especiales correctos
- ✅ Documentación completa

---

## 📝 Próximos Pasos

1. ✅ Crear scripts de testing → HECHO
2. [ ] Ejecutar testing automático
3. [ ] Hacer testing manual en navegadores
4. [ ] Documentar resultados
5. [ ] Crear matriz de compatibilidad
6. [ ] Escribir guía de troubleshooting
7. [ ] Preparar para producción

---

*Documento: PLAN_FASE3_OPCION1_E2E_TESTING.md*  
*Creado: 8 Enero 2026*
