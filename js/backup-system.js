// js/backup-system.js - Sistema de backup MEJORADO
console.log('💾 Cargando Sistema de Backup MEJORADO...');

// Export Backups system class
export class BackupSystem {
    constructor({ DBManager = null, SystemUtils = null, sistemaAuditoria = null, uiManager = null } = {}) {
            this.backups = [];
            this.maxBackups = 10;
            this.autoBackupEnabled = true;
            this.DBManager = DBManager || null;
            this.SystemUtils = SystemUtils || null;
            this.sistemaAuditoria = sistemaAuditoria;
            this.uiManager = uiManager;
            this.cargarBackups();
        }

        inicializar() {
            console.log('✅ Sistema de backup inicializado');
            
            // Configurar backup automático cada 30 minutos
            if (this.autoBackupEnabled) {
                setInterval(() => {
                    this.crearBackup('automatico');
                }, 30 * 60 * 1000); // 30 minutos
            }
        }

        cargarBackups() {
            try {
                const backupsGuardados = localStorage.getItem('pinfraAlmacenBackups');
                if (backupsGuardados) {
                    this.backups = JSON.parse(backupsGuardados);
                    console.log(`📦 ${this.backups.length} backups cargados`);
                }
            } catch (error) {
                console.error('❌ Error cargando backups:', error);
                this.backups = [];
            }
        }

        guardarBackups() {
            try {
                localStorage.setItem('pinfraAlmacenBackups', JSON.stringify(this.backups));
                return true;
            } catch (error) {
                console.error('❌ Error guardando backups:', error);
                return false;
            }
        }

        crearBackup(motivo = 'manual') {
            const db = this.DBManager && this.DBManager.DB ? this.DBManager.DB : (function(){ try { return JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); } catch(e) { return null; } })();
            if (!db) {
                console.error('❌ No se puede crear backup: Base de datos no disponible');
                return null;
            }

            try {
                const timestamp = new Date();
                const backup = {
                    id: 'backup_' + timestamp.getTime(),
                    fecha: timestamp.toISOString(),
                    motivo: motivo,
                    datos: JSON.parse(JSON.stringify(db)), // Deep clone
                    tamaño: 0,
                    version: db.configuracion?.version || 'desconocida'
                };

                // Calcular tamaño
                backup.tamaño = new Blob([JSON.stringify(backup.datos)]).size;

                this.backups.unshift(backup);
                
                // Limitar número de backups
                if (this.backups.length > this.maxBackups) {
                    const removed = this.backups.splice(this.maxBackups);
                    console.log(`🧹 ${removed.length} backups antiguos removidos`);
                }

                this.guardarBackups();

                console.log(`✅ Backup creado: ${motivo} (${backup.tamaño} bytes)`);
                
                // Registrar en auditoría
                const auditoria = this.sistemaAuditoria || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.sistemaAuditoria) || null;
                    if (auditoria && typeof auditoria.registrar === 'function') {
                        auditoria.registrar('BACKUP_CREADO', `Backup: ${motivo} - Productos: ${backup.datos.productos.length}`, 'info');
                    }
                
