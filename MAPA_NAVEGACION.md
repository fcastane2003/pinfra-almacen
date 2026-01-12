# 🗺️ MAPA DE NAVEGACIÓN - ALMACÉN PINFRA

## Estructura General del Prototipo

```
┌─────────────────────────────────────────────────────────────────┐
│  HEADER (Azul Navy #003366)                                     │
│  P  Almacén PINFRA              Juan García - Gerente  [Avatar] │
└─────────────────────────────────────────────────────────────────┘
┌──────────────────┬─────────────────────────────────────────────┐
│   SIDEBAR        │                                             │
│ (Azul Navy)      │        CONTENIDO PRINCIPAL                  │
│                  │                                             │
│ 📊 Dashboard ──→ │  Dashboard                                  │
│ 📦 Inventario    │  ├─ 4 Tarjetas de Estadísticas             │
│ 📋 Requisiciones │  └─ Últimas Requisiciones (tabla)          │
│ 🛒 Compras       │                                             │
│ 👥 Usuarios      │  Inventario                                │
│ 📈 Reportes      │  ├─ Búsqueda en Tiempo Real               │
│                  │  ├─ Tabla de Productos                    │
│                  │  └─ Botones: Crear, Editar, Eliminar      │
│                  │                                             │
│                  │  Requisiciones                             │
│                  │  ├─ Búsqueda y Filtros                    │
│                  │  ├─ Tabla con Estados (badges)            │
│                  │  └─ Botones de Acción                     │
│                  │                                             │
│                  │  Compras                                   │
│                  │  ├─ Órdenes de Compra                     │
│                  │  ├─ Filtrado por Estado                   │
│                  │  └─ Montos y Proveedores                  │
│                  │                                             │
│                  │  Usuarios                                  │
│                  │  ├─ Registro de Usuarios                  │
│                  │  ├─ Roles y Departamentos                 │
│                  │  └─ Gestión de Acceso                     │
│                  │                                             │
│                  │  Reportes                                  │
│                  │  ├─ Cards de Reportes                     │
│                  │  └─ Opciones de Exportación               │
│                  │                                             │
└──────────────────┴─────────────────────────────────────────────┘
```

---

## 🎯 Flujo de Navegación Detallado

### OPCIÓN 1: EXPLORACIÓN DEL DASHBOARD

```
┌─────────────────────────────────────────┐
│ DASHBOARD (Entrada Principal)           │
├─────────────────────────────────────────┤
│                                         │
│  📊 Estadísticas Principales:           │
│  ├─ 📦 1,245 Productos en Stock        │
│  ├─ ⚠️  47 Stock Bajo                   │
│  ├─ 📋 12 Requisiciones Pendientes     │
│  └─ 🚨 8 Sin Stock                      │
│                                         │
│  📈 Últimas Requisiciones:              │
│  ├─ #REQ-2026-001 [Completada]  ✅    │
│  ├─ #REQ-2026-002 [Pendiente]   ⚠️    │
│  └─ #REQ-2026-003 [Aprobada]    ℹ️    │
│                                         │
└─────────────────────────────────────────┘
```

### OPCIÓN 2: GESTIÓN DE INVENTARIO

```
┌──────────────────────────────────────────────┐
│ INVENTARIO                                   │
├──────────────────────────────────────────────┤
│                                              │
│ [Buscar...]  [Filtrar por Categoría] [⬇️]  │
│                                              │
│ ┌────────────────────────────────────────┐ │
│ │ SKU      │ Nombre    │ Stock │ Acciones│ │
│ ├────────────────────────────────────────┤ │
│ │PROD-001  │ Tornillo  │ 450   │ ✏️ 🗑️  │ │
│ │PROD-002  │ Tuerca    │ 85    │ ✏️ 🗑️  │ │
│ │PROD-003  │ Cable     │ 0     │ ✏️ 🗑️  │ │
│ │PROD-004  │ Pintura   │ 23    │ ✏️ 🗑️  │ │
│ └────────────────────────────────────────┘ │
│                                              │
│ [+ Nuevo Producto]                          │
│                                              │
└──────────────────────────────────────────────┘
                     │
                     ↓
            ┌──────────────────────┐
            │ MODAL: Nuevo Producto│
            ├──────────────────────┤
            │ SKU: [_________]     │
            │ Nombre: [_________]  │
            │ Categoría: [▼]       │
            │ Stock Actual: [___]  │
            │ Stock Mínimo: [___]  │
            │ Costo: [_________]   │
            │                      │
            │ [Cancelar] [Guardar] │
            └──────────────────────┘
```

### OPCIÓN 3: REQUISICIONES

```
┌───────────────────────────────────────────────┐
│ REQUISICIONES                                 │
├───────────────────────────────────────────────┤
│                                               │
│ [Buscar...]  [Estado: ▼] [Filtrar]          │
│                                               │
│ ┌─────────────────────────────────────────┐  │
│ │ Número      │ Solicitante │ Estado    │ │  │
│ ├─────────────────────────────────────────┤  │
│ │#REQ-001     │ Carlos M.   │ ✅ Complet│ │  │
│ │#REQ-002     │ María G.    │ ⚠️ Pendient│ │  │
│ │#REQ-003     │ Juan L.     │ ℹ️ Aprobada│ │  │
│ └─────────────────────────────────────────┘  │
│                                               │
│ [+ Nueva Requisición]                         │
│                                               │
└───────────────────────────────────────────────┘
```

