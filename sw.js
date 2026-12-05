/* Hand-written service worker. Bump CACHE_VERSION when files change. */
const CACHE_VERSION = 'namaste-v1';
const SHELL = ['./', 'index.html', 'contact.html', 'services.html', 'business.html', 'prices.html', 'offline.html',
  'assets/css/styles.css', 'assets/js/app.js', 'assets/data/prices.js', 'assets/data/prices.json',
  'assets/fonts/inter-var.woff2', 'assets/fonts/fraunces-var.woff2', 'assets/img/icon-192.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE_VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE_VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') {
    // Network first for pages, cached copy or offline page as fallback.
    e.respondWith(fetch(req).then(r => { const c = r.clone(); caches.open(CACHE_VERSION).then(x => x.put(req, c)); return r; })
      .catch(() => caches.match(req).then(r => r || caches.match('offline.html'))));
    return;
  }
  // Cache first for static assets.
  e.respondWith(caches.match(req).then(r => r || fetch(req).then(res => { const c = res.clone(); caches.open(CACHE_VERSION).then(x => x.put(req, c)); return res; })));
});
