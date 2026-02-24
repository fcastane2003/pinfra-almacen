# Corrección: Requisiciones en Reportes - Items y PDF Preview

## Problemas Reportados
1. **Items mostrando "0"** en la tabla de requisiciones en lugar del conteo real
2. **PDF preview no funciona** - solo descarga el archivo en lugar de mostrar preview en modal

## Análisis del Problema

### Problema 1: Items = 0
**Ubicación del error**: `static/js/reportes.js` línea 494
```javascript
// ANTES (incorrecto):
<td class="text-center">${r.total_items || r.items?.length || 0}</td>
```

**Causa raíz**: El endpoint backend `/api/requisiciones/requisiciones` no estaba devolviendo:
- `total_items`: Conteo de items/detalles
- `numero_requisicion`: Número de la requisición
- `fecha_solicitud`: Fecha en formato requerido
- `solicitante`: Nombre del solicitante

El backend solo devolvía: `id`, `folio`, `estado`, `fecha`, `usuario`, `usuario_id`, `total`

### Problema 2: PDF Preview - Solo Descarga
**Ubicación del error**: `static/js/reportes.js` línea 847-866
```javascript
// ANTES (problemas):
const url = `/api/requisiciones/requisiciones/${requisicionId}/exportar-pdf?token=${token}`;
document.getElementById('contenidoEvidencia').innerHTML = `
    <iframe src="${url}" style="width: 100%; height: 70vh; border: none;"></iframe>
`;
```

**Causas identificadas**:
1. Token en parámetro URL no siempre funciona en iframes
2. Navegadores modernos fuerzan descarga de PDFs en iframes
3. iframe no es ideal para PDFs - mejor usar objeto `<object>` tag
4. El PDF se descargaba porque el navegador detectaba el MIME type

## Soluciones Implementadas

### Fix 1: Backend - Enriquecer datos de requisiciones
**Archivo**: `src/routes/requisiciones.py` (líneas 197-219)

```python
item = {
    "id": r.id,
    "folio": r.numero,
    "numero_requisicion": r.numero,  # ← NUEVO
    "estado": r.estado,
    "fecha": (
        r.fecha_solicitud.strftime("%d/%m/%Y") if r.fecha_solicitud else ""
    ),
    "fecha_solicitud": (  # ← NUEVO
        r.fecha_solicitud.strftime("%d/%m/%Y") if r.fecha_solicitud else ""
    ),
    "usuario": usuario_nombre,
    "solicitante": usuario_nombre,  # ← NUEVO
    "usuario_id": r.solicitante_id,
    "total": total_req,
    "total_items": len(r.detalles),  # ← NUEVO - Conteo de items
}

if incluir_detalles:
    item["detalles"] = detalles_req
    item["items"] = detalles_req  # ← NUEVO
```

**Cambios**:
- ✅ Agregado `numero_requisicion` (copia de folio para compatibilidad)
- ✅ Agregado `fecha_solicitud` (copia de fecha para compatibilidad)
- ✅ Agregado `solicitante` (copia de usuario para compatibilidad)
- ✅ Agregado `total_items` (conteo real de detalles/items)
- ✅ Agregado `items` cuando se incluyen detalles

### Fix 2: Frontend - Tabla de requisiciones
**Archivo**: `static/js/reportes.js` (líneas 483-501)

```javascript
// ANTES:
<td class="text-center">${r.total_items || r.items?.length || 0}</td>

// DESPUÉS:
<td class="text-center">${r.total_items || 0}</td>
```

Ahora accede directamente a `r.total_items` que viene del backend.

**Cambios en mapeo de campos**:
```javascript
// Mapeo flexible para soportar ambas fuentes (backend anterior/nuevo):
- Número requisición: `${r.numero_requisicion || r.folio || 'REQ-' + r.id}`
- Fecha: `${r.fecha_solicitud || r.fecha || 'N/A'}`
- Solicitante: `${r.solicitante || r.usuario || 'N/A'}`
- Items: `${r.total_items || 0}` (ahora confiable)
```

### Fix 3: Función PDF Preview
**Archivo**: `static/js/reportes.js` (líneas 847-878)

