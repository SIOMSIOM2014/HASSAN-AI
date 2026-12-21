const CACHE='ai-global-studio-v1';
const CORE=['./game.html','./skywatch.html','./manifest.webmanifest','./icon.svg'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
  const u=new URL(event.request.url);
  if(event.request.method!=='GET')return;
  if(u.origin===location.origin){
    event.respondWith(caches.match(event.request).then(hit=>hit||fetch(event.request).then(res=>{
      if(res.ok){const copy=res.clone();caches.open(CACHE).then(c=>c.put(event.request,copy));}
      return res;
    }).catch(()=>caches.match('./game.html'))));
  } else if(u.hostname==='cdn.jsdelivr.net' && u.pathname.includes('/three@')){
    event.respondWith(caches.match(event.request).then(hit=>hit||fetch(event.request).then(res=>{
      if(res.ok){const copy=res.clone();caches.open(CACHE).then(c=>c.put(event.request,copy));}
      return res;
    })));
  }
});