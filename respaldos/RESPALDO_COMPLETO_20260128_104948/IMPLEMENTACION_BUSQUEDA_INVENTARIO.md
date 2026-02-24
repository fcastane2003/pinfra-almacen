# 🔍 Implementación de Búsqueda Rápida en Módulo de Inventario

## 📋 Descripción General

Se ha implementado un sistema completo de búsqueda y filtrado rápido en el módulo de inventario que permite localizar productos de forma ágil sin necesidad de navegar por múltiples páginas.

---

## ✨ Características Implementadas

### 1. **Búsqueda por Nombre/SKU/Descripción**
   - Campo de texto que filtra en tiempo real
   - Busca en:
     - **Nombre del producto**
     - **SKU (código)**
     - **Descripción**
   - Búsqueda **case-insensitive** (mayúsculas/minúsculas)
   - Resultados instantáneos mientras escribes

### 2. **Filtro por Letra Inicial**
   - 27 botones (A-Z + Todos)
   - Filtra productos por letra inicial del nombre
   - Solo muestra productos que comienzan con esa letra
   - Selección visual clara (botón activo resaltado)
   - Botón "Todos" para resetear el filtro

### 3. **Búsqueda y Filtro Combinados**
   - Puedes usar búsqueda Y filtro de letra al mismo tiempo
   - Se aplican ambos filtros simultáneamente
   - Mantiene contexto entre navegación de páginas

### 4. **Botón Limpiar Búsqueda**
   - Limpia texto de búsqueda en un clic
   - Resetea filtro de letra
   - Regresa a página 1 con todos los productos

---

## 🔧 Cambios Técnicos Realizados

### **Backend (Flask)**

#### Archivo: `src/routes/inventario.py`

**Cambios en ruta `/api/inventario/productos`:**

```python
# Parámetros nuevos añadidos:
buscar = request.args.get("buscar", "").strip().lower()
filtro_letra = request.args.get("letra", "").strip().upper()

# Filtro por búsqueda (nombre, SKU o descripción)
if buscar:
    query = query.filter(
        db.or_(
            Producto.nombre.ilike(f"%{buscar}%"),
            Producto.sku.ilike(f"%{buscar}%"),
            Producto.descripcion.ilike(f"%{buscar}%")
        )
    )

# Filtro por letra inicial del nombre
if filtro_letra:
    query = query.filter(Producto.nombre.ilike(f"{filtro_letra}%"))

# Ordenar por SKU automáticamente
query = query.order_by(Producto.sku)
```

**Ventajas:**
- ✅ Búsqueda SQL eficiente (sin procesar en Python)
- ✅ Mantiene paginación correcta
- ✅ Caso insensible
- ✅ Búsqueda parcial (no requiere palabra exacta)

---

### **Frontend - API Client**

#### Archivo: `static/js/api-client.js`

**Método `Inventario.getProductos()` actualizado:**

```javascript
getProductos: async (page = 1, per_page = 10, buscar = "", letra = "") => {
    let url = `${API_BASE}/inventario/productos?page=${page}&per_page=${per_page}`;
    
    if (buscar) {
        url += `&buscar=${encodeURIComponent(buscar)}`;
    }
    if (letra) {
        url += `&letra=${encodeURIComponent(letra)}`;
    }
    
    const response = await fetch(url, {
        headers: getHeaders()
    });
    return response.json();
}
```

**Ventajas:**
- ✅ Parámetros opcionales
- ✅ URL encoding correcto
- ✅ Compatible con código existente

---

### **Frontend - HTML**

#### Archivo: `templates/modules/inventario.html`

**Nueva sección de controles añadida en card-header:**

