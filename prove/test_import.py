"""Prova dell'importazione da foglio di calcolo, del recupero per esercizio e delle note lunghe.
Il file Excel di prova viene costruito qui, con dati inventati e la stessa struttura delle schede vere.
Uso: python3 test_import.py [indirizzo]   (predefinito: http://localhost:8765/index.html)"""
import io, json, sys, tempfile, zipfile
from xml.sax.saxutils import escape
from playwright.sync_api import sync_playwright
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/index.html'
OUT = '/home/claude/tracker-build/'
errs = []
QUIET = ('Failed to load resource', 'when fetching the script')   # il sorgente servito da solo chiede i caratteri a Google e non ha sw.js: non sono errori dell'app


def check(c, l):
    print(('ok   ' if c else 'FAIL ') + l)
    if not c: errs.append(l)


# ---------- file di prova ----------
HEAD = ['TARGET', 'ESERCIZIO', 'SERIE', 'REP GOAL', 'REST', 'NOTE ESECUZIONE', "INTENSITA'", None, 'SET 1', 'SET 2', 'SET 3', 'SET 4', 'NOTE MICROCICLO SUCCESSIVO']
LONG = 'falla lenta in discesa, tre secondi, uno di fermo in basso e poi spinta esplosiva senza staccare il bacino dallo schienale, piedi a metà pedana e ginocchia in linea con le punte'
SCHEDA = [
    ['UPPER A'], HEAD,
    [('rich', ['Spal', 'le']), 'Lento manubri', '3', '8-12', '2 minuti', 'Gomiti sotto i polsi', 'RIR: 1', None, '20kg x10', '20kg x9', '18kg x10', None, '22kg'],
    ['Petto', 'Panca inclinata', '2', '6-8, 8-10', "3'", None, 'RIR: 1 alla prima, 0 alla seconda', None, '60kg x7 (+1)', '55kg x9 (/)', None, None, '62,5kg - scapole addotte'],
    ['Dorso', 'Rematore singolo', '2', '8-10', '60" tra i lati', None, 'RIR 0', None, '32,5kg x8', '30kg x'],
    [None, 'Plank', '3', '30 secondi', '45 secondi', 'glutei contratti'],
    ['LOWER'], HEAD,
    ['Quads', 'Leg press', '2', '8-10', '4/5 minuti', '1 secondo di fermo in basso', 'RIR: 1', None, '180kg x9', '180kg x8', None, None, '185kg - ' + LONG],
    ['Glutei', 'Hip thrust', '3', '6-10', '2 minuti ', None, 'RIR: 0', None, '100kg x10', '100kg x9', '100kg x8', None, '105kg'],
    ['Polpacci', 'Calf in piedi', '3', '10-15', '1:30', None, None, None, 'libero x15', 'libero x12', 'elastico x10'],
    [None, 'da rivedere con il coach'],
    ['Addome', 'Crunch al cavo', '3', '8-12', '2 minuti', None, 'Una parziale su ogni set', None, '40kg x12', '40kg x10', '/'],
    ['UPPER B & <core>'], HEAD,
    ['Addome', 'Crunch al cavo', '3', '8-12', '2 minuti', 'Di spalle', None, None, '40kg x11'],
    ['Bicipiti', 'Curl manubri', '3', '10-15', '90', None, 'RIR 0', None, '12kg', '10kg'],
    ['Avambraccio', 'Flessioni', "da fare quando il giorno dopo NON c'è nessun Upper"],
    ['2 set (RIR: 0)', '8-10'],
]
VECCHIA = [
    ['PUSH'], HEAD,
    [('inline', 'Petto'), ('inline', 'Chest press'), 3, '6-10', '3 minuti', None, 'RIR: 0', None, '70kg x9', '70kg x8', '65kg x8'],
    ['Spalle', 'Alzate laterali', 3.0, '10-15', '2 minuti', None, 'RIR: 0', None, '8kg x14', '8kg x12', '8kg x11'],
    ['PULL'], HEAD,
    ['Dorso', 'Lat machine', 2, '8-10', '3 minuti', None, 'RIR 0-1', None, '65kg x9', '60kg x10'],
]
DIARIO = [['DATA', 'PESO', 'PASSI', 'NOTE'], ['01/12/2026', '71,4', 9000, 'giornata tranquilla'], ['02/12/2026', '71,2', 11000]]
NASCOSTO = [['SEGRETA'], HEAD, ['Petto', 'Non deve comparire', '3', '8-10', '2 minuti']]


