# 📦 PROTOTIPO INTERACTIVO - ALMACÉN PINFRA

## 🎯 Descripción General

He creado un **prototipo HTML/CSS/JavaScript completamente funcional** que simula la navegación y operaciones del sistema **Almacén PINFRA** sin necesidad de backend.

---

## 📂 Archivos Creados

### 1. **PROTOTIPO_ALMACEN_PINFRA.html** (50 KB)
Archivo principal - Abre directamente en el navegador.

**Características:**
- ✅ Menú lateral con 6 módulos
- ✅ Tablas interactivas con búsqueda
- ✅ Modales para crear/editar registros
- ✅ Datos de ejemplo realistas
- ✅ Diseño responsive
- ✅ Colores corporativos PINFRA (Azul Navy + Gold)
- ✅ Sin dependencias externas

### 2. **INSTRUCCIONES_PROTOTIPO.md** (10 KB)
Guía completa de uso con:
- Cómo abrir y navegar
- Descripción de cada módulo
- Funcionalidades demostrables
- Scenarios de presentación
- Notas técnicas

---

## 🎨 Módulos Incluidos

```
PROTOTIPO
├── 📊 DASHBOARD
│   ├── Estadísticas principales (productos, stock bajo, etc.)
│   └── Últimas requisiciones
│
├── 📦 INVENTARIO
│   ├── Tabla de productos (SKU, Nombre, Stock)
│   ├── Búsqueda en tiempo real
│   ├── Estados visuales (OK, Bajo, Sin Stock)
│   └── CRUD (Crear, Editar, Eliminar)
│
├── 📋 REQUISICIONES
│   ├── Tabla de solicitudes
│   ├── Filtrado por estado
│   ├── Crear nuevas requisiciones
│   └── Ver detalles
│
├── 🛒 COMPRAS
│   ├── Órdenes de compra
│   ├── Estados y montos
│   ├── Proveedores
│   └── Acciones por estado
│
├── 👥 USUARIOS
│   ├── Registro de usuarios
│   ├── Roles (Admin, Gerente, Almacenero)
│   ├── Departamentos
│   └── Crear/Editar/Desactivar
│
└── 📈 REPORTES
    ├── Movimientos de Stock
    ├── Requisiciones
    ├── Compras
    ├── Inventario Final
    └── Exportación (PDF, Excel, Email)
```

---

## 🚀 Cómo Usar

### **Opción 1: Doble clic**
```
Navega a: C:\Users\francisco.castaneda\almacen-pinfra
Doble clic en: PROTOTIPO_ALMACEN_PINFRA.html
```

### **Opción 2: Click derecho**
```
Click derecho en PROTOTIPO_ALMACEN_PINFRA.html
→ Abrir con → Chrome (o navegador que uses)
```

### **Opción 3: Desde VS Code**
```
Click derecho en PROTOTIPO_ALMACEN_PINFRA.html
→ Open with Live Server
```

---

## 🎯 Qué Puedes Hacer

### Navegación
- [x] Haz clic en el menú lateral para cambiar entre módulos
- [x] El menú se resalta indicando la sección actual

### Búsqueda
- [x] Digita en la barra de búsqueda
- [x] La tabla se filtra automáticamente

### Crear Registros
- [x] Haz clic en "+ Nuevo Producto/Requisición/Orden/Usuario"
- [x] Completa el formulario modal
- [x] Haz clic en "Guardar"

### Editar Registros
- [x] Haz clic en "Editar" en la fila de la tabla
- [x] Se abre el modal con los datos

### Ver Detalles
- [x] Haz clic en "Ver" para abrir el detalle en modal

### Cerrar Modales
- [x] Haz clic en la X roja
- [x] O haz clic en "Cancelar"
- [x] O haz clic fuera del modal

---

## 🎨 Diseño Visual

**Paleta PINFRA:**
```
Azul Navy:     #003366 (Encabezado, Sidebar, Títulos)
Azul Claro:    #0066CC (Botones principales)
Dorado:        #d4a574 (Detalles, Logo)
Verde:         #27ae60 (Estado OK, Completado)
Amarillo:      #f39c12 (Estado Pendiente, Bajo)
Rojo:          #dc3545 (Estado Error, Sin Stock)
Gris:          #95a5a6 (Secundarios)
```

---

## 📱 Funciona En

- ✅ **Escritorio** (1920x1080, 1366x768, etc.)
- ✅ **Tablet** (iPad, Android tablets)
- ✅ **Móvil** (iPhones, Androids)
- ✅ **Todos los navegadores** (Chrome, Firefox, Safari, Edge)

---

## 💾 Datos de Ejemplo

### **Productos:**
| SKU | Nombre | Stock | Estado |
|-----|--------|-------|--------|
| PROD-001 | Tornillo Acero M10 | 450 | ✅ OK |
| PROD-002 | Tuerca Acero M10 | 85 | ⚠️ Bajo |
| PROD-003 | Cable Eléctrico 2.5mm | 0 | 🚨 Sin Stock |
| PROD-004 | Pintura Industrial 20L | 23 | ✅ OK |

### **Requisiciones:**
- #REQ-2026-001: Carlos Mendoza (Completada)
- #REQ-2026-002: María García (Pendiente)
- #REQ-2026-003: Juan López (Aprobada)

### **Órdenes de Compra:**
- #OC-2026-0045: $5,250 (Completada)
- #OC-2026-0046: $8,750 (Pendiente)
- #OC-2026-0044: $3,125 (Borrador)

