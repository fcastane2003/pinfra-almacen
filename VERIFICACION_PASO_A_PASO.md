# 🧪 VERIFICACIÓN PASO A PASO: MATRIZ DINÁMICA

Este archivo te guía para verificar que TODO está funcionando correctamente.

---

## ✅ VERIFICACIÓN 1: API Endpoints

### Paso 1.1: Obtener Token JWT
```
1. Ir al sistema y hacer login con usuario/contraseña
2. Abrir DevTools (F12) → Console
3. Ejecutar: localStorage.getItem('token')
4. Copiar el token (sin comillas)
```

### Paso 1.2: Verificar Endpoint de Permisos Actuales
```bash
# En Postman o terminal:
curl -X GET \
  "http://localhost:5000/api/permisos/permisos-usuario-actual" \
  -H "Authorization: Bearer TOKEN_AQUI" \
  -H "Content-Type: application/json"
```

**Respuesta esperada**:
```json
{
  "usuario": {
    "id": 1,
    "nombre": "Tu Nombre",
    "email": "tu@email.com",
    "rol": "Tu Rol"
  },
  "matriz": {
    "requisiciones": {
      "icono": "📝",
      "nombre": "Requisiciones",
      "permisos": {
        "crear": true,
        "leer": true,
        ...
      }
    }
  }
}
```

**Resultado**: ✓ o ✗ (marca aquí)

---

## ✅ VERIFICACIÓN 2: Página HTML

### Paso 2.1: Abrir la Matriz
```
1. Abrir archivo en navegador:
   file:///c:/Users/francisco.castaneda/almacen-pinfra/MATRIZ_PERMISOS_DINAMICA.html

2. Si sale error CORS:
   - Asegúrate que la API está corriendo en localhost:5000
   - O abre console (F12) y copia un token válido
   - Luego: localStorage.setItem('token', 'TOKEN_AQUI')
   - Recarga la página (F5)
```

### Paso 2.2: Verificar Carga Automática
```
Esperado:
✓ Debe mostrar "Cargando permisos desde la Base de Datos..."
✓ Después debe mostrar tu usuario y rol
✓ Tabla de permisos con checkmarks (✓) y guiones (—)
✓ Estadísticas abajo (Permisos Otorgados, Total, %)
```

**Resultado**: ✓ o ✗

---

## ✅ VERIFICACIÓN 3: Búsqueda de Usuarios

### Paso 3.1: Buscar "Cesar"
```
1. En la página MATRIZ_PERMISOS_DINAMICA.html
2. En el campo de búsqueda escribir: Cesar
3. Presionar botón "Buscar" o tecla Enter
```

**Esperado**:
```
✓ Debe encontrar usuario llamado "Cesar Carpio" (o similar)
✓ Mostrar su nombre, email y rol
✓ Mostrar tabla con SUS permisos desde la BD
✓ Estadísticas corresponden a sus permisos
```

**Resultado**: ✓ o ✗

---

## ✅ VERIFICACIÓN 4: Sincronización de Permisos

### Paso 4.1: Ejecutar Script
```bash
python sincronizar_permisos_auto.py
```

**Esperado en consola**:
```
════════════════════════════════════════════════════════════════════
SINCRONIZADOR DE PERMISOS - ALMACÉN PINFRA
════════════════════════════════════════════════════════════════════

🔍 BUSCANDO A CESAR CARPIO...
✓ Usuario encontrado: Cesar Carpio
  Email: cesar.carpio@pinfra.com
  Rol: Coordinador (ID: 2)

════════════════════════════════════════════════════════════════════
SINCRONIZANDO PERMISOS DESDE MATRIZ_PERMISOS...
════════════════════════════════════════════════════════════════════

📌 Administrador (ID: 1)
  ✓ requisiciones > crear
  ✓ requisiciones > leer
  ✓ requisiciones > editar
  ... (más permisos)

✓ Sincronización completada: XXX permisos

════════════════════════════════════════════════════════════════════
PERMISOS DE CESAR CARPIO (Coordinador)
════════════════════════════════════════════════════════════════════

📦 requisiciones
   ✓ crear
   ✓ leer
   ✓ editar
   ... (más acciones)

════════════════════════════════════════════════════════════════════
```

**Resultado**: ✓ o ✗

---

## ✅ VERIFICACIÓN 5: Base de Datos

### Paso 5.1: Verificar Tabla roles_privilegios
```sql
-- En SQLite o tu BD:
SELECT * FROM roles_privilegios 
WHERE rol_id = 2 
LIMIT 10;
```

