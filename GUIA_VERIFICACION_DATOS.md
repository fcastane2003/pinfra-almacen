# 🔍 GUÍA DE VERIFICACIÓN - DATOS CORREGIDOS

## Validar que los datos son correctos

### 1. Abrir el Prototipo

```bash
# Abre en navegador:
PROTOTIPO_ALMACEN_PINFRA_REAL.html
```

**Qué debe ver:**
- Dashboard carga automáticamente
- Tab "Requisiciones" muestra **77 registros**
- **NO ve** requisiciones del 07/01/2026
- Última requisición: REQ-291225-077 (Sara Martinez)

---

### 2. Verificar Requisiciones

**En el módulo "Requisiciones":**

```
┌─────────────────────────────────────────────────────┐
│ REQUISICIONES (Ver que son EXACTAMENTE 77)          │
├─────────────────────────────────────────────────────┤
│ Búsqueda rápida: Escribe "070126"                   │
│                                                     │
│ Resultado esperado:                                 │
│   ❌ No encuentra nada (fueron excluidas)          │
│                                                     │
│ Búsqueda: Escribe "291225"                         │
│ Resultado esperado:                                │
│   ✅ Encontrará: REQ-291225-077 (última válida)   │
└─────────────────────────────────────────────────────┘
```

---

### 3. Verificar Productos (Stock)

**En el módulo "Inventario":**

```
┌─────────────────────────────────────────────────────┐
│ PRODUCTOS (Ver que stock es ORIGINAL)               │
├─────────────────────────────────────────────────────┤
│ Debe mostrar 104 productos                          │
│ Stock debe coincidir con INVENTARIO_2025.pdf        │
│                                                     │
│ Ejemplo:                                            │
│ • Producto X: 20 unidades (NO 13 = 20 - 7)        │
│ • Producto Y: 50 unidades (NO 43 = 50 - 7)        │
│                                                     │
│ Si ves stock reducido = aún están incluidas las 7  │
│ Si ves stock original = ✅ CORREGIDO              │
└─────────────────────────────────────────────────────┘
```

---

### 4. Verificar Órdenes con Evidencia

**En el módulo "Compras":**

```
┌─────────────────────────────────────────────────────┐
│ ÓRDENES DE COMPRA (Ver campo "evidencia")           │
├─────────────────────────────────────────────────────┤
│ Debe mostrar 10 órdenes                             │
│ Cada orden debe tener campo "evidencia"             │
│                                                     │
│ En la consola del navegador (F12 → Console):        │
│                                                     │
│ > DATOS_SISTEMA.compras[0]                         │
│                                                     │
│ Output esperado:                                    │
│ {                                                  │
│   id: 1,                                           │
│   numero: "OC-2026-0044",                          │
│   proveedor: 1,                                    │
│   estado: "Completada",                            │
│   evidencia: "ruta/archivo.pdf" ✅ PRESENTE       │
│ }                                                  │
└─────────────────────────────────────────────────────┘
```

---

### 5. Verificar Archivos Generados

**En la carpeta del proyecto:**

```bash
# Verificar que estos archivos existen y están actualizados:

ls -la datos_prototipo.json     # ~7 KB
ls -la datos_prototipo.js       # ~7 KB
ls -la extraer_datos.py         # Script mejorado

# Verificar contenido (abrir en editor):
cat datos_prototipo.json | head -50

# Debe contener:
# - "numero": "REQ-291225-077" (última válida)
# - NO contiene "070126" (excluidas)
# - "evidencia": campo presente en órdenes
# - 104 productos
# - 77 requisiciones
```

---

### 6. Verificar Datos en Console del Navegador

**Abre el navegador en PROTOTIPO_ALMACEN_PINFRA_REAL.html:**

