// Doğalgaz Faturam: önce ağ, ağ yoksa önbellek (çevrimdışı açılış için)
const CACHE = "dogalgaz-v9";
const FILES = ["dogalgaz.html", "dogalgaz.webmanifest", "dogalgaz-192.png", "dogalgaz-512.png", "dogalgaz-180.png", "dogalgaz-katsayi.json"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("dogalgaz-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok && new URL(e.request.url).origin === location.origin) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); } return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true })));
});
