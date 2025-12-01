// js/purchase-suggestions.js - Sistema de sugerencias CORREGIDO
console.log('💡 Cargando Sistema de Sugerencias CORREGIDO...');

export class SistemaSugerenciasCompra {
    constructor({ DBManager = null, uiUtils = null, sistemaAuditoria = null, SystemUtils = null, uiManager = null } = {}) {
        this.sugerencias = [];
        this.ultimaActualizacion = null;
        this.config = {
            factorReposicion: 3,
            considerarLeadTime: false,
            margenSeguridad: 1.2
        };
        this.inicializado = false;
        this.DBManager = DBManager;
        this.uiUtils = uiUtils;
        this.sistemaAuditoria = sistemaAuditoria;
        this.uiManager = uiManager;
        this.SystemUtils = SystemUtils;
    }

    inicializar() {
        if (this.inicializado) {
            console.warn('⚠️ Sistema de sugerencias ya inicializado');
            return;
        }
        
        console.log('✅ Sistema de sugerencias inicializado');
        this.inicializado = true;
        
        // Verificar que tenemos acceso a los datos
        const db = this.DBManager && this.DBManager.DB ? this.DBManager.DB : (function(){ try { return JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}') } catch(e) { return null } })();
        if (!db || !db.productos) {
            console.warn('⚠️ No hay datos disponibles para sugerencias');
        }
    }

    actualizarSugerencias() {
        console.log('💡 Actualizando sugerencias de compra...');
        
        if (!this.verificarDatos()) {
            console.warn('⚠️ No se pueden calcular sugerencias - datos no disponibles');
            this.sugerencias = [];
            this.actualizarInterfaz();
            return;
        }
        
        this.calcularSugerencias();
        this.actualizarInterfaz();
        this.ultimaActualizacion = new Date().toISOString();
    }

    verificarDatos() {
        const db = this.DBManager && this.DBManager.DB ? this.DBManager.DB : null;
        return db && db.productos && Array.isArray(db.productos);
    }

    calcularSugerencias() {
        if (!this.verificarDatos()) {
            console.warn('⚠️ No hay datos para calcular sugerencias');
            this.sugerencias = [];
            return [];
        }

        const inventario = this.DBManager && this.DBManager.DB ? this.DBManager.DB.productos : [];
        const sugerencias = [];

        inventario.forEach(producto => {
            const sugerencia = this.analizarProducto(producto);
            if (sugerencia) {
                sugerencias.push(sugerencia);
            }
        });

        // Ordenar por prioridad (más crítico primero)
        this.sugerencias = sugerencias.sort((a, b) => b.prioridad - a.prioridad);
        
        console.log(`📊 ${sugerencias.length} sugerencias calculadas`);
        
        // Registrar en auditoría si hay sugerencias críticas
        const criticas = sugerencias.filter(s => s.nivelCritico >= 4).length;
        const auditoria = this.sistemaAuditoria || null;
        if (criticas > 0 && auditoria && typeof auditoria.registrar === 'function') {
            auditoria.registrar('SUGERENCIAS_CALCULADAS', 
                `${sugerencias.length} sugerencias, ${criticas} críticas`, 'info');
        }
        
        return this.sugerencias;
    }

    analizarProducto(producto) {
        if (!producto || !producto.id) return null;

        const cantidadActual = producto.cantidad || 0;
        const stockMinimo = producto.stockMinimo || 1;
        const unidad = producto.unidad || 'Pza';

        // Producto agotado - CRÍTICO
        if (cantidadActual === 0) {
            return {
                id: 'sug_' + Date.now() + '_' + producto.id,
                productoId: producto.id,
                productoNombre: producto.nombre,
                cantidadActual: 0,
                stockMinimo: stockMinimo,
                cantidadSugerida: stockMinimo * this.config.factorReposicion,
                nivelCritico: 5,
                mensaje: '🔴 PRODUCTO AGOTADO - Reposición urgente requerida',
                prioridad: 100,
                unidad: unidad,
                tipo: 'agotado',
                fechaCalculo: new Date().toISOString()
            };
        }

        // Producto por debajo del stock mínimo - ALTA PRIORIDAD
        if (cantidadActual <= stockMinimo) {
            const cantidadNecesaria = (stockMinimo * this.config.factorReposicion) - cantidadActual;
            
            return {
                id: 'sug_' + Date.now() + '_' + producto.id,
                productoId: producto.id,
                productoNombre: producto.nombre,
                cantidadActual: cantidadActual,
                stockMinimo: stockMinimo,
                cantidadSugerida: Math.max(1, cantidadNecesaria),
                nivelCritico: 4,
                mensaje: '🟡 STOCK BAJO - Por debajo del nivel mínimo',
                prioridad: 80,
                unidad: unidad,
                tipo: 'bajo',
                fechaCalculo: new Date().toISOString()
            };
        }

        // Producto cercano al stock mínimo - MEDIA PRIORIDAD
        const margen = stockMinimo * 1.5;
        if (cantidadActual <= margen) {
            const cantidadNecesaria = (stockMinimo * this.config.factorReposicion * 0.5) - cantidadActual;
            
            return {
                id: 'sug_' + Date.now() + '_' + producto.id,
                productoId: producto.id,
                productoNombre: producto.nombre,
                cantidadActual: cantidadActual,
                stockMinimo: stockMinimo,
                cantidadSugerida: Math.max(1, cantidadNecesaria),
                nivelCritico: 3,
                mensaje: '🟠 STOCK POR DEBAJO DEL MARGEN - Considerar reposición',
                prioridad: 60,
                unidad: unidad,
                tipo: 'advertencia',
                fechaCalculo: new Date().toISOString()
            };
        }

        // Producto con buen stock pero podría optimizarse - BAJA PRIORIDAD
        if (cantidadActual <= stockMinimo * 2) {
            return {
                id: 'sug_' + Date.now() + '_' + producto.id,
                productoId: producto.id,
                productoNombre: producto.nombre,
                cantidadActual: cantidadActual,
                stockMinimo: stockMinimo,
                cantidadSugerida: Math.max(1, stockMinimo),
                nivelCritico: 2,
                mensaje: '🔵 STOCK ADECUADO - Reposición opcional',
                prioridad: 40,
                unidad: unidad,
                tipo: 'optimizacion',
                fechaCalculo: new Date().toISOString()
            };
        }

        return null;
    }

    actualizarInterfaz() {
        console.log('🎨 Actualizando interfaz de sugerencias');
        
        // CORRECCIÓN: Cambiar 'sugerenciasContainer' por 'sugerenciasContent'
        const sugerenciasContainer = document.getElementById('sugerenciasContent');
        
        if (!sugerenciasContainer) {
            console.warn('⚠️ No se encontró contenedor de sugerencias');
            return;
        }

        if (this.sugerencias.length === 0) {
            sugerenciasContainer.innerHTML = `
                <div class="sugerencia-item" style="background: var(--bg-secondary); padding: 20px; text-align: center; border-radius: 8px;">
                    <div style="font-size: 48px; margin-bottom: 10px;">✅</div>
                    <h3 style="margin: 0 0 10px 0; color: var(--success);">Stock en buen estado</h3>
                    <p style="margin: 0; color: var(--text-muted);">No se requieren acciones inmediatas de reposición</p>
                </div>
            `;
            return;
        }

        // Renderizar sugerencias
        sugerenciasContainer.innerHTML = this.sugerencias.map(sugerencia => {
            const colores = {
                5: 'var(--error)',
                4: 'var(--warning)',
                3: 'var(--warning)',
                2: 'var(--info)'
            };

            const iconos = {
                5: '🔴',
                4: '🟠', 
                3: '🟡',
                2: '🔵'
            };

            return `
                <div class="sugerencia-item" style="
                    background: var(--bg-card);
                    border-left: 4px solid ${colores[sugerencia.nivelCritico] || 'var(--border)'};
                    padding: 15px;
                    margin-bottom: 10px;
                    border-radius: 4px;
                    box-shadow: var(--shadow);
                    border: 1px solid var(--border);
                ">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
                        <div style="flex: 1;">
                            <strong style="display: block; margin-bottom: 5px; color: var(--text);">
                                ${iconos[sugerencia.nivelCritico] || '⚪'} ${this.escapeHtml(sugerencia.productoNombre)}
                            </strong>
                            <div style="font-size: 0.9em; color: var(--text-muted);">
                                ID: ${this.escapeHtml(sugerencia.productoId)} | 
                                Stock actual: ${sugerencia.cantidadActual} ${this.escapeHtml(sugerencia.unidad)} | 
                                Mínimo: ${sugerencia.stockMinimo} ${this.escapeHtml(sugerencia.unidad)}
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="font-size: 1.2em; font-weight: bold; color: ${colores[sugerencia.nivelCritico]};">
                                +${sugerencia.cantidadSugerida} ${this.escapeHtml(sugerencia.unidad)}
                            </div>
                        </div>
                    </div>
                    <div style="color: ${colores[sugerencia.nivelCritico]}; font-size: 0.9em; margin-bottom: 10px;">
                        ${sugerencia.mensaje}
                    </div>
                    <div style="display: flex; gap: 10px;">
                        <button class="btn small apply-suggestion" data-suggestion-id="${sugerencia.id}" style="background: var(--success); color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">
                            ✅ Aplicar
                        </button>
                        <button class="btn small skip-suggestion" data-suggestion-id="${sugerencia.id}" style="background: var(--secondary); color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">
                            ⏭️ Omitir
                        </button>
                    </div>
                </div>
            `;
        }).join('');
    }

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    aplicarSugerencia(sugerenciaId) {
        const sugerencia = this.sugerencias.find(s => s.id === sugerenciaId);
        if (!sugerencia) {
            console.warn('⚠️ Sugerencia no encontrada:', sugerenciaId);
            this.mostrarNotificacion('Sugerencia no encontrada', 'error');
            return;
        }

        // Buscar el producto en la base de datos
        const producto = this.DBManager?.DB?.productos?.find(p => p.id === sugerencia.productoId) || (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return db.productos?.find(p => p.id === sugerencia.productoId); } catch(e){ return undefined } })();
        if (!producto) {
            console.error('❌ Producto no encontrado:', sugerencia.productoId);
            this.mostrarNotificacion('Producto no encontrado', 'error');
            return;
        }

        // Actualizar la cantidad del producto
        const cantidadAnterior = producto.cantidad || 0;
        producto.cantidad = cantidadAnterior + sugerencia.cantidadSugerida;

        // Guardar cambios
        this.guardarCambios();

        console.log(`✅ Sugerencia aplicada: ${sugerencia.productoNombre} +${sugerencia.cantidadSugerida}`);

                const auditoria = this.sistemaAuditoria || null;
            if (auditoria && typeof auditoria.registrar === 'function') {
                auditoria.registrar('SUGERENCIA_APLICADA', `Producto: ${sugerencia.productoNombre} - Cantidad agregada: ${sugerencia.cantidadSugerida} ${sugerencia.unidad}`, 'info');
            }

        // Mostrar notificación
        this.mostrarNotificacion(
            `Stock de ${sugerencia.productoNombre} actualizado: +${sugerencia.cantidadSugerida} ${sugerencia.unidad}`,
            'success'
        );

        // Recargar la interfaz
        this.actualizarSugerencias();
        
        // Actualizar UI si está disponible
        const uiManager = this.uiManager || null;
        if (uiManager && typeof uiManager.renderProductos === 'function') {
            uiManager.renderProductos();
        }
        const uiManager2 = this.uiManager || null;
        if (uiManager2 && typeof uiManager2.updateSystemIndicators === 'function') {
            uiManager2.updateSystemIndicators();
        }
    }

