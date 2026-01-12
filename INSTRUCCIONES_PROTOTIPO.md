# 🎯 Prototipo Interactivo - Almacén PINFRA

## ¿Qué es?
Un prototipo **HTML/CSS/JavaScript** que simula la navegación completa del sistema **Almacén PINFRA**, sin necesidad de backend. Es una demostración interactiva que muestra la funcionalidad, diseño y flujos del sistema.

---

## 📁 Archivo Principal
**`PROTOTIPO_ALMACEN_PINFRA.html`**

Abre este archivo en cualquier navegador web (Chrome, Firefox, Safari, Edge, etc.)

### Características:
- ✅ Menú lateral navegable
- ✅ 6 módulos funcionales con datos de ejemplo
- ✅ Tablas interactivas con búsqueda
- ✅ Modales (ventanas emergentes) para formularios
- ✅ Diseño responsivo (funciona en móvil y escritorio)
- ✅ Estilos según marca corporativa PINFRA
- ✅ Sin dependencias externas (HTML + CSS + JavaScript puros)

---

## 🎨 Módulos Disponibles

### 1️⃣ **Dashboard**
**¿Qué muestra?**
- Estadísticas principales del inventario
  - Total de productos en stock
  - Productos con stock bajo
  - Requisiciones pendientes
  - Productos sin stock
- Últimas requisiciones creadas

**¿Para qué?**
Visualización rápida del estado general del almacén

---

### 2️⃣ **Inventario**
**¿Qué muestra?**
- Tabla de todos los productos
- Información por producto:
  - SKU (código único)
  - Nombre del producto
  - Categoría
  - Stock actual vs. Mínimo
  - Estado de stock (OK, Bajo, Sin Stock)
- Botones para Editar y Eliminar

**¿Para qué?**
Gestionar productos del almacén, actualizar cantidades, crear nuevos productos

**Acciones:**
- Buscar productos por nombre o SKU
- Crear nuevo producto (botón "+ Nuevo Producto")
- Editar producto existente
- Eliminar producto

---

