# Handoff — Modulo 3, Batch Media Generation at Scale (avvio 16 dic 2026)

> **STATO: MODULO COMPLETATO E CHIUSO (19 dic 2026)** — HW3 sottomesso e post
> LinkedIn pubblicato. Questo file resta come TRACCIA STORICA del completamento:
> non riaprire in una nuova chat. Per la capstone → `handoff-capstone.md`
> (che contiene anche i transfer M3→capstone); per il futuro «fabbrica Nebius»
> → `notes/nebius-media-toolkit.md` nel repo corso. Le 4 sintesi delle lezioni
> vivono nella chat del modulo (per design).

> File di ripresa per una chat FRESCA dedicata al Modulo 3 del corso. Lettura:
> prima questo, poi la memoria del corso (hub: `dtc-production-ai-agents-course`).
> Lo stato della CAPSTONE vive in `docs/internal/handoff-capstone.md` — il
> Live Q&A è AVVENUTO (16 dic, 17:00 CET): criteri pubblicati (Standard +
> Research, attempt 0 entro 7 gen 2027). Dettagli nel suo handoff.
> Chat in italiano; prompt e artefatti pubblici in inglese.

## Contesto in tre righe

- M3 consegnato il 15 dic (PR #24, istruttore Nebius): le 4 lezioni sono
  SCRITTE e hanno VIDEO, README riscritto, `code/` completa (8 script +
  4 notebook `nb-*.ipynb`). kids_bad.csv non serve più.
- HW3 «Factory Scale Challenge» RISCRITTO quota-friendly: 200 illustrazioni,
  **una Spot GPU basta**. Scadenza: **lun 21 dic 23:59 UTC** (mar 22 dic 00:59 CET).
- Capstone: Q&A FATTO 16 dic — criteri pubblicati (Standard + Research,
  attempt 0 entro 7 gen 2027); strategia confermata = lavorare
  Standard-conforme, esperimenti citati nel README. Stato e prossimi passi in
  `handoff-capstone.md` (già aggiornato al 17 dic).

## Stato lezioni (16 dic mattina) — protocollo video-first

L'utente guarda il video PRIMA di leggere l'md; l'md della sintesi è
condensato; i dettagli video-only si verificano contro il codice del repo,
mai assunti. **Le sintesi di 3.1 e 3.2 le SCRIVE l'utente nella chat fresca:
l'assistente le integra lì** (non sono in questo file di proposito).

| Lezione | Video | File | Stato |
|---|---|---|---|
| 3.1 Batch Generation with Serverless Jobs | https://youtu.be/2REWYwhNM9A | `01-batch-jobs.md` | video visto, sintesi utente integrata e verificata col codice (17 dic) |
| 3.2 Spot GPUs and Surviving Interruptions | https://youtu.be/TnQgeR1i8bo | `02-spot-and-interruption.md` | video visto, sintesi integrata (18 dic) |
| 3.3 Reducing Media Generation Costs | https://youtu.be/MeqYnG0dGGE | `03-optimizing-cost.md` | video visto (era in testa alla playlist per lo scambio), sintesi integrata (18 dic) |
| 3.4 Keeping Batch Runs Within Limits | https://youtu.be/ggbnwOyjosQ | `04-run-limits.md` | video visto, sintesi integrata (18 dic) |

Codice di lezione in `03-batch-media-generation-at-scale/code/`: `batch_jobs.py`,
`batch_costs.py`, `spot_resume.py`, `run_limits.py`, `limited_worker.py`,
`pause_worker.py`, `lesson_runs.py`, `module2.py` + notebook
`nb-batch-jobs / nb-batch-costs / nb-run-limits / nb-spot-resume (.ipynb)`.

## Port Marimo (19 dic) + libreria portabile

- I 4 notebook del modulo hanno port Marimo in `code/` (`nb-*-marimo.py`), pattern
  M2 evoluto: cella `mo` ISOLATA, switch `run_live` + `require_live`, `cleanup_live`
  separato, campi marimo per bucket/run_name/tariffe/limiti/parallel, celle async
  dove serve, replay offline (3.3/3.4 aprono sui `course-example` bundled;
  3.1/3.2 solo replay di run propri completati). Codice di lezione INTATTO.
- Gate verdi 19 dic: `marimo check --fix`, export headless offline senza errori
  (3.4 riproduce il recording: 5 generate · 20 unstarted · 60% vs floor 70% ·
  0.0984 USD), ruff solo con i B018 voluti (UI marimo). Run live NON ancora fatti
  (costano denaro — decisione dell'utente, pensati prima dell'HW3).
- Attenzione marimo: i nomi con prefisso `_` sono PRIVATI della cella — le
  import cross-cella non devono avere underscore (fix F821 sul 3.3).
- **Primo run live da port marimo: 3.1 OK (19 dic)** — run
  `lesson31-run1-3d0d379ed90f` su `plum-gull-bucket-1`: 25/25, overlap 182 s,
  ~0.75 USD reali (0.3284 GPU-ore). Avviso HF anonimo nei log = atteso (le Job
  CLI di lezione non ricevono env; l'iniezione di HF_TOKEN arriverà col driver
  HW3, il CLI supporta `--env`). M3 `code/.env` creato con solo `BUCKET` (da
  hw2, valore mai esposto).
- **Secondo run live: 3.2 OK + cleanup (19 dic)** — run
  `lesson32-run1-c67db76f87f0`: cancel durante la pausa (traceback Errno 107
  post-cancel nei log = riflesso atteso, k06 non ha scritto nulla), 5
  checkpoint + 20 ridisegnati nel resume, 0 rigenerati, 25/25; 0.2738 GPU-ore
  = 0.6243 USD spot a 2.28 (tariffa aggiornata nel campo) vs 1.2322 on-demand
  = risparmio 0.6079 USD. Il traceback post-cancel è la forma reale di
  preemption che il protocollo sopravvive.
- Design della libreria portabile Nebius: `notes/nebius-media-toolkit.md`
  (inventario controller/worker-side dei pezzi riusabili, forma pacchetto sul
  precedente `examples/mediafactory`, regole di estrazione DOPO HW3+capstone,
  gotchas da codificare).

## HW3 — spec operativa (versione 15 dic, quota-friendly)

- **Obiettivo**: UNA illustrazione per ordine per i 200 ordini di
  `examples/mediafactory/data/kids.csv`. Testo chiave: «Use the Spot quota you
  already have. One available GPU is enough.» La richiesta di ≥10 VM è SPARITA.
- **Dati**: ogni riga vuole i campi del worker `wish`, `greeting`, `prompt`
  (mantenere `id`); check con `load_kids`. Idea personalizzata riutilizzabile
  dall'HW1.
- **Esecuzione**: gruppi da 25 (8 gruppi), sequenziali con 1 GPU o 2 in
  parallelo; su ogni Job `--preemptible --follows-spot-price` + `--timeout`.
- **Interrupt & resume**: dopo le prime immagini, cancellare UN Job
  (`nebius ai job cancel`), salvare gli ID completi/leggibili di quel gruppo e
  rilanciare SOLO il resto come replacement Job (stessi limiti). PROVA DI
  REDRAW: confrontare gli ID che il replacement ha DAVVERO disegnato (dai
  timing) con la lista salvata; verificare che i PNG originali mantengano lo
  stesso fingerprint.
- **Giudice**: `review_picture` in `code/batch_costs.py` con chiave Token
  Factory; brief PERSONALIZZATO via parametro `brief` (sostituisce la
  checklist Natale delle lezioni).
- **Consegnabile**: template `summary.json` è DENTRO il homework; 4 domande +
  post LinkedIn (Learning in Public) + submit sulla piattaforma entro il 21 dic.
  Voce/video sul campione = OPZIONALI (fuori dal minimo richiesto).
- **Costi di lezione pubblicati**: 3.3 ≈ 3.03 USD, 3.4 ≈ 0.10 USD.
- **Dove si lavora**: creare `hw3/` alla radice del repo corso (regola di
  separazione hw/lezioni; il codice di lezione NON si tocca).

## Ambiente e gotchas (dettagli nei file memoria dedicati)

- venv Python 3.12 nel repo corso (`uv sync --extra notebooks`).
- Cert fix macOS + environment guard allo Setup: [[nebius-sdk-macos-cert-fix]].
- `HF_TOKEN` evita il throttling di HF Hub se un worker scarica pesi:
  [[hf-token-batch-tip]] — passato via env dal NOSTRO codice, mai all'agente.
- Notebook: quelli del corso sono `.ipynb`; se si portano a marimo valgono le
  convenzioni [[prefers-marimo-notebooks]] (gate `marimo check --fix` + export
  headless, interlock, celle scratch con prefisso `_`).
- Spot oggi: H100/H200 con capacity; L40S spot storicamente senza capacity.
  **Prezzo H100 spot eu-north1 19 dic: 2,276 USD/h** (endpoint pubblico
  `api.nebius.cloud/billing/v1alpha1/spot-price`) — quasi 3× i rate d'esempio dei
  notebook (0.79/0.85, inizio dic). Sconto vs on-demand ora ~49%. Run 3.1 reale
  costato ~0.75 USD (0.3284 GPU-ore). Per i live: aggiornare i campi tariffa e
  alzare `budget_usd` nel 3.4 (default 0.25 viene RIFIUTATO da `check_budget` a
  2.276). Alternativo regioni più economiche (eu-south1 1.52) ma non per le
  lezioni: regione = quella del progetto/bucket, platform pinnato h100.
  On-demand H100: **4.50 USD/h stabile da ott 2026** (confermato 19 dic) →
  risparmio spot 2.224/GPU-h (~49%). Il CLI offre anche
  `--spot-pricing-policy-id` = CAP al prezzo spot massimo (esclusiva con
  `--follows-spot-price` e `--on-demand`): HW3 resta follower per spec del
  homework, il cap è opzione per il toolkit quando lo spot si avvicina
  all'on-demand (endpoint prezzi pubblico e unauthenticated, una curl prima
  del lancio).
