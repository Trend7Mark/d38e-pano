// Doğalgaz Faturam https://trend7mark.github.io/dogalgaz/ adresine taşındı; eski service worker kendini kaldırır.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("dogalgaz-")).map(k => caches.delete(k)))).then(() => self.registration.unregister())); });
