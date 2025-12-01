// tests/ui-utils.test.js - Tests unitarios para UIUtils
import { UIUtils } from '../js/ui-utils.js';

describe('UIUtils', () => {
    let uiUtils;
    let testContainer;

    beforeEach(() => {
        uiUtils = new UIUtils();
        testContainer = document.createElement('div');
        document.body.appendChild(testContainer);
    });

    afterEach(() => {
        testContainer.remove();
        uiUtils.destroy();
    });

    test('debe cachear selectores correctamente', () => {
        testContainer.innerHTML = '<div id="test-element">Test</div>';
        
        const element1 = uiUtils.$('#test-element');
        const element2 = uiUtils.$('#test-element');
        
        expect(element1).toBe(element2);
        expect(uiUtils.cache.has('#test-element')).toBe(true);
    });

    test('debe manejar visibilidad de elementos', () => {
        const element = document.createElement('div');
        element.classList.add('hidden');
        
        uiUtils.show(element);
        expect(element.classList.contains('hidden')).toBe(false);
        
        uiUtils.hide(element);
        expect(element.classList.contains('hidden')).toBe(true);
    });

    test('debe sanitizar HTML correctamente', () => {
        const unsafe = '<script>alert("xss")</script>Texto normal';
        const safe = uiUtils.escapeHtml(unsafe);
        
        expect(safe).not.toContain('<script>');
        expect(safe).toContain('&lt;script&gt;');
    });

    test('debe aplicar debounce correctamente', (done) => {
        let callCount = 0;
        const debouncedFn = uiUtils.debounce(() => {
            callCount++;
        }, 100);

        debouncedFn();
        debouncedFn();
        debouncedFn();

        setTimeout(() => {
            expect(callCount).toBe(1);
            done();
        }, 150);
    });

    test('debe validar formularios correctamente', () => {
        testContainer.innerHTML = `
            <form id="test-form">
                <input type="text" name="nombre" required />
                <input type="email" name="email" />
            </form>
        `;
        
        const form = uiUtils.$('#test-form');
        const validation = uiUtils.validateForm(form);
        
        expect(validation.isValid).toBe(false);
        expect(validation.errors).toHaveLength(1);
    });

    test('debe crear elementos seguros', () => {
        const safeElement = uiUtils.createSafeElement('div', '<script>alert("xss")</script>', {
            id: 'test-safe'
        });
        
        expect(safeElement.textContent).not.toContain('<script>');
        expect(safeElement.id).toBe('test-safe');
    });

    test('debe manejar event delegation', () => {
        testContainer.innerHTML = `
            <div class="container">
                <button class="test-btn">Click</button>
            </div>
        `;
        
        let clickCount = 0;
        const cleanup = uiUtils.delegateEvent(testContainer, 'click', '.test-btn', () => {
            clickCount++;
        });
        
        const button = uiUtils.$('.test-btn');
        button.click();
        
        expect(clickCount).toBe(1);
        
        cleanup();
        button.click();
        expect(clickCount).toBe(1); // No debería incrementar después de cleanup
    });
});