═══════════════════════════════════════════════════════════════════════════════
                       📋 INSTRUCCIONES FASE 2
                    Sesión 2: Implementación Completa
═══════════════════════════════════════════════════════════════════════════════

FECHA PREVISTA: 7 de enero de 2026 (después de Fase 1)
DURACIÓN ESTIMADA: 4 horas
PRIORIDAD: Alta
ESTADO: Preparado

═══════════════════════════════════════════════════════════════════════════════
                    🎯 OBJETIVO DE FASE 2
═══════════════════════════════════════════════════════════════════════════════

Implementar completamente los 4 Tableros Ejecutivos con:
✓ Optimización de consultas SQL
✓ Paginación y filtros avanzados
✓ Tests pytest completos
✓ Documentación Swagger/OpenAPI
✓ Validación de rendimiento
✓ Preparación para producción

Resultado esperado: 4 endpoints 100% funcionales, testeados y documentados

═══════════════════════════════════════════════════════════════════════════════
                    📊 DESGLOSE DE TAREAS (4 HORAS)
═══════════════════════════════════════════════════════════════════════════════

TAREA 1: OPTIMIZACIÓN DE QUERIES (45 minutos)
──────────────────────────────────────────────────────────────────────────────

Descripción:
Optimizar todas las consultas a base de datos para mejor rendimiento

Subtareas:
  [ ] 1.1 Revisar calcular_valor_inventario()
      └─ Agregar prefetch_related para relaciones
      └─ Considerar índices en costo_promedio
      └─ Validar rendimiento con 1000+ productos

  [ ] 1.2 Revisar calcular_valor_costo_vendido()
      └─ Usar joins en lugar de iteraciones
      └─ Filtrar por estado específico en SQL
      └─ Usar aggregate functions (SUM, COUNT)

  [ ] 1.3 Revisar obtener_productos_bajo_stock()
      └─ Usar query filter eficiente
      └─ Calcular % en SQL si es posible
      └─ Ordenamiento en SQL

  [ ] 1.4 Revisar obtener_requisiciones_pendientes()
      └─ Usar count() en lugar de len()
      └─ Filtros SQL optimizados
      └─ Evitar N+1 queries

Resultado esperado:
  └─ Todas las funciones optimizadas
  └─ Queries < 200ms para 1000+ registros
  └─ No hay N+1 queries

═════════════════════════════════════════════════════════════════════════════════

TAREA 2: MEJORAS DE ENDPOINTS (90 minutos)
──────────────────────────────────────────────────────────────────────────────

2.1 AGREGAR PAGINACIÓN
  [ ] Parámetro: page (default 1)
  [ ] Parámetro: per_page (default 10, máx 100)
  [ ] Respuesta incluya:
      ├─ "pagina_actual": 1
      ├─ "items_por_pagina": 10
      ├─ "total_items": 150
      └─ "total_paginas": 15

2.2 AGREGAR FILTROS AVANZADOS
  [ ] Filtro por fecha inicio: fecha_inicio (formato ISO)
  [ ] Filtro por fecha fin: fecha_fin (formato ISO)
  [ ] Filtro por estado (en requisiciones): estado=PENDIENTE,COMPLETADA
  [ ] Filtro por prioridad (en requisiciones): prioridad=ALTA,URGENTE
  [ ] Validación de parámetros

2.3 AGREGAR ORDENAMIENTO
  [ ] Parámetro: sort_by (campo)
  [ ] Parámetro: order (asc/desc)
  [ ] Campos permitidos por endpoint:
      ├─ kpis: valor, rotacion, rentabilidad
      ├─ salud: estado, porcentaje
      ├─ financiero: gasto, proveedor
      └─ requisiciones: fecha, estado, prioridad

2.4 MEJORAR RESPUESTAS
  [ ] Agregar metadata de paginación
  [ ] Agregar información de filtros aplicados
  [ ] Agregar información de ordenamiento
  [ ] Agregar timestamps de respuesta

Resultado esperado:
  └─ 4 endpoints con paginación
  └─ 4 endpoints con filtros
  └─ 4 endpoints con ordenamiento
  └─ Respuestas enriquecidas