- Quota REALE del progetto (letta in console 17 dic, eu-north1): 8 VM
  preemptible (0/8), 8 VM regolari, 8 GPU per piattaforma «for regular VMs»,
  10 dischi / 4 TiB SSD. Il «2+2 per regione» negli md di lezione è il default
  di un account NUOVO, non il nostro: per l'HW3 la quota non è il collo —
  il limite operativo resta la capacity spot al lancio.
- Watcher quotidiano attivo (repo upstream + 2 pagine piattaforma, fino al
  30 gen 2027); baseline aggiornata al 15 dic, `personal` = `54d2cb2` pushato.
- GOTCHA playlist YouTube del corso: ha SCAMBIATO i video di 3.2 e 3.3
  (scoperto 17 dic) — fidarsi dei `video_url` nel frontmatter degli md,
  non dell'ordine della playlist.

## Regole che valgono

- Il soggetto dell'HW assegnato si rispetta: **illustrazioni per i kids** — la
  capstone «Il Cuoco» entra SOLO nel Learning in Public o dopo la submission.
- Sync upstream ogni lunedì (ultimo fatto martedì 15 dic).
- Markdown senza simboli di valuta nudi (usare «USD» o backtick).
- Capstone: la condizione del vincolo dell'11 dic è arrivata (criteri
  pubblicati al Q&A 16 dic) e `handoff-capstone.md` è già aggiornato
  (17 dic); la revoca formale spetta all'utente — qui capstone SOLO nel
  Learning in Public o dopo la submission HW3.

