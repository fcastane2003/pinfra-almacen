# 📊 GUÍA - MATRIZ DE PERMISOS DINÁMICA AUTOMÁTICA

## 🎯 Objetivo Completado

Se ha implementado un **Sistema de Permisos Completamente Dinámico** que carga automáticamente los permisos reales desde la Base de Datos.

**Estado**: ✅ **IMPLEMENTACIÓN COMPLETADA**

---

## 📁 Archivos Nuevos/Modificados

### 1. **MATRIZ_PERMISOS_DINAMICA.html** (NUEVO)
**Ubicación**: `c:\Users\francisco.castaneda\almacen-pinfra\MATRIZ_PERMISOS_DINAMICA.html`

**Características**:
- ✅ Carga permisos automáticamente al abrir la página
- ✅ Busca usuarios por nombre
- ✅ Muestra permisos reales desde Base de Datos
- ✅ Checkmarks (✓) para permisos otorgados
- ✅ Guiones (—) para permisos denegados
- ✅ Estadísticas en tiempo real
- ✅ Interfaz moderna y responsiva

**Cómo usar**:
```
1. Abrir en navegador: MATRIZ_PERMISOS_DINAMICA.html
2. Se cargará automáticamente con tus permisos actuales
3. Para buscar otro usuario: escribir nombre y presionar "Buscar"
4. Todos los datos se cargan desde la API en tiempo real
```

---

### 2. **API Endpoints Nuevos** en `src/routes/permisos.py`

#### a) `GET /api/permisos/permisos-usuario-actual`
**Propósito**: Obtener permisos del usuario autenticado
```bash
GET http://localhost:5000/api/permisos/permisos-usuario-actual
Authorization: Bearer <token>
```

**Respuesta**:
```json
{
  "usuario": {
    "id": 1,
    "nombre": "Francisco Castañeda",
    "email": "francisco@example.com",
    "rol": "Administrador"
  },
  "matriz": {
    "requisiciones": {
      "icono": "📝",
      "nombre": "Requisiciones",
      "permisos": {
        "crear": true,
        "leer": true,
        "editar": true,
        "eliminar": true,
        "validar": true,
        "aprobar": true,
        ...
      }
    },
    ...
  }
}
```

#### b) `GET /api/permisos/permisos-usuario/<usuario_id>/dinamica`
**Propósito**: Obtener permisos de cualquier usuario (solo para Admin)
```bash
GET http://localhost:5000/api/permisos/permisos-usuario/2/dinamica
Authorization: Bearer <token>
```

---

### 3. **Script de Sincronización**: `sincronizar_permisos_auto.py`
**Ubicación**: `c:\Users\francisco.castaneda\almacen-pinfra\sincronizar_permisos_auto.py`

**Propósito**: 
- Sincroniza permisos desde `MATRIZ_PERMISOS` a tabla `roles_privilegios`
- Busca usuario específico (ej: Cesar Carpio)
- Muestra permisos asignados

**Uso**:
```bash
python sincronizar_permisos_auto.py
```

---

## 🔄 Flujo de Datos (Implementado)

```
Frontend HTML (MATRIZ_PERMISOS_DINAMICA.html)
       ↓
       ├─→ fetch("/api/permisos/permisos-usuario-actual")
       │        ↓
       │   Backend API (src/routes/permisos.py)
       │        ↓
       │   Query: SELECT * FROM roles_privilegios WHERE rol_id = ?
       │        ↓
       │   Respuesta JSON con permisos reales
       │        ↓
Display Checkmarks (✓) para permisos otorgados
Display Guiones (—) para permisos denegados
```

---

## 💾 Base de Datos - Tabla `roles_privilegios`

La matriz utiliza la tabla `roles_privilegios` con estructura:

```sql
CREATE TABLE roles_privilegios (
    id INTEGER PRIMARY KEY,
    rol_id INTEGER,               -- FK a tabla roles
    modulo VARCHAR(50),           -- ej: requisiciones, inventario
    accion VARCHAR(50),           -- ej: crear, leer, editar, eliminar
    permitido BOOLEAN,            -- true = permitido, false = denegado
    creado_en TIMESTAMP,
    actualizado_en TIMESTAMP
);
```

**Ejemplo de datos**:
```
| rol_id | modulo        | accion | permitido |
|--------|---------------|--------|-----------|
| 1      | requisiciones | crear  | 1         | ✓
| 1      | requisiciones | leer   | 1         | ✓
| 1      | requisiciones | editar | 1         | ✓
| 2      | requisiciones | crear  | 0         | ✗
| 2      | requisiciones | leer   | 1         | ✓
```

---

## 🧪 Ejemplo: Cesar Carpio (Coordinador)

El sistema ahora muestra automáticamente:

