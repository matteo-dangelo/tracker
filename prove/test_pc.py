# Prova della disposizione per computer: stessa app, finestra larga. Dati inventati.
# uso: python3 test_pc.py [indirizzo]   (senza indirizzo prova il sorgente servito sulla porta 8765)
import sys, json, tempfile
from playwright.sync_api import sync_playwright
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/index.html'
QUIET = ('Failed to load resource', 'when fetching the script')   # il sorgente servito da solo chiede i caratteri a Google e non ha sw.js: non sono errori dell'app
ok = bad = 0; errs = []


def check(c, l):
    global ok, bad
    if c: ok += 1; print('ok  ', l)
    else: bad += 1; print('FAIL', l)


HEAD = ['TARGET', 'ESERCIZIO', 'SERIE', 'REP GOAL', 'REST', 'NOTE ESECUZIONE', "INTENSITA'", '', 'SET 1', 'SET 2', 'SET 3']
PIANO = [['TIRATA'], HEAD,
         ['Dorso', 'Lat machine', '3', '8-10', '3 minuti', 'Petto in fuori', 'RIR: 1', '', '50kg x9', '50kg x8', '45kg x9'],
         ['Bicipiti', 'Curl manubri', '3', '10-15', '90', '', 'RIR: 0', '', '10kg x13', '10kg x11'],
         ['GAMBE'], HEAD,
         ['Quads', 'Leg press', '3', '8-10', '4 minuti', '', 'RIR: 1', '', '120kg x9', '120kg x8'],
         ['Femorali', 'Leg curl', '3', '8-12', '2 minuti', '', 'RIR: 0', '', '35kg x11']]
TSV = '\n'.join('\t'.join(r) for r in PIANO)


