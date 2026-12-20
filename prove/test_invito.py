# Codice d'invito: la schermata che un dispositivo mai usato vede prima di tutto.
# uso: python3 test_invito.py                      (variante con un codice di prova + pacchetto vero su 8766 + sorgente su 8765)
#      python3 test_invito.py --vivo <indirizzo>   (solo i controlli sul pacchetto vero, a quell'indirizzo)
# Il codice vero non sta in nessun file: per provarlo una volta, TRK_CODICE='...' nell'ambiente.
import sys, os, json, subprocess, time, hashlib, base64
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/claude/tracker-build')
import invito
SRC = os.environ.get('TRK_SRC', '/home/claude/diario/index.html'); VERO = os.environ.get('TRK_CODICE', '')
LIVE = sys.argv[2] if sys.argv[1:2] == ['--vivo'] else None
PKG = LIVE or 'http://localhost:8766/'; SORG = 'http://localhost:8765/'; VAR = 'http://localhost:8768/'; PROVA = 'codice di prova 12'
SEED = open('/home/claude/tracker-build/dati_inventati.js', encoding='utf-8').read().replace('%THEME%', 'elettrico').replace('%MODE%', 'chiaro')
errs = []
def check(c, l):
    print(('ok   ' if c else 'FAIL ') + l)
    if not c: errs.append(l)
ok = lambda page: page.evaluate("localStorage.getItem('tracker:ok')")
def fresh(b, url, wide=False):
    ctx = b.new_context(viewport={'width': 1440, 'height': 900} if wide else {'width': 390, 'height': 844}, locale='it-IT', service_workers='block')
    page = ctx.new_page(); page.set_default_timeout(20000); page.on('pageerror', lambda e: errs.append('pageerror ' + str(e))); page.goto(url); return ctx, page
srv = None
if not LIVE:
    v = invito.verifier(PROVA); json.dump(v, open('/tmp/invito-prova.json', 'w'))
    subprocess.run([sys.executable, '/home/claude/tracker-build/build.py', SRC, '/tmp/pkg-invito'], check=True, capture_output=True, env=dict(os.environ, TRK_INVITO='/tmp/invito-prova.json'))
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8768', '--bind', '127.0.0.1', '--directory', '/tmp/pkg-invito'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        if not LIVE:
            c, g = fresh(b, VAR); g.wait_for_selector('#gate-code')
            check('su invito' in g.inner_text('h1') and g.locator('#ob-name').count() == 0 and g.evaluate("document.querySelector('#nav').hidden"), 'dispositivo mai usato: prima di tutto chiede il codice d\u2019invito')
            g.click('[data-a="gate-go"]'); check('Scrivi il codice' in g.inner_text('#gate-err'), 'campo vuoto: lo dice')
            g.fill('#gate-code', 'codice di prova 13'); g.click('[data-a="gate-go"]'); g.wait_for_selector('#gate-err'); g.wait_for_selector('[data-a="gate-go"]:not([disabled])')
            check('non è corretto' in g.inner_text('#gate-err') and ok(g) is None and g.locator('#ob-name').count() == 0, 'codice sbagliato: rifiutato, non si entra')
            g.fill('#gate-code', '  CODICE di-Prova  12 '); g.click('[data-a="gate-go"]'); g.wait_for_selector('#ob-name')
            m = hashlib.pbkdf2_hmac('sha256', invito.clean(PROVA).encode(), base64.b64decode(v['s']), v['n'], 32)
            check(ok(g) == invito.part(m, 'tracker invite proof v1') and len(ok(g)) == 43, 'codice giusto, anche con maiuscole, spazi e trattini: si passa al primo avvio')
            g.reload(); g.wait_for_selector('#ob-name'); check(g.locator('#gate-code').count() == 0, 'riaprendo, il codice non viene più chiesto')
            c.close(); c, g = fresh(b, VAR); g.wait_for_selector('#gate-code'); g.fill('#gate-code', PROVA); g.press('#gate-code', 'Enter'); g.wait_for_selector('#ob-name'); check(True, 'il tasto Invio vale come il pulsante')
            c.close(); c, g = fresh(b, VAR); g.wait_for_selector('#gate-code'); g.evaluate(SEED); g.reload(); g.wait_for_selector('.top h1')
            check(g.locator('#gate-code').count() == 0 and ok(g) is None, 'dispositivo che ha già i suoi dati: non viene chiuso fuori')
            c.close(); c, g = fresh(b, VAR, True); g.wait_for_selector('#gate-code'); check(g.evaluate('document.documentElement.scrollWidth <= innerWidth') and g.locator('.brand').count() <= 1, 'su computer la schermata sta nella pagina')
            page_txt = open('/tmp/pkg-invito/index.html', encoding='utf-8').read(); check(invito.clean(PROVA) not in invito.clean(page_txt) and v['h'] in page_txt, 'nel pacchetto c\u2019è l\u2019impronta, non il codice')
            c.close(); c, g = fresh(b, SORG); g.wait_for_selector('#ob-name'); check(g.locator('#gate-code').count() == 0, 'sorgente non costruito (e versione dentro Claude): nessuna schermata d\u2019invito'); c.close()
        c, g = fresh(b, PKG); g.wait_for_selector('#gate-code'); g.fill('#gate-code', PROVA); g.click('[data-a="gate-go"]'); g.wait_for_selector('#gate-err')
        check('non è corretto' in g.inner_text('#gate-err') and ok(g) is None, 'pacchetto vero (%s): chiede il codice e rifiuta quello di prova' % PKG)
        if VERO:
            g.wait_for_selector('[data-a="gate-go"]:not([disabled])'); g.fill('#gate-code', VERO); g.click('[data-a="gate-go"]'); g.wait_for_selector('#ob-name'); check(len(ok(g)) == 43, 'pacchetto vero: il codice vero fa entrare')
            check(invito.clean(VERO) not in invito.clean(g.content()), 'pacchetto vero: il codice non è scritto nella pagina')
        b.close()
finally:
    if srv: srv.terminate()
print('ERRORI:', errs if errs else 'nessuno'); sys.exit(1 if errs else 0)
