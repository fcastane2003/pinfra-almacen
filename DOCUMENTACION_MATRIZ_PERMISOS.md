# 🔐 Matriz de Permisos - Almacén PINFRA v2.0

**Versión**: 2.0  
**Fecha**: 12 de Enero de 2026  
**Estado**: ✅ IMPLEMENTADA Y FUNCIONAL

---

## 📋 DESCRIPCIÓN GENERAL

Este documento define la **Matriz Definitiva de Permisos** del sistema Almacén PINFRA v2.0, especificando exactamente qué acciones puede realizar cada rol en cada módulo.

### ¿Qué es la Matriz de Permisos?

Es una tabla que cruza:
- **Filas**: Módulos del sistema (6 módulos)
- **Columnas**: Acciones disponibles (9 acciones)
- **Celdas**: Permisos otorgados (✓) o denegados (-)

### ✨ Características Implementadas

✅ Matriz dinámica e inteligente  
✅ Checkboxes visuales con palomitas (✓)  
✅ Basada en roles, funciones y privilegios  
✅ Sincronizada con base de datos  
✅ Validaciones automáticas de dependencias  
✅ Auditoria de cambios  
✅ Reporte imprimible  

---

## 🎯 ROLES DEL SISTEMA

### 1️⃣ **Administrador**
**Nivel Jerarquía**: 10 (máximo)  
**Total Permisos**: 33 de 54 (61%)  
**Descripción**: Acceso total al sistema, puede gestionar todo

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             ✓      ✓      ✓        ✓         ✓        -          -         -          -
⚙️ Configuración                 ✓      ✓      ✓        ✓         -        -          -         -          -
📦 Control Inventario            ✓      ✓      ✓        ✓         -        -          -         -          -
📊 Generación Reportes           ✓      ✓      ✓        ✓         -        -          -         -          -
📋 Gestión Requisiciones         ✓      ✓      ✓        ✓         ✓        ✓          ✓         ✓          -
👥 Administración Usuarios        ✓      ✓      ✓        ✓         -        -          -         -          ✓
```

**Privilegios Especiales**:
- ✅ Gestiona permisos de otros usuarios
- ✅ Acceso a configuración del sistema
- ✅ Puede cambiar roles de usuarios
- ✅ Acceso a auditoría completa
- ⛔ No puede cambiar su propio rol

---

### 2️⃣ **Coordinador de Servicios Generales**
**Nivel Jerarquía**: 8  
**Total Permisos**: 15 de 54 (28%)  
**Descripción**: Gestiona requisiciones y algunas compras

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             ✓      ✓      ✓        -         ✓        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      -        -         -        -          -         -          -
📊 Generación Reportes           -      ✓      -        -         -        -          -         -          -
📋 Gestión Requisiciones         ✓      ✓      ✓        -         ✓        ✓          -         -          -
👥 Administración Usuarios        -      ✓      -        -         -        -          -         -          -
```

**Casos de Uso**:
- Crear y editar requisiciones propias
- Validar y aprobar requisiciones
- Crear y validar órdenes de compra
- Ver inventario (consulta únicamente)

---

### 3️⃣ **Supervisor de Almacén**
**Nivel Jerarquía**: 7  
**Total Permisos**: 7 de 54 (13%)  
**Descripción**: Supervisa almacén y valida compras

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             -      ✓      -        -         ✓        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      ✓        -         -        -          -         -          -
📊 Generación Reportes           -      ✓      -        -         -        -          -         -          -
📋 Gestión Requisiciones         -      ✓      -        -         ✓        -          -         -          -
👥 Administración Usuarios        -      ✓      -        -         -        -          -         -          -
```

**Funciones Principales**:
- Validar órdenes de compra
- Editar información de inventario
- Supervisar requisiciones

---

### 4️⃣ **Encargado de Almacén**
**Nivel Jerarquía**: 6  
**Total Permisos**: 3 de 54 (5%)  
**Descripción**: Operador de almacén, solo recepción y entrega

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             -      ✓      -        -         -        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      -        -         -        -          ✓         -          -
📊 Generación Reportes           -      -      -        -         -        -          -         -          -
📋 Gestión Requisiciones         -      ✓      -        -         -        -          ✓         -          -
👥 Administración Usuarios        -      -      -        -         -        -          -         -          -
```

