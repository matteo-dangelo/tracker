# Tracker: nota di consegna

Aggiornata al 20 dicembre 2026. Questo archivio è pubblico: la nota contiene solo informazioni tecniche e di prodotto. Il contesto personale del progetto e le preferenze di chi lo dirige stanno nella memoria di Claude e nelle conversazioni precedenti, da consultare all'inizio.

## Che cos'è

Tracker è un diario personale di allenamento, alimentazione e abitudini. È una pagina web installabile sul telefono (Android e iPhone), pensata per essere data anche a persone che non usano Claude. Dal 20 dicembre 2026 ha anche una disposizione propria per le finestre da computer. Chi dirige il progetto non programma: tutto il codice lo scrive e lo prova Claude.

## Dove si trova ogni cosa

| Cosa | Dove |
| --- | --- |
| App pubblicata | https://matteo-dangelo.github.io/tracker/ |
| Archivio | `matteo-dangelo/tracker` su GitHub, pubblico |
| Ramo `main` | Il sito costruito, servito da GitHub Pages (origine: `main`, cartella radice, HTTPS forzato) |
| Ramo `sviluppo` | Questo: sorgente, strumenti, prove, nota |
| Versione interna a Claude | Artifact «Tracker», slug `4ca32b34-b09d-4ef5-820d-3e8994b25a71`, capacità `db` e `user`; stesso sorgente, senza le parti da app installabile |
| Bozzetti grafici | Artifact «Tracker: tre proposte di stile», slug `5ddd9354-4571-4908-a6cb-9632f3931b8b` (schermate Pop e icone); tela «Tracker: dieci proposte di stile», slug `8ff2ed85-3c08-49ae-9c76-4bbf443a8964` (le dieci bozze da cui vengono i cinque stili aggiunti) |
| Indagine sulle altre app | Documento «Tracker: cosa imparare dalle migliori app di fitness e benessere», id `b6cb6126-257d-45f0-ad5d-55b630c96382` |
| Fogli Google e app AppSheet delle prime versioni | Superati. Non toccarli; cancellarli solo su richiesta esplicita |

