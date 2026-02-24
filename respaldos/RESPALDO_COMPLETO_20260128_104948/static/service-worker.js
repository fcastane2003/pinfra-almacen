/**
 * Service Worker para Almacén PINFRA PWA
 * Versión: 1.0.0
 * Proporciona caché offline y mejora el rendimiento
 */

const CACHE_NAME = 'almacen-pinfra-v1.0.1';
const STATIC_CACHE = 'almacen-static-v1.0.1';
const DYNAMIC_CACHE = 'almacen-dynamic-v1.0.1';

// Archivos esenciales que siempre deben estar en caché
const STATIC_ASSETS = [
    '/',
    '/login',
    '/static/css/corporate.css',
    '/static/css/modales.css',
    '/static/css/requisiciones.css',
    '/static/js/app.js',
    '/static/js/api-client.js',
    '/static/js/modulos-control.js',
    '/static/js/requisiciones.js',
    '/static/js/inventario.js',
    '/static/images/logo.png',
    '/static/images/icono.png',
    '/static/icons/icon-192x192.png',
    '/static/icons/icon-512x512.png',
    '/static/manifest.json'
];

// URLs que no deben ser cacheadas
const EXCLUDE_FROM_CACHE = [
    '/api/auth/login',
    '/api/auth/logout',
    '/api/auth/me'
];

/**
 * Evento de instalación - Cachear archivos estáticos
 */
self.addEventListener('install', (event) => {
    console.log('📦 Service Worker: Instalando...');
    
    event.waitUntil(
        caches.open(STATIC_CACHE)
            .then((cache) => {
                console.log('📥 Service Worker: Cacheando archivos estáticos');
                return cache.addAll(STATIC_ASSETS);
            })
            .then(() => {
                console.log('✅ Service Worker: Instalación completada');
                return self.skipWaiting();
            })
            .catch((error) => {
                console.error('❌ Error cacheando archivos:', error);
            })
    );
});

/**
 * Evento de activación - Limpiar cachés antiguos
 */
self.addEventListener('activate', (event) => {
    console.log('🔄 Service Worker: Activando...');
    
    event.waitUntil(
        caches.keys()
            .then((cacheNames) => {
                return Promise.all(
                    cacheNames.map((cacheName) => {
                        if (cacheName !== STATIC_CACHE && cacheName !== DYNAMIC_CACHE) {
                            console.log('🗑️ Eliminando caché antiguo:', cacheName);
                            return caches.delete(cacheName);
                        }
                    })
                );
            })
            .then(() => {
                console.log('✅ Service Worker: Activado');
                return self.clients.claim();
            })
    );
});

/**
 * Evento fetch - Interceptar peticiones
 */
self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // Ignorar peticiones a otros orígenes
    if (!url.origin.includes(self.location.origin)) {
        return;
    }

    // Ignorar peticiones POST (no se pueden cachear) - pasar directamente a red
    if (request.method !== 'GET') {
        event.respondWith(
            fetch(request).catch(err => {
                console.error('❌ Error en petición:', err);
                return new Response(JSON.stringify({ error: 'Error de red' }), {
                    status: 503,
                    headers: { 'Content-Type': 'application/json' }
                });
            })
        );
        return;
    }

    // No cachear peticiones de autenticación
    if (EXCLUDE_FROM_CACHE.some(path => url.pathname.includes(path))) {
        event.respondWith(fetch(request));
        return;
    }

    // Estrategia: Network First para API, Cache First para estáticos
    if (url.pathname.startsWith('/api/')) {
        // Network First para datos de API
        event.respondWith(networkFirst(request));
    } else {
        // Cache First para recursos estáticos
        event.respondWith(cacheFirst(request));
    }
});

/**
 * Estrategia Cache First
 * Busca primero en caché, si no está, va a red
 */
async function cacheFirst(request) {
    const cachedResponse = await caches.match(request);
    
    if (cachedResponse) {
        // Actualizar caché en segundo plano
        fetchAndCache(request);
        return cachedResponse;
    }
    
    return fetchAndCache(request);
}

/**
 * Estrategia Network First
 * Intenta red primero, si falla usa caché
 */
async function networkFirst(request) {
    try {
        const networkResponse = await fetch(request);
        
        // Guardar en caché dinámico solo si es GET y exitoso
        if (networkResponse.ok && request.method === 'GET') {
            const cache = await caches.open(DYNAMIC_CACHE);
            cache.put(request, networkResponse.clone());
        }
        
        return networkResponse;
    } catch (error) {
        // Si falla la red, buscar en caché
        const cachedResponse = await caches.match(request);
        
        if (cachedResponse) {
            return cachedResponse;
        }
        
        // Respuesta de fallback para cuando no hay conexión
        if (request.headers.get('Accept').includes('application/json')) {
            return new Response(
                JSON.stringify({ 
                    error: 'Sin conexión a internet',
                    offline: true 
                }),
                { 
                    status: 503,
                    headers: { 'Content-Type': 'application/json' }
                }
            );
        }
        
        // Página offline para HTML
        return caches.match('/offline.html') || new Response(
            '<html><body><h1>Sin conexión</h1><p>Por favor, verifica tu conexión a internet.</p></body></html>',
            { headers: { 'Content-Type': 'text/html' } }
        );
    }
}

/**
 * Fetch y guardar en caché
 */
async function fetchAndCache(request) {
    try {
        const response = await fetch(request);
        
        // Solo cachear respuestas exitosas y método GET
        if (response.ok && request.method === 'GET') {
            const cache = await caches.open(DYNAMIC_CACHE);
            cache.put(request, response.clone());
        }
        
        return response;
    } catch (error) {
        // Si falla, intentar desde caché
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        throw error;
    }
}

/**
 * Evento de sincronización en segundo plano
 */
self.addEventListener('sync', (event) => {
    console.log('🔄 Service Worker: Sincronización en segundo plano');
    
    if (event.tag === 'sync-requisiciones') {
        event.waitUntil(syncRequisiciones());
    }
});

/**
 * Sincronizar requisiciones pendientes
 */
async function syncRequisiciones() {
    // Aquí puedes implementar la sincronización de datos offline
    console.log('📤 Sincronizando requisiciones pendientes...');
}

/**
 * Notificaciones push
 */
self.addEventListener('push', (event) => {
    const options = {
        body: event.data ? event.data.text() : 'Nueva notificación',
        icon: '/static/icons/icon-192x192.png',
        badge: '/static/icons/icon-72x72.png',
        vibrate: [100, 50, 100],
        data: {
            dateOfArrival: Date.now(),
            primaryKey: 1
        },
        actions: [
            { action: 'ver', title: 'Ver' },
            { action: 'cerrar', title: 'Cerrar' }
        ]
    };
    
    event.waitUntil(
        self.registration.showNotification('Almacén PINFRA', options)
    );
});

/**
 * Click en notificación
 */
self.addEventListener('notificationclick', (event) => {
    event.notification.close();
    
    if (event.action === 'ver') {
        event.waitUntil(
            clients.openWindow('/requisiciones')
        );
    }
});

console.log('🚀 Service Worker cargado correctamente');
