# Tracker: nota di consegna

Aggiornata al 20 dicembre 2026. Questo archivio è pubblico: la nota contiene solo informazioni tecniche e di prodotto. Il contesto personale del progetto e le preferenze di chi lo dirige stanno nella memoria di Claude e nelle conversazioni precedenti, da consultare all'inizio.

## Che cos'è

Tracker è un diario personale di allenamento, alimentazione e abitudini. È una pagina web installabile sul telefono (Android e iPhone), pensata per essere data anche a persone che non usano Claude. Chi dirige il progetto non programma: tutto il codice lo scrive e lo prova Claude.

## Dove si trova ogni cosa

| Cosa | Dove |
| --- | --- |
| App pubblicata | https://matteo-dangelo.github.io/tracker/ |
| Archivio | `matteo-dangelo/tracker` su GitHub, pubblico |
| Ramo `main` | Il sito costruito, servito da GitHub Pages (origine: `main`, cartella radice, HTTPS forzato) |
| Ramo `sviluppo` | Questo: sorgente, strumenti, prove, nota |
| Versione interna a Claude | Artifact «Tracker», slug `4ca32b34-b09d-4ef5-820d-3e8994b25a71`, capacità `db` e `user`; stesso sorgente, senza le parti da app installabile |
| Bozzetti grafici | Artifact «Tracker: tre proposte di stile», slug `5ddd9354-4571-4908-a6cb-9632f3931b8b` (schermate Pop e icone) |
| Indagine sulle altre app | Documento «Tracker: cosa imparare dalle migliori app di fitness e benessere», id `b6cb6126-257d-45f0-ad5d-55b630c96382` |
| Fogli Google e app AppSheet delle prime versioni | Superati. Non toccarli; cancellarli solo su richiesta esplicita |

Versione online al momento della consegna: build `bde9b1415a`, commit `372f3f8` su `main`.

## Come riprendere

1. Collegare l'archivio alla sessione con accesso in scrittura e clonarlo due volte: `main` in `/home/claude/tracker`, `sviluppo` in `/home/claude/tracker-dev`.
2. Eseguire `bash /home/claude/tracker-dev/ripristina.sh`: rimette i file nei percorsi fissi che gli script usano e installa i caratteri.
3. In entrambi i cloni impostare l'identità dei commit: nome `matteo-dangelo`, email `355068287+matteo-dangelo@users.noreply.github.com`. L'account blocca i caricamenti che espongono l'email privata.

File di lavoro dopo il ripristino:

| File | Funzione |
| --- | --- |
| `/home/claude/diario/index.html` | Sorgente unico dell'app. Si modifica solo questo |
| `/home/claude/tracker-build/build.py` | Costruisce la versione installabile in `/home/claude/tracker-app` |
| `/home/claude/diario-test/run2.py` | Prova completa dell'app (due contesti: senza account, e con un finto `window.claude`) |
| `/home/claude/tracker-build/test_dist.py` | Prova del pacchetto installabile in locale |
| `/home/claude/tracker-build/test_update.py` | Prova del percorso di aggiornamento con tre versioni di seguito |
| `/home/claude/tracker-build/test_live.py` | Prova dell'indirizzo pubblico, passando dal proxy dell'ambiente |

## Ciclo di lavoro per ogni modifica

1. Modificare `/home/claude/diario/index.html`. Controllare la sintassi estraendo lo script e passando `node --check`.
2. Servire la cartella con `python3 -m http.server 8765` da `/home/claude/diario` ed eseguire `run2.py`. Mai aprire l'app da `file://`: il browser di prova lì azzera la memoria locale a caso.
3. `python3 build.py`, poi servire `/home/claude/tracker-app` sulla porta 8766 ed eseguire `test_dist.py`; `test_update.py` quando si tocca aggiornamento, cache o memoria.
4. Guardare almeno una schermata per ogni modifica visibile, in tema chiaro e scuro.
5. Pubblicare: copiare il contenuto di `/home/claude/tracker-app` nel clone di `main`, commit, `git -c push.negotiate=true push origin main`. Attendere circa un minuto, poi `test_live.py`.
6. Salvare il sorgente: `bash salva.sh` nel clone di `sviluppo`, commit, push.
7. Ripubblicare lo stesso sorgente nell'artifact «Tracker», per tenere allineata la versione interna a Claude.

## Architettura

- Un solo file `index.html`, JavaScript senza librerie dentro una funzione anonima. Lo stato guida il disegno con stringhe modello; le azioni passano per attributi `data-a` (oggetto `A`), i campi per `data-f`; ogni testo dell'utente passa da `esc()`.
- I dati stanno nel telefono, in `localStorage`, con chiavi `diario:v1:<documento>`. Il prefisso non va cambiato: farebbe sparire i dati di chi usa l'app. Le scelte legate al singolo dispositivo stanno nella chiave `tracker:dev`.
- Documenti: `settings`, `plan` (sessioni ed esercizi), `diet` (pasti), `habits`, `live` (allenamento in corso), `m-AAAA-MM` (pesate, pasti spuntati, allenamenti, attività, abitudini, giornata). Vince l'ultima scrittura, per documento, sul campo `u`.
- Dentro Claude (`window.claude` presente, costante `inClaude`) i documenti vengono anche copiati nello spazio privato dell'artifact. Fuori da Claude questa parte è spenta e si attivano installazione, uso senza rete, avviso di versione nuova, scaricamento della copia come file.
- La copia manuale è un testo JSON `{app:'diario-allenamento', v:1, at, docs}`. L'identificativo interno resta questo.
- Costruzione: caratteri Bricolage Grotesque e DM Sans serviti dall'app (pacchetti `@fontsource`, licenza OFL), regole CSP restrittive (`connect-src 'self'`), `manifest.webmanifest`, icone PNG ricavate dal segno dei gradini, `sw.js`, `version.json`, `.nojekyll`.
- `sw.js`: la pagina si chiede sempre alla rete con `cache: 'no-cache'` e si ripiega sulla copia salvata se la rete manca; gli altri file si prendono prima dalla copia. Il nome della cache dipende dal contenuto.
- Aggiornamenti: `build.py` scrive in `version.json` l'impronta del sorgente e la inserisce nella pagina (`BUILD`). L'app aperta confronta le due all'avvio e quando torna visibile; se differiscono mostra in Oggi la riga «C'è una versione nuova».

