// js/ui-utils.js - Utilidades de UI centralizadas y optimizadas
console.log('🔧 Cargando UI Utils optimizadas...');

// Export class UIUtils
export class UIUtils {
        constructor() {
            this.cache = new Map();
            this.debounceTimers = new Map();
            this.focusableElements = 'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';
        }

        // ===== SELECTORES CACHEADOS =====
        $(selector, root = document) {
            if (this.cache.has(selector)) {
                return this.cache.get(selector);
            }
            const element = root.querySelector(selector);
            if (element) {
                this.cache.set(selector, element);
            }
            return element;
        }

        $$(selector, root = document) {
            const cacheKey = `all-${selector}`;
            if (this.cache.has(cacheKey)) {
                return this.cache.get(cacheKey);
            }
            const elements = Array.from(root.querySelectorAll(selector));
            this.cache.set(cacheKey, elements);
            return elements;
        }

        clearCache(selector = null) {
            if (selector) {
                this.cache.delete(selector);
                this.cache.delete(`all-${selector}`);
            } else {
                this.cache.clear();
            }
        }

        // ===== MANEJO DE VISIBILIDAD =====
        show(element) {
            if (element) {
                element.classList.remove('hidden');
                element.style.display = '';
            }
            return element;
        }

        hide(element) {
            if (element) {
                element.classList.add('hidden');
            }
            return element;
        }

        toggle(element, force) {
            if (element) {
                if (force !== undefined) {
                    return force ? this.show(element) : this.hide(element);
                }
                element.classList.toggle('hidden');
            }
            return element;
        }

        // ===== MANEJO DE MODALES =====
        showModal(modalElement) {
            if (!modalElement) return null;

            // Guardar elemento activo para restaurar foco
            this.lastActiveElement = document.activeElement;

            // Configurar modal
            modalElement.setAttribute('aria-hidden', 'false');
            modalElement.setAttribute('aria-modal', 'true');
            modalElement.classList.remove('hidden');
            
            // Trap de foco
            this.setupFocusTrap(modalElement);
            
            // Event listener para ESC
            this.escHandler = (e) => {
                if (e.key === 'Escape') {
                    this.hideModal(modalElement);
                }
            };
            document.addEventListener('keydown', this.escHandler);

            // Enfocar primer elemento enfocable
            const firstFocusable = this.getFocusableElements(modalElement)[0];
            if (firstFocusable) {
                firstFocusable.focus();
            }

            return modalElement;
        }

        hideModal(modalElement) {
            if (!modalElement) return null;

            // Remover atributos
            modalElement.setAttribute('aria-hidden', 'true');
            modalElement.removeAttribute('aria-modal');
            modalElement.classList.add('hidden');
            
            // Remover event listeners
            if (this.escHandler) {
                document.removeEventListener('keydown', this.escHandler);
                this.escHandler = null;
            }

            // Restaurar foco
            if (this.lastActiveElement) {
                this.lastActiveElement.focus();
                this.lastActiveElement = null;
            }

            return modalElement;
        }

        setupFocusTrap(modalElement) {
            const focusableElements = this.getFocusableElements(modalElement);
            if (focusableElements.length === 0) return;

            const firstElement = focusableElements[0];
            const lastElement = focusableElements[focusableElements.length - 1];

            this.focusTrapHandler = (e) => {
                if (e.key !== 'Tab') return;

                if (e.shiftKey) {
                    if (document.activeElement === firstElement) {
                        e.preventDefault();
                        lastElement.focus();
                    }
                } else {
                    if (document.activeElement === lastElement) {
                        e.preventDefault();
                        firstElement.focus();
                    }
                }
            };

            modalElement.addEventListener('keydown', this.focusTrapHandler);
        }

        getFocusableElements(container) {
            return Array.from(container.querySelectorAll(this.focusableElements))
                .filter(el => !el.disabled && el.getAttribute('tabindex') !== '-1');
        }

        // ===== DEBOUNCE OPTIMIZADO =====
        debounce(func, wait, immediate = false) {
            const key = func.toString();
            
            return (...args) => {
                const later = () => {
                    this.debounceTimers.delete(key);
                    if (!immediate) func.apply(this, args);
                };
                
                const callNow = immediate && !this.debounceTimers.has(key);
                clearTimeout(this.debounceTimers.get(key));
                this.debounceTimers.set(key, setTimeout(later, wait));
                
                if (callNow) func.apply(this, args);
            };
        }

