const V = 'folga-efbe279957', ARQ = ['./', 'manifest.webmanifest', 'inter.woff2', 'icone-f9fd2482-192.png', 'icone-f9fd2482-512.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(ARQ.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('folga-') && x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') { /* com internet, abre sempre a versão mais nova; sem internet ou com rede lenta, a guardada */
    e.respondWith((async () => { const c = await caches.open(V), g = await c.match('./');
      const rede = fetch(r.url, { cache: 'no-cache' }).then(x => { if (x.ok) c.put('./', x.clone()); return x; });
      if (!g) return rede; rede.catch(() => {});
      return Promise.race([rede.then(x => x.ok ? x : g).catch(() => g), new Promise(f => setTimeout(f, 3500, g))]).then(x => x === g ? g.clone() : x); })());
    return; }
  e.respondWith(caches.match(r).then(g => g || fetch(r)));
});
