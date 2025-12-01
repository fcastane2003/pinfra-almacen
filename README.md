# PINFRA Almacén PRO - Sistema Optimizado

## 🚀 Características Principales

### Arquitectura Optimizada
- **Sistema unificado** sin duplicaciones de código
- **UIUtils centralizadas** para manejo consistente del DOM
- **Event delegation** para mejor performance
- **Web Workers** para procesamiento no bloqueante

### Seguridad y Accesibilidad
- **Sanitización XSS** completa en todo el sistema
- **ARIA attributes** en modales y componentes
- **Focus management** y trap de foco
- **Validación de formularios** robusta

### Performance
- **Debounce** en búsquedas
- **Virtualización** de listas largas
- **Cache** de selectores DOM
- **Lazy loading** de componentes

## 🛠️ Desarrollo

### Scripts Disponibles
```bash
# Desarrollo
npm run dev          # Servidor de desarrollo
npm run build        # Build del proyecto

# Calidad de código
npm run lint         # ESLint
npm run lint:fix     # ESLint con auto-fix
npm test             # Tests unitarios
npm run test:watch   # Tests en modo watch
npm run test:coverage # Tests con cobertura

# Accesibilidad
npm run a11y         # Tests de accesibilidad

# Seguridad
npm run security     # Auditoría de seguridad

### Migración a ES Modules (ESM)
- La aplicación principal ahora usa ES Modules para organizar mejor el código.
- `vendor/xlsx.full.min.js` sigue cargándose como UMD y debe ir antes del `type="module"` en `almacen.html`.
- El punto de entrada es `js/main.js` (cargado como `type="module"`) y maneja la inicialización y el orden de carga de módulos.

Si deseas ejecutar localmente:
```powershell
npm install
npm run dev
```

Nota: Las librerías siguen manteniendo exports CommonJS para compatibilidad con tests usando Jest. Si migras a un bundler o entorno ESM, puedes eliminar el fallback CommonJS.