# Handoff — Modulo 3, Batch Media Generation at Scale (avvio 16 dic 2026)

> File di ripresa per una chat FRESCA dedicata al Modulo 3 del corso. Lettura:
> prima questo, poi la memoria del corso (hub: `dtc-production-ai-agents-course`).
> Lo stato della CAPSTONE vive in `docs/internal/handoff-capstone.md` — la
> capstone è FERMA fino all'esito del Live Q&A di STASERA (16 dic, 17:00 CET).
> Chat in italiano; prompt e artefatti pubblici in inglese.

## Contesto in tre righe

- M3 consegnato il 15 dic (PR #24, istruttore Nebius): le 4 lezioni sono
  SCRITTE e hanno VIDEO, README riscritto, `code/` completa (8 script +
  4 notebook `nb-*.ipynb`). kids_bad.csv non serve più.
- HW3 «Factory Scale Challenge» RISCRITTO quota-friendly: 200 illustrazioni,
  **una Spot GPU basta**. Scadenza: **lun 21 dic 23:59 UTC** (mar 22 dic 00:59 CET).
- Capstone: FERMA (vincolo fino al Q&A di stasera); strategia = lavorare
  Standard-conforme, esperimenti citati nel README, track decisa dopo.

## Stato lezioni (16 dic mattina) — protocollo video-first

L'utente guarda il video PRIMA di leggere l'md; l'md della sintesi è
condensato; i dettagli video-only si verificano contro il codice del repo,
mai assunti. **Le sintesi di 3.1 e 3.2 le SCRIVE l'utente nella chat fresca:
l'assistente le integra lì** (non sono in questo file di proposito).

| Lezione | Video | File | Stato |
|---|---|---|---|
| 3.1 Batch Generation with Serverless Jobs | https://youtu.be/2REWYwhNM9A | `01-batch-jobs.md` | video VISTO dall'utente, sintesi da integrare |
| 3.2 Spot GPUs and Surviving Interruptions | https://youtu.be/TnQgeR1i8bo | `02-spot-and-interruption.md` | video visto (in corso), sintesi da integrare |
| 3.3 Reducing Media Generation Costs | https://youtu.be/MeqYnG0dGGE | `03-optimizing-cost.md` | da vedere |
| 3.4 Keeping Batch Runs Within Limits | https://youtu.be/ggbnwOyjosQ | `04-run-limits.md` | da vedere |

Codice di lezione in `03-batch-media-generation-at-scale/code/`: `batch_jobs.py`,
`batch_costs.py`, `spot_resume.py`, `run_limits.py`, `limited_worker.py`,
`pause_worker.py`, `lesson_runs.py`, `module2.py` + notebook
`nb-batch-jobs / nb-batch-costs / nb-run-limits / nb-spot-resume (.ipynb)`.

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
- Watcher quotidiano attivo (repo upstream + 2 pagine piattaforma, fino al
  30 gen 2027); baseline aggiornata al 15 dic, `personal` = `54d2cb2` pushato.

## Regole che valgono

- Il soggetto dell'HW assegnato si rispetta: **illustrazioni per i kids** — la
  capstone «Il Cuoco» entra SOLO nel Learning in Public o dopo la submission.
- Sync upstream ogni lunedì (ultimo fatto martedì 15 dic).
- Markdown senza simboli di valuta nudi (usare «USD» o backtick).
- Capstone FERMA: se l'utente porta l'esito del Q&A di stasera, si aggiorna
  `handoff-capstone.md` — zero progettazione capstone prima.

## Q&A di stasera (16 dic, 17:00 CET)

- Form: qna.dtcdev.click/r/production-ai-agents-for-generative-media —
  l'utente ha submitato 2 domande: 1) quota (ormai OBSOLETA dopo la
  riscrittura quota-friendly; non cancellabile, downvotata per farla
  affondare); 2) modelli video multi-keyframe su Nebius (VALIDA — dietro c'è
  la pista FLF2V verificata: `Wan2.1-FLF2V-14B-720P` open-weight, nessun
  template FLF su Nebius, endpoint custom da container documentato).
- Dal Q&A si attendono dettagli su progetti e criteri capstone.

## Prossimi passi proposti (ordine consigliato — l'utente comanda)

1. Sintesi 3.1 + 3.2 (utente scrive; assistente integra e verifica col codice).
2. Video 3.3 + 3.4 (servono per `budget_usd` e limiti dell'HW3).
3. `hw3/`: preparare i dati (wish/greeting/prompt su kids.csv) + driver.
4. Run pilota su pochi ordini, poi i 200 con interrupt + resume.
5. `summary.json` + 4 domande + post LinkedIn + submit.