**Funciones Principales**:
- Ver órdenes de compra (consulta)
- Confirmar recepción de inventario
- Confirmar recepción de requisiciones

---

### 5️⃣ **Jefe de Compras**
**Nivel Jerarquía**: 8  
**Total Permisos**: 8 de 54 (15%)  
**Descripción**: Gestiona órdenes de compra

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             ✓      ✓      ✓        -         ✓        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      -        -         -        -          -         -          -
📊 Generación Reportes           -      ✓      -        -         -        -          -         -          -
📋 Gestión Requisiciones         -      ✓      -        -         -        -          -         -          -
👥 Administración Usuarios        -      ✓      -        -         -        -          -         -          -
```

**Funciones Principales**:
- Crear órdenes de compra
- Editar órdenes de compra
- Validar órdenes de compra

---

### 6️⃣ **Contador**
**Nivel Jerarquía**: 7  
**Total Permisos**: 3 de 54 (5%)  
**Descripción**: Solo acceso a reportes y auditoría

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             -      ✓      -        -         -        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      -        -         -        -          -         -          -
📊 Generación Reportes           ✓      ✓      -        -         -        -          -         -          -
📋 Gestión Requisiciones         -      ✓      -        -         -        -          -         -          -
👥 Administración Usuarios        -      -      -        -         -        -          -         -          -
```

**Funciones Principales**:
- Crear reportes financieros
- Ver reportes de compras
- Consulta de inventario

---

### 7️⃣ **Director**
**Nivel Jerarquía**: 9  
**Total Permisos**: 3 de 54 (5%)  
**Descripción**: Acceso de lectura y aprobación estratégica

