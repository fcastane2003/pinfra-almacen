# 🚀 INSTRUCCIONES PARA APLICAR EL HOTFIX

## ⚡ PASO 1: Detener el Servidor (si está corriendo)

En PowerShell:
```powershell
# Si el servidor Flask está corriendo, presiona: Ctrl+C
# Espera a que se detenga completamente
```

---

## 🔄 PASO 2: Limpiar Caché de Navegador

Es CRÍTICO limpiar caché para que se cargue el archivo actualizado.

### Chrome / Edge:
1. Presiona: `Ctrl + Shift + Supr`
2. Selecciona: **"Desde siempre"** en el desplegable de tiempo
3. Marca: ✅ Cookies, ✅ Archivos almacenados en caché
4. Haz clic: **"Borrar datos"**
5. Cierra todas las pestañas de la aplicación

### Firefox:
1. Presiona: `Ctrl + Shift + Supr`
2. Selecciona: **"Todo"** en el desplegable de tiempo
3. Marca: ✅ Cookies, ✅ Caché
4. Haz clic: **"Limpiar"**
5. Cierra todas las pestañas de la aplicación

---

## ▶️ PASO 3: Iniciar el Servidor

En PowerShell, dentro de la carpeta del proyecto:
```powershell
cd C:\Users\francisco.castaneda\almacen-pinfra
python app.py
```

Debes ver:
```
* Serving Flask app 'app'
* Running on http://127.0.0.1:5000
```

---

## 🌐 PASO 4: Abrir la Aplicación

1. Abre: `http://localhost:5000`
2. Login: `admin@pinfra.com.mx` / `admin`
3. Ve al módulo: **Reportes**

---

## 🔍 PASO 5: Validación Automática

Cuando se cargue la página de reportes:

1. Abre: **F12** (Herramientas del Desarrollador)
2. Ve a la pestaña: **Console**
3. Debes ver un bloque como este:

```
═══════════════════════════════════════════════════════════════
📊 SISTEMA DE REPORTES - VALIDACIÓN AUTOMÁTICA
═══════════════════════════════════════════════════════════════
✅ Chart.js v4.4.0 disponible
✅ Sistema de limpieza de gráficos presente (limpiarGraficosAnteriores)
✅ Función disponible: cargarTodosDatos()
✅ Función disponible: crearGraficos()
✅ Función disponible: renderizarDashboard()
✅ Función disponible: renderizarGraficos()
✅ Sistema CHARTS_STORAGE presente (almacenamiento de referencias)

🎯 RESUMEN:
✅ Sistema completamente operacional - Canvas error debe estar RESUELTO
═══════════════════════════════════════════════════════════════
```

**Si ves "✅ Sistema completamente operacional":**
- ✅ El hotfix está aplicado correctamente
- ✅ El error de Canvas está resuelto
- ✅ Sistema listo para usar

---

## ⏰ PASO 6: Test de 30 Segundos

El error original ocurría cada 30 segundos. Ahora debe DESAPARECER:

1. En la página de Reportes, espera **30 segundos**
2. Observa los gráficos
3. Debes ver:
   - Gráficos actualizados ✅
   - **NO debe haber** error "Canvas is already in use" ❌
   - Mensaje en Console: `[REPORTES] ✅ Gráficos creados exitosamente (Canvas limpio)`

---

## 🧪 PASO 7: Test Manual de Recarga (Opcional)

Para verificar que el sistema de limpieza funciona:

1. En F12 Console, ejecuta:
```javascript
recrearGraficos()
```

2. Debes ver:
```
🔄 Recreando gráficos...
✅ Intento de recreación completado
```

3. Los gráficos deben actualizarse sin errores ✅

---

## ❌ SI AÚN HAY ERROR...

### Diagnóstico:

En F12 Console, ejecuta:
```javascript
// Verificar si el sistema está presente
typeof limpiarGraficosAnteriores;  // Debe decir: "function"
typeof CHARTS_STORAGE;               // Debe decir: "object"
```

### Si dice "undefined":

El archivo `reportes_profesional.js` no se actualizó. Intenta:

1. Cierra completamente el navegador
2. **Limpia caché** nuevamente
3. Reinicia servidor
4. Abre en navegador fresco

### Si dice "function" pero sigue error:

Podría ser un problema con Chart.js. Verifica:
```javascript
typeof Chart;  // Debe decir: "function"
```

---

## 📊 RESULTADOS ESPERADOS

### Antes del hotfix:
```
reportes_profesional.js:109 ❌ [REPORTES] Error al crear gráficos: → 
Error: Canvas is already in use. Chart with ID '0' must be destroyed 
before the canvas with ID 'chartEntradasSalidas' can be reused.
```

### Después del hotfix:
```
reportes_profesional.js:1191 ✅ [REPORTES] ✅ Gráficos creados 
exitosamente (Canvas limpio)
```

---

## 🎯 CHECKLIST FINAL

- [ ] Servidor detenido
- [ ] Caché del navegador limpiado
- [ ] Servidor reiniciado
- [ ] Página de Reportes abierta
- [ ] F12 Console muestra "✅ Sistema completamente operacional"
- [ ] Esperaste 30 segundos sin error "Canvas is already in use"
- [ ] Test manual `recrearGraficos()` funciona
- [ ] ✅ Sistema completamente operacional

---

## 🚀 ¡LISTO!

Si completaste todos los pasos y todo muestra ✅:

**El sistema está completamente funcional y listo para producción** 🎉

---

## 📞 SOPORTE

Si algo no funciona:

1. Revisa `HOTFIX_CANVAS_ERROR_APPLIED.md` para detalles técnicos
2. Verifica que F12 Console no muestre otros errores
3. Intenta en navegador anónimo/incógnito (evita caché)
4. Recarga página: `Ctrl + Shift + R` (hard refresh)

