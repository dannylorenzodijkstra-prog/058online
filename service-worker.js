const CACHE_NAME = "058online-v5";
const ASSETS = [
    "./",
    "./index.html",
    "./manifest.json",
    "./Logo.png",
    "./icon-512.png"
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
    );
    self.skipWaiting();
});

self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(
                keys
                    .filter((key) => key !== CACHE_NAME)
                    .map((key) => caches.delete(key))
            )
        )
    );
    self.clients.claim();
});

self.addEventListener("fetch", (event) => {
    // Laat YouTube API-calls en externe verzoeken altijd rechtstreeks via het netwerk gaan
    if (!event.request.url.startsWith(self.location.origin)) {
        return;
    }

    // Network-first: altijd de nieuwste versie laden als er internet is, anders uit cache
    event.respondWith(
        fetch(event.request)
            .then((response) => {
                if (response && response.ok && event.request.method === "GET") {
                    const clone = response.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
                }
                return response;
            })
            .catch(() => caches.match(event.request))
    );
});