                return backup.id;

            } catch (error) {
                console.error('❌ Error al crear backup:', error);
                return null;
            }
        }

        restaurarBackup(backupId) {
            try {
                const backup = this.backups.find(b => b.id === backupId);
                if (!backup) {
                    throw new Error('Backup no encontrado');
                }

                if (!confirm(`¿Está seguro de que desea restaurar el backup del ${new Date(backup.fecha).toLocaleString()}? Esto sobreescribirá todos los datos actuales.`)) {
                    return false;
                }

                // Crear backup actual antes de restaurar
                this.crearBackup('antes_de_restaurar');

                // Restaurar datos
                if (this.DBManager && this.DBManager.DB) {
                    // Update DBManager with restored data and persist
                    this.DBManager.DB = JSON.parse(JSON.stringify(backup.datos));
                    if (typeof this.DBManager.guardarBaseDeDatos === 'function') this.DBManager.guardarBaseDeDatos().catch(console.error);
                } else {
                    // No DBManager - persist fallback to localStorage
                    localStorage.setItem('pinfraAlmacenDB', JSON.stringify(backup.datos));
                }

                console.log('✅ Backup restaurado correctamente');
                
                // Registrar en auditoría
                const auditoria = this.sistemaAuditoria || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.sistemaAuditoria) || null;
                if (auditoria && typeof auditoria.registrar === 'function') {
                    auditoria.registrar('BACKUP_RESTAURADO', `Backup restaurado: ${backup.motivo} - ${backup.fecha}`, 'warn');
                }

                // Recargar la interfaz
                const uiManager = this.uiManager || null;
                if (uiManager) {
                    uiManager.renderCurrentView();
                    uiManager.updateSystemIndicators();
                }

                const systemUtils = this.SystemUtils || null;
                if (systemUtils && typeof systemUtils.showNotification === 'function') {
                    systemUtils.showNotification('Backup restaurado correctamente', 'success');
                }

                return true;

            } catch (error) {
                console.error('❌ Error restaurando backup:', error);
                
                if (systemUtils && typeof systemUtils.showNotification === 'function') {
                    systemUtils.showNotification('Error al restaurar backup', 'error');
                }
                
                return false;
            }
        }

        eliminarBackup(backupId) {
            try {
                const backupIndex = this.backups.findIndex(b => b.id === backupId);
                if (backupIndex === -1) {
                    throw new Error('Backup no encontrado');
                }

                const backup = this.backups[backupIndex];
                
                if (!confirm(`¿Está seguro de que desea eliminar el backup del ${new Date(backup.fecha).toLocaleString()}?`)) {
                    return false;
                }

                this.backups.splice(backupIndex, 1);
                this.guardarBackups();

                console.log('✅ Backup eliminado');
                
                // Registrar en auditoría
                const auditoria = this.sistemaAuditoria || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.sistemaAuditoria) || null;
                if (auditoria && typeof auditoria.registrar === 'function') {
                    auditoria.registrar('BACKUP_ELIMINADO', `Backup eliminado: ${backup.motivo} - ${backup.fecha}`, 'warn');
                }

                return true;

            } catch (error) {
                console.error('❌ Error eliminando backup:', error);
                return false;
            }
        }

        obtenerBackups() {
            return this.backups.map(backup => ({
                id: backup.id,
                fecha: backup.fecha,
                motivo: backup.motivo,
                tamaño: backup.tamaño,
                productos: backup.datos.productos.length,
                version: backup.version
            }));
        }

        exportarBackup(backupId) {
            try {
                const backup = this.backups.find(b => b.id === backupId);
                if (!backup) {
                    throw new Error('Backup no encontrado');
                }

                const contenido = JSON.stringify(backup, null, 2);
                const blob = new Blob([contenido], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `pinfra-backup-${backup.id}.json`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);

                console.log('✅ Backup exportado');
                return true;

            } catch (error) {
                console.error('❌ Error exportando backup:', error);
                return false;
            }
        }

        importarBackup(file) {
            return new Promise((resolve, reject) => {
                const reader = new FileReader();
                
                reader.onload = (e) => {
                    try {
                        const backupData = JSON.parse(e.target.result);
                        
                        // Validar estructura del backup
                        if (!backupData.datos || !backupData.datos.productos) {
                            throw new Error('Archivo de backup inválido');
                        }

                        // Agregar a la lista de backups
                        backupData.id = 'backup_importado_' + Date.now();
                        backupData.fecha = new Date().toISOString();
                        backupData.motivo = 'importado';
                        backupData.tamaño = new Blob([e.target.result]).size;

                        this.backups.unshift(backupData);
                        this.guardarBackups();

                        console.log('✅ Backup importado correctamente');
                        resolve(backupData.id);

                    } catch (error) {
                        console.error('❌ Error importando backup:', error);
                        reject(error);
                    }
                };
                
                reader.onerror = (error) => {
                    console.error('❌ Error leyendo archivo:', error);
                    reject(error);
                };
                
                reader.readAsText(file);
            });
        }

        limpiarBackupsAntiguos() {
            const initialCount = this.backups.length;
            
            if (this.backups.length > this.maxBackups) {
                this.backups = this.backups.slice(0, this.maxBackups);
                this.guardarBackups();
            }
            
            const removed = initialCount - this.backups.length;
            if (removed > 0) {
                console.log(`🧹 ${removed} backups antiguos limpiados`);
            }
            
            return removed;
        }

        getStats() {
            return {
                totalBackups: this.backups.length,
                totalSize: this.backups.reduce((sum, backup) => sum + (backup.tamaño || 0), 0),
                autoBackupEnabled: this.autoBackupEnabled,
                maxBackups: this.maxBackups
            };
        }
    }

    // Inicializar sistema de backup
    // Export only the class, main.js will create the instance if needed
}

console.log('✅ Sistema de backup MEJORADO cargado');

// Compatibilidad CommonJS para tests
// CommonJS fallback
// ES Modules only - CommonJS removed