def until(page, js, ms=8000):   # attesa fatta da qui: wait_for_function usa eval, vietato dalle regole di sicurezza della versione installabile
    for _ in range(ms // 50):
        if page.evaluate(js): return
        page.wait_for_timeout(50)
    raise TimeoutError(js)


def box(page, sel): return page.locator(sel).first.bounding_box()
def plan(page): return json.loads(page.evaluate("localStorage.getItem('diario:v1:plan')") or '{"sessions":[]}')
def text(page): return page.inner_text('#main').lower()
def nav(page, what): page.click(f'#nav [data-a="tab"][data-tab="{what}"]')
def view(page): return page.get_attribute('#main', 'data-v')
def fits(page): return page.evaluate("(() => { const m = document.querySelector('#main'); return document.documentElement.scrollWidth <= innerWidth && m.scrollWidth <= m.clientWidth + 1; })()")
def nav_hidden(page): return page.evaluate("document.querySelector('#nav').hidden")
def centred(page, sel, vw, vh, tol=30): b = box(page, sel); return abs(b['x'] + b['width'] / 2 - vw / 2) <= tol and abs(b['y'] + b['height'] / 2 - vh / 2) <= tol
def beside(a, b): return a['x'] + a['width'] <= b['x'] + 1 and a['y'] < b['y'] + b['height'] and b['y'] < a['y'] + a['height']   # a a sinistra di b, sulla stessa fascia
def paste(page):
    page.click('[data-a="imp-open"]'); page.wait_for_selector('.panel'); page.click('[data-a="imp-paste"]'); page.fill('#imp-in', TSV); page.click('[data-a="imp-text"]')
    until(page, "!!document.querySelector('[data-a=\"imp-do\"]')")


def open_ctx(p, w, h, mobile=False):
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width': w, 'height': h}, locale='it-IT', is_mobile=mobile, has_touch=mobile)
    ctx.add_init_script(AMMESSO); page = ctx.new_page(); page.set_default_timeout(8000)
    page.on('pageerror', lambda e: errs.append('pageerror ' + str(e))); page.on('console', lambda m: errs.append('console ' + m.text) if m.type == 'error' and not any(x in m.text for x in QUIET) else None)
    return ctx, page


def start(page):
    page.goto(URL); page.wait_for_selector('#ob-name'); page.fill('#ob-name', 'Giulia')
    for _ in range(3): page.click('[data-a="ob-next"]')
    page.wait_for_selector('.top h1')
    if page.locator('[data-a="inst-x"]').count(): page.click('[data-a="inst-x"]')


with sync_playwright() as p:
    W, H = 1440, 900
    ctx, page = open_ctx(p, W, H)

    # ---------- primo avvio ----------
    page.goto(URL); page.wait_for_selector('#ob-name')
    b = box(page, '.ob'); check(abs(b['x'] + b['width'] / 2 - W / 2) <= 30 and b['width'] <= 540 and nav_hidden(page), 'primo avvio: una colonna al centro, senza colonna laterale')
    page.fill('#ob-name', 'Giulia'); page.press('#ob-name', 'Enter'); page.click('[data-a="ob-next"]'); page.click('[data-a="ob-next"]'); page.wait_for_selector('.top h1')
    if page.locator('[data-a="inst-x"]').count(): page.click('[data-a="inst-x"]')

    # ---------- colonna laterale e pagina di oggi ----------
    n = box(page, '#nav'); labels = [x.strip() for x in page.locator('#nav .tab span').all_inner_texts()]
    check(n['x'] < 30 and 230 <= n['width'] <= 270 and n['height'] > H - 60, 'colonna laterale a sinistra, alta quanto la finestra')
    check(labels == ['Oggi', 'Allenamento', 'Alimentazione', 'Andamenti', 'Impostazioni'] and page.locator('#nav .brand').count() == 1, 'colonna laterale: tutte le sezioni con il nome, andamenti e impostazioni')
    check(view(page) == 'oggi' and page.locator('.home').count() == 1 and page.locator('.top [data-a="settings"]').count() == 0 and page.locator('#main [data-a="stats"]').count() == 0, 'oggi: disposizione larga, impostazioni e andamenti solo nella colonna laterale')
    check(beside(box(page, '.home > .col'), box(page, '.rail')) and page.locator('.rail .cd').count() >= 28, 'oggi: il calendario del mese è aperto accanto ai blocchi')
    blk = page.locator('.dash .blk'); check(blk.count() == 2 and beside(blk.nth(0).bounding_box(), blk.nth(1).bounding_box()), 'oggi: i blocchi sono affiancati')
    check(fits(page), 'oggi: niente esce dalla finestra')
    month = page.inner_text('.rail .cal-t')
    page.click('.rail [data-a="cal-m"][data-d="-1"]'); prev = page.inner_text('.rail .cal-t')
    check(prev != month and page.locator('#sheet .panel').count() == 0, 'calendario accanto: cambia mese senza aprire finestre')
    page.click('.rail .cd:not([disabled]) >> nth=9'); h1 = page.inner_text('.top h1')
    check(not h1.startswith('Ciao') and page.locator('[data-a="day-flip"]').count() == 1 and page.inner_text('.rail .cal-t') == prev and page.locator('.rail .cd.sel').count() == 1, 'calendario accanto: un clic apre un giorno passato')
    page.click('[data-a="wt-open"]'); page.wait_for_selector('#wt-val'); check(centred(page, '.panel', W, H), 'finestra del peso al centro dello schermo'); page.fill('#wt-val', '70,8'); page.press('#wt-val', 'Enter')
    until(page, "!document.querySelector('#sheet .panel')"); check('70,8' in text(page) and page.locator('.rail .cd.sel i').count() == 1, 'giorno passato: peso salvato con Invio, il calendario lo segna')
    page.click('[data-a="day-flip"]'); check(page.inner_text('.top h1') == 'Ciao, Giulia' and page.inner_text('.rail .cal-t') == month, 'torna a oggi: giorno e mese tornano quelli di oggi')
    page.click('button.pill-date'); page.wait_for_selector('.panel .cal'); check(centred(page, '.panel', W, H), 'il calendario si apre anche dalla data, in una finestra al centro'); page.keyboard.press('Escape')
    until(page, "!document.querySelector('#sheet .panel')")

    # ---------- nuova sessione, a righe ----------
    nav(page, 'allenamento'); check(view(page) == 'allenamento' and page.locator('.cols.one').count() == 1, 'allenamento senza storico: una colonna sola')
    page.click('[data-a="ses-new"]'); page.wait_for_selector('#ses-name')
    check(nav_hidden(page) and view(page) == 'session', 'editor di sessione: schermata di lavoro, senza colonna laterale')
    page.fill('#ses-name', 'Spinta'); page.fill('#ex-name-0', 'Panca piana'); page.fill('#ex-note-0', 'Scapole addotte'); page.select_option('#ex-rest-0', '90')
    a, s, t, r = box(page, '#ex-name-0'), box(page, '#ex-n-0'), box(page, '#ex-note-0'), box(page, '#ex-rest-0')
    check(beside(a, s) and t['y'] > a['y'] + a['height'] - 1 and beside(t, r), 'editor: nome e numeri su una riga, nota e recupero sulla riga sotto')
    page.click('[data-a="ex-add"]'); page.fill('#ex-name-1', 'Lento avanti'); check(fits(page), 'editor: niente esce dalla finestra')
    page.click('[data-a="ses-save"]'); page.wait_for_selector('.top h1')
    ses = plan(page)['sessions']
    check(len(ses) == 1 and ses[0]['name'] == 'Spinta' and [e['name'] for e in ses[0]['ex']] == ['Panca piana', 'Lento avanti'] and ses[0]['ex'][0].get('rest') == 90 and not nav_hidden(page), 'sessione salvata dal computer, con il recupero del primo esercizio')

    # ---------- importazione ----------
    page.click('[data-a="imp-open"]'); page.wait_for_selector('.panel'); check(centred(page, '.panel', W, H), 'importa: la finestra di scelta del file è al centro'); page.keyboard.press('Escape')
    until(page, "!document.querySelector('#sheet .panel')"); paste(page)
    cards = page.locator('.cols.imp > .col > .stack > section')
    check(view(page) == 'import' and nav_hidden(page) and cards.count() == 2, 'importa: anteprima con le due sessioni lette')
    check(beside(box(page, '.cols.imp .side'), cards.nth(0).bounding_box()) and beside(cards.nth(0).bounding_box(), cards.nth(1).bounding_box()), 'importa: scelte a sinistra, sessioni affiancate a destra')
    check(page.locator('.cols.imp .side [data-a="imp-do"]').count() == 1 and fits(page), 'importa: il tasto di conferma sta con le scelte, niente esce dalla finestra')
    page.click('[data-a="imp-do"]'); page.wait_for_selector('.top h1')
    check([s['name'] for s in plan(page)['sessions']] == ['Spinta', 'TIRATA', 'GAMBE'] and page.locator('[data-a="imp-undo"]').count() == 1, 'importazione confermata: due sessioni in più')
    page.click('[data-a="imp-undo"]'); check([s['name'] for s in plan(page)['sessions']] == ['Spinta'], 'importazione annullata: resta solo la sessione di prima')
    paste(page); page.click('[data-a="imp-do"]'); page.wait_for_selector('.top h1'); check(len(plan(page)['sessions']) == 3, 'importazione rifatta')

    # ---------- allenamento in corso ----------
    page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg')
    rows = page.locator('.cols.wk .side .li')
    check(view(page) == 'workout' and nav_hidden(page) and rows.count() == 2 and beside(box(page, '.cols.wk .side'), box(page, '.cols.wk > .col >> nth=1')), 'allenamento in corso: elenco degli esercizi accanto a quello attuale')
    page.fill('#w-kg', '40'); page.fill('#w-reps', '8'); page.press('#w-reps', 'Enter')
    until(page, "document.querySelectorAll('.chips button.chip').length === 1"); check('1 di 3 serie' in rows.nth(0).inner_text() and rows.nth(0).get_attribute('aria-current') == 'true', 'serie salvata con Invio: l\'elenco la conta')
    rows.nth(1).click(); check(page.inner_text('#main h1') == 'Lento avanti' and page.locator('.cols.wk .side .li').nth(1).get_attribute('aria-current') == 'true', 'un clic sull\'elenco porta all\'altro esercizio')
    check(fits(page), 'allenamento in corso: niente esce dalla finestra')
    page.click('[data-a="back"]'); page.wait_for_selector('.top h1')
    check(page.locator('#nav .live').count() == 1 and 'Spinta' in page.inner_text('#nav .live'), 'uscendo, la colonna laterale ricorda l\'allenamento in corso')
    page.click('#nav .live'); page.wait_for_selector('#w-kg'); check(view(page) == 'workout', 'dalla colonna laterale si riprende l\'allenamento')
    page.click('[data-a="w-end"] >> nth=-1'); page.wait_for_selector('.panel [data-a="yes"]'); check(centred(page, '.panel', W, H), 'conferma di chiusura al centro'); page.click('.panel [data-a="yes"]')
    until(page, "document.querySelector('#main').dataset.v === 'done'"); b = box(page, '.ob')
    check(abs(b['x'] + b['width'] / 2 - W / 2) <= 30 and nav_hidden(page), 'riepilogo di fine allenamento al centro'); page.click('[data-a="done-close"]'); page.wait_for_selector('.top h1')
    check(page.locator('#nav .live').count() == 0 and view(page) == 'oggi', 'chiuso il riepilogo si torna a oggi')

    # ---------- sezioni su due colonne ----------
    nav(page, 'allenamento'); cols = page.locator('.cols > .col')
    check(page.locator('.cols.one').count() == 0 and cols.count() == 2 and beside(cols.nth(0).bounding_box(), cols.nth(1).bounding_box()) and 'ultimi allenamenti' in cols.nth(1).inner_text().lower(), 'allenamento: sessioni a sinistra, storico a destra')
    check(fits(page), 'allenamento: niente esce dalla finestra')
    nav(page, 'cibo'); cols = page.locator('.cols > .col'); t = text(page)
    check(view(page) == 'cibo' and page.locator('.seg2').count() == 0 and cols.count() == 2 and beside(cols.nth(0).bounding_box(), cols.nth(1).bounding_box()) and 'i tuoi pasti' in t and '70,8' in t, 'alimentazione: pasti e peso insieme, senza interruttore')
    page.click('[data-a="meal-new"]'); page.wait_for_selector('#meal-name'); page.fill('#meal-name', 'Colazione'); page.press('#meal-name', 'Enter'); until(page, "!document.querySelector('#sheet .panel')")
    check('colazione' in text(page) and fits(page), 'alimentazione: pasto creato da tastiera, niente esce dalla finestra')
    page.click('#nav [data-a="stats"]')
    check(view(page) == 'stats' and not nav_hidden(page) and page.get_attribute('#nav [data-a="stats"]', 'aria-current') == 'page' and page.locator('#nav .tab.on').count() == 1 and page.locator('#main [data-a="back"]').count() == 0, 'andamenti: una sezione della colonna laterale, senza tasto indietro')
    cs = page.locator('.gridc > section'); check(cs.count() >= 2 and beside(cs.nth(0).bounding_box(), cs.nth(1).bounding_box()) and fits(page), 'andamenti: schede su due colonne')
    page.click('[data-a="stats-n"][data-v="4"]'); check(page.get_attribute('[data-a="stats-n"][data-v="4"]', 'aria-pressed') == 'true' and not nav_hidden(page), 'andamenti: il periodo si cambia come prima')
    page.click('.gridc [data-a="ex-detail"] >> nth=0'); page.wait_for_selector('.panel'); check(centred(page, '.panel', W, H, 40), 'andamento di un esercizio in una finestra al centro'); page.keyboard.press('Escape'); until(page, "!document.querySelector('#sheet .panel')")
    page.click('#nav [data-a="settings"]'); page.wait_for_selector('#set-name'); check(centred(page, '.panel', W, H, 40) and view(page) == 'stats', 'impostazioni dalla colonna laterale, da qualunque sezione'); page.keyboard.press('Escape')
    until(page, "!document.querySelector('#sheet .panel')")

    # ---------- la finestra si stringe e si allarga ----------
    nav(page, 'oggi'); page.set_viewport_size({'width': 390, 'height': 844}); until(page, "!document.querySelector('.home')")
    n = box(page, '#nav'); check(n['y'] > 700 and n['width'] > 300 and page.locator('#nav .brand').count() == 0 and page.locator('.top [data-a="settings"]').count() == 1 and page.locator('#main [data-a="stats"]').count() == 1, 'finestra stretta: torna la disposizione del telefono')
    page.set_viewport_size({'width': W, 'height': H}); until(page, "!!document.querySelector('.home')"); check(box(page, '#nav')['x'] < 30 and page.locator('#nav .brand').count() == 1, 'finestra larga: torna la disposizione per computer')
    nav(page, 'allenamento'); page.click('[data-a="ses-edit"] >> nth=0'); page.wait_for_selector('#ses-name'); page.fill('#ses-name', 'Spinta bis'); page.set_viewport_size({'width': 390, 'height': 844}); page.wait_for_timeout(300)
    page.press('#ses-name', 'Tab'); page.wait_for_timeout(200); check(page.input_value('#ses-name') == 'Spinta bis', 'cambiare larghezza mentre si scrive non perde il testo')
    page.set_viewport_size({'width': W, 'height': H}); page.wait_for_timeout(300); check(page.input_value('#ses-name') == 'Spinta bis' and beside(box(page, '#ex-name-0'), box(page, '#ex-n-0')), 'tornati larghi, l\'editor è di nuovo a righe con il testo scritto'); page.click('[data-a="back"]'); page.wait_for_selector('.top h1')

    # ---------- altre larghezze ----------
    for w, h in ((1000, 700), (1024, 768), (1280, 720), (1366, 768), (1920, 1080), (2560, 1440)):
        page.set_viewport_size({'width': w, 'height': h}); page.wait_for_timeout(250); out = []
        nav(page, 'oggi'); out.append(('oggi', fits(page) and beside(box(page, '.home > .col'), box(page, '.rail'))))
        nav(page, 'allenamento'); out.append(('allenamento', fits(page)))
        nav(page, 'cibo'); out.append(('alimentazione', fits(page)))
        page.click('#nav [data-a="stats"]'); out.append(('andamenti', fits(page)))
        nav(page, 'allenamento'); page.click('[data-a="ses-edit"] >> nth=0'); page.wait_for_selector('#ses-name'); out.append(('editor', fits(page) and beside(box(page, '#ex-name-0'), box(page, '#ex-n-0')))); page.click('[data-a="back"]')
        paste(page); out.append(('importa', fits(page) and page.locator('.cols.imp .side').count() == 1)); page.click('[data-a="back"]'); page.wait_for_selector('.top h1')
        page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg'); out.append(('in corso', fits(page))); page.click('[data-a="w-end"] >> nth=-1'); page.click('.panel [data-a="yes"]'); page.wait_for_selector('.top h1')
        nb = page.evaluate("(() => { const n = document.querySelector('#nav'); return n.scrollHeight <= n.clientHeight + 1; })()")
        check(all(v for _, v in out) and nb, f'{w}×{h}: tutte le pagine stanno nella finestra' + ('' if all(v for _, v in out) and nb else ' · no: ' + ', '.join(k for k, v in out if not v) + ('' if nb else ', colonna laterale')))
    ctx.close()

    # ---------- telefono: niente di tutto questo ----------
    ctx, page = open_ctx(p, 390, 844, mobile=True); start(page)
    check(page.locator('.home, .cols, .gridc, .brand, .rail, .blk').count() == 0 and page.locator('.top [data-a="settings"]').count() == 1 and page.locator('#nav .tab').count() == 3 and page.locator('#nav .tab span').count() == 1, 'telefono: una colonna, barra in basso, impostazioni in alto')
    page.click('[data-a="tab"][data-tab="cibo"]'); check(page.locator('.seg2').count() == 1 and page.locator('.cols').count() == 0, 'telefono: pasti e peso con l\'interruttore, come prima')
    page.click('[data-a="tab"][data-tab="oggi"]'); page.click('[data-a="stats"]'); check(nav_hidden(page) and page.locator('#main [data-a="back"]').count() == 1 and page.locator('.gridc').count() == 0, 'telefono: andamenti a tutto schermo con il tasto indietro, come prima')
    n = box(page, '.app'); check(n['width'] == 390, 'telefono: la pagina è larga quanto lo schermo')
    ctx.close()
    ctx, page = open_ctx(p, 820, 1180, mobile=True); start(page)
    check(page.locator('.home, .brand').count() == 0 and box(page, '.app')['width'] == 480, 'tavoletta in verticale: resta la colonna del telefono al centro')
    ctx.close()

check(not errs, 'nessun errore nella console' + ('' if not errs else ': ' + ' | '.join(errs[:5])))
print(f'\n{ok} ok, {bad} fail')
print('ERRORI:', 'nessuno' if not bad else bad)
sys.exit(1 if bad else 0)
