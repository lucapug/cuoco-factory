# Handoff — Capstone «Il Cuoco» (stato corrente)

> File di ripresa AUTOREVOLE per il filone capstone, aggiornato al 17 dic 2026.
> La capstone attinge da TUTTI i moduli del corso (M1–M4) e non è inclusa in
> nessuno: ogni insegnamento utile alla capstone confluisce QUI, non negli
> handoff dei moduli. Storia del periodo Module 2 (2–15 dic): archivio in
> `handoff-module2.md`. Modulo 3 / HW3: `handoff-module3.md`.
> Chat in italiano; artefatti pubblici e prompt in inglese.

## Stato adesso (17 dic — documenti riallineati)

- **17 dic: il riallineamento dei documenti stanti è ESEGUITO** (ex sezione
  «Da allineare», lista lì sotto): `docs/proposal.md` (Chatterbox,
  FLF2V, voce fuori campo giovane, mermaid su percorso keyframe, costi
  onestati), `docs/project-rubric.md` (copia sincronizzata upstream: 11 aree
  Standard × 0–2, Research, tentativi 0/1/2), `pipeline/planner.py`
  (motion_prompt = percorso keyframe FLF, docstring aggiornata),
  `casting/anchor/SELECTION.md` + `casting/README.md` (spec motion nuova,
  nota storica sulla vecchia), `README.md` repo (**track Standard
  dichiarata**, pointer per i reviewer, spec clip, date attempt 0 7 gen
  2027). 39 test pytest verdi.
- **Fonte Luzzati VERIFICATA su fonti multiple (17 dic)**: *Pulcinella*
  (1973, Gianini & Luzzati) con musiche da *Il turco in Italia* di Rossini —
  IMDb `tt0070574`, archivio Annecy 1973 (film-730009), WQXR. Citabile negli
  artefatti pubblici (il requisito della seconda fonte è soddisfatto).
- Chat dedicata capstone aperta il 17 dic: il modulo 3 si studia in un'altra
  chat, che scriverà qui cosa è trasferibile alla capstone.
- **Il Q&A è arrivato: i criteri sono pubblicati e chiari** (Standard e
  Research con rubriche proprie, attempt 0 entro 7 gen 2027 — dettagli su
  `projects/README.md` e `ideas.md` upstream, sincronizzati il 16 pomeriggio).
  La condizione del vincolo dell'11 dic è arrivata (criteri pubblicati); la
  revoca formale spetta all'utente.
- Q&A: le 2 domande submitate hanno avuto risposta (vedi sezione sotto).

## Esito Q&A (16 dic, 17:00 CET)