## Decisioni e vincoli da rispettare

- Stile Pop definitivo, dieci tavolozze, tema chiaro e scuro. Nome «Tracker», icona con i tre gradini. Nome, icona, nome utente GitHub e nome dell'archivio non si cambiano più: l'app è già installata su un telefono.
- Nessun contenuto precompilato: sessioni, pasti e abitudini li definisce chi usa l'app. Tutto deve restare personalizzabile e riordinabile, senza appesantire l'interfaccia.
- Sezioni escluse per scelta: ciclo, misure del corpo e foto. Non aggiungerle.
- Sicurezza: niente accessi nascosti ai dati altrui, ma senza eccessi; l'obiettivo è un'app senza falle evidenti.
- Niente vibrazione sui tocchi; resta solo alla fine del conto alla rovescia del recupero.
- Non digitare mai password o codici: accessi e creazione di account li fa la persona. Chiedere il consenso prima di creare account o progetti, accettare termini, cambiare impostazioni di un account.

## Lavori in coda

L'ordine lo decide chi dirige il progetto; al momento della consegna non è stato fissato.

### 1. Copia online cifrata

Approvata. Una voce in fondo alle impostazioni permette di creare un account con email e password e di tenere online una copia dei dati, per recuperarli se il telefono si perde.

- Servizio: Firebase, piano gratuito. Accesso con email e password, una raccolta Firestore con un documento per utente, regole che lasciano leggere e scrivere solo il proprietario. Regione europea.
- Niente libreria Firebase: chiamate dirette con `fetch` (accesso, rinnovo del gettone, lettura e scrittura del documento). Vanno aggiunti gli indirizzi di Google a `connect-src`.
- Cifratura sul telefono prima dell'invio: chiave ricavata dalla password con PBKDF2, contenuto cifrato con AES-GCM. Né chi gestisce il progetto né Google possono leggere la copia.
- Conseguenza da spiegare nell'interfaccia: con la password dimenticata la copia online non è recuperabile. Al cambio di password la copia va cifrata di nuovo.
- Interfaccia: la funzione nuova si chiama «Copia online»; la copia manuale attuale diventa una riga secondaria, «Esporta i dati».
- Stato: nessun codice scritto. Il progetto Firebase va creato dalla persona nel proprio account Google; le istruzioni le ha già ricevute, la conferma non è ancora arrivata. Le prove automatiche richiedono un finto servizio locale che imiti le chiamate.

### 2. Importazione da foglio di calcolo

Richiesta: caricare le sessioni da un file Excel di programmazione dell'allenamento, dello stesso tipo usato da chi dirige il progetto.

- Lettura senza librerie: un file `.xlsx` è un archivio compresso; si apre con `DecompressionStream('deflate-raw')` e si legge con `DOMParser`. Ripieghi: CSV e celle incollate.
- Riconoscimento costruito sul modello di quei file, non universale.
- Mai scrittura diretta: anteprima di ciò che è stato riconosciuto, correzione, conferma. Aggiunge senza cancellare, con annullamento. File non riconosciuto: messaggio, dati intatti.
- Gli esercizi vanno abbinati per nome a quelli esistenti, per non perdere lo storico tra un programma e il successivo.
- Stato: nessun codice. Servono due file di esempio, che vanno richiesti: non sono più nello spazio di lavoro.

### 3. Proposte dell'indagine

Sette proposte in ordine di priorità, descritte nel documento dell'indagine: primo avvio con esempi facoltativi, abitudini con frequenza settimanale e pause, riepilogo da condividere come immagine, serie di riscaldamento e recupero per esercizio, rientro senza colpa dopo una pausa, esportazione CSV, obiettivo di peso facoltativo. In attesa di scelta.

### 4. Indirizzo di prova

Un secondo archivio pubblicato (per esempio `tracker-prova`) per guardare le modifiche prima che arrivino a chi usa l'app. Attenzione: i due indirizzi condividono l'origine `matteo-dangelo.github.io` e quindi la memoria locale del browser. La versione di prova deve usare un prefisso di memoria diverso, impostato dalla costruzione.

### 5. Verifiche ancora da fare

- iPhone: installazione, istruzioni mostrate da Safari, uso senza rete, conto alla rovescia, schermo acceso in allenamento. Mai provato.
- Percorso di aggiornamento sull'indirizzo vero: provato solo in locale. Va ricontrollato alla prima modifica pubblicata.
- Grafici con mesi di dati reali.
- Su Android l'installazione è riuscita su un telefono vero; l'apertura in modalità aereo non è stata confermata.

## Stato dell'account GitHub

Verifica in due passaggi attiva, email privata attiva, blocco dei caricamenti che espongono l'email attivo, piano gratuito. L'app GitHub di Claude è installata e autorizzata sull'archivio; una sessione nuova deve solo ricollegarlo.
