# 🚀 GUÍA RÁPIDA - MATRIZ DE PERMISOS

**Versión**: 2.0  
**Fecha**: 12 de Enero de 2026  
**Tiempo de Lectura**: 5 minutos

---

## ⚡ INICIO RÁPIDO

### 1️⃣ VER LA MATRIZ VISUAL

```
Archivo: MATRIZ_PERMISOS_VISUAL.html
Acción: Abrir en navegador
Tiempo: 10 segundos
```

**Pasos**:
1. Ir a: `C:\Users\francisco.castaneda\almacen-pinfra\`
2. Abrir: `MATRIZ_PERMISOS_VISUAL.html`
3. Hacer clic en botones de roles
4. Ver matriz dinámica con checkmarks ✓

**Resultado**: Verás tabla interactiva con permisos de cada rol

---

### 2️⃣ CONSULTAR API

```
Endpoint: GET /api/permisos/matriz-dinamica/{rol_nombre}
Método: JSON
Ejemplo:
```

```bash
curl -H "Authorization: Bearer TOKEN" \
  "http://localhost:5000/api/permisos/matriz-dinamica/Administrador"
```

**Respuesta**:
```json
{
  "rol": "Administrador",
  "matriz": {
    "ordenes_compra": {
      "icono": "🛒",
      "nombre": "Órdenes de Compra",
      "permisos": {
        "crear": true,
        "leer": true,
        "editar": true,
        ...
      }
    }
  }
}
```

---

### 3️⃣ VALIDAR PERMISO DE USUARIO

```bash
curl -X POST \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"modulo": "requisiciones", "accion": "aprobar"}' \
  http://localhost:5000/api/permisos/validar-permiso
