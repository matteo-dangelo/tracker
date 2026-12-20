import sys, os, tempfile
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
URL='https://matteo-dangelo.github.io/tracker/'
import json; LOCAL=json.load(open('/home/claude/tracker-app/version.json'))['build']
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py
errs=[]
def check(c,l):
    print(('ok   ' if c else 'FAIL ')+l)
    if not c: errs.append(l)
u=urlparse(os.environ['HTTPS_PROXY']); proxy={'server':f'{u.scheme}://{u.hostname}:{u.port}'}
if u.username: proxy.update(username=u.username, password=u.password or '')
with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], proxy=proxy, viewport={'width':390,'height':844}, locale='it-IT', is_mobile=True, has_touch=True)
    ctx.add_init_script(AMMESSO); page=ctx.new_page(); page.set_default_timeout(25000); ext=[]
    page.on('request', lambda r: ext.append(r.url) if not r.url.startswith(URL) and not r.url.startswith(('data:','blob:')) else None)
    page.on('pageerror', lambda e: errs.append('pageerror '+str(e))); page.on('console', lambda m: errs.append('console '+m.text) if m.type=='error' else None)
    r=page.goto(URL); check(r.status==200 and page.url==URL, f'indirizzo raggiungibile in https ({r.status})')
    page.wait_for_selector('#ob-name'); check(page.title()=='Tracker','titolo Tracker')
    check(page.evaluate("navigator.serviceWorker.ready.then(r => !!r.active && r.scope)")==URL,'funzionamento senza rete attivato, limitato a /tracker/')
    m=page.evaluate("fetch('manifest.webmanifest').then(r => r.json())"); check(m['name']=='Tracker' and m['display']=='standalone','scheda di installazione letta')
    st=page.evaluate("Promise.all(['icons/icon-192.png','icons/icon-512.png','icons/maskable-512.png','icons/apple-touch-icon.png','version.json'].map(f => fetch(f,{cache:'no-store'}).then(r => r.status)))"); check(all(s==200 for s in st),'icone e file di versione presenti: '+str(st))
    b=page.evaluate("fetch('version.json',{cache:'no-store'}).then(r => r.json()).then(v => v.build)"); check(b==LOCAL, f'online c\u2019\u00e8 la versione appena costruita ({b}, attesa {LOCAL})')
    nf=len([f for f in os.listdir('/home/claude/tracker-app/fonts') if f.endswith('.woff2')]); page.wait_for_timeout(4000); got=page.evaluate("caches.keys().then(k => Promise.all(k.map(n => caches.open(n).then(c => c.keys())))).then(l => l.flat().filter(r => r.url.endsWith('.woff2')).length)"); check(got==nf, f'caratteri di tutti gli stili messi da parte per l\u2019uso senza rete ({got} di {nf})')
    page.evaluate("document.fonts.ready"); check(page.evaluate("document.fonts.check('800 20px \"Bricolage Grotesque\"') && document.fonts.check('400 16px \"DM Sans\"')"),"caratteri caricati dall'app stessa")
    page.screenshot(path='/home/claude/tracker-build/live1.png')
    page.fill('#ob-name','Prova')
    for _ in range(3): page.click('[data-a="ob-next"]')
    page.wait_for_selector('.top h1'); check('metti tracker tra le app' in page.inner_text('#main').lower(),'invito a installare visibile')
    page.wait_for_timeout(6000); check(page.locator('[data-a="upd"]').count()==0,'nessun avviso di versione nuova (quella online coincide)')
    page.screenshot(path='/home/claude/tracker-build/live2.png')
    ctx.set_offline(True); page.reload(); page.wait_for_selector('.top h1')
    check('Ciao, Prova' in page.inner_text('h1') and page.evaluate("document.fonts.check('800 20px \"Bricolage Grotesque\"')"),'senza rete: app, dati e caratteri presenti')
    check(len(ext)==0,'nessuna richiesta verso altri siti'+(': '+str(ext[:3]) if ext else ''))
    ctx.close()
print('ERRORI:', errs if errs else 'nessuno'); sys.exit(1 if errs else 0)