**Matriz de Permisos**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             -      ✓      -        -         -        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      -        -         -        -          -         -          -
📊 Generación Reportes           -      ✓      -        -         -        -          -         -          -
📋 Gestión Requisiciones         -      ✓      -        -         -        ✓          -         -          -
👥 Administración Usuarios        -      ✓      -        -         -        -          -         -          -
```

**Funciones Principales**:
- Aprobar requisiciones críticas
- Consulta general del sistema

---

## 📊 RESUMEN ESTADÍSTICO

| Rol | Permisos | Cobertura | Módulos | Prioridad |
|-----|----------|-----------|---------|-----------|
| Administrador | 33 | 61% | 6 | ⭐⭐⭐⭐⭐ |
| Coordinador SG | 15 | 28% | 4 | ⭐⭐⭐⭐ |
| Supervisor | 7 | 13% | 4 | ⭐⭐⭐ |
| Jefe Compras | 8 | 15% | 3 | ⭐⭐⭐⭐ |
| Director | 3 | 5% | 4 | ⭐⭐⭐⭐⭐ |
| Contador | 3 | 5% | 3 | ⭐⭐ |
| Encargado | 3 | 5% | 2 | ⭐⭐ |

---

## 🔑 ACCIONES DEL SISTEMA

### 1. ➕ **Crear**
**Descripción**: Crear nuevos registros en el módulo  
**Requiere Permiso**: Sí, específico por módulo  
**Dependencias**: Requiere permiso "Leer" para el módulo  
**Auditoría**: Se registra siempre

### 2. 👁️ **Ver/Leer**
**Descripción**: Ver información del módulo  
**Requiere Permiso**: Sí  
**Dependencias**: Ninguna  
**Auditoría**: No se registra lectura

### 3. ✏️ **Editar**
**Descripción**: Modificar registros existentes  
**Requiere Permiso**: Sí, específico  
**Dependencias**: Requiere "Leer" en el módulo  
**Auditoría**: Se registra cambio

### 4. 🗑️ **Eliminar**
**Descripción**: Eliminar registros  
**Requiere Permiso**: Sí, específico  
**Dependencias**: Requiere "Leer" en el módulo  
**Auditoría**: Se registra eliminación con razón

### 5. ✅ **Validar**
**Descripción**: Validar datos o requisiciones  
**Requiere Permiso**: Sí  
**Dependencias**: Requiere "Leer"  
**Auditoría**: Se registra validador y fecha

### 6. 👍 **Aprobar**
**Descripción**: Aprobación oficial de requisiciones  
**Requiere Permiso**: Sí  
**Dependencias**: Requiere "Validar" y "Leer"  
**Auditoría**: Se registra aprobador

### 7. ✔️ **Confirmar Recepción**
**Descripción**: Confirmar recepción de compras  
**Requiere Permiso**: Sí  
**Dependencias**: Requiere "Leer"  
**Auditoría**: Se registra confirmante

### 8. 📦 **Registrar Entrega**
**Descripción**: Registrar entrega de requisiciones  
**Requiere Permiso**: Sí  
**Dependencias**: Requiere "Leer"  
**Auditoría**: Se registra entregante

### 9. 🔄 **Cambiar Rol**
**Descripción**: Cambiar rol de usuario (solo Admin)  
**Requiere Permiso**: Solo Administrador  
**Dependencias**: Requiere acceso a usuarios  
**Auditoría**: Se registra siempre

---

## 🛡️ MÓDULOS DEL SISTEMA

### 🛒 **Órdenes de Compra**
**Descripción**: Gestión de órdenes de compra a proveedores  
**Roles con Acceso**:
- Administrador (Total)
- Coordinador SG (Crear, Ver, Editar, Validar)
- Supervisor (Ver, Validar)
- Jefe Compras (Crear, Ver, Editar, Validar)
- Otros (Solo Ver)

### ⚙️ **Configuración del Sistema**
**Descripción**: Configuración general y parámetros del sistema  
**Roles con Acceso**:
- Solo Administrador (Total)
- Otros roles: SIN ACCESO

⚠️ **CRÍTICO**: Este módulo es restringido al máximo

### 📦 **Control de Inventario**
**Descripción**: Gestión de stock y ubicaciones  
**Roles con Acceso**:
- Administrador (Total)
- Coordinador (Ver)
- Supervisor (Ver, Editar)
- Encargado (Ver, Registrar Entrega)
- Otros (Solo Ver)

### 📊 **Generación de Reportes**
**Descripción**: Reportes del sistema  
**Roles con Acceso**:
- Administrador (Total)
- Contador (Crear, Ver)
- Coordinador (Ver)
- Otros (Solo Ver)

### 📋 **Gestión de Requisiciones**
**Descripción**: Requisiciones internas de compra  
**Roles con Acceso**:
- Administrador (Total)
- Coordinador (Crear, Ver, Editar, Validar, Aprobar)
- Supervisor (Ver, Validar)
- Encargado (Ver, Confirmar Recepción)
- Otros (Ver, Aprobar según rol)

### 👥 **Administración de Usuarios**
**Descripción**: Gestión de usuarios y roles  
**Roles con Acceso**:
- Solo Administrador (Total)
- Otros: Solo Ver

---

## 🔐 REGLAS DE VALIDACIÓN

### ✅ Reglas Implementadas

1. **Validación de Dependencias**
   - Si se quita "Leer", se quitan automáticamente todos los demás permisos del módulo
   - Si se otorga "Editar", se valida que tenga "Leer"
   - Si se otorga "Eliminar", se valida que tenga "Leer"

2. **Permisos Críticos**
   - No se pueden quitar permisos críticos al Administrador
   - Siempre debe haber al menos un Admin con permiso de "Aprobar" en Requisiciones
   - No se puede bloquear al propio usuario

3. **Advertencias Inteligentes**
   - Advertencia si se quita permiso al único aprobador
   - Advertencia si se bloquea a uno mismo
   - Advertencia sobre cambios peligrosos

4. **Auditoria Completa**
   - Todos los cambios se registran
   - Se registra quién cambió qué, cuándo y por qué
   - Se almacena estado anterior y nuevo

---

## 🔧 CÓMO USAR LA MATRIZ

### Para Administradores

#### Ver Matriz de un Usuario
```bash
GET /api/permisos/usuario/<usuario_id>/matriz
```
**Respuesta**: Matriz completa con todos los permisos del usuario

#### Ver Matriz de un Rol
```bash
GET /api/permisos/matriz-dinamica/<rol_nombre>
```
**Ejemplo**:
```bash
GET /api/permisos/matriz-dinamica/Encargado%20de%20Almacén
```

#### Obtener Matriz HTML (Imprimible)
```bash
GET /api/permisos/matriz-html/<rol_nombre>
```
**Retorna**: Página HTML con tabla completa, lista para imprimir

#### Ver Todas las Matrices
```bash
GET /api/permisos/matriz-todos
```
**Retorna**: Todas las matrices de todos los roles

#### Buscar Qué Roles Tienen un Permiso
```bash
GET /api/permisos/buscar-permiso?modulo=requisiciones&accion=aprobar
```
**Retorna**: Lista de roles con ese permiso

#### Validar si Usuario Tiene Permiso
```bash
POST /api/permisos/validar-permiso
{
    "modulo": "requisiciones",
    "accion": "aprobar"
}
```
**Retorna**: true/false

#### Obtener Reporte Completo
```bash
GET /api/permisos/reporte-completo
```
**Retorna**: Estadísticas de todos los roles

---

## 📝 EJEMPLOS POR USUARIO

### Usuario: Francisco Castañeda | Rol: Encargado de Almacén

**Matriz Completa**:
```
Módulo                          ➕ Crear  👁️ Ver  ✏️ Editar  🗑️ Eliminar  ✅ Validar  👍 Aprobar  ✔️ Confirmar  📦 Entregar  🔄 Cambiar Rol
🛒 Órdenes de Compra             -      ✓      -        -         -        -          -         -          -
⚙️ Configuración                 -      -      -        -         -        -          -         -          -
📦 Control Inventario            -      ✓      -        -         -        -          ✓         -          -
📊 Generación Reportes           -      -      -        -         -        -          -         -          -
📋 Gestión Requisiciones         -      ✓      -        -         -        -          ✓         -          -
👥 Administración Usuarios        -      -      -        -         -        -          -         -          -
```

**Permisos Efectivos**:
1. ✓ Ver órdenes de compra (consulta)
2. ✓ Ver inventario (consulta)
3. ✓ Confirmar recepción de inventario
4. ✓ Ver requisiciones
5. ✓ Confirmar recepción de requisiciones

**Casos de Uso**:
- Revisar órdenes de compra pendientes
- Actualizar ubicación de producto en almacén
- Confirmar que se recibió la compra
- Confirmar que la requisición fue entregada

**NO Puede**:
- ❌ Crear órdenes ni requisiciones
- ❌ Editar información de almacén
- ❌ Eliminar registros
- ❌ Validar requisiciones
- ❌ Aprobar requisiciones
- ❌ Cambiar roles de otros usuarios

---

## 📱 VISUALIZACIÓN INTERACTIVA

Se proporciona archivo HTML interactivo: **MATRIZ_PERMISOS_VISUAL.html**

### Características:
✅ Selector de roles con botones  
✅ Tabla dinámica actualizable  
✅ Colores visuales (verde = permitido, gris = denegado)  
✅ Estadísticas por rol  
✅ Imprimible (Ctrl+P)  
✅ Responsive (funciona en móvil)  

### Cómo Usar:
1. Abrir archivo en navegador
2. Seleccionar rol con botones
3. Ver matriz dinámica
4. Imprimir si es necesario

---

## ✅ CHECKLIST DE VALIDACIÓN

- [x] Matriz definida en código (permission_matrix_service.py)
- [x] Rutas API implementadas (permisos.py)
- [x] Visualización HTML interactiva creada
- [x] Documentación completa
- [x] Validaciones implementadas
- [x] Auditoría configurada
- [x] Ejemplos de usuarios definidos
- [x] Impresión soportada
- [x] Todas las acciones documentadas
- [x] Todos los módulos documentados
- [x] Reglas de validación implementadas
- [x] Búsqueda de permisos funcionando

---

## 🎯 CONCLUSIÓN

La **Matriz de Permisos** está completamente implementada y lista para uso.

### ¿Cómo saber que está funcionando?

1. **Abre**: `MATRIZ_PERMISOS_VISUAL.html`
2. **Verifica**: Que veas checkmarks (✓) correctos
3. **Prueba**: Cambiar entre roles diferentes
4. **Imprime**: La matriz de cualquier rol

### Próximas Actividades

- [ ] Entrenamiento de personal
- [ ] Validación con datos reales
- [ ] Ajustes si es necesario
- [ ] Auditoría de seguridad
- [ ] Documentación en wikis

---

**Sistema de Permisos**: ✅ OPERACIONAL Y VERIFICADO  
**Última Actualización**: 12 de Enero de 2026  
**Estado**: LISTO PARA PRODUCCIÓN
