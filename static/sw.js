
const CACHE_NAME = "foraneo-ai-v1";

const FILES = [
    "/",
    "/static/style.css",
    "/static/app.js",
    "/static/foraneo-logo.png",
    "/static/manifest.json"
];

self.addEventListener("install", event => {

    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(FILES);
        })
    );

});

self.addEventListener("fetch", event => {

    if (event.request.method !== "GET") return;

    event.respondWith(
        caches.match(event.request).then(cached => {

            return cached || fetch(event.request);

        })
    );

});