Versione online al momento della consegna: build `81d57b31bd`, commit `aed1cab` su `main` (le funzioni sono quelle della `8fdcab2997`, commit `db33a3c`; in più la richiesta ai motori di ricerca di non elencare la pagina, dalla `7fc5417da4`, e il codice d'invito; la precedente ancora, prima versione installabile: build `bde9b1415a`, commit `372f3f8`).

## Come riprendere

1. Collegare l'archivio alla sessione con accesso in scrittura e clonarlo due volte: `main` in `/home/claude/tracker`, `sviluppo` in `/home/claude/tracker-dev`.
2. Eseguire `bash /home/claude/tracker-dev/ripristina.sh`: rimette i file nei percorsi fissi che gli script usano e installa i caratteri.
3. In entrambi i cloni impostare l'identità dei commit: nome `matteo-dangelo`, email `355068287+matteo-dangelo@users.noreply.github.com`. L'account blocca i caricamenti che espongono l'email privata.

File di lavoro dopo il ripristino:

| File | Funzione |
| --- | --- |
| `/home/claude/diario/index.html` | Sorgente unico dell'app. Si modifica solo questo |
| `/home/claude/tracker-build/build.py` | Costruisce la versione installabile in `/home/claude/tracker-app` (accetta sorgente e cartella di uscita come argomenti) |
| `/home/claude/tracker-build/prova.sh` | Costruisce, avvia i due server locali ed esegue le prove indicate; senza argomenti le esegue tutte |
| `/home/claude/diario-test/run2.py` | Prova completa dell'app su telefono (due contesti: senza account, e con un finto `window.claude`): 98 controlli |
| `/home/claude/tracker-build/test_import.py` | Importazione da foglio: costruisce un `.xlsx`, un CSV e un TSV inventati: 60 controlli |
| `/home/claude/tracker-build/test_pc.py` | Disposizione per computer, da 1000 a 2560 punti di larghezza, e ritorno a quella del telefono: 59 controlli |
| `/home/claude/tracker-build/test_stili.py` | Scelta dello stile, tenuta di ogni pagina in ogni stile a tre larghezze, contrasti misurati per stile, tavolozza e tema (circa 5.900 misure); usa `dati_inventati.js` |
| `/home/claude/tracker-build/test_dist.py` | Prova del pacchetto installabile in locale |
| `/home/claude/tracker-build/test_update.py` | Prova del percorso di aggiornamento con tre versioni di seguito |
| `/home/claude/tracker-build/test_passaggio.py` | Dalla versione pubblicata (clone di `main`) a quella nuova: dati, allenamento lasciato a metà, uso senza rete. Va eseguita prima di copiare il pacchetto nel clone |
| `/home/claude/tracker-build/test_live.py` | Prova dell'indirizzo pubblico, passando dal proxy dell'ambiente; controlla anche che online ci sia la versione appena costruita |

Le prove `test_import.py`, `test_pc.py` e `test_stili.py` accettano un indirizzo: senza, provano il sorgente (porta 8765); con `http://localhost:8766/` provano il pacchetto, dove valgono le regole CSP e i caratteri sono quelli veri. Nel pacchetto `wait_for_function` non è utilizzabile (usa `eval`): le prove aspettano con un ciclo proprio.

## Ciclo di lavoro per ogni modifica

1. Modificare `/home/claude/diario/index.html`. Controllare la sintassi estraendo lo script e passando `node --check`.
2. `bash /home/claude/tracker-build/prova.sh`: costruisce il pacchetto ed esegue tutte le prove (una decina di minuti; si possono indicare solo alcune). Mai aprire l'app da `file://` nelle prove: il browser di prova lì azzera la memoria locale a caso.
3. Guardare almeno una schermata per ogni modifica visibile, in tema chiaro e scuro; per le modifiche di aspetto, in ognuno dei sei stili e a larghezza da computer.
4. Pubblicare: copiare il contenuto di `/home/claude/tracker-app` nel clone di `main` (prima togliere dal clone i file vecchi, tranne `.git`), commit, `git -c push.negotiate=true push origin main`. Attendere circa un minuto, poi `test_live.py`.
5. Salvare il sorgente: `bash salva.sh` nel clone di `sviluppo`, commit, push.
6. Ripubblicare lo stesso sorgente nell'artifact «Tracker», per tenere allineata la versione interna a Claude.

Pubblicazione, commit e push si fanno solo su richiesta esplicita di chi dirige il progetto.

## Architettura

- Un solo file `index.html`, JavaScript senza librerie dentro una funzione anonima. Lo stato guida il disegno con stringhe modello; le azioni passano per attributi `data-a` (oggetto `A`), i campi per `data-f`; ogni testo dell'utente passa da `esc()`.
- I dati stanno nel telefono, in `localStorage`, con chiavi `diario:v1:<documento>`. Il prefisso non va cambiato: farebbe sparire i dati di chi usa l'app. Le scelte legate al singolo dispositivo stanno nella chiave `tracker:dev`.
- Documenti: `settings`, `plan` (sessioni ed esercizi), `diet` (pasti), `habits`, `live` (allenamento in corso), `m-AAAA-MM` (pesate, pasti spuntati, allenamenti, attività, abitudini, giornata). Vince l'ultima scrittura, per documento, sul campo `u`.
- Dentro Claude (`window.claude` presente, costante `inClaude`) i documenti vengono anche copiati nello spazio privato dell'artifact. Fuori da Claude questa parte è spenta e si attivano installazione, uso senza rete, avviso di versione nuova, scaricamento della copia come file.
- La copia manuale è un testo JSON `{app:'diario-allenamento', v:1, at, docs}`. L'identificativo interno resta questo.
- Costruzione: i caratteri di tutti gli stili sono serviti dall'app (pacchetti `@fontsource`, licenza OFL; 28 file, elenco `FACES` in `build.py`, che deve corrispondere al collegamento a Google Fonts presente nel sorgente e usato solo fuori dal pacchetto), regole CSP restrittive (`connect-src 'self'`), `manifest.webmanifest`, icone PNG ricavate dal segno dei gradini, `sw.js`, `version.json`, `.nojekyll`. Il pacchetto pesa circa 0,9 MB.
- `sw.js`: la pagina si chiede sempre alla rete con `cache: 'no-cache'` e si ripiega sulla copia salvata se la rete manca; gli altri file si prendono prima dalla copia. Il nome della cache dipende dal contenuto. All'installazione di una versione nuova la pagina e la scheda di installazione si scaricano con `cache: 'reload'`: senza, la copia per l'uso senza rete poteva restare sulla pagina vecchia quando il browser ne aveva ancora una copia ritenuta fresca.
- Importazione da foglio (voce in Allenamento): legge `.xlsx` senza librerie (indice dello ZIP letto a mano, `DecompressionStream('deflate-raw')`, `DOMParser`), CSV e TSV, oppure celle incollate. Riconosce lo schema per intestazioni (colonna dell'esercizio più SERIE o REP GOAL; il nome della sessione è la cella isolata subito sopra). Mai scrittura diretta: anteprima per foglio, correzione, conferma; aggiunge senza cancellare, con annullamento finché il piano non cambia; gli esercizi si abbinano per nome a quelli esistenti e allo storico, così conservano l'identificativo. Un esercizio può avere un recupero proprio (`rest`, secondi) e i carichi del foglio come riferimento (`ref`), che non contano per record e grafici. Le righe fuori schema sono elencate, non importate.
- Disposizione per computer: dalla larghezza di 1000 punti (`WIDE`, funzione `wide()`), con foglio di stile in fondo al blocco base, tutto dentro `@media (min-width:1000px)`. Le viste aggiungono contenitori solo quando `wide()` è vero, quindi sotto quella larghezza l'HTML prodotto è quello di prima; `#main` porta `data-v` con il nome della pagina. Sezioni, andamenti e impostazioni stanno in una colonna laterale (`#nav`); Oggi ha i blocchi in due pile e il calendario del mese sempre aperto; modifica di una sessione, importazione, allenamento in corso e riepilogo nascondono la colonna, come sul telefono, e si lasciano con Indietro. Le finestre si aprono al centro.
- Stili: Pop è il foglio base; gli altri cinque (Editoriale, Neo-brutale, Minimale, Atletico, Aurora) valgono quando la radice ha `data-style`, impostato da `applyTheme` e, al primo disegno, dallo script in testa alla pagina. Ogni regola è avvolta in `:where([data-style=…])`, così pesa quanto la regola base che sostituisce e conta solo l'ordine nel file; in fondo c'è un blocco per la larghezza da computer. La scelta sta in Impostazioni, Aspetto (`settings.style`, elenco `STYLES`).
- Tavolozze: `PALS` ha per ognuna il nome, il colore principale (regge testo bianco), il secondo e il terzo (reggono testo scuro) e un tono più chiaro del principale per i grafici sul tema scuro (`--c1g`, uguale al principale nel tema chiaro). Prugna ha preso il posto di Ciliegia: chi aveva `ciliegia` salvato passa a `prugna` alla lettura delle impostazioni.
- Aggiornamenti: `build.py` scrive in `version.json` l'impronta del sorgente e la inserisce nella pagina (`BUILD`). L'app aperta confronta le due all'avvio e quando torna visibile; se differiscono mostra in Oggi la riga «C'è una versione nuova».

## Decisioni e vincoli da rispettare

- Sei stili selezionabili, con Pop predefinito, dieci tavolozze, tema chiaro e scuro. Nome «Tracker», icona con i tre gradini. Nome, icona, nome utente GitHub e nome dell'archivio non si cambiano più: l'app è già installata su un telefono.
- Sotto i 1000 punti di larghezza la disposizione resta quella del telefono: ogni modifica alla versione per computer va confrontata con le schermate del telefono.
- Ogni stile e ogni tavolozza nuovi devono superare le misure di `test_stili.py`: testo ad almeno 4,5 a 1 sul suo fondo (3 a 1 per i testi grandi e per i grafici), in chiaro e in scuro; secondo e terzo colore distinguibili anche per chi distingue male rosso e verde.
- Nessun contenuto precompilato: sessioni, pasti e abitudini li definisce chi usa l'app. Tutto deve restare personalizzabile e riordinabile, senza appesantire l'interfaccia.
- Sezioni escluse per scelta: ciclo, misure del corpo e foto. Non aggiungerle.
- Sicurezza: niente accessi nascosti ai dati altrui, ma senza eccessi; l'obiettivo è un'app senza falle evidenti.
- Niente vibrazione sui tocchi; resta solo alla fine del conto alla rovescia del recupero.
- Non digitare mai password o codici: accessi e creazione di account li fa la persona. Chiedere il consenso prima di creare account o progetti, accettare termini, cambiare impostazioni di un account.
- L'app è destinata a poche persone conosciute da chi dirige il progetto: va trovata il meno possibile da altri. La pagina chiede ai motori di ricerca di non elencarla (`robots: noindex` nel sorgente, verificato da `build.py`), il pacchetto non porta testo descrittivo (`build.py` toglie il meta `claude:search` e il manifesto non ha descrizione), su GitHub l'archivio resta senza descrizione, sito e argomenti, e il README di `main` non descrive l'app. Non aggiungere descrizioni, argomenti o link pubblici. Sito e archivio restano comunque raggiungibili da chi ne ha l'indirizzo: con il piano gratuito di GitHub non possono essere riservati.
- Codice d'invito: un dispositivo mai usato chiede un codice prima di tutto; chi ha già i propri dati sul dispositivo non lo vede. Nella pagina c'è solo un'impronta lenta del codice (`strumenti/invito.json`: sale, impronta, numero di passaggi), mai il codice, che conosce solo chi dirige il progetto e che non va scritto in nessun file. È un deterrente e non una serratura: la pagina è pubblica, e chi sa leggerne il codice può saltare la schermata. Per cambiare codice: `python3 invito.py impronta '<codice nuovo>' > invito.json`, poi costruire e pubblicare; chi è già entrato non viene interrogato di nuovo. `TRK_INVITO=nessuno` costruisce senza schermata. Le prove automatiche partono da dispositivi già ammessi (chiave `tracker:ok`); la schermata ha la sua prova in `test_invito.py`. `build.py` scrive anche il README di `main`: non rimetterci una descrizione dell'app.

## Lavori in coda

L'ordine lo decide chi dirige il progetto; al momento della consegna non è stato fissato.

Nota del 20 dicembre 2026. La copia online cifrata con allineamento fra dispositivi (primo lavoro dell'elenco) è stata costruita e provata contro un servizio simulato, ma non è pubblicata e non è ancora in questo archivio: sta solo nell'ambiente di lavoro, in attesa di un archivio privato. Chi riprende il lavoro chieda a chi dirige il progetto a che punto è prima di ricominciarla.

### 1. Copia online cifrata e allineamento fra dispositivi

Approvata come copia di recupero. Una voce in fondo alle impostazioni permette di creare un account con email e password e di tenere online una copia dei dati, per recuperarli se il telefono si perde.

- Servizio: Firebase, piano gratuito. Accesso con email e password, una raccolta Firestore con un documento per utente, regole che lasciano leggere e scrivere solo il proprietario. Regione europea.
- Niente libreria Firebase: chiamate dirette con `fetch` (accesso, rinnovo del gettone, lettura e scrittura del documento). Vanno aggiunti gli indirizzi di Google a `connect-src`.
- Cifratura sul dispositivo prima dell'invio: chiave ricavata dalla password con PBKDF2, contenuto cifrato con AES-GCM. Né chi gestisce il progetto né Google possono leggere la copia.
- Conseguenza da spiegare nell'interfaccia: con la password dimenticata la copia online non è recuperabile. Al cambio di password la copia va cifrata di nuovo.
- Interfaccia: la funzione nuova si chiama «Copia online»; la copia manuale attuale diventa una riga secondaria, «Esporta i dati».
- Da decidere, ora che esiste la versione per computer: se la stessa copia debba anche tenere allineati più dispositivi della stessa persona. Oggi telefono e computer hanno ciascuno i propri dati, e l'unico ponte è la copia manuale, che sostituisce i dati di arrivo. La regola attuale, vince l'ultima scrittura per documento, non basta per i documenti mensili modificati su due dispositivi senza rete: lì serve un'unione più fine (per giorno e per voce).
- Stato: nessun codice scritto. Il progetto Firebase va creato dalla persona nel proprio account Google; le istruzioni le ha già ricevute, la conferma non è ancora arrivata. Le prove automatiche richiedono un finto servizio locale che imiti le chiamate.

### 2. Importazione da foglio di calcolo

Fatta e pubblicata il 20 dicembre 2026 (vedi Architettura). Restano: la prova con il file di un'altra persona, mai visto durante lo sviluppo; eventualmente il trascinamento del file sulla finestra da computer.

### 3. Proposte dell'indagine

Sette proposte in ordine di priorità, descritte nel documento dell'indagine: primo avvio con esempi facoltativi, abitudini con frequenza settimanale e pause, riepilogo da condividere come immagine, serie di riscaldamento e recupero per esercizio, rientro senza colpa dopo una pausa, esportazione CSV, obiettivo di peso facoltativo. In attesa di scelta.

### 4. Indirizzo di prova

Un secondo archivio pubblicato (per esempio `tracker-prova`) per guardare le modifiche prima che arrivino a chi usa l'app. Attenzione: i due indirizzi condividono l'origine `matteo-dangelo.github.io` e quindi la memoria locale del browser. La versione di prova deve usare un prefisso di memoria diverso, impostato dalla costruzione.

### 5. Verifiche ancora da fare

- Tutto ciò che è stato pubblicato il 20 dicembre 2026 (importazione, computer, stili, tavolozze) è provato solo con Chrome nell'ambiente di lavoro: mancano un telefono vero, un computer vero, Firefox e Safari.
- iPhone: installazione, istruzioni mostrate da Safari, uso senza rete, conto alla rovescia, schermo acceso in allenamento, lettura dei file `.xlsx` (richiede `DecompressionStream`). Mai provato.
- Percorso di aggiornamento: provato in locale dalla versione pubblicata a quella nuova, e l'indirizzo vero è stato controllato dopo la pubblicazione; non è ancora stato visto su un telefono con l'app installata.
- Stili: guardati su una quindicina di schermate ciascuno sul telefono e su sei o sette al computer, non su ogni finestra. I contrasti sono misurati su tre pagine (Oggi, Andamenti, allenamento in corso).
- La visione di chi distingue male i colori è simulata con un modello, non provata con persone.
- Grafici con mesi di dati reali.
- Su Android l'installazione è riuscita su un telefono vero; l'apertura in modalità aereo non è stata confermata.

## Stato dell'account GitHub

Verifica in due passaggi attiva, email privata attiva, blocco dei caricamenti che espongono l'email attivo, piano gratuito. L'app GitHub di Claude è installata e autorizzata sull'archivio; una sessione nuova deve solo ricollegarlo.
