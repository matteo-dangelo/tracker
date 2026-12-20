import json, sys
from playwright.sync_api import sync_playwright

URL = 'http://localhost:8765/index.html'
OUT = '/home/claude/diario-test/'
errors = []

MOCK = """
(() => {
  const mem = window.__mem = JSON.parse(localStorage.getItem('__cloud') || '{}');
  window.__sets = [];
  const listeners = [];
  const snap = () => ({ metadata: { fromCache: false, hasPendingWrites: false },
    docs: Object.keys(mem).map(id => ({ id, exists: true, data: () => Object.freeze(JSON.parse(JSON.stringify(mem[id]))) })) });
  const db = { collection(path) { window.__path = path; return {
    onSnapshot(next) { listeners.push(next); setTimeout(() => next(snap()), 300); return () => {}; },
    doc(id) { return { async set(body) { await new Promise(r => setTimeout(r, 40)); mem[id] = body; window.__sets.push(id);
      localStorage.setItem('__cloud', JSON.stringify(mem)); listeners.forEach(l => l(snap())); } }; } }; } };
  const user = { async id() { return 'u_test'; } };
  window.claude = { use: async n => n === 'db' ? db : n === 'user' ? user : null };
})();
"""

def check(cond, label):
    print(('ok   ' if cond else 'FAIL ') + label)
    if not cond: errors.append(label)

def main_text(page): return page.inner_text('#main').lower()
def tab(page, t): page.click(f'[data-a="tab"][data-tab="{t}"]')

def ago(page, n): return page.evaluate("n => { const d = new Date(); d.setDate(d.getDate() - n); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }", n)

