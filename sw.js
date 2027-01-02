const CACHE_NAME = 'maktabatullah-v1.0.3';
const REQUIRED_CORE_ASSETS = [
  './',
  './index.html',
  './help.html',
  './vid.html',
  './jquery.min.js',
  './localforage.js',
  './fatawa.js',
  './fatawa_eng.js',
  './eng_ur_db.js',
  './icon.png',
  './icon-192.png',
  './icon-512.png',
  './manifest.json',
  './manifest.webmanifest'
];

const OPTIONAL_ASSETS = [
  './drive_pages_map.js'
];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE_NAME).then(function (cache) {
      return cache.addAll(REQUIRED_CORE_ASSETS).then(function () {
        return Promise.all(
          OPTIONAL_ASSETS.map(function (asset) {
            return fetch(asset).then(function (resp) {
              if (resp && resp.status === 200) {
                return cache.put(asset, resp);
              }
            }).catch(function () {
              // Optional large asset (e.g. drive_pages_map.js) may not be deployed
            });
          })
        );
      });
    })
  ).then(function () {
    return self.skipWaiting();
  });
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(
        keys.filter(function (key) {
          return key !== CACHE_NAME;
        }).map(function (key) {
          return caches.delete(key);
        })
      );
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener('fetch', function (event) {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;

  const pathname = url.pathname.toLowerCase();
  if (pathname.endsWith('.am') || pathname.indexOf('.am.') !== -1 || pathname.endsWith('.pdf') || pathname.indexOf('/fatawa_fiqh_viewer/data/') !== -1 || pathname.indexOf('/unicode_data/') !== -1) {
    return;
  }

  if (pathname.endsWith('/drive_pages_map.js')) {
    event.respondWith(
      caches.match(event.request, { ignoreSearch: true }).then(function (cached) {
        if (cached) return cached;
        return fetch(event.request).then(function (response) {
          if (response && response.status === 200) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then(function (cache) {
              cache.put(event.request, copy);
            });
          }
          return response;
        });
      })
    );
    return;
  }

  const isAppShell =
    event.request.mode === 'navigate' ||
    pathname.endsWith('.html') ||
    pathname.endsWith('.js') ||
    pathname.endsWith('.json') ||
    pathname.endsWith('.webmanifest') ||
    pathname.endsWith('/');

  if (isAppShell) {
    event.respondWith(
      caches.match(event.request, { ignoreSearch: true }).then(function (cached) {
        const refresh = fetch(event.request, { cache: 'no-cache' })
          .then(function (response) {
            if (response && response.status === 200) {
              const copy = response.clone();
              caches.open(CACHE_NAME).then(function (cache) {
                cache.put(event.request, copy);
              });
            }
            return response;
          })
          .catch(function () {
            return null;
          });
        if (cached) {
          event.waitUntil(refresh);
          return cached;
        }
        return refresh.then(function (response) {
          if (response) return response;
          return caches.match(event.request, { ignoreSearch: true });
        });
      })
    );
    return;
  }

  event.respondWith(
    caches.match(event.request, { ignoreSearch: true }).then(function (cached) {
      if (cached) return cached;
      return fetch(event.request).then(function (response) {
        if (response && response.status === 200) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then(function (cache) {
            cache.put(event.request, copy);
          });
        }
        return response;
      });
    })
  );
});
