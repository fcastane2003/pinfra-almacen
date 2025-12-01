// js/sistema-inicializacion.js - Sistema de Inicialización (DI-friendly)
console.log('🚀 sistema-inicializacion.js cargado - Sistema de inicialización (DI-friendly)');

export class SistemaInicializacion {
  constructor({ DBManager = null, uiManager = null, sistemaAuditoria = null, sistemaBackup = null, sistemaSugerencias = null, SystemUtils = null } = {}) {
    this.DBManager = DBManager;
    this.uiManager = uiManager;
    this.sistemaAuditoria = sistemaAuditoria;
    this.sistemaBackup = sistemaBackup;
    this.sistemaSugerencias = sistemaSugerencias;
    this.SystemUtils = SystemUtils;
    this.timeoutIds = [];
    this.estado = 'inicializando';
  }

  async inicializar() {
    try {
      console.log('🔧 SistemaInicializacion: inicializar()');
      await this.esperarDOMListo();
      this.actualizarEstadoCarga('Inicializando sistema...');
      await this.cargarBaseDeDatos();
      await this.inicializarComponentes();
      await this.configurarInterfaz();
      this.ocultarPantallaCarga();
      this.estado = 'listo';
      console.log('✅ SistemaInicializacion: listo');
      if (this.sistemaAuditoria && typeof this.sistemaAuditoria.registrar === 'function') {
        this.sistemaAuditoria.registrar('SISTEMA_INICIADO', 'Sistema inicializado correctamente', 'info');
      }
    } catch (error) {
      console.error('❌ Error crítico en inicialización:', error);
      this.mostrarErrorInicializacion(error);
    }
  }

  esperarDOMListo() {
    return new Promise(resolve => {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', resolve); else resolve();
    });
  }

  async cargarBaseDeDatos() {
    this.actualizarEstadoCarga('Cargando base de datos...');
    const dbManager = this.DBManager || null;
    try {
      if (!dbManager) throw new Error('DBManager no disponible');
      if (typeof dbManager.inicializar === 'function') await dbManager.inicializar();
      const db = (dbManager && dbManager.DB) ? dbManager.DB : null;
      if (!db || !Array.isArray(db.productos)) {
        const initial = { productos: [], proveedores: [], solicitantes: [], configuracion: { version: '2.3-CORREGIDO', ultimaActualizacion: new Date().toISOString() } };
        if (dbManager && typeof dbManager.guardarBaseDeDatos === 'function') { dbManager.DB = initial; await dbManager.guardarBaseDeDatos(); } else { /* local initial, no global sync in DI-first */ }
      }
      if (dbManager && dbManager.DB) {
        // DBManager already initialized; DB content is in dbManager.DB
      } else {
        // DB fallback local to this instance
      }
      const productCount = dbManager && dbManager.DB ? (dbManager.DB.productos?.length || 0) : 0;
      console.log(`✅ Base de datos cargada: ${productCount} productos`);
    } catch (error) {
      console.error('❌ Error cargando base de datos:', error);
      // emergency local DB created (no global writes)
      if (dbManager && dbManager.DB) {
        dbManager.DB = { productos: [], proveedores: [], solicitantes: [], configuracion: { version: '2.3-EMERGENCIA', fechaCreacion: new Date().toISOString(), ultimaActualizacion: new Date().toISOString() } };
      }
    }
  }

  async inicializarComponentes() {
    this.actualizarEstadoCarga('Inicializando componentes...');
    const components = [
      { nombre: 'Auditoría', instancia: this.sistemaAuditoria || null, metodo: 'inicializar', critico: false },
      { nombre: 'Backup', instancia: this.sistemaBackup || null, metodo: 'inicializar', critico: false },
      { nombre: 'Sugerencias', instancia: this.sistemaSugerencias || null, metodo: 'inicializar', critico: false },
      { nombre: 'UI Manager', instancia: this.uiManager || null, metodo: 'initialize', critico: true }
    ];
    for (const componente of components) {
      try {
        if (componente.instancia && typeof componente.instancia[componente.metodo] === 'function') { await componente.instancia[componente.metodo](); console.log(`✅ ${componente.nombre} inicializado`); } else { console.warn(`⚠️ ${componente.nombre} no disponible o método no encontrado`); if (componente.critico) throw new Error(`Componente crítico ${componente.nombre} no disponible`); }
      } catch (error) { console.error(`❌ Error inicializando ${componente.nombre}:`, error); if (componente.critico) throw error; }
    }
  }

