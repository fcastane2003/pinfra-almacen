// js/audit-log.js - Sistema de auditoría MEJORADO
console.log('📝 Cargando Sistema de Auditoría MEJORADO...');

// Export class SistemaAuditoriaPinfra as ES module
export class SistemaAuditoriaPinfra {
    constructor({ SystemUtils = null } = {}) {
            this.registros = [];
            this.maxRegistros = 1000;
            this.niveles = {
                debug: 0,
                info: 1,
                warn: 2,
                error: 3,
                critical: 4
            };
            this.nivelActual = 'info';
            this.SystemUtils = SystemUtils || null;
            this.cargarAuditoria();
        }

        inicializar() {
            console.log('✅ Auditoría inicializada');
        }

        cargarAuditoria() {
            try {
                const auditoriaGuardada = localStorage.getItem('auditoriaPinfra');
                if (auditoriaGuardada) {
                    this.registros = JSON.parse(auditoriaGuardada);
                    console.log(`📋 ${this.registros.length} registros de auditoría cargados`);
                }
            } catch (error) {
                console.error('❌ Error cargando auditoría:', error);
                this.registros = [];
            }
        }

        guardarAuditoria() {
            try {
                localStorage.setItem('auditoriaPinfra', JSON.stringify(this.registros));
                return true;
            } catch (error) {
                console.error('❌ Error guardando auditoría:', error);
                return false;
            }
        }

        registrar(accion, detalles, nivel = 'info', usuario = 'sistema') {
            // Verificar nivel de log
            if (this.niveles[nivel] < this.niveles[this.nivelActual]) {
                return null;
            }

            const registro = {
                id: 'audit_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9),
                timestamp: new Date().toISOString(),
                usuario: usuario,
                accion: accion,
                detalles: detalles,
                nivel: nivel,
                userAgent: navigator.userAgent,
                url: (typeof window !== 'undefined' ? window.location.href : null)
            };

            this.registros.unshift(registro);
            
            // Limitar registros
            if (this.registros.length > this.maxRegistros) {
                this.registros = this.registros.slice(0, this.maxRegistros);
            }
            
            this.guardarAuditoria();
            
            // Log en consola según nivel
            const emoji = this.getEmojiForLevel(nivel);
            console.log(`${emoji} AUDITORÍA [${nivel.toUpperCase()}]: ${accion}`, detalles);
            
            return registro.id;
        }

        getEmojiForLevel(nivel) {
            const emojis = {
                debug: '🔍',
                info: 'ℹ️',
                warn: '⚠️',
                error: '❌',
                critical: '🚨'
            };
            return emojis[nivel] || '📝';
        }

        obtenerRegistros(filtros = {}) {
            let registrosFiltrados = [...this.registros];

            // Aplicar filtros
            if (filtros.nivel) {
                registrosFiltrados = registrosFiltrados.filter(r => r.nivel === filtros.nivel);
            }

            if (filtros.usuario) {
                registrosFiltrados = registrosFiltrados.filter(r => r.usuario === filtros.usuario);
            }

            if (filtros.accion) {
                registrosFiltrados = registrosFiltrados.filter(r => r.accion.includes(filtros.accion));
            }

            if (filtros.fechaInicio) {
                registrosFiltrados = registrosFiltrados.filter(r => new Date(r.timestamp) >= new Date(filtros.fechaInicio));
            }

            if (filtros.fechaFin) {
                registrosFiltrados = registrosFiltrados.filter(r => new Date(r.timestamp) <= new Date(filtros.fechaFin));
            }

            if (filtros.limite) {
                registrosFiltrados = registrosFiltrados.slice(0, filtros.limite);
            }

            return registrosFiltrados;
        }

        obtenerEstadisticas() {
            const stats = {
                total: this.registros.length,
                porNivel: {},
                porUsuario: {},
                porAccion: {},
                ultimaActualizacion: new Date().toISOString()
            };

            // Contar por nivel
            this.registros.forEach(registro => {
                stats.porNivel[registro.nivel] = (stats.porNivel[registro.nivel] || 0) + 1;
                stats.porUsuario[registro.usuario] = (stats.porUsuario[registro.usuario] || 0) + 1;
                
                const accionBase = registro.accion.split('_')[0];
                stats.porAccion[accionBase] = (stats.porAccion[accionBase] || 0) + 1;
            });

            return stats;
        }

