# Il passaggio vero: chi ha oggi l'app pubblicata riceve la versione nuova. Da eseguire prima di copiare il pacchetto nel clone di main. Dati inventati.
# uso: python3 test_passaggio.py [cartella del pacchetto nuovo] [cartella della versione pubblicata]
import sys, os, json, shutil, subprocess, tempfile, time
from playwright.sync_api import sync_playwright
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py
NEW = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/tracker-app'; OLD = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/tracker'; SERVE = '/home/claude/serve-passaggio'; URL = 'http://localhost:8767/'
errs = []; n = 0
def check(c, l):
    global n
    print(('ok   ' if c else 'FAIL ') + l); n += 1
    if not c: errs.append(l)
def until(page, js, ms=15000):
    for _ in range(ms // 100):
        if page.evaluate(js): return
        page.wait_for_timeout(100)
    raise TimeoutError(js)
shutil.rmtree(SERVE, ignore_errors=True); shutil.copytree(OLD, SERVE, ignore=shutil.ignore_patterns('.git'))
v1 = json.load(open(SERVE + '/version.json'))['build']; v2 = json.load(open(NEW + '/version.json'))['build']; print('pubblicata oggi:', v1, '· nuova:', v2)
if v1 == v2: print('Le due versioni coincidono: non c\'è nessun passaggio da provare.'); sys.exit(0)
NF = len([f for f in os.listdir(NEW + '/fonts') if f.endswith('.woff2')])
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8767', '--bind', '127.0.0.1'], cwd=SERVE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width': 390, 'height': 844}, locale='it-IT', is_mobile=True, has_touch=True)
        ctx.add_init_script(AMMESSO); page = ctx.new_page(); page.set_default_timeout(10000); page.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        page.goto(URL); page.wait_for_selector('#ob-name'); page.fill('#ob-name', 'Giulia')
        for _ in range(3): page.click('[data-a="ob-next"]')
        page.wait_for_selector('.top h1'); page.click('[data-a="inst-x"]')
        page.click('.top [data-a="settings"]'); page.wait_for_selector('#set-name'); page.click('.grp-h:has-text("Aspetto")'); page.click('.pal:has-text("Fragola")'); page.click('[data-a="set-mode"][data-v="scuro"]'); page.keyboard.press('Escape')
        page.click('[data-a="tab"][data-tab="allenamento"]'); page.click('[data-a="ses-new"]'); page.fill('#ses-name', 'Spinta'); page.fill('#ex-name-0', 'Panca piana'); page.click('[data-a="ses-save"]'); page.wait_for_selector('.top h1')
        page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg'); page.fill('#w-kg', '40'); page.fill('#w-reps', '8'); page.click('[data-a="w-save"]'); page.click('[data-a="back"]')
        page.click('[data-a="tab"][data-tab="oggi"]'); page.evaluate("navigator.serviceWorker.ready.then(r => !!r.active)"); page.wait_for_timeout(1500)
        old = json.loads(page.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).filter(k => k.startsWith('diario:v1:')).map(k => [k, localStorage.getItem(k)])))"))
        check(json.loads(old['diario:v1:settings'])['theme'] == 'fragola' and json.loads(old['diario:v1:live'])['w'] is not None, 'versione pubblicata: tavolozza Fragola in scuro, una sessione e un allenamento lasciato a metà')
        shutil.copytree(NEW, SERVE, dirs_exist_ok=True)   # la pubblicazione: i file nuovi allo stesso indirizzo
        page.evaluate("() => { const n = Date.now.bind(Date); Date.now = () => n() + 3600e3; document.dispatchEvent(new Event('visibilitychange')); }")
        page.wait_for_selector('[data-a="upd"]'); check(True, 'app aperta durante la pubblicazione: compare l\'avviso della versione nuova')
        page.click('[data-a="upd"]'); until(page, "!!document.querySelector('.top h1') && document.documentElement.innerHTML.includes('" + v2 + "')")
        now = json.loads(page.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).filter(k => k.startsWith('diario:v1:')).map(k => [k, localStorage.getItem(k)])))"))
        check('Ciao, Giulia' in page.inner_text('.top h1') and all(now.get(k) == v for k, v in old.items() if not k.endswith(':settings')) and json.loads(now['diario:v1:plan'])['sessions'][0]['name'] == 'Spinta', 'dopo il tocco: versione nuova, sessione, allenamento in corso e diario identici a prima')
        check(json.loads(now['diario:v1:settings'])['theme'] == 'fragola' and page.evaluate("document.documentElement.dataset.mode") == 'scuro', 'tavolozza e tema scelti restano')
        page.click('[data-a="resume"]'); page.wait_for_selector('#w-kg'); check(page.locator('.chips button.chip').count() == 1 and page.inner_text('#main h1') == 'Panca piana', 'l\'allenamento lasciato a metà si riprende con la serie già fatta'); page.click('[data-a="back"]')
        page.click('.top [data-a="settings"]'); page.wait_for_selector('#set-name'); page.click('.grp-h:has-text("Aspetto")'); page.click('.pal.sty[data-k="atletico"]'); page.keyboard.press('Escape')
        until(page, "caches.keys().then(k => k.length === 1)"); until(page, "caches.keys().then(k => caches.open(k[0])).then(c => c.keys()).then(l => l.filter(r => r.url.endsWith('.woff2')).length === " + str(NF) + ")")
        check(True, f'i caratteri di tutti gli stili sono stati messi da parte: {NF} file')
        ctx.set_offline(True); page.reload(); page.wait_for_selector('.top h1'); page.evaluate('document.fonts.ready'); page.wait_for_timeout(500)
        st = page.evaluate("document.documentElement.dataset.style"); f1 = page.evaluate("document.fonts.check('italic 800 40px \"Barlow Condensed\"')"); f2 = page.evaluate("document.fonts.check('500 16px Barlow')"); h = page.inner_text('.top h1')
        loaded = page.evaluate("[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight + ' ' + f.style)")
        check(st == 'atletico' and f1 and f2 and 'CIAO' in h.upper(), 'senza rete: versione nuova, stile scelto con i suoi caratteri, dati presenti' + ('' if st == 'atletico' and f1 and f2 else f' · stile {st}, titoli {f1}, testo {f2}, caricati {loaded}'))
        ctx.set_offline(False); page.wait_for_timeout(5600); check(page.locator('[data-a="upd"]').count() == 0, 'nessun avviso superfluo dopo l\'aggiornamento')
        ctx.close()
finally:
    srv.terminate()
print(f'{n - len(errs)} ok, {len(errs)} fail'); print('ERRORI:', errs if errs else 'nessuno'); sys.exit(1 if errs else 0)
