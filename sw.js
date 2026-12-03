/* Cache-first offline shell, adapted from the MIT-licensed Offline PWA Notes service worker. */
const CACHE_NAME='academic-fieldbook-v01';const STATIC_ASSETS=['./','./index.html','./style.css','./search.js','./app.js','./manifest.webmanifest','./icon-192.png','./icon-512.png','./LICENSE-UPSTREAM.txt'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE_NAME).then(cache=>cache.addAll(STATIC_ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('academic-fieldbook-')&&k!==CACHE_NAME).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{const r=event.request;if(r.method!=='GET'||new URL(r.url).origin!==self.location.origin)return;event.respondWith(caches.match(r).then(v=>v||fetch(r).catch(()=>r.mode==='navigate'?caches.match('./index.html'):Response.error())))});
