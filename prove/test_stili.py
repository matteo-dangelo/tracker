# Prova degli stili grafici e delle tavolozze: scelta nelle impostazioni, tenuta di ogni pagina in ogni stile, contrasti misurati.
# uso: python3 test_stili.py [indirizzo]   (senza indirizzo prova il sorgente servito sulla porta 8765). Dati inventati: dati_inventati.js
import os, re, sys, json, tempfile, urllib.request
from playwright.sync_api import sync_playwright
AMMESSO = "try{localStorage.setItem('tracker:ok','1')}catch(e){}"   # dispositivo già ammesso: il codice d'invito ha la sua prova in test_invito.py

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/index.html'
QUI = os.path.dirname(os.path.abspath(__file__))
QUIET = ('Failed to load resource', 'when fetching the script')   # il sorgente servito da solo chiede i caratteri a Google e non ha sw.js: non sono errori dell'app
SEED = open(QUI + '/dati_inventati.js', encoding='utf-8').read().replace('%THEME%', 'elettrico').replace('%MODE%', 'chiaro')
SRC = urllib.request.urlopen(URL).read().decode('utf-8')
PALS = {m[0]: list(m[1:]) for m in re.findall(r"(\w+): \['[^']+', '(#\w{6})', '(#\w{6})', '(#\w{6})', '(#\w{6})'\]", SRC)}
STY = ['pop', 'editoriale', 'neobrutale', 'minimale', 'atletico', 'aurora']; NAMES = ['Pop', 'Editoriale', 'Neo-brutale', 'Minimale', 'Atletico', 'Aurora']
FONT = {'editoriale': 'Fraunces', 'neobrutale': 'Space Grotesk', 'minimale': 'Inter Tight', 'atletico': 'Barlow Condensed', 'aurora': 'Plus Jakarta Sans', 'pop': 'Bricolage Grotesque'}
ok = bad = 0; errs = []; ext = []


def check(c, l):
    global ok, bad
    if c: ok += 1; print('ok  ', l)
    else: bad += 1; print('FAIL', l)