    async guardarCambios() {
        if (this.DBManager && typeof this.DBManager.guardarBaseDeDatos === 'function') {
            return await this.DBManager.guardarBaseDeDatos();
        } else if (this.DBManager && typeof this.DBManager.guardarBaseDeDatos === 'function') {
            return await this.DBManager.guardarBaseDeDatos();
        } else {
            // Fallback
            // Save current DB snapshot to localStorage when DBManager is not available
            const snapshot = this.DBManager && this.DBManager.DB ? this.DBManager.DB : (function(){ try { return JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); } catch(e) { return {}; } })();
            localStorage.setItem('pinfraAlmacenDB', JSON.stringify(snapshot));
            return true;
        }
    }

    omitirSugerencia(sugerenciaId) {
        const sugerenciaIndex = this.sugerencias.findIndex(s => s.id === sugerenciaId);
        if (sugerenciaIndex === -1) {
            console.warn('⚠️ Sugerencia no encontrada:', sugerenciaId);
            this.mostrarNotificacion('Sugerencia no encontrada', 'error');
            return;
        }

        const sugerencia = this.sugerencias[sugerenciaIndex];
        this.sugerencias.splice(sugerenciaIndex, 1);

        console.log(`⏭️ Sugerencia omitida: ${sugerencia.productoNombre}`);

            const auditoria = this.sistemaAuditoria || null;
            if (auditoria && typeof auditoria.registrar === 'function') {
                auditoria.registrar('SUGERENCIA_OMITIDA', `Producto: ${sugerencia.productoNombre}`, 'info');
            }

        this.mostrarNotificacion(`Sugerencia omitida: ${sugerencia.productoNombre}`, 'info');

        // Actualizar interfaz
        this.actualizarInterfaz();
    }

    obtenerResumen() {
        const total = this.sugerencias.length;
        const criticas = this.sugerencias.filter(s => s.nivelCritico >= 4).length;
        const advertencias = this.sugerencias.filter(s => s.nivelCritico === 3).length;
        const optimizaciones = this.sugerencias.filter(s => s.nivelCritico <= 2).length;

        return {
            total,
            criticas,
            advertencias,
            optimizaciones,
            ultimaActualizacion: this.ultimaActualizacion
        };
    }

    exportarSugerencias() {
        try {
            const datos = {
                sugerencias: this.sugerencias,
                resumen: this.obtenerResumen(),
                fechaExportacion: new Date().toISOString(),
                totalProductos: (this.DBManager?.DB?.productos?.length ?? (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return (db.productos && db.productos.length) || 0 } catch(e){ return 0 } })()),
                configuracion: this.config
            };

            const contenido = JSON.stringify(datos, null, 2);
            const blob = new Blob([contenido], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `sugerencias-compra-${new Date().toISOString().split('T')[0]}.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            console.log('✅ Sugerencias exportadas');

            // Registrar en auditoría
            const auditoriaExport = this.sistemaAuditoria || null;
            if (auditoriaExport && typeof auditoriaExport.registrar === 'function') {
                auditoriaExport.registrar('SUGERENCIAS_EXPORTADAS', `${this.sugerencias.length} sugerencias exportadas`, 'info');
            }

            this.mostrarNotificacion('Sugerencias exportadas correctamente', 'success');

            return true;

        } catch (error) {
            console.error('❌ Error exportando sugerencias:', error);
            this.mostrarNotificacion('Error al exportar sugerencias', 'error');
            return false;
        }
    }

    generarOrdenesCompra() {
        const sugerenciasCriticas = this.sugerencias.filter(s => s.nivelCritico >= 4);
        
        if (sugerenciasCriticas.length === 0) {
            this.mostrarNotificacion('No hay sugerencias críticas para generar órdenes de compra', 'warning');
            return;
        }

        let contenido = 'ÓRDENES DE COMPRA - SISTEMA PINFRA\n';
        contenido += '=====================================\n';
        contenido += `Fecha: ${new Date().toLocaleDateString()}\n`;
        contenido += `Total de productos: ${sugerenciasCriticas.length}\n\n`;

        sugerenciasCriticas.forEach((sugerencia, index) => {
            contenido += `${index + 1}. ${sugerencia.productoNombre}\n`;
            contenido += `   ID: ${sugerencia.productoId}\n`;
            contenido += `   Cantidad a comprar: ${sugerencia.cantidadSugerida} ${sugerencia.unidad}\n`;
            contenido += `   Stock actual: ${sugerencia.cantidadActual} ${sugerencia.unidad}\n`;
            contenido += `   Stock mínimo: ${sugerencia.stockMinimo} ${sugerencia.unidad}\n`;
            contenido += `   Prioridad: ${sugerencia.nivelCritico}/5\n`;
            contenido += `   Observaciones: ${sugerencia.mensaje}\n\n`;
        });

        const blob = new Blob([contenido], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `ordenes-compra-${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        // Registrar en auditoría
        const auditoriaOrdenes = this.sistemaAuditoria || null;
        if (auditoriaOrdenes && typeof auditoriaOrdenes.registrar === 'function') {
            auditoriaOrdenes.registrar('ORDENES_COMPRA_GENERADAS', `${sugerenciasCriticas.length} órdenes de compra generadas`, 'info');
        }

        this.mostrarNotificacion(`${sugerenciasCriticas.length} órdenes de compra generadas`, 'success');
    }

    configurar(factorReposicion = null, margenSeguridad = null) {
        if (factorReposicion !== null) {
            this.config.factorReposicion = Math.max(1, factorReposicion);
        }
        if (margenSeguridad !== null) {
            this.config.margenSeguridad = Math.max(1, margenSeguridad);
        }

        console.log('⚙️ Configuración de sugerencias actualizada:', this.config);
        
        // Registrar cambio de configuración
        const audCfg = this.sistemaAuditoria || null;
        if (audCfg && typeof audCfg.registrar === 'function') {
            audCfg.registrar('CONFIG_SUGERENCIAS_ACTUALIZADA', `Factor: ${this.config.factorReposicion}, Margen: ${this.config.margenSeguridad}`, 'info');
        }

        this.actualizarSugerencias();
    }

    mostrarNotificacion(mensaje, tipo = 'info') {
        console.log(`📢 ${tipo.toUpperCase()}: ${mensaje}`);
        
        // Intentar usar SystemUtils si está disponible
        const sysUtils = this.SystemUtils || null;
        if (sysUtils && typeof sysUtils.showNotification === 'function') {
            sysUtils.showNotification(mensaje, tipo);
            return;
        }
        
        // Intentar usar uiManager si está disponible (DI preferido)
        const uiMgr = this.uiManager || null;
        if (uiMgr && typeof uiMgr.showToast === 'function') {
            uiMgr.showToast(mensaje, tipo);
            return;
        }
        
        // Fallback: usar toast del DOM
        const toast = document.getElementById('toast');
        if (toast) {
            toast.textContent = mensaje;
            toast.className = 'toast';
            
            const colores = {
                'error': '#e74c3c',
                'success': '#27ae60', 
                'warning': '#f39c12',
                'info': '#3498db'
            };
            
            toast.style.background = colores[tipo] || colores.info;
            toast.classList.remove('hidden');
            
            setTimeout(() => {
                toast.classList.add('hidden');
            }, 4000);
        } else {
            // Fallback final: console
            console.log(`[${tipo.toUpperCase()}] ${mensaje}`);
        }
    }

    obtenerEstadisticasDetalladas() {
        const productos = this.DBManager?.DB?.productos || (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return db.productos || [] } catch(e) { return [] } })();
        const totalProductos = productos.length;
        const productosConStockBajo = productos.filter(p => p.cantidad > 0 && p.cantidad <= (p.stockMinimo || 1)).length;
        const productosAgotados = productos.filter(p => p.cantidad === 0).length;
        const productosConStockOptimo = productos.filter(p => p.cantidad > (p.stockMinimo || 1) * 2).length;

        return {
            totalProductos,
            productosConStockBajo,
            productosAgotados,
            productosConStockOptimo,
            sugerenciasActivas: this.sugerencias.length,
            ultimaActualizacion: this.ultimaActualizacion,
            configuracion: this.config
        };
    }

    reiniciar() {
        this.sugerencias = [];
        this.ultimaActualizacion = null;
        console.log('🔄 Sistema de sugerencias reiniciado');
        
        const audReset3 = this.sistemaAuditoria || null;
        if (audReset3 && typeof audReset3.registrar === 'function') {
            audReset3.registrar('SUGERENCIAS_REINICIADAS', 'Sistema de sugerencias reiniciado', 'info');
        }
    }
}

// Inicializar sistema de sugerencias
// Export only the class, main.js will create the instance if needed

console.log('✅ Sistema de sugerencias CORREGIDO cargado');

// Compatibilidad CommonJS para tests
// CommonJS fallback
// ES Modules only - CommonJS removed