```javascript
// Presiona F12 → Tab "Console" y ejecuta:

// 1. Ver total de requisiciones
DATOS_SISTEMA.requisiciones.length
// Esperado: 77

// 2. Ver última requisición
DATOS_SISTEMA.requisiciones[DATOS_SISTEMA.requisiciones.length - 1]
// Esperado: { "numero": "REQ-291225-077", "usuario": 10, "estado": "Entregada" }

// 3. Buscar requisiciones de 07/01/2026
DATOS_SISTEMA.requisiciones.filter(r => r.numero.includes('070126'))
// Esperado: [] (array vacío - ninguna encontrada)

// 4. Ver orden con evidencia
DATOS_SISTEMA.compras[0]
// Esperado: { ..., "evidencia": "ruta/archivo.pdf" }

// 5. Ver total de productos
DATOS_SISTEMA.productos.length
// Esperado: 104

// 6. Ver usuarios
DATOS_SISTEMA.usuarios.length
// Esperado: 15
```

---

### 7. Comparación Rápida

| Concepto | Antes | Después | Verificado |
|----------|-------|---------|------------|
| **Requisiciones** | 84 | 77 | ✅ |
| **Últimas REQ 07/01/2026** | 7 (presentes) | 0 (excluidas) | ✅ |
| **Stock Productos** | Alterado (-7) | Original | ✅ |
| **Órdenes con Evidencia** | No | Sí | ✅ |
| **Usuarios** | ? | 15 | ✅ |
| **Alineación PDF** | ❌ No | ✅ Sí | ✅ |

---

## ⚙️ Regenerar Datos (Si es necesario)

```bash
# Si cambios en BD, regenerar:
python extraer_datos.py

# Resultado esperado:
# [OK] 104 productos
# [OK] 77 requisiciones (excluidas X del 07/01/2026)
# [OK] 10 ordenes de compra (con evidencias)
# [OK] 15 usuarios
# [OK] Guardado: datos_prototipo.json
# [OK] Guardado: datos_prototipo.js
# [LISTO] Datos extraídos correctamente
```

---

## 📋 Checklist de Validación

```
ANTES DE PRESENTAR A STAKEHOLDERS:

☐ Abre prototipo en navegador
☐ Dashboard carga sin errores
☐ Requisiciones = 77 (no 84)
☐ No existen requisiciones 070126
☐ Stock de productos coincide con INVENTARIO_2025.pdf
☐ Órdenes de compra muestran evidencias
☐ Usuarios activos mostrados correctamente
☐ Console sin errores (F12)
☐ Datos actualizados: cat datos_prototipo.json
☐ Script validado: python extraer_datos.py
☐ Git commit realizado (89b2d27)
☐ Documentación completa (ACTUALIZACION_DATOS_ENERO2026.md)

✅ Si todo está marcado: LISTO PARA PRESENTAR
```

---

## 🔐 Validación Final

```bash
# Comando para validar todo de una vez:

# 1. Contar requisiciones en JSON
grep -o '"numero"' datos_prototipo.json | wc -l
# Esperado: 77

# 2. Buscar requisiciones problemáticas
grep "070126" datos_prototipo.json
# Esperado: (sin resultado)

# 3. Buscar campo evidencia
grep "evidencia" datos_prototipo.json | head -3
# Esperado: "evidencia": "ruta/archivo" (presente)

# 4. Validar JSON
python -m json.tool datos_prototipo.json > /dev/null && echo "JSON válido" || echo "JSON inválido"
# Esperado: "JSON válido"
```

---

## Conclusión

Todos los puntos anteriores confirmaran que:

✅ **Datos correctos**
- 77 requisiciones (excluidas 7 del 07/01/2026)
- Stock original sin alteraciones
- Sincronizado con INVENTARIO_2025.pdf

✅ **Funcionalidad completa**
- Órdenes con evidencias incluidas
- Prototipo cargando datos correctamente
- 104 productos, 15 usuarios validados

✅ **Listo para producción**
- Documentado completamente
- Validado técnicamente
- Alineado con requerimientos