HEAD = ['TARGET', 'ESERCIZIO', 'SERIE', 'REP GOAL', 'REST', 'NOTE ESECUZIONE', "INTENSITA'", '', 'SET 1', 'SET 2', 'SET 3']
TSV = '\n'.join('\t'.join(r) for r in [['TIRATA'], HEAD, ['Dorso', 'Lat machine con presa larga', '3', '8-10', '3 minuti', 'Petto in fuori', 'RIR: 1', '', '50kg x9', '50kg x8', '45kg x9'], ['Bicipiti', 'Curl manubri', '3', '10-15', '90', '', 'RIR: 0', '', '10kg x13', '10kg x11']])
AUDIT = r"""// Contrasto fra un testo e il fondo su cui si trova davvero, risalendo gli antenati e componendo trasparenze e sfumature (caso peggiore).
(() => {
  const parse = c => { let m = /^rgba?\(([^)]+)\)/.exec(c); if (m) { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(parseFloat); return [p[0] / 255, p[1] / 255, p[2] / 255, p[3] == null ? 1 : p[3]]; }
    m = /^color\(srgb ([^)]+)\)/.exec(c); if (m) { const p = m[1].split(/[ \/]+/).filter(Boolean).map(parseFloat); return [p[0], p[1], p[2], p[3] == null ? 1 : p[3]]; } return null; };
  const over = (t, b) => { const a = t[3]; return [t[0] * a + b[0] * (1 - a), t[1] * a + b[1] * (1 - a), t[2] * a + b[2] * (1 - a), 1]; };
  const lin = v => v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4), lum = c => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const stops = g => (g.match(/rgba?\([^)]+\)|color\(srgb [^)]+\)/g) || []).map(parse).filter(Boolean);
  const uniq = l => { const seen = new Set(), o = []; for (const c of l) { const k = c.map(v => Math.round(v * 60)).join(); if (!seen.has(k)) { seen.add(k); o.push(c); } } return o.slice(0, 40); };
  function grounds(el) {   // possible colours behind the element's text
    const chain = []; for (let n = el; n && n.nodeType === 1; n = n.parentElement) chain.unshift(n);
    let bases = [[1, 1, 1, 1]];
    for (const n of chain) { const cs = getComputedStyle(n), c = parse(cs.backgroundColor), img = cs.backgroundImage;
      if (c && c[3] > 0) bases = bases.map(b => over(c, b));
      if (img && img !== 'none') { const st = stops(img); if (st.length) bases = uniq(bases.flatMap(b => st.map(s => over(s, b)).concat(/transparent|, 0\)|\/ 0\)/.test(img) ? [b] : []))); } }
    return bases;
  }
  window.__probe = list => list.map(([sel, label, graphic]) => { const el = document.querySelector(sel); if (!el) return null;
    const cs = getComputedStyle(el), svg = el instanceof SVGElement && el.tagName !== 'svg', fg0 = parse(graphic === 'bg' ? cs.backgroundColor : svg && cs.fill !== 'none' && el.tagName === 'text' ? cs.fill : cs.color); if (!fg0) return null;
    const gs = grounds(graphic === 'bg' ? el.parentElement : el); let worst = 99; for (const g of gs) worst = Math.min(worst, cr(over(fg0, g), g));
    const size = parseFloat(cs.fontSize), w = parseInt(cs.fontWeight) || 400, need = graphic ? 3 : (size >= 24 || (size >= 18.66 && w >= 700)) ? 3 : 4.5;
    return { label, ratio: Math.round(worst * 100) / 100, need }; }).filter(Boolean);
})();
"""
P = {'oggi': [('.top h1', 'titolo'), ('.pill-date', 'data'), ('.card.c1 .eyebrow', 'allenamento: etichetta'), ('.card.c1 .big', 'allenamento: nome'), ('.card.c1 .dots > span:last-child', 'allenamento: riga piccola'), ('.card.c1 .btn', 'allenamento: tasto'),
              ('.card.soft .big', 'giornata: titolo'), ('.card.soft .sub', 'giornata: testo'), ('.pill.on span', 'abitudine fatta'), ('.pill:not(.on) span', 'abitudine da fare'), ('.ch.sq[aria-pressed=false]', 'energia: numero'), ('.st-v', 'sonno: valore'),
              ('.tile.c2 .eyebrow', 'peso: etichetta'), ('.tile.c2 .big', 'peso: valore'), ('.tile.c2 .sub', 'peso: testo'), ('.tile.c3 .eyebrow', 'pasti: etichetta'), ('.tile.c3 .big', 'pasti: valore'), ('.tile.c3 .sub', 'pasti: testo'),
              ('#nav .tab.on span', 'barra: sezione attiva'), ('#nav .tab:not(.on)', 'barra: icona', 'fg'), ('.done-row b', 'andamenti: riga'), ('.done-row small', 'andamenti: testo piccolo')],
     'incorso': [('#main h1', 'esercizio: titolo'), ('.hint', 'nota'), ('.info.soft .eyebrow', 'volta scorsa: etichetta'), ('.info.soft b', 'volta scorsa: valore'), ('.info.c3 .eyebrow', 'oggi prova: etichetta'), ('.info.c3 b', 'oggi prova: valore'),
                 ('button.chip .chip-h', 'serie fatta: etichetta'), ('button.chip .chip-v', 'serie fatta: valore'), ('button.chip .chip-h svg', 'serie fatta: spunta', 'fg'), ('.chip.cur .chip-v', 'serie attuale'), ('#rest .eyebrow', 'recupero: etichetta'), ('#rest-t', 'recupero: tempo'),
                 ('.card.c2 label', 'peso e ripetizioni: etichetta'), ('.st-in', 'peso e ripetizioni: valore'), ('.btn.ink', 'salva serie'), ('.li small', 'poi: etichetta'), ('.btn.text', 'tasto di testo'), ('.seg.on', 'segmento fatto', 'fg')],
     'andamenti': [('.bar-t', 'titolo'), ('.ch[aria-pressed=true]', 'periodo scelto'), ('.ch[aria-pressed=false]', 'periodo non scelto'), ('.card.soft .big', 'scheda: titolo'), ('.card.soft .sub', 'scheda: testo'), ('.chart text', 'grafico: numeri'), ('.card.soft .hint', 'scheda: nota'),
                   ('.li b', 'record: nome'), ('.li small', 'record: data'), ('.li .num', 'record: valore')]}