        // ===== SANITIZACIÓN Y SEGURIDAD =====
        escapeHtml(unsafe) {
            if (typeof unsafe !== 'string') return unsafe;
            return unsafe
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/"/g, "&quot;")
                .replace(/'/g, "&#039;");
        }

        sanitizeForTextContent(unsafe) {
            if (typeof unsafe !== 'string') return String(unsafe);
            const div = document.createElement('div');
            div.textContent = unsafe;
            return div.innerHTML;
        }

        safeSetInnerHTML(element, html) {
            if (!element) return;
            element.innerHTML = this.sanitizeForTextContent(html);
        }

        createSafeElement(tag, content, attributes = {}) {
            const element = document.createElement(tag);
            
            if (content) {
                if (tag === 'script' || tag === 'style') {
                    element.textContent = content;
                } else {
                    element.textContent = this.sanitizeForTextContent(content);
                }
            }
            
            Object.entries(attributes).forEach(([key, value]) => {
                if (key.startsWith('on')) {
                    console.warn(`⚠️ Atributo de evento bloqueado por seguridad: ${key}`);
                    return;
                }
                element.setAttribute(key, value);
            });
            
            return element;
        }

        // ===== RENDERIZADO SEGURO DE LISTAS =====
        renderList(container, items, itemRenderer, options = {}) {
            if (!container) return;

            const { virtualize = false, chunkSize = 50 } = options;
            
            if (virtualize && items.length > chunkSize * 2) {
                this.renderVirtualizedList(container, items, itemRenderer, chunkSize);
            } else {
                this.renderSimpleList(container, items, itemRenderer);
            }
        }

        renderSimpleList(container, items, itemRenderer) {
            const fragment = document.createDocumentFragment();
            
            items.forEach((item, index) => {
                const element = itemRenderer(item, index);
                if (element) {
                    fragment.appendChild(element);
                }
            });
            
            container.innerHTML = '';
            container.appendChild(fragment);
        }

        renderVirtualizedList(container, items, itemRenderer, chunkSize = 50) {
            // Implementación básica de virtualización
            let currentChunk = 0;
            
            const renderChunk = () => {
                const start = currentChunk * chunkSize;
                const end = start + chunkSize;
                const chunk = items.slice(start, end);
                
                this.renderSimpleList(container, chunk, itemRenderer);
                
                if (end < items.length) {
                    currentChunk++;
                    requestIdleCallback(renderChunk);
                }
            };
            
            renderChunk();
        }

        // ===== MANEJO DE EVENTOS =====
        delegateEvent(container, eventType, selector, handler) {
            if (!container) return () => {};
            
            const eventHandler = (event) => {
                let target = event.target;
                while (target && target !== container) {
                    if (target.matches(selector)) {
                        handler.call(target, event, target);
                        return;
                    }
                    target = target.parentElement;
                }
            };
            
            container.addEventListener(eventType, eventHandler);
            
            // Retornar función para remover el listener
            return () => container.removeEventListener(eventType, eventHandler);
        }

        // ===== NOTIFICACIONES Y TOAST =====
        showToast(message, type = 'info', duration = 4000) {
            const toast = this.$('#toast');
            if (!toast) {
                console.log(`[${type.toUpperCase()}] ${message}`);
                return;
            }

            // Configurar toast
            toast.textContent = message;
            toast.className = 'toast';
            
            const colors = {
                success: '#10b981',
                error: '#ef4444',
                warning: '#f59e0b',
                info: '#3b82f6'
            };
            
            toast.style.background = colors[type] || colors.info;
            this.show(toast);

            // Auto-ocultar
            setTimeout(() => {
                this.hide(toast);
            }, duration);
        }

        // ===== VALIDACIÓN DE FORMULARIOS =====
        validateForm(formElement) {
            if (!formElement) return { isValid: false, errors: [] };
            
            const inputs = Array.from(formElement.elements);
            const errors = [];
            
            inputs.forEach(input => {
                if (input.required && !input.value.trim()) {
                    errors.push({
                        field: input.name,
                        message: `${input.labels?.[0]?.textContent || input.placeholder || 'Este campo'} es requerido`
                    });
                    this.markInvalid(input);
                } else if (input.validity && !input.validity.valid) {
                    errors.push({
                        field: input.name,
                        message: input.validationMessage
                    });
                    this.markInvalid(input);
                } else {
                    this.markValid(input);
                }
            });
            
            return {
                isValid: errors.length === 0,
                errors
            };
        }

        markInvalid(input) {
            input.classList.add('invalid');
            input.classList.remove('valid');
        }

        markValid(input) {
            input.classList.add('valid');
            input.classList.remove('invalid');
        }

        // ===== UTILIDADES DE PERFORMANCE =====
        throttle(func, limit) {
            let inThrottle;
            return (...args) => {
                if (!inThrottle) {
                    func.apply(this, args);
                    inThrottle = true;
                    setTimeout(() => inThrottle = false, limit);
                }
            };
        }

        async measurePerformance(name, operation) {
            const start = performance.now();
            const result = await operation();
            const end = performance.now();
            
            console.log(`⏱️ ${name}: ${(end - start).toFixed(2)}ms`);
            return result;
        }

        // ===== DESTRUCTOR PARA LIMPIEZA =====
        destroy() {
            this.cache.clear();
            this.debounceTimers.clear();
            
            if (this.escHandler) {
                document.removeEventListener('keydown', this.escHandler);
            }
            
            if (this.focusTrapHandler) {
                const modals = this.$$('.modal');
                modals.forEach(modal => {
                    modal.removeEventListener('keydown', this.focusTrapHandler);
                });
            }
        }
    }

    // Instancia global única
    // Do not auto-initialize UIUtils, main.js will handle it

// No global convenience aliases; main.js can expose them if needed.

// Compatibilidad CommonJS para tests
// CommonJS fallback
// ES Modules only - CommonJS removed

console.log('✅ UI Utils optimizadas cargadas');