═════════════════════════════════════════════════════════════════════════════════

TAREA 3: TESTING PYTEST (60 minutos)
──────────────────────────────────────────────────────────────────────────────

Crear tests/test_tableros_ejecutivos.py

3.1 TESTS UNITARIOS
  [ ] Test obtener_fecha_inicio() con diferentes valores
  [ ] Test calcular_tasa_rotacion() sin productos
  [ ] Test calcular_valor_inventario() con NULL values
  [ ] Test calcular_valor_costo_vendido() sin requisiciones
  [ ] Test obtener_productos_bajo_stock() con límite
  [ ] Test obtener_requisiciones_pendientes() sin datos

3.2 TESTS DE INTEGRACIÓN
  [ ] Test GET /api/reportes/tableros/kpis-ejecutivo (sin params)
  [ ] Test GET /api/reportes/tableros/kpis-ejecutivo (con dias=60)
  [ ] Test GET /api/reportes/tableros/salud-operacional
  [ ] Test GET /api/reportes/tableros/financiero (diferentes periodos)
  [ ] Test GET /api/reportes/tableros/requisiciones

3.3 TESTS DE PARÁMETROS
  [ ] Test con parámetro dias inválido
  [ ] Test con page/per_page fuera de rango
  [ ] Test con formato de fecha incorrecto
  [ ] Test con estado no válido

3.4 TESTS DE RESPUESTAS
  [ ] Validar status code 200
  [ ] Validar estructura JSON
  [ ] Validar campos requeridos
  [ ] Validar tipos de datos
  [ ] Validar valores numéricos no negativos

Comando para ejecutar:
  pytest tests/test_tableros_ejecutivos.py -v --tb=short

Resultado esperado:
  └─ 40+ tests con 100% de cobertura
  └─ Todos los tests PASSED

═════════════════════════════════════════════════════════════════════════════════

TAREA 4: DOCUMENTACIÓN SWAGGER (45 minutos)
──────────────────────────────────────────────────────────────────────────────

Actualizar documentación OpenAPI/Swagger

4.1 DOCUMENTAR ENDPOINT: kpis-ejecutivo
  [ ] GET /api/reportes/tableros/kpis-ejecutivo
      ├─ Descripción: Obtiene KPIs ejecutivos...
      ├─ Parámetros:
      │  └─ dias (query, integer, optional, default=30)
      ├─ Respuesta 200:
      │  └─ application/json
      ├─ Respuesta 500:
      │  └─ Error interno
      └─ Ejemplo de request/response

4.2 DOCUMENTAR ENDPOINT: salud-operacional
  [ ] GET /api/reportes/tableros/salud-operacional
      └─ Misma estructura

4.3 DOCUMENTAR ENDPOINT: financiero
  [ ] GET /api/reportes/tableros/financiero
      └─ Misma estructura

4.4 DOCUMENTAR ENDPOINT: requisiciones
  [ ] GET /api/reportes/tableros/requisiciones
      └─ Misma estructura

4.5 DOCUMENTAR MODELOS
  [ ] Schema para respuesta KPIs
  [ ] Schema para respuesta Salud
  [ ] Schema para respuesta Financiero
  [ ] Schema para respuesta Requisiciones

Acceso a Swagger:
  http://localhost:5000/apidocs/

Resultado esperado:
  └─ 4 endpoints completamente documentados en Swagger
  └─ Ejemplos de request/response visibles
  └─ Modelos con definición de campos

═════════════════════════════════════════════════════════════════════════════════

TAREA 5: VALIDACIÓN DE RENDIMIENTO (30 minutos)
──────────────────────────────────────────────────────────────────────────────

5.1 PRUEBAS DE CARGA
  [ ] Endpoint kpis-ejecutivo: 100 requests/segundo
  [ ] Endpoint salud-operacional: 100 requests/segundo
  [ ] Endpoint financiero: 100 requests/segundo
  [ ] Endpoint requisiciones: 100 requests/segundo

5.2 PRUEBAS DE RESPUESTA
  [ ] Tiempo respuesta < 500ms (sin caché)
  [ ] Tiempo respuesta < 100ms (con caché)
  [ ] Uso de memoria < 50MB
  [ ] CPU usage < 30%