def col(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s


def xlsx(sheets):
    sst, idx = [], {}
    def si(xml):
        if xml not in idx: idx[xml] = len(sst); sst.append(xml)
        return idx[xml]
    parts = {}
    for k, (name, state, rows) in enumerate(sheets, 1):
        out = []
        for r, row in enumerate(rows, 1):
            cs = []
            for c, v in enumerate(row, 1):
                ref = f'{col(c)}{r}'
                if v is None: continue
                if isinstance(v, (int, float)): cs.append(f'<c r="{ref}"><v>{v}</v></c>')
                elif isinstance(v, tuple) and v[0] == 'inline': cs.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(v[1])}</t></is></c>')
                elif isinstance(v, tuple) and v[0] == 'rich':
                    runs = ''.join('<r><rPr><b/></rPr><t>' + escape(t) + '</t></r>' for t in v[1]) + '<rPh><t>fonetico</t></rPh>'
                    cs.append('<c r="%s" t="s"><v>%d</v></c>' % (ref, si(runs)))
                else: cs.append('<c r="%s" t="s"><v>%d</v></c>' % (ref, si('<t xml:space="preserve">' + escape(v) + '</t>')))
            out.append(f'<row r="{r}">{"".join(cs)}</row>' if cs else f'<row r="{r}"/>')
        parts[f'xl/worksheets/sheet{k}.xml'] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{"".join(out)}</sheetData></worksheet>'
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    parts['xl/workbook.xml'] = '<?xml version="1.0" encoding="UTF-8"?><workbook ' + ns + '><sheets>' + ''.join('<sheet name="%s" sheetId="%d" %sr:id="rId%d"/>' % (escape(n), k, 'state="hidden" ' if st else '', k) for k, (n, st, _) in enumerate(sheets, 1)) + '</sheets></workbook>'
    parts['xl/_rels/workbook.xml.rels'] = '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Id="rId{k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{k}.xml"/>' for k in range(1, len(sheets) + 1)) + '</Relationships>'
    parts['xl/sharedStrings.xml'] = '<?xml version="1.0" encoding="UTF-8"?><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' + ''.join(f'<si>{x}</si>' for x in sst) + '</sst>'
    parts['[Content_Types].xml'] = '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        for name, text in parts.items():
            z.writestr(zipfile.ZipInfo(name), text.encode('utf-8'), zipfile.ZIP_STORED if name.endswith('.rels') else zipfile.ZIP_DEFLATED)   # una parte non compressa, le altre sì
    return buf.getvalue()


BOOK = xlsx([('DIARIO', False, DIARIO), ('m1', False, VECCHIA), ('Foglio2', False, []), ('riservato', True, NASCOSTO), ('Scheda 2', False, SCHEDA)])
XLSX = {'name': 'scheda-prova.xlsx', 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'buffer': BOOK}
def flat(v): return '' if v is None else (''.join(v[1]) if isinstance(v, tuple) else str(v))
def quoted(t): return '"' + t.replace('"', '""') + '"' if any(ch in t for ch in ';"\n') else t
CSV = '\r\n'.join(';'.join(quoted(flat(v)) for v in row) for row in VECCHIA).replace('PUSH', 'PUSH è').encode('windows-1252')
TSV = '\n'.join('\t'.join(flat(v) for v in row) for row in VECCHIA)