```html
<!-- Controles de búsqueda -->
<div class="row g-2">
    <!-- Campo de búsqueda por nombre o SKU -->
    <div class="col-md-6">
        <div class="input-group">
            <span class="input-group-text"><i class="fas fa-search"></i></span>
            <input type="text" 
                   class="form-control" 
                   id="campoBusqueda" 
                   placeholder="Buscar por nombre, SKU o descripción...">
            <button class="btn btn-outline-secondary" 
                    type="button" 
                    id="btnLimpiarBusqueda">
                <i class="fas fa-times"></i>
            </button>
        </div>
    </div>

    <!-- Filtro por letra inicial -->
    <div class="col-md-6">
        <div class="d-flex align-items-center gap-2">
            <span>Filtrar por letra:</span>
            <div class="btn-group btn-group-sm flex-wrap" 
                 role="group" 
                 id="grupoLetras">
                <!-- Se llena dinámicamente con A-Z -->
            </div>
        </div>
    </div>
</div>
```

**Características visuales:**
- ✅ Responsive (se adapta a móvil)
- ✅ Ícono de búsqueda
- ✅ Botón limpiar integrado
- ✅ Botones de letra con Bootstrap

---

### **Frontend - JavaScript**

#### Archivo: `static/js/inventario.js`

**1. Variables globales nuevas:**

```javascript
let busquedaActual = "";
let letraActual = "";
```

**2. Función `cargarProductos()` mejorada:**

```javascript
async function cargarProductos(pagina = 1, buscar = "", letra = "") {
    try {
        const resultado = await Inventario.getProductos(pagina, porPagina, buscar, letra);
        // ... resto del código
        paginaActual = pagina;
    }
}
```

**3. Nueva función `configurarBusqueda()`:**

Implementa:
- ✅ Generación dinámica de botones A-Z
- ✅ Evento `input` en campo de búsqueda (búsqueda en tiempo real)
- ✅ Evento `click` en botones de letra
- ✅ Evento `click` en botón limpiar
- ✅ Estados visuales (clase `active`)

```javascript
function configurarBusqueda() {
    // Generar botones A-Z
    const grupoLetras = document.getElementById('grupoLetras');
    grupoLetras.innerHTML = '<button...>Todos</button>';
    for (let i = 65; i <= 90; i++) {
        const letra = String.fromCharCode(i);
        // crear botón...
    }

    // Evento búsqueda
    const campoBusqueda = document.getElementById('campoBusqueda');
    campoBusqueda.addEventListener('input', (e) => {
        busquedaActual = e.target.value.trim();
        paginaActual = 1;
        cargarProductos(paginaActual, busquedaActual, letraActual);
    });

    // Evento limpiar
    const btnLimpiar = document.getElementById('btnLimpiarBusqueda');
    btnLimpiar.addEventListener('click', () => {
        busquedaActual = "";
        letraActual = "";
        // resetear todo...
    });

    // Eventos letras
    document.querySelectorAll('.letra-filter').forEach(btn => {
        btn.addEventListener('click', () => {
            // actualizar letraActual...
            // cargar productos...
        });
    });
}
```

**4. Actualización de paginación:**

```javascript
function actualizarPaginacion(totalPages, paginaActual) {
    // Botones incluyen parámetros de búsqueda:
    onclick="cargarProductos(${paginaActual - 1}, '${busquedaActual}', '${letraActual}')"
}
```

**5. Todas las llamadas a `cargarProductos()` actualizadas:**

```javascript
// Antes:
cargarProductos(paginaActual)

// Ahora:
cargarProductos(paginaActual, busquedaActual, letraActual)
```

---

## 📊 Flujo de Funcionamiento

```
┌─────────────────────────────────────────────────────────────┐
│                  Usuario en Inventario                       │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
   Escribe en   Hace click en   Click en
   búsqueda     letra (A-Z)     "Limpiar"
        │             │             │
        └─────────────┼─────────────┘
                      │
                      ▼
            campoBusqueda.addEventListener()
            letra-filter.addEventListener()
            btnLimpiar.addEventListener()
                      │
                      ▼
          busquedaActual = "..."
          letraActual = "..."
          paginaActual = 1
                      │
                      ▼
        cargarProductos(paginaActual, buscar, letra)
                      │
                      ▼
        Inventario.getProductos(paginaActual, buscar, letra)
                      │
                      ▼ HTTP GET /api/inventario/productos
                      │  ?page=X&per_page=10
                      │  &buscar=...
                      │  &letra=...
                      │
                      ▼ Backend Flask
        query.filter(nombre.ilike('%' + buscar + '%'))
        query.filter(nombre.ilike(letra + '%'))
        query.paginate(page, per_page)
                      │
                      ▼
        JSON response con productos filtrados
                      │
                      ▼
        Renderizar tabla
        Actualizar paginación
        Mostrar resultados
```

