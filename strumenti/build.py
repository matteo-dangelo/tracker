import os, sys, shutil, hashlib, json, re
from playwright.sync_api import sync_playwright
SRC=sys.argv[1] if len(sys.argv)>1 else '/home/claude/diario/index.html'; OUT=sys.argv[2] if len(sys.argv)>2 else '/home/claude/tracker-app'; NM='/home/claude/tracker-build/node_modules/@fontsource'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT+'/fonts'); os.makedirs(OUT+'/icons')
s=open(SRC,encoding='utf-8').read()
# invitation code: the page carries only a salt and a slow fingerprint of it (invito.json, beside this file), never the code; TRK_INVITO=nessuno builds without the screen
INV=os.environ.get('TRK_INVITO') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'invito.json')
if INV=='nessuno': gate=''
else: g=json.load(open(INV)); assert set(g)=={'s','h','n'} and g['n']>=300000; gate=json.dumps(g,separators=(',',':'))
assert s.count("'%GATE%'")==1; s=s.replace("'%GATE%'","'"+gate+"'")
BUILD=hashlib.sha256(s.encode('utf-8')).hexdigest()[:10]
assert s.count("'%BUILD%'")==1; s=s.replace("'%BUILD%'","'"+BUILD+"'")
# the published page carries no descriptive text for search engines, and asks them not to list it
s,n=re.subn(r'<meta name="claude:search"[^>]*>\n','',s); assert n==1
assert s.count('<meta name="robots" content="noindex, nofollow, noarchive">')==1
# fonts served by the app itself: no request leaves for another site
FACES=[('Bricolage Grotesque', 'bricolage-grotesque', [(600, 'normal'), (700, 'normal'), (800, 'normal')]), ('DM Sans', 'dm-sans', [(400, 'normal'), (500, 'normal'), (700, 'normal')]), ('Fraunces', 'fraunces', [(600, 'normal'), (700, 'normal'), (400, 'italic')]), ('Inter', 'inter', [(400, 'normal'), (500, 'normal'), (600, 'normal'), (700, 'normal')]), ('Space Grotesk', 'space-grotesk', [(400, 'normal'), (500, 'normal'), (700, 'normal')]), ('Inter Tight', 'inter-tight', [(600, 'normal'), (700, 'normal')]), ('Barlow Condensed', 'barlow-condensed', [(700, 'italic'), (800, 'italic')]), ('Barlow', 'barlow', [(400, 'normal'), (500, 'normal'), (600, 'normal'), (700, 'normal')]), ('Plus Jakarta Sans', 'plus-jakarta-sans', [(500, 'normal'), (600, 'normal'), (700, 'normal'), (800, 'normal')])]   # every look's typefaces: (family, package, [(weight, style)])
css=''
for fam,pkg,ws in FACES:
    for w,st in ws:
        f=f'{pkg}-latin-{w}-{st}.woff2'; shutil.copy(f'{NM}/{pkg}/files/{f}', f'{OUT}/fonts/{f}')
        css+=f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:swap;src:url('fonts/{f}') format('woff2')}}\n"
for _,pkg,_ in FACES:
    lic=[x for x in os.listdir(f'{NM}/{pkg}') if x.upper().startswith('LICENSE')]
    if lic: shutil.copy(f'{NM}/{pkg}/{lic[0]}', f'{OUT}/fonts/LICENSE-{pkg}.txt')
link='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@400;500;700&family=Fraunces:ital,wght@0,600;0,700;1,400&family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;700&family=Inter+Tight:wght@600;700&family=Barlow+Condensed:ital,wght@1,700;1,800&family=Barlow:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap">'
assert s.count(link)==1; s=s.replace(link,'<style>\n'+css+'</style>')
head='''<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="icons/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Tracker">'''
vp='<meta name="viewport" content="width=device-width, initial-scale=1">'
assert s.count(vp)==1; s=s.replace(vp,head)
open(OUT+'/index.html','w',encoding='utf-8').write(s)
json.dump({"name":"Tracker","short_name":"Tracker","lang":"it","start_url":"./","scope":"./","display":"standalone","orientation":"portrait","background_color":"#FFFFFF","theme_color":"#FFFFFF",
  "icons":[{"src":"icons/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icons/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icons/maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]}, open(OUT+'/manifest.webmanifest','w'), ensure_ascii=False, indent=1)
pills='<rect x="19" y="56" width="17" height="26" rx="8.5" fill="#2747F5"/><rect x="41.5" y="40" width="17" height="42" rx="8.5" fill="#FF7A2F"/><rect x="64" y="24" width="17" height="58" rx="8.5" fill="#FFD84D"/>'
open(OUT+'/icons/favicon.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#111"/>{pills}</svg>')
def svg(size, scale): return f'<body style="margin:0;background:#111"><svg width="{size}" height="{size}" viewBox="0 0 100 100" style="display:block"><rect width="100" height="100" fill="#111"/><g transform="translate(50 50) scale({scale}) translate(-50 -50)">{pills}</g></svg>'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg=b.new_page()
    for name,size,scale in (('icon-192.png',192,1),('icon-512.png',512,1),('maskable-512.png',512,.74),('apple-touch-icon.png',180,1)):
        pg.set_viewport_size({'width':size,'height':size}); pg.set_content(svg(size,scale)); pg.screenshot(path=f'{OUT}/icons/{name}', clip={'x':0,'y':0,'width':size,'height':size})
    b.close()
shell=['./','index.html','manifest.webmanifest']+sorted('fonts/'+f for f in os.listdir(OUT+'/fonts') if f.endswith('.woff2'))+sorted('icons/'+f for f in os.listdir(OUT+'/icons'))
h=hashlib.sha256()
for f in shell[1:]: h.update(open(OUT+'/'+f,'rb').read())
open(OUT+'/sw.js','w').write('''// Tracker: keeps the app usable without a connection. The page is fetched fresh when online, from the cache when not.
const V = 'tracker-%s';
const SHELL = %s;
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL.map(u => /\\.(woff2|png|svg)$/.test(u) ? u : new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())); });   // the page itself is always taken fresh from the server, never from the browser's own copy
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') {
    e.respondWith(fetch(r.url, { cache: 'no-cache', credentials: 'same-origin' }).then(res => { if (res.ok) { const copy = res.clone(); caches.open(V).then(c => c.put('index.html', copy)); } return res; }).catch(() => caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(r).then(hit => hit || fetch(r)));
});
''' % (h.hexdigest()[:10], json.dumps(shell)))
open(OUT+'/.nojekyll','w').write('')
json.dump({'build':BUILD}, open(OUT+'/version.json','w'))
open(OUT+'/README.md','w',encoding='utf-8').write('# Tracker\n\nProgetto personale.\n\nI caratteri tipografici sono distribuiti con licenza SIL Open Font License; i testi delle licenze sono nella cartella `fonts`.\n')   # nothing here describes the app: it is meant for a few known people
print('build',BUILD); print(sorted(os.listdir(OUT)), sorted(os.listdir(OUT+'/fonts')), sorted(os.listdir(OUT+'/icons')), sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(OUT) for f in fs)//1024, 'KB')
