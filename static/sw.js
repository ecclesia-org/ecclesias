// 새 예루살렘 선교회 앱 — 인터넷이 약하거나 끊겨도 한 번 본 화면은 다시 열리도록
const VERSION = 'v23';
const CORE = ['/', '/offline/', '/assets/style.css?v=1', '/assets/app.js?v=1', '/assets/icons/icon-192.png', '/manifest.webmanifest'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open('core-' + VERSION).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(
    keys.filter((k) => !k.endsWith(VERSION)).map((k) => caches.delete(k))
  )).then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // 유튜브·글꼴 등 바깥 것은 손대지 않음

  // 그림·글꼴 모양 같은 고정 파일: 저장해 둔 것을 먼저
  if (url.pathname.startsWith('/assets/')) {
    e.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      const copy = res.clone();
      caches.open('assets-' + VERSION).then((c) => c.put(req, copy));
      return res;
    })));
    return;
  }

  // 화면(글·설교 목록): 늘 새것을 먼저, 인터넷이 안 되면 저장해 둔 것
  e.respondWith(fetch(req).then((res) => {
    if (res.ok) {
      const copy = res.clone();
      caches.open('pages-' + VERSION).then((c) => c.put(req, copy));
    }
    return res;
  }).catch(() => caches.match(req).then((hit) => hit || caches.match('/offline/'))));
});