- **Domanda quota** (ormai obsoleta per l'HW3): Mikhail Rozhkov (Nebius)
  prende in carico l'ampliamento e si informa — non ricordava che fosse stato
  un prerequisito dell'HW3 originale, poi superato dall'approccio
  quota-friendly (una Spot GPU basta). Nessuna promessa: la richiesta
  8→10 VMs+dischi è ora in mano agli istruttori; per il capstone Standard
  (batch su gruppi sequenziali) NON serve.
- **Domanda modelli video multi-keyframe**: risposta ATTESA E CONFERMATA —
  nei loro template non c'è un modello multi-keyframe, ma si PUÒ portare un
  modello proprio in un container servito da Nebius. La pista verificata il
  14 dic (`Wan2.1-FLF2V-14B-720P` come endpoint custom) è SANCITA dal teacher.
- Il resto del Q&A aveva già anticipato i commit del pomeriggio (Research
  definita con rubrica propria, criteri, attempt 0, ideas page) — vedi hub
  memoria. Aperto da chiarire in un altro momento: «Allow local GPUs and
  other providers» vs «on Nebius» nel README Standard.
- **Strategia (14 dic)**: si lavora Standard-conforme (rubrica 11 aree,
  massimo 22, in `projects/README.md` upstream); gli esperimenti che emergono
  si citano nel README; la scelta della track è rimandata a quando i criteri
  arrivano.
- Q&A: 2 domande submitate dall'utente — quella sulla quota è ormai OBSOLETA
  (HW3 riscritto quota-friendly il 15 dic; downvotata, non cancellabile);
  quella sui modelli video multi-keyframe su Nebius è VALIDA.

## Cosa esiste già (verificato, in `pipeline/`)

- Agente PydanticAI: planner sub-agent + tool Endpoint Sana + Job voce;
  giudice separato nel loop (`zai-org/GLM-5.3-Flash` via Token Factory, pinned).
- **Dish = batch di 8 opzioni a seed variato** (`DISH_SEED + i`), il giudice
  si ferma alla prima PASS; retry con endpoint caldo (max 3 batch).
- **Primo record verticale completo** — ricetta 041 (torta della nonna), run
  `20261211T155006Z`: dish PASS al seed 9 → voce castata in-loop → caption
  it/en con SRT → trace schema 2 su `s3://cuoco-factory-bucket` (11 oggetti);
  GPU ≈ 0.39 USD. Dettagli e numeri: archivio `handoff-module2.md`.
- **Voce**: Chatterbox clonato da reference sintetica (`assets/voice/nonna-ref.wav`),
  DECISO 13 dic: le battute sono esclamate da una **voce fuori campo giovane**
  (non dalla nonna); su 100 battute solo 2 in prima persona (075, 081).
- **Captions**: audio IT + caption default EN burn-in; `caption_it` +
  `caption_en` nel sidecar; timing SRT deterministico dal WAV.
- **Video (direzione fissata, non costruita)**: clip 5 s su PERCORSO di
  keyframe — primo piano del piatto → camera si allontana → la nonna entra e
  si inchina piano (in movimento, non posa statica); stile 2D d'autore ispirato
  a Luzzati (*Pulcinella*, 1973 — fonte da riverificare prima di citare).
  Pista tecnica verificata il 14 dic: FLF open-weight = `Wan2.1-FLF2V-14B-720P`
  (Wan2.2 NON ha FLF), nessun template FLF su Nebius ma endpoint custom da
  container documentato (pesi via bucket volume, esempio docs H100) — dettagli
  in `capstone-video-keyframes`.
- **Repo pronto per i reviewer**: layout (pipeline/ + scripts/ + tests/ +
  docs/internal/), 39 test pytest (unit + integration, FunctionModel), CI
  verde su 3.12 e 3.14 (nulla può spendere). Evidenze vecchie con path
  assoluti locali: da valutare prima del passaggio a public.
- **Casting**: anchor nonna v2 (`casting/anchor/anchor-open.png`, Sana seed 7);
  frontier reference scartato per «brand infidelity» (~0.60 USD — citabile).
- **Dati**: `data/recipes_100.csv` schema v2 (100 ricette italiane, battute
  incluse).

## Etichette umane (golden set, file di transito)

- 13 dic, seed 9 del 041: immagine VALIDA ma PASS clemente — **giudice PASS,
  umano FAIL** (brief chiedeva «wedge slice on a plate», immagine = torta
  intera con fetta tolta). Prima etichetta umana del golden set.

## Da allineare — FATTO il 17 dic

- [x] `docs/proposal.md`: Kokoro → Chatterbox multilingual (Kokoro resta
  fallback nel codice), TI2V-5B → `Wan2.1-FLF2V-14B-720P` custom container
  (Q&A sancito), «by the chef» → voce fuori campo giovane, mermaid
  first/last frame, costi: numeri clip/voce marcati «da misurare sulle
  nostre run» invece dei riferimenti corso (che erano per modelli diversi).
- [x] `docs/project-rubric.md`: riscritta come copia sincronizzata upstream
  (11 aree Standard × 0–2 = 22, Research max 24, tentativi 7/15/29 gen,
  sharing = blog dettagliato + link social per il 2/2).
- [x] `pipeline/planner.py`: `motion_prompt` descrive ora il percorso
  keyframe (dish first frame → camera pull back → nonna entra e inchina in
  movimento, linguaggio 2D d'autore); docstring con la direzione fissata.
- [x] `casting/anchor/SELECTION.md`: sezione Motion spec riscritta
  (13 dic); `casting/README.md`: nota storica sulla vecchia spec round-1
  (la tabella storica resta com'è).
- [x] `README.md` repo: track Standard dichiarata con pointer reviewer
  (Quickstart, evidenze in `runs/`, rubrica), «chef dancing beside the dish»
  → percorso keyframe, date corrette a attempt 0 (7 gen 2027).

## Prossimi passi (si sbloccano DOPO il Q&A di stasera, col «via»)

1. **Batch 100 record (10 video) con una interruzione → resume** — il
   «Capstone Step» del Modulo 3; il costo per asset accettato viene dal
   `summary.json` stesso schema dell'HW3 (events/metrics/summary della
   mediafactory: marginale c=r×t_gen + fisso F per worker).
2. **Golden set 30 con etichette umane** + accordo giudice-umano (M4).
3. **SLO**: pass/fail su successo, p95 per asset, costo per asset accettato,
   go/no-go (M4).
4. **Passo video**: keyframe Qwen-Edit con DUE reference (utente 9 dic:
   niente servizi locali finché la factory 3090 non è risistemata), clip sulla
   pista verificata; keyframe giudicati PRIMA del clip.
5. ~~Allineare proposal, rubric, motion_prompt, SELECTION~~ — FATTO 17 dic
   (vedi sopra); track Standard dichiarata nel README repo.
6. Sperimenti da citare nel README: anchor sì/no sull'identità; opzioni a
   seed variato vs riscrittura prompt (oggi n=1 ricetta).

## Sfide chiave (bussola per le decisioni)

1. Identità del personaggio alla scala (anchor castato a mano; brand infidelity).
2. Calibrazione del giudice (PASS clemente etichettato FAIL dall'umano).
3. Riproducibilità per-piattaforma (stesso seed su GPU diversa = pixel
   diversi; fallback = eventi tracciati; gambe A/B sulla stessa GPU).
4. Costo per asset ACCETTATO (i tentativi respinti si pagano lo stesso).

## Dove vive cosa

- Cronologia sessioni 2–15 dic (skeleton 041, voice casting, riorganizzazione
  + CI, record completo): `handoff-module2.md` (ARCHIVIO).
- Fatti durevoli: file memoria `capstone-design-feedback`,
  `capstone-video-style-luzzati`, `capstone-video-keyframes`,
  `capstone-voice-speaker-decision`, `capstone-human-labels`,
  `course-nebius-ops`. Hub corso: `dtc-production-ai-agents-course`.

## Transfer dal Modulo 3 + HW3 (19 dic — scritto dalla chat del Modulo 3)

Convenzione hub: il modulo scrive qui i transfer per la chat capstone. HW3 è
COMPLETO tranne il judge v2 sui 200 (in corso): driver idempotente con
interruzione+resume REALE provati, giudice, costi — in
`production-ai-agents-for-media-generation/hw3/` (scripts/ + runs/). È
l'implementazione di riferimento per il Capstone Step (passo 1 qui sotto).

**1. Il Capstone Step ha già un riferimento funzionante.** Il driver HW3
(`hw3/scripts/run.py` + `hw3_common.py`) realizza esattamente il passo 1
(batch con una interruzione → resume): macchina a stati con receipts per Job +
state file JSON → riavvio senza perdite (dimostrato oggi: un crash DOPO il
cancel ha perso un ciclo, non la run; al rerun g1/g2 sono stati registrati e il
resume è partito). Submit con `--dry-run` prima, receipt `*-job.json`, ondate
da 2 slot, `over_limits` che rifiuta NUOVE submission lasciando finire le
attive. La prova di resume è quella della lezione 3.2: ID disegnati DAVVERO dai
timing (`drawn_order_ids`) ∩ snapshot pre-cancel = 0, fingerprint originali
invariati.

**2. Limiti e SLO (3.4 → M4).** Limiti scelti PRIMA del lancio
(budget/deadline/floor) + tassonomia `stop_reason` pronta per il go/no-go M4:
`queue_completed` / `acceptance_rate_below_minimum` / `budget_limit` /
`job_timeout` / `controller_error` / stati platform minuscoli. Claim del
prefisso run con `manifest.json` + `IfNoneMatch="*"` (un solo controller).
Numeri HW3 per calibrare: gruppo 25 immagini ≈ 6,5–8,2 min ≈ 0,25–0,31 USD;
run 200 ≈ 2,37 USD GPU + 0,018 giudice; **il resume costa un startup intero**
(g1-resume: 6,5 min per 4 asset) — sul batch capstone conta nel costo per asset
accettato.

**3. Costo per asset accettato (3.3 → SLO).** Vita COMPLETA di ogni Job
(created→finished) × spot rate, tentativi interrotti inclusi; wall = prima
submission → ultimo esito; fee giudice dai trace receipts. Per i Job cancellati
`finished_at` può mancare: fallback sul timestamp dell'operazione di cancel o
del LastModified dello snapshot (attenzione: `spot_resume.finished_time` fa
`op["description"]` diretto e puù raises KeyError — hw3 usa `finished_time_safe`
in `hw3_common.py` con `.get()`).

**4. Spot rate volatile → budget calcolato LIVE.** H100 spot eu-north1: 0,85
(inizio dic) → **2,276** (19 dic); on-demand stabile 4,50 → sconto ~49%.
Endpoint pubblico unauthenticated
`api.nebius.cloud/billing/v1alpha1/spot-price`; `hw3_common.current_spot_rate`
lo legge all'avvio. I budget vanno calibrati sul rate reale (con allowance
0,404, un budget 0,25 RIFIUTA la submission). Esiste anche il cap:
`--spot-pricing-policy-id` (esclusivo con follows-spot-price/on-demand).
Quota reale del progetto: 8 VM preemptible (non 2 da docs) → 2 Job paralleli
comodi (HW3: peak 2 su 9 Job).

**5. Giudice — tre lezioni durevoli.**
(a) `module2.live_judge()` su Gemma 3 / Token Factory: 400 «Conversation roles
must alternate» — doppio messaggio system (instructions + schema
PromptedOutput). Fix provato: schema server-side via `response_format` +
checklist nel messaggio utente (`hw3/scripts/judge.py::build_judge`, sonda in
`hw3/runs/judge_probe.py`). Se il giudice capstone usa lo stesso costrutto
(instructions + PromptedOutput), fare SUBITO i judge-format tests (le lezioni
ci hanno speso 0,0115 USD).
(b) **Brief = SOLO checklist** (lezione v1→v2 di HW3): passare l'intero prompt
come «Storybook scene: …» fa auditare al giudice anche le prop di scena (k07
RETRY per una coperta a stelle non visibile). Per il dish capstone: brief =
must-show del piatto + must-not-show, MAI il testo del prompt/motion.
(c) Cache verdetti per hash di identità (dati+brief+modello+istruzioni):
re-judge gratis su rerun — utile per i 100 asset. E validare il giudice a vista
prima del golden set: scaricare 1–2 RETRY e guardarle (HW3 k07: la firma
era REALE — il giudice non allucinava).

**6. Prompt dish — lezioni v1→v2 (Sana).** Sana firma sistematicamente gli
angoli (171/190 RETRY di HW3) e mette lettere su libri/blocchi → negativi
anti-firma espliciti IN CODA («Absolutely no text, no letters, no numbers, no
signatures, no watermarks, no artist marks…»), niente prop che invitano
lettering (libri aperti!), eroe enfatizzato («The single hero object, centered
and brightly lit»). Il dish capstone (8 opzioni seed) usa Sana: attesi stessi
artifact, stesse contromisure → first-PASS rate più alto = meno batch per dish
= costo per asset accettato più basso (il retry-loop max-3-batch già previsto
è la rotta rigenerazione).

**7. Interruzione — comportamenti REALI osservati (per il resume dei record).**
Il cancel NON è istantaneo: grace period → g1 ha continuato a disegnare 5→24
durante CANCELLING (log fermi a 24/25: riflesso post-segnale). Upload troncati:
3 PNG (k22–k24) salvate a metà e scartate dai fingerprint a 3 strati → finite
nel resume (k22–k25). Checkpoint a conteggio ≥ soglia ma il listing può
laggare: la soglia è orientativa, la PROVA è il fingerprint. HF_TOKEN via
`--env` sui Job (stampa mascherata): download autenticati = cold start più
corti = meno GPU-tempo (`hw3_common.submit_group` è il riferimento).

**8. Repair triage per il passo video.** Giudice fa la diagnosi, il costo
sceglie la rotta: artefatto localizzato → ritocco scriptato (crop/inpaint —
e il passo video prevedeva già Qwen-Edit: è esattamente la rotta ritocco);
difetto semantico → rigenerazione. Entrambi pagano un re-judge. Keyframe
giudicati PRIMA del clip = il punto dove il ritocco costa un decimo.

**9. Riuso diretto consigliato.** `hw3_common.py` (submit_group mascherato,
current_spot_rate, finished_time_safe), la macchina a stati di `run.py`, il
costrutto judge + cache, summarize con la proof — adattando il worker (dish
Endpoint vs santa-worker Job) e i limiti al passo 1 (100 record). Budget
suggerito per il batch capstone: leggerlo dal rate live, non dall'intuizione.