### OPCIÓN 4: COMPRAS

```
┌────────────────────────────────────────────────┐
│ COMPRAS - ÓRDENES DE COMPRA                    │
├────────────────────────────────────────────────┤
│                                                │
│ [Buscar...] [Estado: ▼] [Filtrar]            │
│                                                │
│ ┌──────────────────────────────────────────┐  │
│ │ OC         │ Proveedor      │ Estado   │  │  │
│ ├──────────────────────────────────────────┤  │
│ │#OC-0045    │ Distribuidora   │ ✅ Complet│  │
│ │#OC-0046    │ Proveedora      │ ⚠️ Pendient│  │
│ │#OC-0044    │ Ferretería      │ 🔵 Borrador│  │
│ └──────────────────────────────────────────┘  │
│                                                │
│ [+ Nueva Orden de Compra]                      │
│                                                │
└────────────────────────────────────────────────┘
```

### OPCIÓN 5: USUARIOS

```
┌──────────────────────────────────────────────┐
│ USUARIOS                                     │
├──────────────────────────────────────────────┤
│                                              │
│ [Buscar...] [Rol: ▼] [Filtrar]             │
│                                              │
│ ┌────────────────────────────────────────┐  │
│ │ Nombre    │ Rol         │ Departamento│  │
│ ├────────────────────────────────────────┤  │
│ │ Juan G.   │ 🔒 Admin    │ Dirección  │  │
│ │ Carlos M. │ 📊 Gerente  │ Producción │  │
│ │ María G.  │ 📦 Almacen. │ Almacén    │  │
│ │ Juan L.   │ 🔒 Admin    │ TI         │  │
│ └────────────────────────────────────────┘  │
│                                              │
│ [+ Nuevo Usuario]                            │
│                                              │
└──────────────────────────────────────────────┘
```

### OPCIÓN 6: REPORTES

