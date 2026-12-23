/* 클로드 주간 활용법: 한 번 연 페이지는 오프라인에서도 열리게. 같은 사이트 파일은 네트워크 우선, 글꼴은 캐시 우선 */
const V='cw-2026-12-24';const PRE=['./','./index.html','./weeks.json','./manifest.webmanifest'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET')return;
  if(u.origin===location.origin){e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('./'))))}
  else if(/jsdelivr/.test(u.host)){e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(r=>{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp));return r})))}});
