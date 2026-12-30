const SHELL_CACHE='exam-pulse-shell-v4';
const DATA_CACHE='exam-pulse-data-v4';
const SHELL=['./','./index.html','./manifest.json','./styles/main.css','./app.bundle.js','./assets/exam-pulse-icon.svg','./admin.html','./admin-review.html','./sw.js'];
const DATA=['./data/published-jobs.json','./data/closed-jobs.json','./data/published-results.json','./data/source-checks.json','./data/categories.json','./data/exam-calendar.json','./data/sources.json','./privacy.html'];
self.addEventListener('install',event=>event.waitUntil(caches.open(SHELL_CACHE).then(c=>c.addAll(SHELL)).then(()=>caches.open(DATA_CACHE)).then(c=>c.addAll(DATA)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>![SHELL_CACHE,DATA_CACHE].includes(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
  const req=event.request;
  if(req.method!=='GET'||new URL(req.url).origin!==self.location.origin)return;
  const isData=DATA.some(path=>new URL(req.url).pathname.endsWith(path.replace('./','/')));
  if(isData){
    event.respondWith(fetch(req).then(response=>{if(response.ok){const copy=response.clone();caches.open(DATA_CACHE).then(c=>c.put(req,copy));}return response;}).catch(()=>caches.match(req,{ignoreSearch:true}).then(r=>r||new Response('{}',{headers:{'Content-Type':'application/json'}}))));
    return;
  }
  if(req.mode==='navigate'){
    event.respondWith(fetch(req).catch(()=>caches.match('./index.html')));
    return;
  }
  event.respondWith(caches.match(req).then(cached=>cached||fetch(req)));
});