  async configurarInterfaz() { this.actualizarEstadoCarga('Configurando interfaz...'); try { this.configurarTema(); this.configurarEventosGlobales(); this.actualizarIndicadoresSistema(); } catch (error) { console.error('❌ Error configurando interfaz:', error); } }

  configurarTema() { const themeToggle = document.getElementById('themeToggle'); if (!themeToggle) return; themeToggle.addEventListener('click', () => { document.body.classList.toggle('dark-theme'); const isDark = document.body.classList.contains('dark-theme'); localStorage.setItem('theme', isDark ? 'dark' : 'light'); const auditoria = this.sistemaAuditoria || null; if (auditoria && typeof auditoria.registrar === 'function') auditoria.registrar('TEMA_CAMBIADO', `Tema ${isDark ? 'oscuro' : 'claro'} activado`, 'info'); }); const savedTheme = localStorage.getItem('theme'); if (savedTheme === 'dark') document.body.classList.add('dark-theme'); }

  configurarEventosGlobales() {
    const dbManager = this.DBManager || null;
    if (typeof window !== 'undefined') {
      window.addEventListener('beforeunload', (e) => {
        if (dbManager && dbManager.hayCambiosSinGuardar) {
          e.preventDefault();
          e.returnValue = 'Tienes cambios sin guardar. ¿Estás seguro de que quieres salir?';
          return e.returnValue;
        }
      });
      window.addEventListener('unload', () => {
        if (dbManager && typeof dbManager.guardarBaseDeDatos === 'function') dbManager.guardarBaseDeDatos().catch(console.error);
      });
    }
  }

  actualizarIndicadoresSistema() {
    const dbInfo = document.getElementById('dbInfo');
    if (dbInfo) {
      const productos = this.DBManager && this.DBManager.DB ? (this.DBManager.DB.productos?.length || 0) : 0;
      const proveedores = this.DBManager && this.DBManager.DB ? (this.DBManager.DB.proveedores?.length || 0) : 0;
      dbInfo.textContent = `${productos} productos, ${proveedores} proveedores`;
    }
    if (this.uiManager && typeof this.uiManager.updateSystemIndicators === 'function') this.uiManager.updateSystemIndicators();
  }

  actualizarEstadoCarga(mensaje) { const loadingText = document.getElementById('loadingText'); const loadingDetails = document.getElementById('loadingDetails'); if (loadingText) loadingText.textContent = mensaje; if (loadingDetails) loadingDetails.textContent = this.obtenerDetallesCarga(); console.log(`📋 ${mensaje}`); }

  obtenerDetallesCarga() {
    const productos = this.DBManager && this.DBManager.DB ? (this.DBManager.DB.productos?.length || 0) : 0;
    const proveedores = this.DBManager && this.DBManager.DB ? (this.DBManager.DB.proveedores?.length || 0) : 0;
    return `Productos: ${productos} | Proveedores: ${proveedores} | Memoria: ${Math.round(performance.memory?.usedJSHeapSize / 1048576) || 'N/D'}MB`;
  }

  ocultarPantallaCarga() { const loadingOverlay = document.getElementById('loadingOverlay'); const appContainer = document.getElementById('appContainer'); if (loadingOverlay) { loadingOverlay.style.opacity = '0'; const timeoutId = setTimeout(() => { loadingOverlay.style.display = 'none'; if (appContainer) appContainer.style.display = 'block'; }, 500); this.timeoutIds.push(timeoutId); } else if (appContainer) appContainer.style.display = 'block'; }

  mostrarErrorInicializacion(error) { const loadingOverlay = document.getElementById('loadingOverlay'); if (loadingOverlay) { loadingOverlay.innerHTML = `<div style="text-align: center; color: var(--error); padding: 40px;"><div style="font-size: 48px; margin-bottom: 20px;">❌</div><h2>Error al inicializar el sistema</h2><p style="margin: 20px 0; font-family: monospace; background: rgba(255,255,255,0.1); padding: 10px; border-radius: 4px;">${error.message}</p><div style="margin: 20px 0;"><button onclick="location.reload()" class="btn primary" style="margin: 5px;">🔄 Reintentar</button><button onclick="window.location.href = 'index.html'" class="btn ghost" style="margin: 5px;">🏠 Volver al Inicio</button></div><small>Si el problema persiste, contacte al administrador del sistema.</small></div>`; } console.error('💥 ERROR DE INICIALIZACIÓN:', error); }

  destruir() { this.timeoutIds.forEach(id => clearTimeout(id)); this.timeoutIds = []; }
}

console.log('✅ sistema-inicializacion.js cargado');