### **Usuarios:**
- Juan García (Administrador)
- Carlos Mendoza (Gerente)
- María García (Almacenero)
- Juan López (Administrador)

---

## 🎓 Scenarios de Demostración

### **Scenario 1: Overview General (5 min)**
1. Abre el prototipo
2. Muestra Dashboard (KPIs)
3. Navega rápido por cada módulo
4. Explica el propósito de cada uno

### **Scenario 2: Crear una Requisición (10 min)**
1. Ve a Requisiciones
2. Haz clic en "+ Nueva Requisición"
3. Completa el formulario
4. Haz clic en "Crear Requisición"
5. Muestra que aparece en la tabla

### **Scenario 3: Gestionar Inventario (8 min)**
1. Ve a Inventario
2. Busca "Cable" (filtra en tiempo real)
3. Muestra filtros por estado
4. Edita un producto
5. Explica SKU, Stock, Categorías

### **Scenario 4: Órdenes de Compra (8 min)**
1. Ve a Compras
2. Muestra diferentes estados (Borrador, Pendiente, Completada)
3. Crea una nueva orden
4. Explica proveedores y montos

### **Scenario 5: Usuarios y Permisos (5 min)**
1. Ve a Usuarios
2. Muestra roles y departamentos
3. Crea un nuevo usuario
4. Explica niveles de acceso

### **Scenario 6: Reportes y Analytics (5 min)**
1. Ve a Reportes
2. Muestra tipos de reportes
3. Explica opciones de exportación (PDF, Excel)
4. Destaca la importancia del análisis de datos

---

## 🔧 Características Técnicas

**Tecnologías:**
- HTML5
- CSS3 (Grid, Flexbox, Gradientes, Animaciones)
- JavaScript Vanilla (Sin librerías)

**Tamaño:**
- Archivo único: 50 KB
- No requiere descargas adicionales

**Rendimiento:**
- Carga instantánea
- Sin lag en búsquedas
- Animaciones suaves

**Compatibilidad:**
- No requiere servidor
- No requiere base de datos
- Funciona 100% offline
- Funciona en cualquier navegador moderno

---

## ✨ Elementos Interactivos

### **Botones**
- 🟦 **Primarios** (Azul): Acciones principales
- 🟩 **Success** (Verde): Aprobar, Enviar
- 🟨 **Warning** (Amarillo): Editar, Atención
- 🟥 **Danger** (Rojo): Eliminar, Rechazar

### **Badges**
- ✅ Verde: Completado, OK, Activo
- ⚠️ Amarillo: Pendiente, Bajo
- 🚨 Rojo: Error, Sin Stock, Cancelado
- ℹ️ Azul: Info, Roles

### **Formularios**
- Campos validados visualmente
- Placeholders descriptivos
- Estados focus mejorados
- Modales suavemente animados

---

## 📝 Casos de Uso

### **Presentaciones**
→ Muestra cómo se verá el sistema terminado

### **Capacitación**
→ Enseña a usuarios cómo navegar y usar el sistema

### **Análisis de Requisitos**
→ Valida si el diseño cubre necesidades

### **Prototipos Funcionales**
→ Demuestra flujos antes de codificar

### **Vendido a Clientes**
→ Cierra acuerdos mostrando la interfaz

---

## 🎉 Resumen

Este prototipo es una **demostración completa e interactiva** que muestra:

✅ **Navegación intuitiva** - Menú lateral con 6 módulos  
✅ **Funcionalidades clave** - CRUD, búsqueda, filtrados  
✅ **Interfaz profesional** - Diseño corporativo PINFRA  
✅ **Datos realistas** - Ejemplos próximos a la realidad  
✅ **Interactividad total** - Modales, tablas dinámicas  
✅ **Responsivo** - Funciona en cualquier dispositivo  
✅ **Sin dependencias** - Solo HTML, CSS y JS  

---

## 🚀 Próximos Pasos

El prototipo puede expandirse con:
- Gráficos de estadísticas (Chart.js)
- Validación de formularios mejorada
- Animaciones adicionales
- Tema oscuro/claro
- Más módulos especializados
- Simulación de API calls

---

## 📞 Preguntas Frecuentes

**P: ¿Necesito servidor?**
R: No, abre directamente en el navegador.

**P: ¿Se guardan los datos?**
R: No, es un prototipo. Se resetean al refrescar.

**P: ¿Puedo editarlo?**
R: Sí, es HTML simple. Edítalo con cualquier editor.

**P: ¿Funciona offline?**
R: Sí, 100% offline. Sin conexión a internet.

**P: ¿En móvil funciona?**
R: Sí, es responsive. Abre en navegador del móvil.

---

## 🎯 Conclusión

Ahora tienes una **herramienta visual profesional** para demostrar, presentar y explicar qué hace el sistema **Almacén PINFRA**, cómo funciona y para qué sirve.

**¡Listo para presentar!** 🎉

---

**Ubicación:** 
```
C:\Users\francisco.castaneda\almacen-pinfra\PROTOTIPO_ALMACEN_PINFRA.html
C:\Users\francisco.castaneda\almacen-pinfra\INSTRUCCIONES_PROTOTIPO.md
```

**Comandos útiles:**
```bash
# Ver ambos archivos en explorador
start "C:\Users\francisco.castaneda\almacen-pinfra"

# Abrir prototipo directamente
start "C:\Users\francisco.castaneda\almacen-pinfra\PROTOTIPO_ALMACEN_PINFRA.html"
```