```
┌─────────────────────────────────────────┐
│ REPORTES Y ANÁLISIS                     │
├─────────────────────────────────────────┤
│                                         │
│ ┌─────────────┐ ┌─────────────┐       │
│ │ 📊          │ │ 📈          │       │
│ │ Movimientos │ │ Requisic.   │       │
│ │ de Stock    │ │             │       │
│ └─────────────┘ └─────────────┘       │
│                                         │
│ ┌─────────────┐ ┌─────────────┐       │
│ │ 💰          │ │ 📋          │       │
│ │ Compras     │ │ Inventario  │       │
│ │             │ │ Final       │       │
│ └─────────────┘ └─────────────┘       │
│                                         │
│ [📄 PDF] [📊 Excel] [📧 Email]        │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🎨 MAPEO DE COLORES Y ESTADOS

### Tabla de Estados y Sus Colores

```
┌─────────────────┬──────────────┬─────────────┐
│ Estado          │ Color        │ Badge       │
├─────────────────┼──────────────┼─────────────┤
│ Completado/OK   │ Verde #27ae60│ ✅          │
│ Pendiente       │ Amarillo     │ ⚠️          │
│ Error/Sin Stock │ Rojo         │ 🚨          │
│ Información     │ Azul         │ ℹ️          │
│ Aprobado        │ Azul Claro   │ 🔵          │
│ Borrador        │ Gris         │ ◯           │
└─────────────────┴──────────────┴─────────────┘
```

### Elementos Visuales

```
Botones Primarios (Azul Navy #003366):
┌──────────────────┐
│ Crear/Guardar    │  ← Para acciones principales
└──────────────────┘

Botones Success (Verde #27ae60):
┌──────────────────┐
│ Aprobar/Enviar   │  ← Para confirmaciones
└──────────────────┘

Botones Warning (Amarillo #f39c12):
┌──────────────────┐
│ Editar/Atención  │  ← Para cambios menores
└──────────────────┘

Botones Danger (Rojo #dc3545):
┌──────────────────┐
│ Eliminar/Rechazo │  ← Para acciones críticas
└──────────────────┘

Badges de Estado:
┌──────────────────┐
│ ✅ Completada    │  ← Verde (éxito)
└──────────────────┘
┌──────────────────┐
│ ⚠️ Pendiente     │  ← Amarillo (atención)
└──────────────────┘
┌──────────────────┐
│ 🚨 Sin Stock     │  ← Rojo (error/crítico)
└──────────────────┘
```

---

## 📊 EJEMPLO DE FLUJO COMPLETO

### Crear una Requisición (De inicio a fin)

```
1. Abre PROTOTIPO_ALMACEN_PINFRA.html en navegador
                    ↓
2. Haces clic en "📋 Requisiciones" en menú lateral
                    ↓
3. La página carga el módulo de Requisiciones
                    ↓
4. Ves tabla con requisiciones existentes
                    ↓
5. Haces clic en "+ Nueva Requisición"
                    ↓
6. Se abre Modal: "Nueva/Editar Requisición"
   ┌────────────────────────────────┐
   │ Número:      #REQ-2026-004     │  ← Auto-generado
   │ Solicitante: [______________]  │  ← Escribe tu nombre
   │ Departamento: [▼ Seleccionar] │  ← Elige departamento
   │ Descripción: [_____________]   │
   │ Fecha:       [2026-01-15]       │
   │ Observ.:     [_____________]    │
   │                                │
   │ [Cancelar]  [Crear Requisición]│
   └────────────────────────────────┘
                    ↓
7. Completas los campos
                    ↓
8. Haces clic en "Crear Requisición"
                    ↓
9. Modal se cierra
                    ↓
10. Aparece "✅ Requisición creada exitosamente!"
                    ↓
11. La nueva requisición aparece en la tabla (si refrescas)
```

---

## 🔄 FLUJOS DE INTERACCIÓN CLAVE

### BÚSQUEDA

```
Usuario escribe en barra de búsqueda
         ↓
JavaScript captura evento 'keyup'
         ↓
Compara texto con cada fila de tabla
         ↓
Muestra filas que coinciden
         ↓
Oculta filas que no coinciden
```

### MODAL

```
Usuario haz clic en "+ Nuevo"
         ↓
Modal recibe clase 'show'
         ↓
Modal se hace visible con animación
         ↓
Usuario completa formulario
         ↓
Usuario haz clic en Guardar/Crear
         ↓
Se ejecuta onclick (muestra alerta de éxito)
         ↓
Modal recibe comando closeModal()
         ↓
Modal pierde clase 'show'
         ↓
Modal se oculta con animación
```

### NAVEGACIÓN DE MÓDULOS

```
Usuario haz clic en "Inventario" en sidebar
         ↓
Se ejecuta addEventListener en .menu-link
         ↓
Todas las páginas se ocultan (class 'active' removida)
         ↓
Se agrega class 'active' a página #inventario
         ↓
CSS muestra solo esa página
         ↓
Menú se resalta en azul claro
         ↓
Transición suave (fadeIn animation)
```

---

## 📱 ADAPTABILIDAD POR TAMAÑO DE PANTALLA

### Escritorio (1920x1080)
```
┌─────────────────────────────────────────┐
│  Header: Completo con logo y usuario    │
├──────────────┬──────────────────────────┤
│  Sidebar:    │  Contenido: Ancho total │
│  280px       │                          │
│  (Fijo)      │                          │
└──────────────┴──────────────────────────┘
```

### Tablet (768x1024)
```
┌─────────────────────────────┐
│  Header: Adaptado           │
├──────────┬──────────────────┤
│ Sidebar: │ Contenido: Ancho │
│ 250px    │ variable         │
└──────────┴──────────────────┘
```

### Móvil (375x667)
```
┌──────────────┐
│ Header       │
├──────────────┤
│ Contenido:   │
│ Full width   │
│ (sin sidebar)│
└──────────────┘
```

---

## ✨ ELEMENTOS ESPECIALES

### Tarjetas de Estadísticas

```
┌────────────────────────┐
│  📦                    │
│  Productos en Stock    │
│  1,245                 │
│  ← Borde azul izq.     │
└────────────────────────┘
(Se repite 4 veces con iconos diferentes)
```

### Tabla Interactiva

```
┌──────────┬───────────┬────────┐
│ Encabeza │ Encabeza  │ Encab. │  ← Fondo azul navy
├──────────┼───────────┼────────┤
│ Dato 1   │ Dato 2    │ Dato 3 │
│ Dato 1   │ Dato 2    │ Dato 3 │  ← Se resalta al pasar mouse
│ Dato 1   │ Dato 2    │ Dato 3 │
└──────────┴───────────┴────────┘
```

### Formulario Modal

```
┌─────────────────────────────────┐
│ Título del Modal         [X]    │  ← X es clickeable
├─────────────────────────────────┤
│ Label:                          │
│ [Campo de entrada]              │
│                                 │
│ Label:                          │
│ [Selector ▼]                   │
│                                 │
├─────────────────────────────────┤
│              [Cancelar] [Guardar]│  ← Botones al pie
└─────────────────────────────────┘
```

---

## 🚀 RESUMEN DE NAVEGACIÓN

| Módulo | Función Principal | Datos de Ejemplo |
|--------|------------------|------------------|
| **Dashboard** | Visión general KPIs | 4 tarjetas + tabla |
| **Inventario** | Gestión de productos | 4 productos ejemplo |
| **Requisiciones** | Solicitudes internas | 3 requisiciones |
| **Compras** | Órdenes a proveedores | 3 órdenes |
| **Usuarios** | Gestión de acceso | 4 usuarios |
| **Reportes** | Análisis y exportación | 4 tipos reportes |

---

## 🎯 CONCLUSIÓN

Este mapa visual muestra:
- ✅ Estructura completa del prototipo
- ✅ Flujos de navegación
- ✅ Disposición de elementos
- ✅ Interacciones clave
- ✅ Mapeo de colores y estados
- ✅ Responsividad por dispositivo

**Todo lo que necesitas para entender y usar el prototipo!** 🎉
