/* 桌面版（pywebview）：H5 本身已经从本地随 exe 加载，不需要离线缓存。
 * 这里放一个不预缓存的空 Service Worker，避免网页版 sw.js 预缓存 './' 时
 * 触发 pywebview 本地 HTTP 服务对根路径的 500。 */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