def until(page, js, ms=8000):   # attesa fatta da qui: wait_for_function usa eval, che le regole di sicurezza della versione installabile vietano
    for _ in range(ms // 50):
        if page.evaluate(js): return
        page.wait_for_timeout(50)
    raise TimeoutError(js)


def plan(page): return json.loads(page.evaluate("localStorage.getItem('diario:v1:plan')") or '{"sessions":[]}')
def main_text(page): return page.inner_text('#main').lower()
def tab(page, t): page.click(f'[data-a="tab"][data-tab="{t}"]')
def preview(page): return [{'name': c.locator('h2').inner_text(), 'sub': c.locator('.tile-h .sub').inner_text(), 'ex': [x.inner_text() for x in c.locator('.imp-l .li').all()]} for c in page.locator('#main section.card').all()]


def open_app(p, shots=False):
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width': 390, 'height': 844}, locale='it-IT', is_mobile=True, has_touch=True)
    ctx.add_init_script(AMMESSO); page = ctx.new_page(); page.set_default_timeout(8000)
    page.on('pageerror', lambda e: errs.append('pageerror ' + str(e))); page.on('console', lambda m: errs.append('console ' + m.text) if m.type == 'error' and not any(x in m.text for x in QUIET) else None)
    page.goto(URL); page.wait_for_selector('#ob-name'); page.fill('#ob-name', 'Giulia')
    for _ in range(3): page.click('[data-a="ob-next"]')
    page.wait_for_selector('.top h1')
    if page.locator('[data-a="inst-x"]').count(): page.click('[data-a="inst-x"]')
    return ctx, page


def load(page, files):
    if not page.locator('#imp-file').count(): page.click('[data-a="imp-open"] >> nth=0')
    page.set_input_files('#imp-file', files)


with sync_playwright() as p:
    # ---------- 1. primo avvio: file sbagliati, anteprima, modifica, conferma ----------
    ctx, page = open_app(p)
    def shot(n, full=False): page.screenshot(path=OUT + 'imp-' + n + '.png', full_page=full)
    check('importa la tua scheda' in main_text(page), 'invito a importare nella scheda vuota')
    page.click('[data-a="imp-open"]'); page.wait_for_selector('#imp-file'); page.wait_for_timeout(300); shot('1-scelta')
    load(page, {'name': 'appunti.txt', 'mimeType': 'text/plain', 'buffer': 'lista della spesa\nlatte; pane; uova\n'.encode()})
    page.wait_for_selector('#imp-msg[role="alert"]'); check('non trovo sessioni' in page.inner_text('#imp-msg').lower() and plan(page)['sessions'] == [], 'file senza sessioni: messaggio, dati intatti')
    load(page, {'name': 'vecchio.xls', 'mimeType': 'application/vnd.ms-excel', 'buffer': bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]) + b'\0' * 600})
    page.wait_for_selector('#imp-in'); check('.xls' in page.inner_text('#imp-msg') and plan(page)['sessions'] == [], 'file .xls: spiegazione e campo per incollare le celle')
    load(page, {'name': 'rotto.xlsx', 'mimeType': XLSX['mimeType'], 'buffer': b'PK\x03\x04' + b'non sono un archivio' * 40})
    until(page, "document.querySelector('#imp-msg') && /non riesco a leggere/i.test(document.querySelector('#imp-msg').textContent)"); check(plan(page)['sessions'] == [], 'archivio rovinato: messaggio, dati intatti')
    load(page, XLSX); page.wait_for_selector('#imp-sheet')
    pv = preview(page)
    check(page.inner_text('h1') == 'Dal tuo foglio' and [s['name'] for s in pv] == ['UPPER A', 'LOWER', 'UPPER B & <core>'], 'anteprima: tre sessioni dall\'ultimo foglio visibile, nomi con caratteri speciali intatti')
    check(page.locator('#imp-sheet option').all_inner_texts() == ['DIARIO', 'm1', 'Foglio2', 'Scheda 2'] and page.input_value('#imp-sheet') == '3', 'elenco dei fogli senza quello nascosto, ultimo già scelto')
    check([len(s['ex']) for s in pv] == [4, 4, 2], 'esercizi per sessione: 4, 4, 2')
    e = pv[0]['ex']
    check('Lento manubri' in e[0] and '3 serie · 8-12 ripetizioni · recupero 2:00' in e[0] and 'Carichi: 20×10 · 20×9 · 18×10' in e[0], 'riga letta: serie, ripetizioni, recupero, carichi')
    check('2 serie · 6-10 ripetizioni · recupero 3:00' in e[1] and 'Nel foglio «6-8, 8-10»: ho preso 6-10.' in e[1] and '60×7 · 55×9' in e[1], 'due intervalli: intervallo complessivo e avviso; note tra parentesi ignorate nei carichi')
    check('recupero 1:00' in e[2] and '32,5 kg × 8' in e[2] and 'Carichi non letti: «30kg x».' in e[2], 'virgola decimale letta, cella incompleta segnalata')
    check('3 serie · 30 ripetizioni · recupero 0:45' in e[3] and 'A tempo nel foglio' in e[3] and page.locator('.imp-l small.wn').count() >= 1, 'esercizio a tempo segnalato da controllare')
    l = pv[1]['ex']
    check('recupero 4:00' in l[0] and 'recupero 1:30' in l[2] and 'Carichi: 0 kg × 15 · 12' in l[2] and '«elastico x10»' in l[2], 'recuperi «4/5 minuti» e «1:30», corpo libero come zero chili')
    check('Carichi: 40 kg × 12 · 10' in l[3], 'cella con la sola barra trattata come vuota')
    check('3 serie · 10-15 ripetizioni · recupero 1:30' in pv[2]['ex'][1] and 'Carichi non letti: «12kg», «10kg».' in pv[2]['ex'][1], 'recupero scritto come numero, carichi senza ripetizioni non inventati')
    check('un esercizio è da controllare' in main_text(page), 'conteggio delle righe da controllare')
    check('3 righe non lette' in main_text(page), 'righe fuori schema contate')
    page.click('[data-a="imp-loose"]'); t = page.inner_text('.grp')
    check('da rivedere con il coach' in t and 'Avambraccio · Flessioni' in t and '2 set (RIR: 0) · 8-10' in t, 'righe fuori schema elencate, non scartate in silenzio')
    page.click('[data-a="imp-loose"]')
    check(page.inner_text('[data-a="imp-do"]') == 'Importa 3 sessioni · 10 esercizi', 'tasto di conferma con i totali')
    page.evaluate("document.querySelector('#main').scrollTop = 0"); page.wait_for_timeout(250); shot('2-anteprima'); shot('2-anteprima-intera', True)
    page.click('[data-a="imp-on"][data-i="1"]'); check(page.inner_text('[data-a="imp-do"]') == 'Importa 2 sessioni · 6 esercizi' and 'non la importo' in main_text(page), 'sessione esclusa con un tocco')
    page.click('[data-a="imp-on"][data-i="1"]')
    page.click('[data-a="imp-loads"]'); check('Carichi:' not in page.inner_text('#main') and 'Carichi non letti' not in page.inner_text('#main'), 'carichi tolti dall\'anteprima')
    page.click('[data-a="imp-loads"]'); check('Carichi: 20×10' in page.inner_text('#main'), 'carichi rimessi')
    # modifica dentro l'anteprima
    page.click('[data-a="imp-edit"][data-i="0"]'); page.wait_for_selector('#ses-name')
    check('modifica prima di importare' in main_text(page) and page.input_value('#ex-rest-0') == '120' and page.input_value('#ex-rest-3') == '45', 'editor aperto sulla bozza, recupero per esercizio già compilato')
    check(page.input_value('#ex-note-0') == 'Spalle · RIR: 1\nProssima volta: 22kg\nGomiti sotto i polsi', 'nota composta da muscolo, intensità, prossima volta ed esecuzione; testo con formattazione ricomposto')
    page.wait_for_timeout(250); shot('3-modifica')
    page.fill('#ex-name-3', 'Plank RKC'); page.fill('#ex-rmin-3', '20'); page.fill('#ex-rmax-3', '20'); page.select_option('#ex-rest-3', '60'); page.click('[data-a="ses-save"]')
    page.wait_for_selector('#imp-sheet'); pv = preview(page)
    check('Plank RKC' in pv[0]['ex'][3] and '3 serie · 20 ripetizioni · recupero 1:00' in pv[0]['ex'][3] and 'A tempo nel foglio' not in pv[0]['ex'][3] and plan(page)['sessions'] == [], 'correzione riportata nell\'anteprima, ancora nulla di salvato')
    page.click('[data-a="imp-edit"][data-i="1"]'); page.wait_for_selector('#ses-name'); page.click('[data-a="back"]'); page.wait_for_selector('#imp-sheet')
    check(len(preview(page)) == 3, 'indietro dall\'editor torna all\'anteprima')
    # un altro foglio dello stesso file
    page.select_option('#imp-sheet', '0'); until(page, "/non trovo sessioni/.test(document.querySelector('#toast').textContent)")
    check(page.input_value('#imp-sheet') == '3' and len(preview(page)) == 3, 'foglio senza sessioni: avviso, resta il foglio di prima')
    page.select_option('#imp-sheet', '1'); until(page, "document.querySelectorAll('#main section.card').length === 2"); pv = preview(page)
    check([s['name'] for s in pv] == ['PUSH', 'PULL'] and 'Chest press' in pv[0]['ex'][0] and '3 serie · 6-10 ripetizioni · recupero 3:00' in pv[0]['ex'][0] and '3 serie · 10-15' in pv[0]['ex'][1], 'altro foglio: celle numeriche e testo in linea letti')
    page.select_option('#imp-sheet', '3'); until(page, "document.querySelectorAll('#main section.card').length === 3")
    # conferma
    page.click('[data-a="imp-do"]'); page.wait_for_selector('[data-a="imp-undo"]')
    pl = plan(page); S = {s['name']: s for s in pl['sessions']}
    check(list(S) == ['UPPER A', 'LOWER', 'UPPER B & <core>'] and page.inner_text('h1') == 'Allenamento' and '3 sessioni importate' in page.inner_text('#toast'), 'tre sessioni salvate, scheda Allenamento, avviso e riga per annullare')
    a = S['UPPER A']['ex']
    check({k: a[0][k] for k in ('name', 'n', 'rmin', 'rmax', 'rest', 'ref')} == {'name': 'Lento manubri', 'n': 3, 'rmin': 8, 'rmax': 12, 'rest': 120, 'ref': [[20, 10], [20, 9], [18, 10]]}, 'esercizio salvato con recupero e carichi di riferimento')
    check(a[1]['note'] == 'Petto · RIR: 1 alla prima, 0 alla seconda\nRipetizioni: 6-8, 8-10\nProssima volta: 62,5kg - scapole addotte' and (a[1]['rmin'], a[1]['rmax'], a[1]['rest']) == (6, 10, 180), 'due intervalli: testo originale conservato nella nota')
    check(a[2]['note'] == 'Dorso · RIR 0\nRecupero: 60" tra i lati' and a[2]['rest'] == 60 and a[2]['ref'] == [[32.5, 8]], 'recupero con precisazione: secondi nel campo, testo nella nota')
    check(a[3]['name'] == 'Plank RKC' and (a[3]['rmin'], a[3]['rest']) == (20, 60) and 'ref' not in a[3], 'la correzione fatta in anteprima è quella salvata')
    lw = S['LOWER']['ex']
    check(lw[0]['rest'] == 240 and lw[0]['note'] == 'Quads · RIR: 1\nProssima volta: 185kg - ' + LONG + '\n1 secondo di fermo in basso\nRecupero: 4/5 minuti', 'nota lunga conservata per intero, nell\'ordine utile in palestra')
    check(lw[2]['ref'] == [[0, 15], [0, 12]] and lw[2]['rest'] == 90, 'corpo libero e recupero 1:30 salvati')
    check(lw[3]['id'] == S['UPPER B & <core>']['ex'][0]['id'] and len({x['id'] for s in pl['sessions'] for x in s['ex']}) == 9, 'stesso esercizio in due sessioni: un solo storico')
    check('ref' not in S['UPPER B & <core>']['ex'][1], 'carichi non leggibili: nessun riferimento inventato')
    page.wait_for_timeout(300); shot('4-importate')
    # ---------- 2. in allenamento: riferimento dal foglio, recupero per esercizio, nota lunga ----------
    page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg'); t = page.inner_text('#main')
    check('DAL TUO FOGLIO' in t.upper() and '20×10 · 20×9 · 18×10' in t and 'Oggi prova'.upper() in t.upper() and page.input_value('#w-kg') == '20', 'prima volta: carichi del foglio come riferimento e proposta')
    check(page.locator('#w-note').inner_text() == 'Spalle · RIR: 1\nProssima volta: 22kg\nGomiti sotto i polsi' and page.locator('[data-a="w-note"]').count() == 0, 'nota su più righe, intera se breve')
    page.wait_for_timeout(250); shot('5-allenamento')
    page.click('[data-a="w-save"]'); page.wait_for_selector('#rest-t')
    check(page.inner_text('#rest-t') in ('2:00', '1:59') and page.inner_text('#toast') != 'Nuovo record personale', 'recupero dell\'esercizio (2:00) anche con quello generale spento; nessun record contro i carichi del foglio')
    page.click('[data-a="w-next"]'); page.click('[data-a="w-save"]'); page.wait_for_selector('#rest-t')
    check(page.inner_text('#rest-t') in ('3:00', '2:59'), 'esercizio successivo: il suo recupero, 3:00')
    page.click('[data-a="rest-skip"]'); page.click('[data-a="w-end"]'); page.click('[data-a="yes"]'); page.click('[data-a="done-close"]')
    tab(page, 'allenamento'); check(page.locator('[data-a="imp-undo"]').count() == 0, 'dopo un allenamento l\'annullamento dell\'importazione non è più offerto')
    page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg'); t = page.inner_text('#main')
    check('VOLTA SCORSA' in t.upper() and 'DAL TUO FOGLIO' not in t.upper(), 'seconda volta: vale l\'allenamento vero, non più il foglio')
    page.click('[data-a="w-end"]'); page.click('[data-a="yes"]')
    tab(page, 'allenamento'); page.click('[data-a="ses-start"] >> nth=1'); page.wait_for_selector('#w-kg')
    check(page.locator('[data-a="w-note"]').count() == 1 and page.locator('#w-note.clamp').count() == 1, 'nota lunga ridotta a quattro righe')
    h0 = page.evaluate("document.querySelector('#w-note').offsetHeight"); page.wait_for_timeout(250); shot('6-nota-lunga'); page.click('[data-a="w-note"]')
    check(page.locator('#w-note.clamp').count() == 0 and page.evaluate("document.querySelector('#w-note').offsetHeight") > h0 and page.inner_text('[data-a="w-note"]') == 'Riduci la nota', 'nota lunga aperta per intero con un tocco')
    page.click('[data-a="w-end"]'); page.click('[data-a="yes"]')
    # ---------- 3. seconda importazione: stessi nomi, storico conservato ----------
    ids0 = {x['name']: x['id'] for s in plan(page)['sessions'] for x in s['ex']}
    tab(page, 'allenamento'); load(page, XLSX); page.wait_for_selector('#imp-sheet')
    check('hai già 3 sessioni con gli stessi nomi' in main_text(page) and page.get_attribute('[data-a="imp-rep"][data-v="0"]', 'aria-pressed') == 'true', 'stessi nomi: scelta visibile, si parte da «Aggiungi accanto»')
    page.wait_for_timeout(250); shot('7-stessi-nomi')
    page.click('[data-a="imp-rep"][data-v="1"]'); page.click('[data-a="imp-do"]'); page.wait_for_selector('[data-a="imp-undo"]'); pl = plan(page)
    ids1 = {x['name']: x['id'] for s in pl['sessions'] for x in s['ex']}
    check(len(pl['sessions']) == 3 and ids1['Lento manubri'] == ids0['Lento manubri'] and ids1['Crunch al cavo'] == ids0['Crunch al cavo'] and 'Plank' in ids1 and 'Plank RKC' not in ids1, '«Aggiorna le mie»: tre sessioni, esercizi riconosciuti per nome con lo stesso storico')
    page.click('[data-a="imp-undo"]'); pl = plan(page)
    check('Plank RKC' in {x['name'] for s in pl['sessions'] for x in s['ex']} and page.locator('[data-a="imp-undo"]').count() == 0 and 'annullata' in page.inner_text('#toast'), 'annullamento dalla scheda Allenamento: tutto com\'era')
    load(page, XLSX); page.wait_for_selector('#imp-sheet'); page.click('[data-a="imp-do"]'); page.wait_for_selector('[data-a="imp-undo"]')
    check(len(plan(page)['sessions']) == 6 and page.locator('#toast [data-a="undo"]').count() == 0, '«Aggiungi accanto»: le sessioni di prima restano')
    page.click('[data-a="sort"][data-k="ses"]'); page.click('[data-a="move"][data-k="ses"][data-i="1"][data-d="-1"]'); page.click('[data-a="sort"][data-k="ses"]')
    check(page.locator('[data-a="imp-undo"]').count() == 0 and len(plan(page)['sessions']) == 6, 'dopo un\'altra modifica alle sessioni l\'annullamento non è più offerto, per non cancellarla')
    for s in plan(page)['sessions'][3:]: page.click(f'[data-a="ses-edit"][data-id="{s["id"]}"]'); page.click('[data-a="ses-del"]')
    check(len(plan(page)['sessions']) == 3, 'sessioni doppie tolte a mano')
    # ---------- 4. editor normale: recupero e nota lunga ----------
    page.click('[data-a="ses-new"]'); page.fill('#ses-name', 'Braccia'); page.fill('#ex-name-0', 'Curl'); page.fill('#ex-note-0', 'x' * 500); page.select_option('#ex-rest-0', '90'); page.click('[data-a="ses-save"]')
    b = plan(page)['sessions'][-1]
    check(b['name'] == 'Braccia' and b['ex'][0]['rest'] == 90 and len(b['ex'][0]['note']) == 400, 'sessione fatta a mano: recupero per esercizio e nota fino a 400 caratteri')
    page.click(f'[data-a="ses-edit"][data-id="{b["id"]}"]'); check(page.input_value('#ex-rest-0') == '90', 'recupero riproposto in modifica')
    page.select_option('#ex-rest-0', ''); page.click('[data-a="ses-save"]'); check('rest' not in plan(page)['sessions'][-1]['ex'][0], '«Quello generale» toglie il recupero proprio')
    first = next(s for s in plan(page)['sessions'] if s['name'] == 'UPPER A'); page.click(f'[data-a="ses-edit"][data-id="{first["id"]}"]'); page.click('[data-a="ses-save"]')
    check(next(s for s in plan(page)['sessions'] if s['name'] == 'UPPER A')['ex'][0].get('ref') == [[20, 10], [20, 9], [18, 10]], 'modificare una sessione importata non perde i carichi di riferimento')
    tab(page, 'oggi'); page.click('[data-a="settings"]'); page.click('[data-a="set-group"][data-k="data"]'); page.click('[data-a="backup"]')
    bk = next(s for s in json.loads(page.input_value('#bk-out'))['docs']['plan']['sessions'] if s['name'] == 'UPPER A')['ex'][0]; check(bk['rest'] == 120 and bk['ref'] == [[20, 10], [20, 9], [18, 10]], 'recupero e carichi dentro la copia di sicurezza')
    ctx.close()
    # ---------- 5. CSV e celle incollate ----------
    ctx, page = open_app(p)
    load(page, {'name': 'scheda.csv', 'mimeType': 'text/csv', 'buffer': CSV}); until(page, "document.querySelector('h1') && document.querySelector('h1').textContent === 'Dal tuo foglio'"); pv = preview(page)
    check([s['name'] for s in pv] == ['PUSH è', 'PULL'] and page.locator('#imp-sheet').count() == 0 and 'recupero 3:00' in pv[0]['ex'][0] and 'Carichi: 70×9 · 70×8 · 65×8' in pv[0]['ex'][0], 'CSV con punto e virgola e lettere accentate')
    page.click('[data-a="back"]'); check(plan(page)['sessions'] == [] and page.locator('h1').inner_text() != 'Dal tuo foglio', 'indietro dall\'anteprima: nulla importato')
    page.click('[data-a="imp-open"]'); page.click('[data-a="imp-paste"]'); page.click('[data-a="imp-text"]'); check('incolla prima' in page.inner_text('#toast').lower(), 'celle vuote: richiesta di incollarle')
    page.fill('#imp-in', TSV); page.click('[data-a="imp-text"]'); until(page, "document.querySelector('h1') && document.querySelector('h1').textContent === 'Dal tuo foglio'")
    check([s['name'] for s in preview(page)] == ['PUSH', 'PULL'], 'celle incollate dal foglio')
    page.click('[data-a="imp-do"]'); page.wait_for_selector('[data-a="imp-undo"]'); check(len(plan(page)['sessions']) == 2 and 'ref' in plan(page)['sessions'][0]['ex'][0], 'importazione dalle celle incollate')
    # tema scuro
    tab(page, 'oggi'); page.click('[data-a="settings"]'); page.click('[data-a="set-group"][data-k="look"]'); page.click('[data-a="set-mode"][data-v="scuro"]'); page.click('[data-a="set-done"]')
    tab(page, 'allenamento'); load(page, XLSX); page.wait_for_selector('#imp-sheet'); page.wait_for_timeout(300); page.screenshot(path=OUT + 'imp-8-anteprima-scuro.png')
    page.click('[data-a="imp-edit"][data-i="0"]'); page.wait_for_selector('#ses-name'); page.wait_for_timeout(250); page.screenshot(path=OUT + 'imp-9-modifica-scuro.png'); page.click('[data-a="back"]')
    page.click('[data-a="imp-do"]'); page.wait_for_selector('[data-a="imp-undo"]'); page.wait_for_timeout(300); page.screenshot(path=OUT + 'imp-10-importate-scuro.png')
    ctx.close()
print('ERRORI:', errs if errs else 'nessuno'); sys.exit(1 if errs else 0)