SET = "([st, mode, c]) => { const e = document.documentElement, r = e.style; if (st === 'pop') delete e.dataset.style; else e.dataset.style = st; e.dataset.mode = mode; if (c) { r.setProperty('--c1', c[0]); r.setProperty('--c2', c[1]); r.setProperty('--c3', c[2]); r.setProperty('--c1g', mode === 'scuro' ? c[3] : c[0]); } }"
FITS = """(() => { const m = document.querySelector('#main'), p = document.querySelector('#sheet .panel'), out = [];
  if (document.documentElement.scrollWidth > innerWidth) out.push('pagina');
  if (m.scrollWidth > m.clientWidth + 1) out.push('contenuto');
  if (p && p.scrollWidth > p.clientWidth + 1) out.push('finestra');
  for (const el of document.querySelectorAll('.btn,.tab,.pill,.ch,.chip-v,.tfit,.st-in,.st-v,.eyebrow,.num,.pal,.opt b,h1')) { if (el.offsetParent && el.scrollWidth > el.clientWidth + 2) out.push((el.className || el.tagName) + ' «' + el.textContent.trim().slice(0, 18) + '»'); }
  return out; })()"""


def until(page, js, ms=8000):   # attesa fatta da qui: wait_for_function usa eval, vietato dalle regole di sicurezza della versione installabile
    for _ in range(ms // 50):
        if page.evaluate(js): return
        page.wait_for_timeout(50)
    raise TimeoutError(js)


def open_ctx(p, w, h, mobile, seed):
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], viewport={'width': w, 'height': h}, locale='it-IT', is_mobile=mobile, has_touch=mobile)
    ctx.add_init_script(AMMESSO); page = ctx.new_page(); page.set_default_timeout(8000)
    page.on('pageerror', lambda e: errs.append('pageerror ' + str(e))); page.on('console', lambda m: errs.append('console ' + m.text) if m.type == 'error' and not any(x in m.text for x in QUIET) else None)
    base = URL.rsplit('/', 1)[0]; page.on('request', lambda r: ext.append(r.url) if not r.url.startswith((base, 'data:', 'blob:')) else None)
    if seed: page.add_init_script(seed)
    return ctx, page


def style(page): return page.evaluate("document.documentElement.dataset.style || 'pop'")
def stored(page): return json.loads(page.evaluate("localStorage.getItem('diario:v1:settings')"))
def var(page, n): return page.evaluate("n => document.documentElement.style.getPropertyValue(n).trim()", n)
def look(page):
    page.click('.top [data-a="settings"], #nav [data-a="settings"]'); page.wait_for_selector('#set-name')
    if not page.locator('.pal.sty').count(): page.click('.grp-h:has-text("Aspetto")')
    page.wait_for_selector('.pal.sty')
def close(page): page.keyboard.press('Escape'); until(page, "!document.querySelector('#sheet .panel')")