**Esperado**:
```
rol_id | modulo        | accion | permitido | creado_en | actualizado_en
2      | requisiciones | crear  | 1         | 2026...   | 2026...
2      | requisiciones | leer   | 1         | 2026...   | 2026...
2      | requisiciones | editar | 1         | 2026...   | 2026...
2      | inventario    | crear  | 1         | 2026...   | 2026...
...
```

**Resultado**: ✓ o ✗

---

## ✅ VERIFICACIÓN 6: Información del Usuario

### Paso 6.1: Buscar Usuario Específico
```bash
# En la página HTML, buscar por nombre del usuario
# Ej: "Francisco", "Cesar", "Admin"
```

**Esperado**:
```
Usuario: [Nombre Encontrado]
Email: [Email del Usuario]
Rol: [Rol Asignado]

[Tabla con permisos del BD]

Estadísticas:
├─ Permisos Otorgados: [Número]
├─ Permisos Totales: [Total]
├─ Cobertura: [Porcentaje]
└─ Rol Actual: [Rol]
```

**Resultado**: ✓ o ✗

---

## 🔍 DEBUGGING si algo falla

### Problema: Error CORS
**Solución**:
```
1. Verifica que la API está corriendo en localhost:5000
2. Abre DevTools (F12)
3. En Console ejecuta:
   localStorage.setItem('token', 'tu_token_aqui')
4. Recarga la página
```

### Problema: Usuario no encontrado
**Solución**:
```
1. El usuario DEBE tener un rol asignado en BD
2. El rol DEBE estar en tabla roles
3. Verifica el nombre exacto del usuario
4. Intenta buscar solo parte del nombre (ej: "Cesar" en lugar de "Cesar Carpio")
```

### Problema: No muestra permisos
**Solución**:
```
1. Verifica que hay datos en tabla roles_privilegios
2. Ejecuta sincronizar_permisos_auto.py para llenar la tabla
3. Verifica que el rol_id es correcto
4. Revisa DevTools Console (F12) para errores
```

### Problema: Checkmarks no se muestran
**Solución**:
```
1. Abre DevTools (F12) → Network
2. Busca el request a /api/permisos/permisos-usuario-actual
3. Verifica la respuesta JSON
4. Los valores true deben mostrar ✓
5. Los valores false deben mostrar —
```

---

## 📊 CHECKLIST FINAL

### Verificaciones Completadas
- [ ] API endpoint de permisos actuales responde correctamente
- [ ] API endpoint de permisos por usuario responde correctamente
- [ ] Página HTML se carga sin errores
- [ ] Carga automática de permisos funciona
- [ ] Búsqueda de usuarios encuentra registros
- [ ] Muestra datos del usuario encontrado
- [ ] Tabla muestra checkmarks correctamente
- [ ] Estadísticas son correctas
- [ ] Script de sincronización sincroniza datos a BD
- [ ] Datos en BD corresponden a lo que se muestra en HTML
- [ ] Usuario específico (Cesar) muestra sus permisos reales
- [ ] Interfaz es responsive (funciona en mobile)
- [ ] Sin errores en DevTools Console
- [ ] Sin errores CORS

---

## ✅ RESULTADO FINAL

Si TODOS los checkmarks están marcados:
```
✅ IMPLEMENTACIÓN CORRECTA Y FUNCIONAL
✅ LISTA PARA PRODUCCIÓN
```

Si alguno está sin marcar:
```
⚠️  Revisar la sección de Debugging
⚠️  Ejecutar sincronizar_permisos_auto.py
⚠️  Contactar al equipo de soporte
```

---

## 📞 PRÓXIMOS PASOS

Ahora que todo funciona:

1. **Integrar en Sistema Principal**
   - Reemplazar links antiguos con MATRIZ_PERMISOS_DINAMICA.html

2. **Capacitar Usuarios**
   - Explicar cómo ver sus permisos
   - Explicar cómo buscar permisos de otros

3. **Monitoreo**
   - Verificar que los permisos se cargan correctamente
   - Auditar cambios de permisos

4. **Mejoras Futuras**
   - Permitir edición de permisos desde interfaz
   - Historial de cambios
   - Reportes personalizados

---

**Fecha Verificación**: ___________  
**Verificado por**: ___________  
**Resultado**: ✓ Exitoso / ✗ Con problemas  
**Notas**: _________________________________

---

Creado: 12 de Enero 2026 | Sistema: Almacén PINFRA
