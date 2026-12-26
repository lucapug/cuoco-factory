# Handoff — Modulo 4, Evaluation, Observability and Production (25 dic 2026)

> **STATO: MODULO 4 CHIUSO (26 dic 2026) — tutte e quattro le lezioni studiate, con
> port marimo ed esercizio; transfer alla capstone in `handoff-capstone.md`.**
> File di ripresa per una chat FRESCA dedicata al Modulo 4. Lettura: prima
> questo, poi la memoria del corso (hub: `dtc-production-ai-agents-course`) e
> `course-nebius-ops`. La capstone vive in `handoff-capstone.md` (la sua run dei
> 100 è il campione di evaluation del Modulo 4).
> Chat in italiano; prompt e artefatti pubblici in inglese.
> Regola: ricapitolo grounded prima, esecuzione solo dopo il «via» dell'utente.

## Contesto in tre righe

- M4 non ha homework: si applica direttamente alla capstone (golden set con
  etichette umane + baseline di qualità in 4.1; SLO, readiness e go/no-go in 4.4).
- Il Modulo 4 è studiabile dai soli markdown: tutti e 4 completi. Solo 4.3 e 4.4
  hanno video (pubblicati il 25 dic); 4.1 e 4.2 no.
- Capstone in pausa sulla run dei 100 (pronta, `--live`, ~10–20 USD); dettagli e
  passi aperti in `handoff-capstone.md`.

## Repo corso

- Fork `~/coding/dtc/production-ai-agents-for-media-generation`, branch `personal`,
  allineato a upstream `a239b2d` (merge `ecb719d`, 25 dic).
- Ultimi commit pushati su `origin/personal`: `009d1fa` (port marimo 4.1+4.2) e
  `620351a` (fix immagini invisibili). Albero pulito al 25 dic sera.
- Lezione in `04-evaluation-observability-production/`: 4 md (40/85/145/120 righe),
  `code/` (4 `.ipynb` + librerie `media_quality.py`, `style_gate.py`,
  `trace_run.py`, `slo.py`, `runfolder.py`, …), `data/quality`, `data/style`,
  `data/m3-fake`, `examples/m3-reference-run` (output già compilati).
- Video: 4.3 <https://youtu.be/yv2raARlE68> · 4.4 <https://youtu.be/G7vDChY0egE>

## Stato lezioni

| Lezione | Studio | Esercizio (port marimo) | Note |
|---|---|---|---|
| 4.1 Evaluating Media Quality | FATTO | FATTO — etichette salvate | fresh judge NON attivato (a pagamento, facoltativo) |
| 4.2 Fine-Tuning for Style (opzionale) | FATTO | FATTO in parte | pair guardati, decision cell girata; foglio punteggi lasciato vuoto |
| 4.3 Tracing Runs with MLflow | FATTO (26 dic) | FATTO (26 dic, `647b36a`) | gate byte-identico sulla fixture; esercizio su hw3-run2 |
| 4.4 Production Readiness | FATTO (26 dic) | FATTO (26 dic) | gate `IDENTICAL` sulla fixture; esercizio su hw3-run2: NO-GO |

Port marimo esistenti in `code/`: `nb-media-quality-marimo.py` (4.1) e
`nb-style-tuning-marimo.py` (4.2). I port di `nb-tracing-mlflow.ipynb` e `nb-production-readiness.ipynb` sono
`nb-tracing-mlflow-marimo.py` e `nb-production-readiness-marimo.py` (26 dic).

### Esercizio 4.1 — risultati (25 dic)

Run `quality-baseline-01`, output in `runs/` (gitignored):

- Etichette umane: k01–k04 tutto RETRY; k05 style PASS, resto RETRY. Motivo
  dichiarato su tutte: firma Sana in basso a destra («the well known SANA problem
  of putting signatures everywhere»).
- Checkpoint 3.4: accordo 5/5 (100%) — ma su una sola classe, quindi evidenza
  debole: il golden set misura il difetto del generatore, non il giudice.