with sync_playwright() as p:
    # ---------- scelta dello stile, dalle impostazioni ----------
    ctx, page = open_ctx(p, 390, 844, True, None)
    page.goto(URL); page.wait_for_selector('#ob-name'); page.fill('#ob-name', 'Giulia')
    for _ in range(3): page.click('[data-a="ob-next"]')
    page.wait_for_selector('.top h1')
    if page.locator('[data-a="inst-x"]').count(): page.click('[data-a="inst-x"]')
    pkg = page.locator('meta[http-equiv="Content-Security-Policy"]').count() == 1
    check(style(page) == 'pop' and 'style' not in page.evaluate("Object.keys(document.documentElement.dataset)"), 'primo avvio: stile Pop, come prima')
    look(page)
    check([x.strip() for x in page.locator('.pal.sty b').all_inner_texts()] == NAMES and page.get_attribute('.pal.sty[data-k="pop"]', 'aria-pressed') == 'true', 'impostazioni: sei stili, Pop scelto')
    pals = [x.strip() for x in page.locator('.pal:not(.sty)').all_inner_texts()]
    check(len(pals) == 10 and 'Prugna' in pals and 'Ciliegia' not in pals and len(PALS) == 10, 'impostazioni: dieci tavolozze, Prugna al posto di Ciliegia')
    for k, name in zip(STY[1:] + ['pop'], NAMES[1:] + ['Pop']):
        page.click(f'.pal.sty[data-k="{k}"]')
        check(style(page) == k and stored(page).get('style') == k and page.get_attribute(f'.pal.sty[data-k="{k}"]', 'aria-pressed') == 'true' and name in page.inner_text('.grp-h:has-text("Aspetto")') and page.locator('.pal.sty[aria-pressed="true"]').count() == 1, f'stile {name}: applicato subito e salvato')
    page.click('.pal.sty[data-k="editoriale"]'); close(page); page.reload(); page.wait_for_selector('.top h1')
    check(style(page) == 'editoriale' and 'Fraunces' in page.evaluate("getComputedStyle(document.querySelector('.top h1')).fontFamily"), 'dopo aver riaperto l\'app lo stile scelto resta')
    if pkg:
        page.evaluate('document.fonts.ready'); page.wait_for_timeout(400)
        check(page.evaluate("document.fonts.check('600 30px Fraunces') && document.fonts.check('500 16px Inter')") and page.get_attribute('meta[name="theme-color"]', 'content') == '#FBF8F2', 'pacchetto: caratteri dello stile dentro l\'app, colore della barra del telefono intonato')
    look(page); page.click('[data-a="set-mode"][data-v="scuro"]'); a = (var(page, '--c1'), var(page, '--c1g')); page.click('[data-a="set-mode"][data-v="chiaro"]'); b = (var(page, '--c1'), var(page, '--c1g'))
    check(a[0] == PALS['elettrico'][0] and a[1] == PALS['elettrico'][3] and a[1] != a[0] and b[1] == b[0], 'tema scuro: tono più chiaro per i grafici; tema chiaro: lo stesso colore')
    page.click('.pal:not(.sty):has-text("Prugna")'); check(stored(page)['theme'] == 'prugna' and var(page, '--c1') == PALS['prugna'][0], 'tavolozza Prugna: applicata e salvata'); close(page)
    page.evaluate("(() => { const k = 'diario:v1:settings', s = JSON.parse(localStorage.getItem(k)); s.theme = 'ciliegia'; s.style = 'boh'; localStorage.setItem(k, JSON.stringify(s)); })()"); page.reload(); page.wait_for_selector('.top h1')
    look(page); check(var(page, '--c1') == PALS['prugna'][0] and page.get_attribute('.pal:not(.sty):has-text("Prugna")', 'aria-pressed') == 'true' and style(page) == 'pop', 'chi aveva Ciliegia trova Prugna; uno stile sconosciuto torna a Pop'); close(page)
    ctx.close()

    # ---------- ogni pagina, in ogni stile, sta nella finestra ----------
    for w, h, mobile in ((360, 740, True), (1440, 900, False), (1024, 768, False)):
        ctx, page = open_ctx(p, w, h, mobile, SEED); page.goto(URL); page.wait_for_selector('.top h1'); page.add_style_tag(content='*,*::before,*::after{animation:none!important;transition:none!important}'); out = {}
        tab = lambda t: page.click(f'#nav [data-a="tab"][data-tab="{t}"]')
        def sweep(name):
            for st in STY:
                page.evaluate(SET, [st, 'chiaro', None]); page.evaluate("() => { void document.body.offsetWidth; return document.fonts.ready.then(() => true); }"); page.wait_for_timeout(60); r = page.evaluate(FITS)   # i caratteri dello stile devono essere arrivati prima di misurare
                if r: out.setdefault(st, []).append(name + ': ' + ', '.join(r[:3]))
            page.evaluate(SET, ['pop', 'chiaro', None])
        sweep('oggi')
        look(page); sweep('impostazioni'); close(page)
        page.click('button.pill-date'); page.wait_for_selector('.panel .cal'); sweep('calendario'); close(page)
        page.click('[data-a="wt-open"]'); page.wait_for_selector('#wt-val'); sweep('peso'); close(page)
        tab('cibo'); sweep('alimentazione')
        if mobile: page.click('[data-a="go-cibo"][data-v="peso"]'); sweep('peso, pagina')
        if mobile: tab('oggi'); page.click('#main [data-a="stats"]')
        else: page.click('#nav [data-a="stats"]')
        sweep('andamenti')
        if mobile: page.click('[data-a="back"]')
        tab('allenamento'); sweep('allenamento')
        page.click('[data-a="ses-edit"] >> nth=0'); page.wait_for_selector('#ses-name'); sweep('modifica sessione'); page.click('[data-a="back"]')
        page.click('[data-a="imp-open"]'); page.wait_for_selector('.panel'); sweep('importa, finestra'); page.click('[data-a="imp-paste"]'); page.fill('#imp-in', TSV); page.click('[data-a="imp-text"]'); until(page, "!!document.querySelector('[data-a=\"imp-do\"]')"); sweep('importa'); page.click('[data-a="back"]'); page.wait_for_selector('.top h1')
        page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg'); page.click('[data-a="w-save"]'); page.wait_for_selector('#rest-t'); sweep('allenamento in corso')
        page.click('[data-a="w-end"] >> nth=-1'); page.click('.panel [data-a="yes"]'); until(page, "document.querySelector('#main').dataset.v === 'done'"); sweep('fine allenamento')
        for st, name in zip(STY, NAMES): check(st not in out, f'{w}×{h} · {name}: tutte le pagine stanno nella finestra' + ('' if st not in out else ' · no: ' + ' | '.join(out[st][:4])))
        ctx.close()

    # ---------- contrasti: ogni stile, ogni tavolozza, chiaro e scuro ----------
    ctx, page = open_ctx(p, 390, 844, True, SEED); page.goto(URL); page.wait_for_selector('.top h1'); page.add_style_tag(content='*,*::before,*::after{animation:none!important;transition:none!important}'); page.evaluate(AUDIT); low = {}; n = 0
    for pg in ('oggi', 'andamenti', 'incorso'):
        if pg == 'andamenti': page.click('[data-a="stats"]')
        if pg == 'incorso': page.click('[data-a="back"]'); page.click('[data-a="tab"][data-tab="allenamento"]'); page.click('[data-a="ses-start"] >> nth=0'); page.wait_for_selector('#w-kg'); page.click('[data-a="w-save"]'); page.wait_for_selector('#rest-t')
        for st in STY:
            for mode in ('chiaro', 'scuro'):
                for k, c in PALS.items():
                    page.evaluate(SET, [st, mode, c])
                    for r in page.evaluate('l => window.__probe(l)', [list(x) for x in P[pg]]):
                        n += 1
                        if r['ratio'] < r['need']: low.setdefault(st, []).append(f"{mode} {k} {pg} {r['label']} {r['ratio']}")
    check(n > 5000, f'contrasti misurati: {n}')
    for st, name in zip(STY, NAMES): check(st not in low, f'{name}: testi e grafici sopra soglia in ogni tavolozza, chiaro e scuro' + ('' if st not in low else f' · no, {len(low[st])}: ' + ' | '.join(low[st][:4])))
    ctx.close()

check(not errs, 'nessun errore nella console' + ('' if not errs else ': ' + ' | '.join(errs[:5])))
if 'localhost:8766' in URL or len(sys.argv) > 1: check(not ext, 'pacchetto: nessuna richiesta verso altri siti' + ('' if not ext else ': ' + ' | '.join(sorted(set(ext))[:3])))
print(f'\n{ok} ok, {bad} fail')
print('ERRORI:', 'nessuno' if not bad else bad)
sys.exit(1 if bad else 0)