5.3 PRUEBAS DE ESCALABILIDAD
  [ ] Con 100k productos
  [ ] Con 50k requisiciones
  [ ] Con 1000 proveedores
  [ ] Respuestas < 1 segundo

Herramientas:
  └─ Apache ab
  └─ locust
  └─ pytest-benchmark

Resultado esperado:
  └─ Todos los endpoints < 500ms
  └─ Rate limiter funcionando correctamente
  └─ No hay memory leaks

═════════════════════════════════════════════════════════════════════════════════

TAREA 6: REVISIÓN FINAL (30 minutos)
──────────────────────────────────────────────────────────────────────────────

6.1 CHECKLIST DE CALIDAD
  [ ] Código revisado y limpio
  [ ] No hay warnings o errores
  [ ] Logging funciona correctamente
  [ ] Rate limiters activos
  [ ] Excepciones manejadas

6.2 INTEGRACIÓN
  [ ] Todos los endpoints registrados
  [ ] Blueprint integrado en app.py
  [ ] No hay conflictos con otros endpoints
  [ ] Base de datos accesible

6.3 DOCUMENTACIÓN
  [ ] Swagger actualizado
  [ ] README actualizado
  [ ] Cambios documentados
  [ ] Ejemplos de uso

6.4 BACKUP Y PREPARACIÓN
  [ ] Backup de código actual
  [ ] Backup de base de datos
  [ ] Scripts de rollback preparados

═════════════════════════════════════════════════════════════════════════════════

                        📈 PROGRESO ESPERADO
═════════════════════════════════════════════════════════════════════════════════

ANTES DE FASE 2:
  └─ 4 endpoints básicos funcionales
  └─ 8 funciones utilitarias
  └─ Rate limiters en todos los endpoints

DESPUÉS DE FASE 2:
  ✓ 4 endpoints completamente optimizados
  ✓ Paginación en todas las respuestas
  ✓ Filtros avanzados implementados
  ✓ 40+ tests pytest con 100% cobertura
  ✓ Documentación Swagger completa
  ✓ Validación de rendimiento (< 500ms)
  ✓ Listo para FASE 3 (Análisis Avanzados)

═════════════════════════════════════════════════════════════════════════════════

                        ⏱️  TIMELINE DETALLADO
═════════════════════════════════════════════════════════════════════════════════

Tiempo total: 4 horas

Tarea 1 (Optimización):      45 minutos
Tarea 2 (Mejoras):           90 minutos
Tarea 3 (Testing):           60 minutos
Tarea 4 (Documentación):     45 minutos
Tarea 5 (Rendimiento):       30 minutos
Tarea 6 (Revisión Final):    30 minutos
─────────────────────────────────────
TOTAL:                      300 minutos (5 horas)

BUFFER:                       1 hora
TIEMPO TOTAL CON BUFFER:      4 horas estimadas

═════════════════════════════════════════════════════════════════════════════════

                        🚀 SIGUIENTE PASO
═════════════════════════════════════════════════════════════════════════════════

Una vez FASE 2 está completada:

Seguir con FASE 3 (Sesión 3): Análisis Avanzados
  ├─ 4 nuevos endpoints de análisis
  ├─ 4 endpoints de reportes operacionales
  ├─ Mejoras transversales (filtros, exportación, caché)
  └─ 8 horas aproximadamente

═════════════════════════════════════════════════════════════════════════════════

                      📞 CONTACTO Y PREGUNTAS
═════════════════════════════════════════════════════════════════════════════════

En caso de dudas o problemas durante FASE 2:
  1. Consultar FASE1_RESUMEN_EJECUTIVO.md
  2. Consultar FASE1_CONTROL_CALIDAD.md
  3. Revisar código fuente: src/routes/tableros_ejecutivos.py
  4. Revisar tests existentes: tests/test_*.py

═════════════════════════════════════════════════════════════════════════════════

Estado: ✅ FASE 1 COMPLETADA Y VERIFICADA
Próximo: ⏳ FASE 2 (Listo para comenzar)

═══════════════════════════════════════════════════════════════════════════════