```

**Respuesta**:
```json
{
  "usuario": "Francisco Castañeda",
  "rol": "Encargado de Almacén",
  "modulo": "requisiciones",
  "accion": "aprobar",
  "permiso": false
}
```

---

## 📋 MATRIZ RÁPIDA POR ROL

### 👨‍💼 ADMINISTRADOR (Acceso Total)
**Permisos**: 33/54 (61%)  
**Módulos**: 6/6 (todos)

```
Puede: Crear, Ver, Editar, Eliminar, Validar, Aprobar, TODO
No puede: Nada (acceso total)
```

---

### 📋 COORDINADOR DE SERVICIOS GENERALES
**Permisos**: 15/54 (28%)  
**Módulos**: 4/6

```
✓ Órdenes de Compra: Crear, Ver, Editar, Validar
✓ Requisiciones: Crear, Ver, Editar, Validar, Aprobar
✓ Inventario: Ver
✓ Reportes: Ver
✓ Usuarios: Ver
```

---

### 🔍 SUPERVISOR DE ALMACÉN
**Permisos**: 7/54 (13%)  
**Módulos**: 4/6

```
✓ Órdenes de Compra: Ver, Validar
✓ Inventario: Ver, Editar
✓ Requisiciones: Ver, Validar
✓ Reportes: Ver
✓ Usuarios: Ver
```

---

### 📦 ENCARGADO DE ALMACÉN (Ej: Francisco Castañeda)
**Permisos**: 3/54 (5%)  
**Módulos**: 2/6

```
✓ Órdenes de Compra: Ver
✓ Inventario: Ver, Confirmar Recepción
✓ Requisiciones: Ver, Confirmar Recepción
```

**Puede hacer**:
- ✓ Ver órdenes pendientes
- ✓ Confirmar que se recibió la compra
- ✓ Confirmar que se entregó la requisición

**NO puede hacer**:
- ❌ Crear órdenes
- ❌ Editar datos
- ❌ Aprobar requisiciones

---

### 🛒 JEFE DE COMPRAS
**Permisos**: 8/54 (15%)  
**Módulos**: 3/6

```
✓ Órdenes de Compra: Crear, Ver, Editar, Validar
✓ Inventario: Ver
✓ Reportes: Ver
✓ Requisiciones: Ver
✓ Usuarios: Ver
```

---

### 💰 CONTADOR
**Permisos**: 3/54 (5%)  
**Módulos**: 3/6

```
✓ Órdenes de Compra: Ver
✓ Inventario: Ver
✓ Reportes: Crear, Ver
✓ Requisiciones: Ver
```

---

### 🎯 DIRECTOR
**Permisos**: 3/54 (5%)  
**Módulos**: 4/6

```
✓ Órdenes de Compra: Ver
✓ Inventario: Ver
✓ Reportes: Ver
✓ Requisiciones: Ver, Aprobar
✓ Usuarios: Ver
```

---

## 🔑 SIGNIFICADO DE ACCIONES

| Acción | Icono | Significado | Ejemplo |
|--------|-------|-------------|---------|
| **Crear** | ➕ | Crear nuevo | Nueva requisición |
| **Ver** | 👁️ | Visualizar | Consultar datos |
| **Editar** | ✏️ | Modificar | Cambiar cantidad |
| **Eliminar** | 🗑️ | Borrar | Eliminar registro |
| **Validar** | ✅ | Validar datos | Verificar requisición |
| **Aprobar** | 👍 | Aprobación oficial | Autorizar gasto |
| **Confirmar Recepción** | ✔️ | Confirmar llegada | Confirmar compra |
| **Registrar Entrega** | 📦 | Registrar envío | Entregar requisición |
| **Cambiar Rol** | 🔄 | Cambiar rol usuario | Solo Admin |

---

## 🎯 MÓDULOS EXPLICADOS

| Módulo | Icono | Qué Hace | Quién Accede |
|--------|-------|---------|-------------|
| **Órdenes de Compra** | 🛒 | Compras a proveedores | 5 roles |
| **Configuración** | ⚙️ | Parámetros del sistema | Solo Admin |
| **Inventario** | 📦 | Stock y ubicaciones | 5 roles |
| **Reportes** | 📊 | Reportes del sistema | 4 roles |
| **Requisiciones** | 📋 | Pedidos internos | 5 roles |
| **Usuarios** | 👥 | Gestión de usuarios | 3 roles |

---

## 🔐 EJEMPLOS DE USO

### Ejemplo 1: ¿Puede Francisco Castañeda aprobar una requisición?

**Rol**: Encargado de Almacén  
**Pregunta**: ¿Puede aprobar requisiciones?  
**Respuesta**: ❌ NO

**Razón**: El rol "Encargado de Almacén" no tiene permiso de "Aprobar" en el módulo "Requisiciones"

**Quién puede**: Administrador, Coordinador SG, Director

---

### Ejemplo 2: ¿Puede ver el inventario?

**Rol**: Encargado de Almacén  
**Pregunta**: ¿Puede ver inventario?  
**Respuesta**: ✅ SÍ

**Razón**: Tiene permiso "Ver" en el módulo "Inventario"

**Puede hacer**: Consultar ubicaciones, ver cantidades, etc.

---

### Ejemplo 3: ¿Puede crear una nueva orden de compra?

**Rol**: Jefe de Compras  
**Pregunta**: ¿Puede crear órdenes de compra?  
**Respuesta**: ✅ SÍ

**Razón**: Tiene permiso "Crear" en el módulo "Órdenes de Compra"

**También puede**: Ver, Editar, Validar (pero NO Eliminar)

---

## 📱 ACCESO DESDE DIFERENTES LUGARES

### Acceso Local (Mismo PC)
```
URL: file:///C:/Users/francisco.castaneda/almacen-pinfra/MATRIZ_PERMISOS_VISUAL.html
```

### Acceso Web (API)
```
URL: http://localhost:5000/api/permisos/matriz-html/Administrador
```

### Documentación Técnica
```
Archivo: DOCUMENTACION_MATRIZ_PERMISOS.md
Lectura: 30 minutos
```

---

## 🆘 TROUBLESHOOTING

### Problema: "No veo los checkmarks"
**Solución**: Abrir en navegador moderno (Chrome, Edge, Firefox)

### Problema: "No puedo imprimir"
**Solución**: Usar Ctrl+P, asegurar que está en modo "Landscape"

### Problema: "La API retorna 403 (Forbidden)"
**Solución**: 
1. Verificar que tienes JWT válido
2. Verificar que tienes rol "Administrador"
3. Usar token correcto en header

### Problema: "No aparece el módulo que busco"
**Solución**: Hay 6 módulos únicamente:
- Órdenes de Compra
- Configuración
- Inventario
- Reportes
- Requisiciones
- Usuarios

---

## 📞 SOPORTE

**Para duda sobre permisos específicos**:
1. Consultar: `DOCUMENTACION_MATRIZ_PERMISOS.md`
2. Ver matriz visual: `MATRIZ_PERMISOS_VISUAL.html`
3. Validar en API: `GET /api/permisos/validar-permiso`

**Para cambios de permisos**:
- Solo Administrador puede modificar
- Usar: `POST /api/permisos/usuario/<id>/actualizar`
- Se registra auditoria automáticamente

---

## ✅ RESUMEN

```
Matriz de Permisos: ✅ IMPLEMENTADA
Roles Definidos: ✅ 7 ROLES
Módulos Configurados: ✅ 6 MÓDULOS
Acciones Disponibles: ✅ 9 ACCIONES
API Funcional: ✅ 7 ENDPOINTS
Visualización HTML: ✅ INTERACTIVA
Documentación: ✅ COMPLETA

ESTADO FINAL: 🚀 LISTO PARA PRODUCCIÓN
```

---

**Última Actualización**: 12 de Enero de 2026  
**Versión**: 2.0  
**Estado**: ✅ OPERACIONAL