## Esito Q&A (16 dic, 17:00 CET) — FATTO

- Le 2 domande submitate dall'utente hanno avuto risposta:
  1) **Quota**: Mikhail Rozhkov (Nebius) prende in carico l'ampliamento
     (8→10 VMs+dischi) e si informa — nessuna promessa; per l'HW3
     quota-friendly e per la track Standard NON serve.
  2) **Modelli video multi-keyframe**: risposta attesa CONFERMATA a voce dal
     teacher — nei loro template non c'è un multi-keyframe, ma un modello
     proprio in container su Nebius SI PUÒ portare; la pista verificata il
     14 dic (`Wan2.1-FLF2V-14B-720P` come endpoint custom) è SANCITA.
- Criteri capstone PUBBLICATI: Standard (rubrica 11 aree × 0–2) e Research
  con rubriche proprie, attempt 0 entro 7 gen 2027 (upstream
  `projects/README.md` + `ideas.md`, sincronizzati 16 pomeriggio). Aperto da
  chiarire in altro momento: «Allow local GPUs and other providers» vs
  «on Nebius» nel README Standard.

## HW3 (19 dic) — ESEGUITO E CONSEGNABILE

- Tre run di generazione, tutte con la coreografia completa (8 gruppi da 25,
  2 slot paralleli, interrupt di g1 + replacement, limiti pre-dichiarati:
  budget 5 USD / deadline 120 min / timeout 20m per Job / floor 0.70):
  - **v1 `hw3-run1`**: 5% PASS → floor scattato. Diagnosi: firme d'artista
    Sana negli angoli (171/190 RETRY) + brief che audita tutta la scena.
  - **v2 `hw3-run2` (CONSEGNA)**: brief checklist-only + negativi anti-firma
    espliciti → **1% PASS (peggiore: negation-priming)**. Outcome
    `acceptance_rate_below_minimum` riportato come da homework. Q1 36,0 min ·
    Q2 2 · Q3 2,3845 USD · Q4 0. Prova resume: 11 checkpoint → resume k12–k25,
    0 ridisegnati, fingerprint invariati ✓.
  - **v3 `hw3-run3` (solo diagnostica, NON consegnata)**: retouch angoli
    (feather-blur) sui 198 → 2% PASS. Conclusione: artefatti testuali su tutta
    l'immagine, il riparo economico non basta.