        exportarAuditoria(formato = 'json') {
            try {
                let contenido = '';
                let nombreArchivo = '';
                let tipoMime = '';

                switch (formato) {
                    case 'json':
                        contenido = JSON.stringify(this.registros, null, 2);
                        nombreArchivo = `auditoria-pinfra-${new Date().toISOString().split('T')[0]}.json`;
                        tipoMime = 'application/json';
                        break;

                    case 'csv':
                        contenido = this.convertirACSV();
                        nombreArchivo = `auditoria-pinfra-${new Date().toISOString().split('T')[0]}.csv`;
                        tipoMime = 'text/csv';
                        break;

                    default:
                        throw new Error('Formato no soportado');
                }

                const blob = new Blob([contenido], { type: tipoMime });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = nombreArchivo;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);

                // Registrar exportación
                this.registrar('AUDITORIA_EXPORTADA', `Formato: ${formato} - Registros: ${this.registros.length}`, 'info');

                return true;

            } catch (error) {
                console.error('❌ Error exportando auditoría:', error);
                return false;
            }
        }

        convertirACSV() {
            const headers = ['Timestamp', 'Usuario', 'Acción', 'Detalles', 'Nivel'];
            let csv = headers.join(',') + '\n';

            this.registros.forEach(registro => {
                const fila = [
                    registro.timestamp,
                    registro.usuario,
                    registro.accion,
                    `"${(registro.detalles || '').toString().replace(/"/g, '""')}"`,
                    registro.nivel
                ];
                csv += fila.join(',') + '\n';
            });

            return csv;
        }

        limpiarAuditoria() {
            if (confirm('¿Está seguro de que desea limpiar todos los registros de auditoría? Esta acción no se puede deshacer.')) {
                this.registros = [];
                this.guardarAuditoria();
                console.log('🧹 Auditoría limpiada');
                
                // Registrar la limpieza
                this.registrar('AUDITORIA_LIMPIADA', 'Todos los registros fueron eliminados', 'warn');
                
                return true;
            }
            return false;
        }

        buscarRegistros(termino) {
            if (!termino) return this.registros;

            const terminoLower = termino.toLowerCase();
            return this.registros.filter(registro =>
                registro.accion.toLowerCase().includes(terminoLower) ||
                registro.detalles.toLowerCase().includes(terminoLower) ||
                registro.usuario.toLowerCase().includes(terminoLower) ||
                registro.nivel.toLowerCase().includes(terminoLower)
            );
        }

        // Métodos de configuración
        setNivelLog(nivel) {
            if (this.niveles.hasOwnProperty(nivel)) {
                this.nivelActual = nivel;
                console.log(`🎚️ Nivel de log cambiado a: ${nivel}`);
                return true;
            }
            return false;
        }

        setMaxRegistros(max) {
            if (max >= 100 && max <= 10000) {
                this.maxRegistros = max;
                console.log(`📊 Máximo de registros cambiado a: ${max}`);
                return true;
            }
            return false;
        }

        // Método para obtener resumen de actividades recientes
        obtenerResumenReciente(horas = 24) {
            const fechaLimite = new Date(Date.now() - (horas * 60 * 60 * 1000));
            const registrosRecientes = this.registros.filter(r => new Date(r.timestamp) >= fechaLimite);

            const resumen = {
                total: registrosRecientes.length,
                errores: registrosRecientes.filter(r => r.nivel === 'error' || r.nivel === 'critical').length,
                advertencias: registrosRecientes.filter(r => r.nivel === 'warn').length,
                actividades: registrosRecientes.slice(0, 10) // Últimas 10 actividades
            };

            return resumen;
        }
    }

    // Export only the class, main.js will create the instance if needed
}

console.log('✅ Sistema de auditoría MEJORADO cargado');

// Compatibilidad CommonJS para tests
// CommonJS fallback
// ES Modules only - CommonJS removed