- Giudice 3.3 (rubrica a punteggio): PASS su k01, k02, k05 — stesse PNG. Il
  verdetto cambia con la rubrica, non con l'immagine.
- Baseline sul sample k06–k10: 0/5, tutte per firma.
- k04: checkpoint RETRY per «paint set assente», l'utente per la firma — stesso
  verdetto, motivo diverso.

### Esercizio 4.2 — risultati

Gate registrato: decision `reject`, rendering 1.29× base (limite 1.20×), base
2.577 s, tuned 3.324 s. L'adattatore si scarta per il costo da solo.

### Port ed esercizio 4.3 (26 dic)

- Port `nb-tracing-mlflow-marimo.py`: gate completa verde. Il quarto passo usa
  `notes/marimo-gate/compare_outputs.py` (con README): `GATE: IDENTICAL` sulla fixture.
  Normalizza l'orario nel log di MLflow, i ritorni a capo dei dizionari e le tabelle
  (l'export statico incorpora 10 righe + il totale).
- Lezioni del port: serve il run guard in coda altrimenti `marimo check` avvisa; i
  `print` vanno catturati e mostrati con `mo.plain_text` perché l'export HTML non
  conserva lo stdout; le tabelle sono incorporate come JSON.
- Run HW3 `hw3-run2` preparata: bucket sincronizzato nella cartella (200 PNG + 8
  `metrics_batch.json`) e `summary.json` copiato da `hw3/` con `run_id` e tariffe
  (2.276 USD/h, giudice 0.10/0.30). `prices.yaml` resta a 0.85: è quello della fixture.
- Risultati (`runs/04-evaluation-observability-production/hw3-run2/trace_metrics.json`):
  200 immagini, 201 tracce, 11 senza tempi (Job interrotto); success rate 0.01 (2 PASS);
  p95 0.97 s; 1.19 USD per accettato; costo fisso 94.1% (2.2437 di 2.3845); GPU rifiutata
  96.5%; più costosa k101 (immagine 6.45 s = warm-up).
- Ambiente: la porta 5000 è del ricevitore AirPlay di macOS, MLflow gira su
  `127.0.0.1:5050`, store in `runs/mlflow/` (gitignored). Avvio, da dentro quella cartella:
  `.venv/bin/mlflow server --host 127.0.0.1 --port 5050 --backend-store-uri sqlite:///store.db --default-artifact-root artifacts`
- Se si sposta il magazzino MLflow: il percorso degli artefatti è scritto in due
  posti dello store SQLite, `experiments.artifact_location` e il tag
  `mlflow.artifactLocation` di ogni traccia (`trace_tags`). Va riscritto in entrambi
  (server fermo), altrimenti la UI dà «Failed to load trace» sulle tracce con immagine.
  Fatto il 26 dic per le 201 tracce di hw3-run2, verificato su k17.
- Commit `647b36a` (26 dic): port 4.3 + `notes/marimo-gate/`, pushato su `origin/personal`.
  Nessun workflow parte sui push a `personal`. Non committati: `hw3/runs/
  judge_corner_probe.py` e il suo JSON (sonda sull'angolo di k17, lasciare fuori).

## Concetti chiariti in chat (da non rifare)

- Stile-vs-brief e stile-vs-reference sono due giudizi diversi: 4.1 usa solo il
  secondo, perché la reference è nata dopo la generazione.
- SLO = soglia dichiarata prima di vedere i risultati. p95 = 95° percentile, non
  probabilità: misura la coda che la media nasconde.
- LoRA = patch dentro lo stesso modello, non cascata. Le 12 immagini servono al
  training, la teapot è il metro (held-out), i 4 brief sono l'esame. Nessuna
  validation perché nessuna model selection; riusare i 4 brief per scegliere il
  dataset li degrada a validation.

## Studio 4.4 (26 dic) — Production Readiness e go/no-go

Resoconto dell'utente integrato; non chiuso con esercizio.

- SLO per run: tre target scritti PRIMA in `slo.yaml`, ciascuno col motivo
  (success rate, p95 tempo per asset, costo per asset accettato); `slo.py --check`
  verifica la run, scrive `slo.md` ed esce con 1 se un target manca. Un numero non
  calcolabile = fallito.
- Regola: **go** se SLO passato e nessuna riga rossa; **go with conditions** se
  ogni rossa ha responsabile e data; altrimenti **no-go**.
- `readiness.md`: cinque righe con evidenza — interruption recovery
  (`regenerated_count = 0`), safety (controllo prima della consegna), permissions
  (tetto di spesa, chiavi limitate, `scan_secrets.py` pulito), licenze dei modelli
  (uso corso = ricerca, non commerciale; Sana «research purposes only»), AI-content
  marking (AI Act art. 50: nessun modello del corso marca l'output, nel riferimento
  la riga è rossa).
- Run di riferimento: no-go (0/25 accettate per la firma; 97% costo fisso).
- Chiusura: `capstone_brief.md`, una pagina, è da cui i valutatori leggono
  valutazione, affidabilità, osservabilità e SLO.
- Frase mnemonica: «tre target scritti prima, cinque righe provate con evidenze, e
  il go arriva solo se lo SLO passa e ogni rosso ha un nome e una data».

## Incidente del giudice (26 dic) — dettagli in `handoff-capstone.md`

`google/gemma-3-27b-it` risponde 404 sul Token Factory (chiave valida; il login
Nebius non c'entra). Colpisce fresh judge 4.1 e `judge_live.py` 4.3; 4.4 NON è
bloccata perché il suo notebook non chiama il giudice in vivo. Sostituto provato:
`nvidia/Nemotron-3.5-Super-VL` (sonda sull'angolo di k17: in k17 e k02 nessuna
firma, nell'angolo e nell'intera; ipotesi «firma nascosta dal buio» non sostenuta).

## Port ed esercizio 4.4 (26 dic) — chiusura del modulo

- Port `nb-production-readiness-marimo.py`: gate verde (`marimo check` pulito, ruff senza
  avvisi, export headless, `GATE: IDENTICAL` sulla fixture). Campo in più rispetto
  all'ufficiale: file dei target SLO (vuoto = `code/slo.yaml`), perché una run si verifica
  contro i SUOI target senza toccare quello del corso (che è il riferimento della gate).
- `compare_outputs.py` esteso: confronta anche i blocchi markdown (`slo.md`, `licences.md`)
  resi con marimo, ignora l'orario della scansione segreti e le celle di prosa del port.
  Rieseguito anche sulla 4.3: ancora `IDENTICAL`.
- Due difetti veri del port trovati dal confronto prima di essere corretti: l'output della
  scansione segreti non era mostrato e alla riga 1 mancava il motivo.
- **Esercizio su `hw3-run2`** (output in `runs/04-evaluation-observability-production/
  hw3-run2/`: `slo.yaml`, `slo.md`, `secrets_scan.json`, `readiness.md`,
  `capstone_brief.md` vuoto):
  - target derivati dai limiti che HW3 aveva dichiarato PRIMA della run (job timeout 20
    min, budget 5 USD, scadenza 120 min, accettazione minima 0.7): success rate ≥ 0.70;
    p95 ≤ 60 s (200 record in 120 min su 2 Job = 72 s per record); costo per accettato
    ≤ 0.0357 USD (5 USD su 140 accettate). Scritti il 26 dic, DOPO la run: dichiarato
    nello yaml.
  - esito: **SLO FAIL 2 su 3** (success rate 0.01; p95 0.97 s PASS; 1.19 USD per
    accettato). Scansione segreti pulita su 441 file. Recovery verde (ripresa dopo 11,
    0 rigenerate).
  - readiness: righe 1–4 verdi con evidenza; riga 5 (AI-content marking) ROSSA, owner
    «me», data 2027-01-07 (data PROPOSTA da ZCode: scadenza attempt 0 — da confermare).
  - **Decisione: NO-GO**, scritta in `slo.md` e nell'ultima riga di `readiness.md`.
  - judge trust dichiarato: accordo 5/5 (100%) del bundle 4.1 ma a classe singola;
    nessuna delle 200 immagini ha etichetta umana.
- Commit `9001a4b` (26 dic): port 4.4 + `notes/marimo-gate/` aggiornati, pushato su
  `origin/personal` (nessun workflow sui push a `personal`). Fuori: i due file della
  sonda su k17 in `hw3/runs/`.

## Cosa resta aperto del Modulo 4

1. `capstone_brief.md` compilato: si fa con la capstone, non con HW3.
2. Riallineo del port 4.1 a eventuali modifiche upstream di `nb-media-quality.ipynb`
   (il fix `3f980d4` non lo toccava).
3. Sondone: `hw3/runs/judge_corner_probe.py` non committato.

## Transfer alla capstone (26 dic)

Scritto in cima a `handoff-capstone.md`, sezione «Transfer dal Modulo 4», per la
chat «Capstone parte 6» (la sezione dice «4.4 solo studiata»: SUPERATA, ora la 4.4 è
chiusa con port ed esercizio). In sintesi: golden set a varietà progettata con accordo
giudice-umano; `slo.yaml` + check + `trace_metrics` sulla run dei 100; MLflow
(schema 3 → tracce); readiness a cinque righe; decisione scritta; `capstone_brief`.
Blocco da sciogliere prima: il modello del giudice.

## Lezioni operative del modulo (da non reimparare)

- Golden set degenere = evidenza debole: se tutto ha lo stesso difetto, l'accordo
  100% misura il generatore, non il giudice. La varietà va progettata.
- La firma di Sana azzera le metriche che passano dal verdetto (tasso di successo,
  costo per accettato) ma non tempi e costi; uno 0 secco su una run vera è già
  una risposta di no-go.
- Il Job interrotto muore prima di scrivere i tempi: le sue immagini restano senza
  durata e fuori dal p95 (11 su 200 in hw3-run2).
- Il costo fisso domina sui lotti piccoli (94% in hw3-run2, 97% nel riferimento).
- Port marimo: vedi gate qui sotto, più run guard in coda, `print` → `mo.plain_text`
  con `redirect_stdout`, tabelle come JSON nell'export statico (10 righe).
- MLflow locale: porta 5000 occupata da AirPlay su macOS → 5050; spostare lo store
  richiede di riscrivere due percorsi nello SQLite.

## Gate per i port marimo (ordine obbligatorio)

1. `uv run marimo check <file>`
2. `uvx ruff check <file>` — pulito quando restano solo i B018 voluti.
3. Export headless offline: `uv run marimo export html <file> -o /tmp/x.html`
4. Diff byte degli output di run contro il notebook ufficiale eseguito prima
   con `uv run --extra notebooks jupyter nbconvert --to notebook --execute`.

Attenzioni specifiche:

- `marimo check` NON vede i parametri mancanti nella firma di una cella (F821):
  non crasha, ma la cella diventa stale in silenzio. Li becca solo ruff.
- Le immagini vanno passate a `mo.image` come miniature PIL o JPEG: oltre
  ~3 MB embeddati marimo scarta l'output dell'intera cella senza errori.
- Regola `branch-expression`: se l'ultima istruzione è if/else, assegnare a
  `_out` e visualizzare una volta sola.
- Dopo un push verificare `gh run list`. Nel repo gira solo «Notify course
  platform», sui push a `main`.

## Collegamenti alla capstone

Il transfer è scritto: `handoff-capstone.md`, sezione «Transfer dal Modulo 4»
(26 dic). Questo file resta come documento storico del modulo; lo stato vivo è
nell'handoff della capstone e nella memoria del corso.
