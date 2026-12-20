import sys, os, shutil, subprocess, tempfile, time
from playwright.sync_api import sync_playwright
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py
SRC=__import__('os').environ.get('TRK_SRC','/home/claude/diario/index.html'); SERVE='/home/claude/serve-test'; URL='http://localhost:8767/'
errs=[]
def check(c,l):
    print(('ok   ' if c else 'FAIL ')+l)
    if not c: errs.append(l)
def deploy(marker):
    src=SRC
    if marker:
        s=open(SRC,encoding='utf-8').read(); assert s.count('<title>Tracker</title>')==1
        src='/home/claude/tracker-build/_src_'+marker+'.html'; open(src,'w',encoding='utf-8').write(s.replace('<title>Tracker</title>','<title>Tracker</title>\n<meta name="x-test" content="'+marker+'">'))
    stage=tempfile.mkdtemp(); out=stage+'/app'
    subprocess.run([sys.executable,'/home/claude/tracker-build/build.py',src,out],check=True,capture_output=True)
    os.makedirs(SERVE,exist_ok=True); shutil.copytree(out,SERVE,dirs_exist_ok=True)   # files replaced in place, as an upload to the same address does
    return open(SERVE+'/version.json').read()
marker=lambda page: page.evaluate("(document.querySelector('meta[name=x-test]')||{}).content||'v1'")
shutil.rmtree(SERVE,ignore_errors=True); v1=deploy(''); print('online:',v1)
srv=subprocess.Popen([sys.executable,'-m','http.server','8767'],cwd=SERVE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width':390,'height':844}, locale='it-IT')
    ctx.add_init_script(AMMESSO); page=ctx.new_page(); page.set_default_timeout(10000)
    page.on('pageerror', lambda e: errs.append('pageerror '+str(e)))
    page.goto(URL); page.wait_for_selector('#ob-name'); page.fill('#ob-name','Giulia')
    for _ in range(3): page.click('[data-a="ob-next"]')
    page.wait_for_selector('.top h1'); page.click('[data-a="inst-x"]')
    page.evaluate("navigator.serviceWorker.ready.then(r => !!r.active)")
    page.wait_for_timeout(5500); check(page.locator('[data-a="upd"]').count()==0, 'stessa versione online: nessun avviso')
    v2=deploy('v2'); print('online:',v2); check(v1!=v2,'la versione messa online ha un identificativo diverso')
    page.evaluate("()=>{const n=Date.now.bind(Date);Date.now=()=>n()+3600e3;document.dispatchEvent(new Event('visibilitychange'));}")
    page.wait_for_selector('[data-a="upd"]'); check(marker(page)=='v1','app aperta durante la pubblicazione: mostra ancora la vecchia e compare l\u2019avviso')
    page.wait_for_timeout(500); page.screenshot(path='/home/claude/tracker-build/upd.png')
    page.click('[data-a="upd"]'); page.wait_for_selector('.top h1'); page.wait_for_function("document.querySelector('meta[name=x-test]')")
    check(marker(page)=='v2' and 'Ciao, Giulia' in page.inner_text('h1'),'dopo il tocco: versione nuova, dati rimasti')
    page.wait_for_timeout(5500); check(page.locator('[data-a="upd"]').count()==0,'avviso sparito dopo l\u2019aggiornamento')
    check('metti tracker tra le app' not in page.inner_text('#main').lower(),'scelte del dispositivo conservate (invito a installare resta chiuso)')
    page.wait_for_function("caches.keys().then(k => k.length === 1)"); ctx.set_offline(True); page.reload(); page.wait_for_selector('.top h1')
    check(marker(page)=='v2' and 'Ciao, Giulia' in page.inner_text('h1'),'senza rete dopo l\u2019aggiornamento: versione nuova e dati')
    ctx.set_offline(False); page.close(); time.sleep(1.2)
    v3=deploy('v3'); print('online:',v3)
    ctx.add_init_script(AMMESSO); page=ctx.new_page(); page.set_default_timeout(10000); page.goto(URL); page.wait_for_selector('.top h1')
    check(marker(page)=='v3' and 'Ciao, Giulia' in page.inner_text('h1'),'app chiusa durante la pubblicazione: alla riapertura \u00e8 gi\u00e0 la nuova, dati rimasti')
    page.wait_for_timeout(5500); check(page.locator('[data-a="upd"]').count()==0,'nessun avviso superfluo alla riapertura')
    ctx.close()
finally:
  srv.terminate()
print('ERRORI:', errs if errs else 'nessuno'); sys.exit(1 if errs else 0)
