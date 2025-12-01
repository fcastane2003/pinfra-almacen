// js/init-compat.js — Minimal compat wrapper (DI-first)
// Re-exports DI-first SistemaInicializacion; no other logic.
import { SistemaInicializacion } from './sistema-inicializacion.js';
export { SistemaInicializacion };
export default SistemaInicializacion;

// Diagnostic message
if (typeof console !== 'undefined') console.log('📦 init-compat.js (compat wrapper) loaded');