### 3️⃣ **Requisiciones**
**¿Qué muestra?**
- Tabla de solicitudes de requisiciones
- Información por requisición:
  - Número único (#REQ-2026-001)
  - Solicitante
  - Departamento (Producción, Mantenimiento, etc.)
  - Fecha de solicitud
  - Cantidad de ítems
  - Estado (Completada, Pendiente, Aprobada, Rechazada)

**¿Para qué?**
Controlar solicitudes de productos de diferentes departamentos

**Acciones:**
- Crear nueva requisición
- Ver detalle de requisición
- Filtrar por estado
- Imprimir requisición

---

### 4️⃣ **Compras**
**¿Qué muestra?**
- Tabla de órdenes de compra
- Información por orden:
  - Número de OC (#OC-2026-0045)
  - Nombre del proveedor
  - Fecha de orden
  - Monto total
  - Estado (Borrador, Pendiente, Completada, Anulada)

**¿Para qué?**
Gestionar órdenes de compra a proveedores para reabastecer el almacén

**Acciones:**
- Crear nueva orden de compra
- Ver detalle de orden
- Editar orden (si está en borrador)
- Marcar como recibida
- Enviar a proveedor

---

### 5️⃣ **Usuarios**
**¿Qué muestra?**
- Tabla de usuarios del sistema
- Información por usuario:
  - Nombre completo
  - Email corporativo
  - Rol (Administrador, Gerente, Almacenero)
  - Departamento
  - Estado (Activo/Inactivo)

**¿Para qué?**
Administrar acceso al sistema, definir roles y permisos

**Acciones:**
- Crear nuevo usuario
- Editar usuario
- Desactivar usuario
- Filtrar por rol

---

### 6️⃣ **Reportes**
**¿Qué muestra?**
- Cards con reportes disponibles:
  - 📊 Movimientos de Stock
  - 📈 Requisiciones
  - 💰 Compras
  - 📋 Inventario Final
- Opciones de exportación:
  - Descargar en PDF
  - Descargar en Excel
  - Enviar por Email

**¿Para qué?**
Obtener información consolidada y analítica del sistema

---

## 🖱️ Cómo Usar el Prototipo

### Paso 1: Abrir el archivo
```bash
# Opción 1: Doble clic en PROTOTIPO_ALMACEN_PINFRA.html
# Opción 2: Click derecho → Abrir con → Navegador web
# Opción 3: Copiar ruta en barra de direcciones del navegador
```

### Paso 2: Navegar entre módulos
- Haz clic en el menú lateral izquierdo
- Se mostrará el módulo seleccionado
- El menú actual se resalta en azul

### Paso 3: Interactuar con elementos

#### Para crear un nuevo registro:
1. Haz clic en el botón "+ Nuevo..." (Producto, Requisición, etc.)
2. Se abrirá un modal (ventana emergente)
3. Completa los campos del formulario
4. Haz clic en "Guardar"

#### Para buscar:
1. Escribe en la barra de búsqueda
2. La tabla se filtra automáticamente mientras escribes

#### Para filtrar:
1. Selecciona una opción del combo (Por ejemplo: Estado)
2. Haz clic en "Filtrar"

#### Para ver detalles:
1. Haz clic en el botón "Ver" de una fila
2. Se abrirá el modal con los datos

#### Para cerrar un modal:
- Haz clic en la X roja en la esquina superior derecha
- O haz clic en "Cancelar"
- O haz clic fuera del modal

---

## 🎨 Diseño y Colores

El prototipo respeta la **marca corporativa PINFRA**:

| Color | Código | Uso |
|-------|--------|-----|
| Azul Navy | #003366 | Encabezado, barra lateral, títulos |
| Azul Claro | #0066CC | Botones primarios, enlaces |
| Verde | #27ae60 | Estados "Completado", "OK", "Activo" |
| Amarillo | #f39c12 | Estados "Pendiente", "Stock Bajo" |
| Rojo | #dc3545 | Estados "Error", "Sin Stock", "Cancelado" |
| Dorado | #d4a574 | Detalles decorativos, logo |

---

## 📱 Responsive Design

El prototipo se adapta a diferentes tamaños de pantalla:
- **Escritorio**: Menú lateral + contenido principal
- **Tablet**: Menú adaptado
- **Móvil**: Interfaz simplificada

---

## 🔍 Elementos Interactivos

### Botones
- **Primarios** (Azul): Acciones principales (Guardar, Crear)
- **Success** (Verde): Aprobar, Enviar
- **Warning** (Amarillo): Editar, Atención
- **Danger** (Rojo): Eliminar, Cancelar
- **Secondary** (Gris): Cancelar, Buscar

### Tablas
- Buscan/filtran datos en tiempo real
- Filas resaltadas al pasar el mouse
- Badges de colores para estados

### Modales
- Formularios para crear/editar registros
- Validación visual (campos marcados)
- Botones de acción en footer

### Badges
- Verde: Completado, Activo, OK
- Amarillo: Pendiente, Bajo
- Rojo: Sin Stock, Cancelado, Error
- Azul: Info, Roles

---

## 💾 Datos de Ejemplo

El prototipo incluye datos realistas de ejemplo:

### Productos:
- PROD-001: Tornillo Acero M10 (450 unidades)
- PROD-002: Tuerca Acero M10 (85 unidades)
- PROD-003: Cable Eléctrico 2.5mm (0 unidades)
- PROD-004: Pintura Industrial 20L (23 unidades)

### Requisiciones:
- #REQ-2026-001 a #REQ-2026-003
- De diferentes departamentos
- Con diferentes estados

### Órdenes de Compra:
- #OC-2026-0044 a #OC-2026-0046
- Diferentes proveedores
- Montos variados

### Usuarios:
- Juan García (Administrador)
- Carlos Mendoza (Gerente)
- María García (Almacenero)
- Juan López (Administrador)

---

## 🚀 Funcionalidades Demostrables

### ✅ Navegación
- [x] Cambio entre módulos
- [x] Menú activo destacado
- [x] Transiciones suaves

### ✅ Gestión de Inventario
- [x] Lista de productos
- [x] Búsqueda por nombre/SKU
- [x] Estados visuales (OK, Bajo, Sin Stock)
- [x] CRUD de productos

### ✅ Requisiciones
- [x] Creación de requisiciones
- [x] Filtrado por estado
- [x] Visualización de detalles

### ✅ Compras
- [x] Órdenes de compra
- [x] Estados de orden
- [x] Montos totales

### ✅ Usuarios
- [x] Registro de usuarios
- [x] Roles y permisos
- [x] Departamentos

### ✅ Reportes
- [x] Cards con reportes
- [x] Opciones de exportación
- [x] Navegación visual

### ✅ UI/UX
- [x] Formularios modales
- [x] Validación visual
- [x] Responsive design
- [x] Colores corporativos
- [x] Búsqueda en tiempo real

---

## 🎓 ¿Cómo Mostrar el Sistema?

### Scenario 1: Demo de flujo completo
1. Abre el prototipo
2. Muestra Dashboard (estadísticas principales)
3. Navega a Inventario (gestión de stock)
4. Navega a Requisiciones (solicitudes)
5. Navega a Compras (órdenes)
6. Explica el rol de Usuarios y Reportes

### Scenario 2: Demo de creación de requisición
1. Navega a Requisiciones
2. Haz clic en "+ Nueva Requisición"
3. Completa el formulario
4. Muestra que se crea correctamente

### Scenario 3: Demo de búsqueda
1. Navega a Inventario
2. Busca "Cable" o "Pintura"
3. Muestra filtrado en tiempo real

### Scenario 4: Demo de reportes
1. Navega a Reportes
2. Muestra tipos de reportes disponibles
3. Explica opciones de exportación

---

## 🔧 Personalización Futura

El prototipo puede ser expandido con:
- Gráficos y estadísticas
- Más datos de ejemplo
- Animaciones adicionales
- Validación de formularios
- Notificaciones
- Temas oscuro/claro
- Más módulos especializados

---

## 📝 Notas Técnicas

**Tecnologías utilizadas:**
- HTML5
- CSS3 (Grid, Flexbox, Gradientes)
- JavaScript vanilla (sin librerías)

**Tamaño:** ~50 KB (un único archivo)

**Compatibilidad:**
- Chrome/Chromium ✅
- Firefox ✅
- Safari ✅
- Edge ✅
- Opera ✅

**No requiere:**
- Servidor web
- Base de datos
- Node.js
- NPM o dependencias

---

## ❓ Preguntas Frecuentes

**P: ¿Los datos se guardan?**
R: No, es un prototipo. Los datos se resetean al refrescar la página.

**P: ¿Puedo editarlo?**
R: Sí, es un archivo HTML. Puedes abrirlo con cualquier editor de texto.

**P: ¿Funciona offline?**
R: Sí, completamente offline. No requiere conexión a internet.

**P: ¿Puedo usarlo en móvil?**
R: Sí, es responsive. Abre el archivo en el navegador del móvil.

**P: ¿Cómo agrego más datos?**
R: Edita el HTML, busca las tablas (`<tbody>`) y agrega más filas.

---

## 🎉 Conclusión

Este prototipo es una **demostración completa e interactiva** del sistema **Almacén PINFRA**. Muestra:

✅ **Estructura de navegación** - Menú lateral con 6 módulos  
✅ **Funcionalidades clave** - CRUD, búsqueda, filtrados  
✅ **Interfaz profesional** - Diseño corporativo y responsive  
✅ **Datos realistas** - Ejemplos próximos a la realidad  
✅ **Interactividad** - Modales, tablas, búsqueda en tiempo real  

**Perfecto para:**
- Presentaciones
- Demostraciones
- Capacitación de usuarios
- Análisis de requisitos
- Validación de diseño

---

**¡Ahora puedes mostrar qué hace el sistema y cómo funciona!** 🚀