- **Fatti durevoli (in memoria corso + Slack)**: la firma Sana è comportamento
  noto (conferma indipendente nel canale + guidance istruttore: «no need of
  post processing for sure» → la strada è rigenerare, ma tasso di roll puliti
  ~1–5% = ~10–50 roll per asset accettato, non viabile col budget HW3). La
  consegna onesta col floor scattato È la lezione del modulo.
- Spesa HW3 totale ≈ 5,03 USD (pilota 0,25 + v1 2,37 + v2 2,37 + giudici 0,05).
- Cleanup ✓ (nessun Job attivo). ANSWERS.md completo in `hw3/ANSWERS.md`
  (risposte, evidenze, Cost accounting, bozza post LinkedIn).
- **Rimane per l'utente**: pubblicare il post LinkedIn (bozza in ANSWERS) con
  link repo + submit sulla piattaforma entro **lun 21 dic 23:59 UTC**.

## Prossimi passi proposti (ordine consigliato — l'utente comanda)

1. ~~Sintesi 3.1 + 3.2~~ — FATTE (17–18 dic, verificate col codice).
2. ~~Video 3.3 + 3.4~~ — VISTI, sintesi integrate (18 dic).
3. ~~Port Marimo dei 4 notebook + design doc libreria~~ — FATTI (19 dic, gate verdi).
4. ~~Run live dei port (3.1, 3.2)~~ — FATTE (19 dic).
5. ~~HW3: dati, driver, pilota, v1+v2+v3, judge, summarize, ANSWERS~~ — FATTO (19 dic).
6. **Utente**: post LinkedIn + submit entro lun 21 dic 23:59 UTC.
7. (Opzionale, dopo la submit) estrazione libreria secondo
   `notes/nebius-media-toolkit.md`; secondo progetto track Research secondo
   `notes/wangp-local-vs-cloud.md`.

## Chiusura modulo (19 dic 2026)

**HW3 SOTTOMESSO** (post LinkedIn pubblicato con il collage `lip_best_of.png`,
link nel form di submission). Risposte consegnate (run `hw3-run2`): Q1 36,0
min · Q2 picco 2 Job · Q3 2,3845 USD · Q4 0 ridisegnati · outcome
`acceptance_rate_below_minimum` riportato come da regola dell'homework.

L'esperimento in tre atti resta l'evidenza principale: v1 5% (brief scene-audit)
→ v2 1% (checklist-only + negativi espliciti: negation-priming peggiorativo) →
v3-diagnostica 2% (blur angoli insufficiente, artefatti su tutta l'immagine) —
la firma Sana è comportamento noto (conferma Slack + guidance istruttore:
rigenerazione sì, post-processing no; tasso di roll puliti ~1–5%). Spesa totale
HW3 ≈ 5,03 USD; il floor ha fatto il suo lavoro: ha messo un prezzo al difetto
del modello prima che uscisse dalla fabbrica.

Dove vive tutto: codice+evidenze in `hw3/` del repo corso (branch `personal`,
pushato fino a `ea2bcde`); port Marimo fino a `1f6003a`; lezioni-Marimo live
(3.1 e 3.2) nei run `lesson31-run1` / `lesson32-run1` del bucket
`plum-gull-bucket-1`; fatti durevoli nella memoria corso
(`course-nebius-ops.md`); transfer capstone in `handoff-capstone.md`; note
future in `notes/nebius-media-toolkit.md` (libreria) e
`notes/wangp-local-vs-cloud.md` (secondo progetto Research, dopo la capstone).
