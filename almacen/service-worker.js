const CACHE_NAME = 'pinfra-almacen-v1';
const urlsToCache = [
  '/almacen/',
  '/almacen/almacen.html',
  '/almacen/styles.css',
  '/almacen/js/app.js',
  '/almacen/vendor/xlsx.full.min.js',
  '/almacen/assets/img/Logo.jpg',
  '/almacen/assets/img/TemaFondo.webp'
];

self.addEventListener('install', function(event) {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(function(cache) {
        return cache.addAll(urlsToCache);
      })
  );
});

self.addEventListener('fetch', function(event) {
  event.respondWith(
    caches.match(event.request)
      .then(function(response) {
        if (response) {
          return response;
        }
        return fetch(event.request);
      }
    )
  );
});