---

## 🎯 Casos de Uso Prácticos

### **Caso 1: Buscar por nombre**
1. Usuario escribe "Bolsa" en el campo
2. Se muestran: "Bolsa Gde 40x48", "Bolsa Chica 24x24", etc.
3. Sin recargar, sin hacer click

### **Caso 2: Filtrar por letra inicial**
1. Usuario hace click en botón "B"
2. Se muestran solo productos que inician con "B"
3. Mantiene la búsqueda anterior si la hay

### **Caso 3: Búsqueda por SKU**
1. Usuario escribe "PROD-009"
2. Se encuentra el producto directamente
3. Funciona aunque el nombre sea diferente

### **Caso 4: Navegar resultados filtrados**
1. Usuario busca "Bolsa"
2. Hay 15 resultados, 10 por página
3. Hace click en página 2
4. Mantiene la búsqueda "Bolsa"
5. Muestra productos 11-15 que contienen "Bolsa"

### **Caso 5: Limpiar todo**
1. Usuario hace click en botón X (limpiar)
2. Se borra la búsqueda
3. Se resetea el filtro de letra
4. Regresa a página 1 con todos los productos

---

## 🚀 Ventajas de la Implementación

| Aspecto | Beneficio |
|---------|-----------|
| **Rendimiento** | Búsqueda SQL eficiente, no en Python |
| **Experiencia** | Búsqueda en tiempo real, sin esperas |
| **Flexibilidad** | Combina búsqueda + filtro letra |
| **Compatibilidad** | No rompe código existente |
| **Escalabilidad** | Funciona con miles de productos |
| **UX** | Interfaz limpia e intuitiva |
| **Móvil** | Responsive, botones tocables |

---

## ✅ Testing Recomendado

### **1. Búsqueda**
- [ ] Escribe "Bolsa" → debe mostrar productos con "Bolsa"
- [ ] Escribe "PROD-009" → debe encontrar por SKU
- [ ] Búsqueda case-insensitive → "BOLSA" = "bolsa"
- [ ] Borrar texto → vuelve a mostrar todos

### **2. Filtro por Letra**
- [ ] Click en "B" → solo productos con "B"
- [ ] Click en "A" → solo productos con "A"
- [ ] Click en "Todos" → todos los productos
- [ ] Botón activo se destaca

### **3. Combinado**
- [ ] Escribe "Bolsa" + Click "B" → solo "Bolsa*" que inicie con B
- [ ] Escribe "Chica" + Click "C" → solo productos "Chica*" que inicien con C

### **4. Paginación**
- [ ] Busca con > 10 resultados
- [ ] Navega entre páginas
- [ ] La búsqueda persiste entre páginas

### **5. Limpiar**
- [ ] Click botón X
- [ ] Búsqueda se borra
- [ ] Filtro letra se resetea
- [ ] Regresa a página 1

---

## 📝 Resumen de Archivos Modificados

| Archivo | Cambios |
|---------|---------|
| `src/routes/inventario.py` | +15 líneas: parámetros buscar/letra |
| `static/js/api-client.js` | +8 líneas: parámetros en URL |
| `templates/modules/inventario.html` | +35 líneas: controles búsqueda |
| `static/js/inventario.js` | +130 líneas: función búsqueda + eventos |
| **Total** | **~188 líneas** de código nuevo |

---

## 🎉 Conclusión

Se ha implementado un sistema completo de búsqueda rápida que permite a los usuarios localizar productos de forma eficiente sin necesidad de navegar por múltiples páginas de paginación. La solución es escalable, mantiene la compatibilidad con código existente, y proporciona una experiencia de usuario mejorada.
