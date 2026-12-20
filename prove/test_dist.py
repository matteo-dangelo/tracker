import sys, tempfile
from playwright.sync_api import sync_playwright
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py
errs=[]
def check(c,l):
    print(('ok   ' if c else 'FAIL ')+l)
    if not c: errs.append(l)
with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width':390,'height':844}, locale='it-IT')
    ctx.add_init_script(AMMESSO); page=ctx.new_page(); page.set_default_timeout(8000); ext=[]
    page.on('request', lambda r: ext.append(r.url) if not r.url.startswith('http://localhost:8766') and not r.url.startswith(('data:','blob:')) else None)
    page.on('pageerror', lambda e: errs.append('pageerror '+str(e))); page.on('console', lambda m: errs.append('console '+m.text) if m.type=='error' else None)
    page.goto('http://localhost:8766/'); page.wait_for_selector('#ob-name')
    check(page.title()=='Tracker', 'titolo Tracker')
    check(page.evaluate("navigator.serviceWorker.ready.then(r => !!r.active)"), 'funzionamento senza rete attivato')
    m=page.evaluate("fetch('manifest.webmanifest').then(r => r.json())"); check(m['name']=='Tracker' and m['display']=='standalone' and len(m['icons'])==3, 'scheda di installazione letta dal browser')
    page.evaluate("document.fonts.ready"); check(page.evaluate("document.fonts.check('800 20px \"Bricolage Grotesque\"') && document.fonts.check('400 16px \"DM Sans\"')"), "caratteri caricati dall'app stessa")
    page.fill('#ob-name','Giulia')
    for _ in range(3): page.click('[data-a="ob-next"]')
    page.wait_for_selector('.top h1'); check('metti tracker tra le app' in page.inner_text('#main').lower(), 'invito a installare visibile nel browser')
    page.screenshot(path='/home/claude/tracker-build/p1.png')
    page.click('[data-a="inst-x"]'); check('metti tracker tra le app' not in page.inner_text('#main').lower(), 'invito chiuso')
    page.click('[data-a="settings"]'); page.click('[data-a="set-group"][data-k="data"]'); page.click('[data-a="backup"]')
    with page.expect_download() as d: page.click('[data-a="bk-save"]')
    check(d.value.suggested_filename.startswith('tracker-copia-') and d.value.suggested_filename.endswith('.json'), 'copia scaricata come file: '+d.value.suggested_filename)
    page.wait_for_timeout(800); ctx.set_offline(True); page.reload(); page.wait_for_selector('.top h1')
    check('Ciao, Giulia' in page.inner_text('h1') and page.evaluate("document.fonts.check('800 20px \"Bricolage Grotesque\"')"), 'senza rete: app, dati e caratteri presenti')
    check(len(ext)==0, 'nessuna richiesta verso altri siti'+(': '+str(ext[:3]) if ext else ''))
    ctx.close()
print('ERRORI:', errs if errs else 'nessuno'); sys.exit(1 if errs else 0)