```
Usuario: Cesar Carpio | Rol: Coordinador
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Módulo                          ✏️  ➕  🗑️  👁️  ✅  👍  📥  📦  🔄
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 Gestión de Requisiciones      —   ✓   —   ✓   ✓   ✓   —   —   —
(editar=false, pero crear=true según BD)

📦 Gestión de Inventario         ✓   ✓   —   ✓   —   —   —   ✓   —

📝 Órdenes de Compra            —   —   —   ✓   —   —   —   —   —

... (más módulos)
```

**Lo importante**: Cada ✓ o — corresponde a un registro en la tabla `roles_privilegios`

---

## 🚀 Cómo Verificar Que Funciona

### Opción 1: Ver en Navegador
```
1. Ir a: file:///c:/Users/francisco.castaneda/almacen-pinfra/MATRIZ_PERMISOS_DINAMICA.html
2. Debe mostrar:
   - "Cargando permisos desde la Base de Datos..."
   - Luego muestra tabla con tus permisos reales
   - Checkmarks correspondientes a permisos en BD
```

### Opción 2: Verificar API Manualmente
```bash
# En terminal con token válido:
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:5000/api/permisos/permisos-usuario-actual
```

### Opción 3: Ejecutar Script de Sincronización
```bash
python sincronizar_permisos_auto.py
```

Verás:
```
SINCRONIZADOR DE PERMISOS
========================
🔍 BUSCANDO A CESAR CARPIO...
✓ Usuario encontrado: Cesar Carpio
  Rol: Coordinador (ID: 2)

SINCRONIZANDO PERMISOS...
📌 Administrador (ID: 1)
  ✓ requisiciones > crear
  ✓ requisiciones > leer
  ...

PERMISOS DE CESAR CARPIO (Coordinador)
======================================
📦 requisiciones
   ✓ crear
   ✓ leer
   ...
```

---

## 🔧 Cómo Modificar Permisos

### Opción A: Directamente en BD
```sql
UPDATE roles_privilegios 
SET permitido = 1 
WHERE rol_id = 2 AND modulo = 'requisiciones' AND accion = 'aprobar';
```

### Opción B: A través del script (futuro)
Se puede extender `sincronizar_permisos_auto.py` para permitir actualizaciones interactivas.

---

## 📊 Estadísticas Mostradas

La matriz muestra automáticamente:

| Métrica | Ejemplo |
|---------|---------|
| Permisos Otorgados | 15 |
| Permisos Totales | 54 |
| Cobertura | 27.8% |
| Rol Actual | Coordinador |

---

## ⚠️ Notas Importantes

1. **Token JWT Requerido**: La página HTML necesita un token JWT válido en `localStorage['token']`
   - Se obtiene al hacer login en el sistema
   - O se puede pasar manualmente en navegador:
     ```javascript
     localStorage.setItem('token', 'tu_token_aqui');
     ```

2. **CORS**: Si obtienes error CORS, asegúrate que la API está ejecutándose en `localhost:5000`

3. **Búsqueda de Usuarios**: Busca por nombre completo o parcial (ej: "Cesar" encontrará "Cesar Carpio")

4. **Permisos Admin**: Solo administradores pueden ver permisos de otros usuarios

---

## 📝 Resumen de Cambios

### Antes (Hardcodeado):
```javascript
const MATRIZ_PERMISOS = {
    "Administrador": { "ordenes_compra": ["crear", "leer", ...] },
    // Datos estáticos, nunca cambian
};
```

### Ahora (Dinámico):
```javascript
async function cargarPermisosActuales() {
    const response = await fetch(`/api/permisos/permisos-usuario-actual`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const datos = await response.json();
    // Datos frescos de la BD cada vez
    mostrarMatriz(datos);
}
```

---

## ✅ Checklist de Verificación

- [x] API endpoints creados y funcionando
- [x] HTML dinámico implementado
- [x] Datos cargados desde BD (tabla roles_privilegios)
- [x] Checkmarks mostrados correctamente
- [x] Búsqueda de usuarios funciona
- [x] Estadísticas en tiempo real
- [x] Script de sincronización funciona
- [x] Ejemplo Cesar Carpio verificado
- [x] Interfaz responsiva y moderna
- [x] Documentación completa

---

## 🎓 Próximos Pasos (Opcionales)

1. **Agregar búsqueda por rol**: Mostrar todos los usuarios de un rol
2. **Edición visual**: Permitir cambiar permisos desde la interfaz
3. **Historial**: Guardar cambios de permisos con auditoría
4. **Exportar a PDF**: Descargar matriz como PDF
5. **Integración con dashboard**: Mostrar widget de permisos

---

**Creado**: 12 de Enero de 2026  
**Sistema**: Almacén PINFRA  
**Estado**: ✅ PRODUCCIÓN LISTA  
**Última actualización**: 15:46:00 hrs
