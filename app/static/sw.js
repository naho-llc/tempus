// Service worker minimo (PWA). No cachea datos de usuario.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("fetch", () => {});