```javascript
// ANTES - Problemas con iframe:
const url = `/api/requisiciones/requisiciones/${requisicionId}/exportar-pdf?token=${token}`;
document.getElementById('contenidoEvidencia').innerHTML = `
    <iframe src="${url}" style="width: 100%; height: 70vh; border: none;"></iframe>
`;

// DESPUÉS - Usar fetch + blob + object tag:
async function verPDFRequisicion(requisicionId) {
    try {
        const token = localStorage.getItem('token');
        const url = `/api/requisiciones/requisiciones/${requisicionId}/exportar-pdf`;
        
        // Fetch con token en header (más confiable que parámetro URL)
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) {
            throw new Error('Error al cargar PDF');
        }
        
        // Convertir a blob
        const blob = await response.blob();
        const blobUrl = window.URL.createObjectURL(blob);
        
        document.getElementById('tituloEvidencia').textContent = `PDF Requisición #${requisicionId}`;
        document.getElementById('btnDescargarEvidencia').href = blobUrl;
        document.getElementById('btnDescargarEvidencia').download = `requisicion_${requisicionId}.pdf`;
        
        // Usar <object> tag en lugar de iframe para mejor compatibilidad
        document.getElementById('contenidoEvidencia').innerHTML = `
            <object data="${blobUrl}" type="application/pdf" style="width: 100%; height: 70vh;"></object>
        `;
        
        new bootstrap.Modal(document.getElementById('modalVerEvidencia')).show();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar PDF de requisición');
    }
}
```

**Mejoras implementadas**:
- ✅ Token pasado en header Authorization (más confiable)
- ✅ Blob conversion previene descarga automática del navegador
- ✅ ObjectURL permite visualización sin CORS issues
- ✅ `<object>` tag mejor que `<iframe>` para PDFs
- ✅ Botón de descarga vinculado al mismo blob

## Archivos Modificados

| Archivo | Líneas | Cambios |
|---------|--------|---------|
| `src/routes/requisiciones.py` | 197-225 | +5 campos nuevos en respuesta API |
| `static/js/reportes.js` | 483-501 | Actualizar mapeo de campos |
| `static/js/reportes.js` | 847-878 | Reescribir función verPDFRequisicion |

## Testing Manual

Para verificar los cambios:

### 1. Items Count
1. Abrir módulo "Reportes"
2. Seleccionar tipo "Requisiciones" en dropdown
3. Aplicar filtros
4. **Esperado**: Columna "Items" debe mostrar números reales (1, 2, 3...) en lugar de todos "0"
5. **Verificar**: Números coinciden con cantidad de detalles en cada requisición

### 2. PDF Preview
1. Ir a tabla de Requisiciones en Reportes
2. Hacer clic en botón PDF (icono rojo de archivo)
3. **Esperado**: Se abre modal con preview del PDF dentro
4. **No esperado**: No debe descargar automáticamente el archivo
5. **Botón descarga**: Debe estar disponible en header del modal para descarga manual

## Compatibilidad

- ✅ Backend mantiene compatibilidad: todos los campos anteriores siguen presentes
- ✅ Frontend usa fallbacks: `num_requisicion || folio || 'REQ-' + id`
- ✅ API acepta `?detalles=true` para incluir array completo si se necesita
- ✅ Token en header es más seguro que parámetro URL
- ✅ Object tag tiene mejor soporte que iframe para PDFs

## Notas Técnicas

1. **total_items**: Calculado como `len(r.detalles)` en backend - siempre sincronizado
2. **PDF Preview**: Usa Blob API + ObjectURL para evitar problemas CORS
3. **Modal**: Reutiliza estructura existente de `#modalVerEvidencia`
4. **Fallbacks**: Frontend soporta múltiples nombres de campos para robustez

## Estados Finales

| Funcionalidad | Antes | Después |
|--------------|-------|---------|
| Items count | 0 (siempre) | Número real ✅ |
| PDF preview | Solo descarga | Preview en modal ✅ |
| Token auth | Parámetro URL | Header Authorization ✅ |
| Display PDF | iframe | object tag ✅ |