def flow(page, shots):
    def shot(n):
        if shots: page.screenshot(path=OUT + n + '.png')
    page.goto(URL); page.wait_for_selector('#ob-name')
    check(page.locator('.ob svg rect').count() == 4, 'segno dei gradini nel benvenuto'); shot('d1')
    page.fill('#ob-name', 'Giulia'); page.click('[data-a="ob-next"]')
    check(page.locator('.opt[aria-pressed="true"]').count() == 3, 'benvenuto: tre sezioni attive, tre spente')
    page.click('[data-a="ob-next"]'); page.click('[data-a="ob-pal"][data-k="fragola"]'); page.click('[data-a="ob-next"]')
    check('Ciao, Giulia' in page.inner_text('h1') and 'crea la tua prima sessione' in main_text(page), 'avvio vuoto con saluto')
    check(page.locator('[data-a="tab"]').count() == 3, 'tre schede: Oggi, Allenamento, Alimentazione')
    # sessione con nota
    page.click('[data-a="ses-new"]'); page.fill('#ses-name', 'Gambe'); page.fill('#ex-name-0', 'Squat con bilanciere'); page.fill('#ex-note-0', 'Fermi a 4')
    page.click('[data-a="ex-add"]'); page.fill('#ex-name-1', 'Affondi in camminata'); page.fill('#ex-n-1', '2'); page.click('[data-a="ses-save"]')
    # primo allenamento
    page.click('[data-a="ses-start"]'); page.wait_for_selector('#w-kg')
    check('fermi a 4' in main_text(page), 'nota dell\'esercizio visibile in allenamento')
    page.fill('#w-kg', '57,5'); page.click('[data-a="w-step"][data-k="kg"][data-d="1"]')
    check(page.input_value('#w-kg') == '60' and page.inner_text('#cur-chip') == '60×8', 'tasto più e tessera aggiornati')
    for i in range(3): page.click('[data-a="w-save"]')
    check(page.locator('.chip').count() == 3, 'tre serie registrate')
    page.click('[data-a="w-next"]'); page.fill('#w-kg', '20'); page.fill('#w-reps', '10'); page.click('[data-a="w-save"]'); page.click('[data-a="w-save"]')
    page.click('[data-a="w-end"]')
    check(page.inner_text('h1') == 'Fatto.' and page.locator('[data-count="5"]').count() == 1 and page.locator('[data-count="1840"]').count() == 1, 'schermata di fine: 5 serie, 1.840 chili')
    page.wait_for_timeout(1100); check(page.inner_text('[data-count="1840"]') == '1.840', 'conteggio animato arriva al valore')
    page.click('[data-a="done-close"]')
    check('allenamento fatto' in main_text(page), 'blocco Allenamento ridotto a una riga')
    mk = page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('diario:v1:m-'))")
    doc = json.loads(page.evaluate("k => localStorage.getItem(k)", mk[0]))
    check(len(doc['workouts']) == 1 and doc['workouts'][0]['ex'][0]['sets'] == [[60, 8], [60, 8], [60, 8]], 'allenamento salvato')
    # seconda volta
    page.click('[data-a="open-block"][data-k="w"]'); page.click('[data-a="ses-start"]'); page.wait_for_selector('#w-kg')
    t = page.inner_text('#main')
    check('60 kg × 8 · 8 · 8' in t and '60 kg × 9 · 8 · 8' in t and page.input_value('#w-reps') == '9', 'volta scorsa e proposta')
    page.click('[data-a="w-save"]'); page.click('[data-a="back"]')
    check('in corso' in main_text(page), 'allenamento resta in corso')
    # peso e pasti
    page.click('.tile [data-a="wt-open"]'); page.fill('#wt-val', '72,4'); page.click('[data-a="wt-step"][data-d="1"]')
    check(page.input_value('#wt-val') == '72,5', 'peso: più un etto')
    page.click('[data-a="wt-save"]')
    page.click('[data-a="meal-new"]'); page.fill('#meal-name', 'Colazione'); page.fill('#meal-k', '420'); page.fill('#meal-p', '32'); page.click('[data-a="meal-save"]')
    tab(page, 'cibo'); check(page.inner_text('h1') == 'Alimentazione', 'scheda unica Alimentazione')
    page.click('[data-a="meal-new"]'); page.fill('#meal-name', 'Pranzo'); page.fill('#meal-k', '820'); page.click('[data-a="meal-save"]')
    page.click('[data-a="targets"]'); page.fill('#tg-k', '2100'); page.click('[data-a="targets-save"]')
    tab(page, 'oggi'); page.click('.pills [data-a="meal-toggle"] >> nth=0')
    check('1 su 2' in page.inner_text('.tile.c3') and '420 di 2.100' in page.inner_text('.tile.c3'), 'pasto spuntato, calorie e obiettivo')
    shot('a1')
    page.click('[data-a="go-cibo"][data-v="pasti"]'); page.click('[data-a="go-cibo"][data-v="peso"]')
    check('media 7 giorni' in main_text(page), 'Peso dentro Alimentazione')
    # ieri
    tab(page, 'oggi'); page.click('[data-a="cal"]'); page.click(f'[data-a="cal-pick"][data-d="{ago(page, 1)}"]')
    check(page.inner_text('h1') == 'Ieri' and page.locator('.pills [aria-pressed="true"]').count() == 0, 'ieri dal calendario: giornata separata')
    page.click('.pills [data-a="meal-toggle"] >> nth=1'); page.click('[data-a="day-flip"]')
    check(page.locator('.pills [data-a="meal-toggle"][aria-pressed="true"]').count() == 1, 'la spunta di ieri non tocca oggi')
    # annulla
    page.click('[data-a="go-cibo"][data-v="pasti"]'); page.click('[data-a="meal-edit"] >> nth=0'); page.click('[data-a="meal-del"]')
    check(page.locator('[data-a="meal-edit"]').count() == 1, 'pasto eliminato senza conferma')
    page.click('#toast [data-a="undo"]'); check(page.locator('[data-a="meal-edit"]').count() == 2, 'Annulla lo riporta')
    page.click('[data-a="sort"][data-k="meals"]'); page.click('[data-a="move"][data-k="meals"][data-i="1"][data-d="-1"]')
    check(json.loads(page.evaluate("localStorage.getItem('diario:v1:diet')"))['meals'][0]['name'] == 'Pranzo', 'pasti riordinati')
    shot('d2'); page.click('[data-a="move"][data-k="meals"][data-i="1"][data-d="-1"]'); page.click('[data-a="sort"][data-k="meals"]')
    check(page.locator('[data-a="move"]').count() == 0 and page.locator('[data-a="meal-edit"]').count() == 2, 'uscita dal riordino')
    # impostazioni raggruppate
    tab(page, 'oggi'); page.click('[data-a="settings"]')
    check(page.locator('.grp-h').count() == 4 and page.locator('[data-a="set-mod"]').count() == 0, 'impostazioni in quattro gruppi chiusi')
    shot('a2')
    page.click('[data-a="set-group"][data-k="mods"]')
    for k in 'ahs': page.click(f'[data-a="set-mod"][data-k="{k}"]')
    page.click('[data-a="set-order"][data-k="c"][data-d="-1"]'); page.click('[data-a="set-order"][data-k="c"][data-d="-1"]')
    page.click('[data-a="set-group"][data-k="train"]'); page.click('[data-a="set-rest"][data-v="60"]'); page.click('[data-a="set-done"]')
    st = json.loads(page.evaluate("localStorage.getItem('diario:v1:settings')"))
    check(st['order'] == ['c', 'w', 'g'] and st['rest'] == 60, 'ordine dei blocchi e recupero salvati')
    # attività, abitudini, giornata
    page.click('[data-a="act-new"]'); page.fill('#act-n', 'Corsa'); page.fill('#act-min', '35'); page.fill('#act-km', '5,2'); page.click('[data-a="act-save"]')
    check(page.locator('[data-a="acts"]').count() == 1, 'attività libera registrata')
    page.click('[data-a="hab-manage"]'); page.fill('#hab-0', 'Stretching'); page.click('[data-a="hab-add"]'); page.fill('#hab-1', 'Due litri di acqua'); page.click('[data-a="hab-move"][data-i="1"][data-d="-1"]'); page.click('[data-a="hab-move"][data-i="0"][data-d="1"]'); page.click('[data-a="hab-save"]')
    page.click('[data-a="hab-toggle"] >> nth=0'); page.click('[data-a="day-en"][data-v="4"]'); page.click('[data-a="day-sl"][data-d="1"]'); page.click('[data-a="day-sl"][data-d="1"]')
    check(page.locator('[data-a="hab-toggle"][aria-pressed="true"]').count() == 1 and '7,5' in page.inner_text('#main'), 'abitudini, energia e sonno')
    page.evaluate("document.querySelector('#main').scrollTop = 99999"); shot('a3'); page.evaluate("document.querySelector('#main').scrollTop = 0")
    page.click('[data-a="hab-toggle"] >> nth=1'); tab(page, 'cibo'); tab(page, 'oggi')
    check('giornata completa' in main_text(page), 'Giornata completa ridotta a una riga')
    # record, recupero, esercizio al volo
    page.click('[data-a="resume"]'); page.fill('#w-kg', '70'); page.click('[data-a="w-save"]')
    check(page.inner_text('#toast') == 'Nuovo record personale' and page.locator('#rest').count() == 1 and page.locator('.chip.pop').count() == 1, 'record, recupero e tessera animata')
    page.wait_for_timeout(700); shot('a4')
    page.click('[data-a="rest-skip"]'); check(page.locator('#rest').count() == 0, 'recupero saltato')
    page.click('[data-a="w-addex"]'); page.fill('#ax-name', 'Plank'); page.click('[data-a="w-addex-save"]')
    check(page.inner_text('h1') == 'Plank' and '3 di 3' in page.inner_text('.bar'), 'esercizio aggiunto al volo')
    page.click('[data-a="w-end"]'); page.click('[data-a="yes"]')
    check(page.inner_text('h1') == 'Fatto.' and page.locator('[data-count="1"]').count() >= 1, 'fine allenamento con un record')
    page.wait_for_timeout(1500); shot('a5'); page.click('[data-a="done-close"]')
    tab(page, 'allenamento'); check('attività libere' in main_text(page) and 'record' not in main_text(page), 'scheda Allenamento senza elenco dei record')
    # un giorno più indietro: calendario, modifica e allenamento a posteriori
    tab(page, 'oggi'); page.click('[data-a="cal"]'); page.wait_for_timeout(350); shot('c1')
    check(page.locator('.cd.tr').count() >= 1 and page.locator('.cd:disabled').count() >= 1, 'calendario: giorni con allenamento segnati, futuri non toccabili')
    d3 = ago(page, 3); page.click(f'[data-a="cal-pick"][data-d="{d3}"]')
    check('torna a oggi' in main_text(page) and 'nessun allenamento registrato' in main_text(page), 'giorno passato aperto dal calendario')
    page.click('[data-a="hab-toggle"] >> nth=0'); page.click('.tile [data-a="wt-open"]'); page.fill('#wt-val', '73,0'); page.click('[data-a="wt-save"]')
    page.click('[data-a="retro"]'); page.click('[data-a="retro-go"] >> nth=0'); page.wait_for_selector('#w-kg'); page.fill('#w-kg', '50'); page.click('[data-a="w-save"]')
    check(page.locator('#rest').count() == 0, 'nessun conto alla rovescia per un allenamento a posteriori')
    page.click('[data-a="w-end"]'); page.click('[data-a="yes"]'); check('esercizi' in main_text(page) and 'minuti' not in main_text(page), 'fine allenamento a posteriori senza minuti')
    page.click('[data-a="done-close"]'); shot('c2')
    doc = json.loads(page.evaluate("k => localStorage.getItem(k)", 'diario:v1:m-' + d3[:7]))
    check(any(w['d'] == d3 for w in doc['workouts']) and doc['weights'].get(d3[8:]) == 73 and len(doc['hab'].get(d3[8:], [])) == 1, 'allenamento, peso e abitudine salvati su quel giorno')
    page.click('[data-a="day-flip"]'); check(page.inner_text('h1') == 'Ciao, Giulia', 'ritorno a oggi')
    # riepilogo settimana scorsa e tema scuro
    tab(page, 'oggi'); page.click('[data-a="open-block"][data-k="c"]') if page.locator('[data-a="open-block"][data-k="c"]').count() else None
    page.click('.tile [data-a="wt-open"]'); page.fill('#wt-day', '2026-12-12'); page.fill('#wt-val', '73,1'); page.click('[data-a="wt-save"]')
    check('la settimana scorsa' in main_text(page) and '73,1 kg' in main_text(page), 'riepilogo della settimana scorsa')
    check(page.locator('svg.chart').count() == 0, 'nessun grafico nella pagina Oggi')
    page.click('[data-a="stats"]')
    check('andamenti' in page.inner_text('.bar').lower() and page.locator('svg.chart').count() >= 4 and 'record per esercizio' in main_text(page) and 'stretching' in main_text(page), 'Andamenti: grafici delle sezioni attive, record, abitudini')
    shot('b1'); page.evaluate("document.querySelector('#main').scrollTop = 620"); shot('b2'); page.evaluate("document.querySelector('#main').scrollTop = 99999"); shot('b3')
    page.click('[data-a="ex-detail"] >> nth=0'); page.click('.sh [data-a="close"]')
    page.click('[data-a="stats-n"][data-v="4"]'); check(page.inner_text('[data-a="stats-n"][aria-pressed="true"]') == '1 mese', 'cambio di periodo')
    page.click('[data-a="back"]'); check(page.locator('.top h1').count() == 1, 'ritorno a Oggi')
    page.click('[data-a="settings"]'); page.click('[data-a="set-group"][data-k="look"]'); page.click('[data-a="set-mode"][data-v="scuro"]'); page.click('[data-a="set-pal"][data-k="cielo"]'); page.click('[data-a="set-done"]')
    check(page.evaluate("document.documentElement.dataset.mode") == 'scuro', 'tema scuro')
    page.wait_for_timeout(300); shot('a6'); page.click('[data-a="stats"]'); page.wait_for_timeout(300); shot('b4'); page.click('[data-a="back"]')
    page.click('[data-a="recap-x"]'); check('la settimana scorsa' not in main_text(page), 'riepilogo chiuso')
    page.reload(); page.wait_for_selector('.top h1')
    check('Ciao, Giulia' in page.inner_text('h1') and page.evaluate("document.documentElement.dataset.mode") == 'scuro', 'dopo la ricarica dati e tema ci sono')
    over = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth || document.querySelector('#main').scrollWidth > document.querySelector('#main').clientWidth")
    check(not over, 'nessuno scorrimento orizzontale')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, locale='it-IT', device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(8000)
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    print('--- senza account, 390 px')
    try: flow(page, True)
    except Exception as e: print('ECCEZIONE', str(e)[:300], errors, page.inner_text('body')[:300]); raise
    ctx.close()
    ctx = b.new_context(viewport={'width': 360, 'height': 740}, locale='it-IT'); ctx.add_init_script(MOCK)
    page = ctx.new_page(); page.set_default_timeout(8000); page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    print('--- con account simulato, 360 px')
    try: flow(page, False)
    except Exception as e: print('ECCEZIONE', str(e)[:300], errors, page.inner_text('body')[:300]); raise
    page.wait_for_timeout(1500)
    mem = page.evaluate('Object.keys(window.__mem).sort()')
    check(page.evaluate('window.__path') == 'data/users/u_test' and set(['settings', 'plan', 'diet', 'live', 'habits']).issubset(set(mem)) and any(k.startswith('m-') for k in mem), 'documenti nel percorso privato: ' + ','.join(mem))
    page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('diario:')).forEach(k => localStorage.removeItem(k))")
    page.reload(); page.wait_for_selector('.top h1', timeout=6000)
    check('Ciao, Giulia' in page.inner_text('h1') and page.evaluate('window.__sets.length') == 0, 'nuovo dispositivo: diario ripreso, nessuna scrittura al caricamento')
    ctx.close(); b.close()

print('\nERRORI:', errors if errors else 'nessuno')
sys.exit(1 if errors else 0)
