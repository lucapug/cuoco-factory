# Handoff — Capstone «Il Cuoco» (stato corrente)

> File di ripresa AUTOREVOLE per il filone capstone, aggiornato al 21 dic 2026.
> La capstone attinge da TUTTI i moduli del corso (M1–M4) e non è inclusa in
> nessuno: ogni insegnamento utile alla capstone confluisce QUI, non negli
> handoff dei moduli. Storia del periodo Module 2 (2–15 dic): archivio in
> `handoff-module2.md`. Modulo 3 / HW3: `handoff-module3.md`.
> Chat in italiano; artefatti pubblici e prompt in inglese.

## 21 dic — correzione sui negativi (fonte di verità: la chat del 20 dic)

- **BUG DEL 20 DIC, CORRETTO IL 21**: tutti i render deep e hybrid di tune v3
  e v4 hanno girato CON «photographic» nei negativi (lo dice il manifest di
  ogni giro, campo `negative_prompt`) e SENZA la coda anti-firma v2 — mentre
  al direttore era stato detto il contrario («quella parola esce», «resta
  solo nello storybook»). Causa: tune v3/v4 leggevano i negativi da
  `settings.DISH_NEGATIVE_PROMPT` (ancora quella storybook) invece che dalla
  lista del casting (`BASE_NEGATIVES` in `scripts/style_casting.py`).
- **Cosa implica**: il verdetto «deep» è stato dato su deep COL FRENO. Il
  prefisso di deep chiede «photorealistic material rendering» dentro una
  scena dipinta — cioè l'intento del direttore (piatto fotografico,
  personaggio animato: chat del 20 dic) — ma il negativo lo contrastava, e
  il «deep = tutto resta illustrazione» riferito al direttore era figlio del
  bug. Deep SENZA freno non è mai stato visto: il primo run live del driver
  su 041/053/095 fa da controllo a vista, a fianco dei 12 PNG di v4.
- **Decisione del direttore, 21 dic**: via «photographic» dai negativi, coda
  anti-firma v2 ripristinata — `settings.DISH_NEGATIVE_PROMPT` è ora la lista
  v2 + la regola scattered-food. **Descrizione dello stile approvata** (vale
  per proposal, README e settings): *an illustrated scene with the dish
  rendered in photographic materials*.

## Stato adesso (21 dic sera — TUTTO NON COMMITTATO, albero di lavoro su main = 67ce7f9)

**In una riga**: pipeline allineata alle decisioni del 20 dic, canone bozzato
per 100/100 record, driver batch costruito e provato (offline e live, con
interruzione reale → resume), 99 test verdi. MANCANO: la revisione del
direttore sul canone, il suo verdetto sull'aspetto del deep senza freno, i
test e la prova live dell'ondata voce a gruppi (codice scritto, non provato),
il commit.

### Fatto il 21 dic (file nell'albero di lavoro, vedi `git status`)

- **pipeline/**: `canon.py` NUOVO (colonna `components` D:/G: → prompt e
  brief, file di revisione, apply sul CSV); `batch.py` NUOVO (driver: stadi
  pending→planned→rendered→accepted→voiced | exhausted, ondate piano / render
  / giudici / voce, stato JSON salvato a ogni opzione, CLAIM = un driver per
  run, limiti, `summary.json` con la prova del resume); `planner.py` riscritto
  (`PlannerPlan` = negative_prompt / motion_prompt / caption_en, più
  `make_canon_drafter`, `record_text`, `without_own_ingredients`); `judge.py`
  (brief senza Plating quando ci sono i tiers, `Judgement` con judge_ms /
  cached / tokens / overloads, `ride_out_overloads` anti-529 che logga ogni
  attesa, `VerdictStore`); `recipe_card.py` (`Card.dish_prompt` dal canone,
  `Dish.sha256`/`gen_s`, reviews = `Judgement`); `agent.py` (`generate_dish`
  senza prompt, retry = stessi prompt, giudice a tiers); `trace.py` schema 3
  (canon, garnish_notes, judge_ms, sha256, prezzi); `gpu_tools.py`
  (`refresh_prices()` spot live, costi con `usd_per_hour`); `gpu_utils.py`
  (`spot_rate()` con User-Agent); `media.py` (`file_sha256`, `png_opens`);
  `settings.py` (stile deep + descrizione approvata, negativi v2,
  MAX_DISH_BATCHES, LLM_PRICE_PER_M); `jobs/openweights_tts.py` (modo
  GRUPPO: `lines` → un load del modello per gruppo).
- **scripts/**: `canon.py` NUOVO (draft / check / apply); `batch_100.py` NUOVO
  (`--records`, `--live`, `--resume`, `--interrupt-after`, `--budget-usd`,
  `--deadline-min`, `--min-acceptance`, `--judge-concurrency`, `--no-voice`,
  `--voice-group-size 25`, `--voice-parallel 2`, `--no-upload`);
  `tune_dish_041.py` e `style_casting.py` marcati storici (leggono
  `dish_prompt` dal planner, che non lo scrive più); README aggiornato.
- **data/**: `recipes_100.csv` con la colonna `components` (per ora solo
  041/053/095); `components_review.md` = IL FILE DA REVISIONARE (100/100
  blocchi, `check` dice «ready to apply»).
- **tests/**: 99 verdi — unit (`test_canon`, `test_judge`, `test_prices`) e
  integration (`test_batch.py`: ondate, limiti, giudice morto, verdetto in
  cache, e un processo ucciso con `os._exit` la cui ripresa non ridisegna
  nulla; `fake_ops.py`). `.gitignore` traccia `runs/**/summary.json`.
- **docs**: proposal (stile, colonna, criterio dish-fidelity),
  `pipeline/README.md`, README (diagramma e tabelle; MANCA la sezione Status
  con l'esito del run).

### Run live del 21 dic — `runs/20261221T153616Z-batch` (041 / 053 / 095)

- Gamba 1 con `--interrupt-after 9`: morta con exit 3 dopo 9 render (endpoint
  acceso, opzione 053 s7 su disco non salvata). Ripresa con `--live`: endpoint
  orfano chiuso (109 s non sorvegliati), opzione adottata, 15 render, endpoint
  fermato PRIMA dei giudici. **Prova del resume: 0 ridisegnati, 0
  fingerprint cambiate.**
- **3/3 accettati al primo batch**: 041 e 053 PASS al seed 10, 095 al seed 13
  (in v4 era 1/6). 24 render, 15 verdetti. **Costo 0.41 USD** (GPU 0.40,
  modelli 0.016) = **0.14 USD per asset accettato**; spot letto live a 2.015
  USD/h; wall 23.5 min.
- **Il giudice è il collo, confermato**: Token Factory 529 sulle richieste con
  immagine mentre il probe solo testo rispondeva in 1 s; 19 overload
  attraversati, 1359 s di attesa cumulativa; p50 25.6 s, p95 450 s a verdetto;
  picco 3 giudici in parallelo. Zero GPU in billing durante l'attesa.
- **Deep senza freno** (fogli di confronto in
  `runs/20261221T153616Z-batch/compare-v4/`): il piatto è nettamente più
  fotografico (custard, zucchero, ceci veri) e la cucina resta dipinta —
  l'intento dichiarato. **DA CONFERMARE dall'occhio del direttore.**
- **Calibrazione**: zucchero a velo sparso sul tagliere attorno alla torta →
  finito in `garnish_notes` invece che in must-not-show (in v4 era violazione):
  la regola scattered-food non è applicata in modo stabile → caso per il
  golden set.
- 8 file caricati su `s3://cuoco-factory-bucket/cuoco/runs/20261221T153616Z-batch/`.

### Gotchas del 21 dic (duraturi)

- `--resume DIR` SENZA `--live` è un dry run: ora stampa un WARNING se nello
  stato c'è un endpoint aperto (per errore è costato un minuto di billing).
- L'endpoint pubblico del prezzo spot risponde 403 allo User-Agent di Python:
  serve un header (`gpu_utils.spot_rate`). Il prezzo nello stesso giorno:
  1.90 → 1.935 → 2.015 USD/h.
- pydantic-ai 2.80: `run.usage` è una proprietà, non un metodo.
- Una lettura esterna di `state.json` ha dato un FileNotFoundError transitorio
  (una volta, non riprodotto in 300 letture): se ricorre, rileggere.

### Ondata voce a gruppi — STATO

Codice SCRITTO, NON PROVATO: `pipeline/batch.py` (`voice_wave`, `voice_job`,
`voice_home`, `to_voice`, esito morbido `voice_incomplete`, `VOICE_TRIES`),
`scripts/batch_100.py` (`submit_voices` / `wait_voices` / `fetch_voices` e i
flag), `pipeline/jobs/openweights_tts.py` (modo `lines`). I 99 test verdi NON
coprono la voce: mancano i fake in `tests/integration/fake_ops.py`
(submit / wait / fetch) e i test (gruppi, Job fallito, resume con Job
aperto). Mai provata live.

### Prossimo turno (ordine)

1. **Direttore**: revisione di `data/components_review.md` (28 record senza
   garnish: tutto definiente → il giudice rifiuta se manca uno qualsiasi) →
   `uv run python scripts/canon.py check` → `apply`. E verdetto sull'aspetto
   del deep senza freno (fogli `compare-v4/`).
2. **Voce a gruppi**: fake e test, poi prova live su 041/053/095 (un Job per 3
   battute, circa 0.2 USD).
3. README: sezione Status con l'esito del run. Commit (solo su richiesta
   dell'utente; `runs/20261221T153616Z-batch/` contiene media gitignored più
   `summary.json` e i 3 `trace.json` tracciati).
4. Pilota 10 record → run dei 100 con interruzione → golden set 30 + SLO.

## Decisioni del 21 dic (dal recap di ripresa — via dell'utente)

- **PARALLELISMO A GRUPPI — voce E giudici** (principio richiesto
  esplicitamente dall'utente, 21 dic, perché non andasse perso): le fasi
  costose del batch NON si pensano un record alla volta ma un GRUPPO di record
  per volta. **Giudici in parallelo → risparmio di TEMPO**: la fase è
  I/O-bound, più record giudicati insieme (5–8), ciascuno in ordine di seed
  fino al primo PASS, GPU ferma intanto. **Voce in Job di GRUPPO → risparmio
  di DENARO**: un cold start per gruppo, non per record (0.20 USD a Job freddo
  → 100 record ≈ 20 USD, contro ≈ 1–2 USD a gruppi), come ondata separata
  dopo il dish. **STATO**: giudici paralleli COSTRUITI (`pipeline/batch.py`,
  `judge_wave`); voce a gruppi DECISA MA DA COSTRUIRE — al driver manca lo
  stadio `accepted → voiced`. Lo stesso principio vale per ogni fase futura
  con costo fisso per istanza (keyframe, clip).
- **Prompt del dish dal canone, planner fuori dal dish prompt**: il piano per
  record (negativi, motion, caption) è congelato nello stato prima del render;
  retry = stessi prompt a semi nuovi, il `fix` del giudice va nel trace.
- **Brief senza riga Plating** quando ci sono i tiers (il canone è il contratto
  visivo intero); colonna `components` con voci `D:`/`G:`.
- **Descrizione dello stile** (proposal, README, settings): *an illustrated
  scene with the dish rendered in photographic materials*.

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

## Style casting (20 dic — griglia completa, verdetto direttore pendent)

- **Griglia completa**: 24/24 render + 24/24 verdetti in
  `casting/runs/20261220T125836Z-style/` (manifest.json con prompt, negativi,
  verdetti, problemi; frozen-plan.json). Script: `scripts/style_casting.py`
  (dry-run / --live / --resume, receipts su render+verdetti, frozen plan,
  judge retry esponenziale 529, circuit breaker, endpoint lazy — render
  prima, giudici dopo, endpoint fermato prima della fase giudici).
  `scripts/README.md` aggiornato.
- **Costo reale**: 3 sessioni H100 spot per 2 crash + 1 completa ≈ 0.46 USD
  GPU totale (0.162 l'ultima: 266 s, 9 render); giudici GLM-Flash ≈ centesimi.
- **Tally giudice**: baseline 1/6 PASS, storybook 0/6, photoreal 0/6,
  painterly 0/6. I problemi concentrati su GEOMETRIA del piatto (fetta vs
  torta intera, forma orecchiette, acciuga invisibile, «served hot» senza
  vapore) — indipendenti dallo stile; le descrizioni condivise del casting
  erano volutamente minime: la correzione è nel prompt engineering del batch.
- **Scoperta chiave (isolation working)**: il FOTOREALISMO collassa la
  composizione — 041 torta intera senza pinoli, 053 foglie senza orecchiette,
  095 CIOTTI DI CECI SENZA PASTA. Stessa descrizione che in storybook/
  painterly rende il piatto composto: il crollo è condizionato dallo stile,
  non dalla descrizione. L'ipotesi «più riconoscibile» risulta RIFUTATA sui
  dati: la fotografia cibo di Sana fa il beauty-shot del soggetto dominante e
  perde i componenti → il criterio dish-fidelity diventa più duro, first-PASS
  giù, costo per asset accettato su.
- **Firme**: apparse nonostante la coda anti-firma v2 — storybook 041 s7/s8,
  painterly (firma + monogramma evidenti, la mood da galleria invita alla
  firma), e flag testo/signature su 14/24 item. Conferma HW3: i negativi non
  bastano, il loop 8-opzioni+giudice è la mitigazione strutturale.
- **Interruption/reale**: 2 crash reali gestiti (credenziali scadute utente;
  529 Token Factory ~15 min di flap, anche il probe beccò la finestra sana).
  OpenCode (piano utente) in cassaforte come re-pin del giudice SE la flappi-
  ness persiste al batch: richiesta base URL + chiave .env + modello vision;
  re-judge completo per consistency + judge-format tests (HW3 5a).
- **Verdetto direttore PENDENT**: fogliare i 24 PNG (nomi ricetta-stile-seed).
  Data la scoperta, la raccomandazione dell'ingegnere è di NON virare al
  fotorealismo puro; scelta comunque sua.
- **NUOVA REGOLA DI SERIE (catch del direttore, 20 dic, CODIFICATA)**:
  ingredienti (o cose simili) sul tavolo FUORI dal piatto = sempre vietato —
  istanze documentate: 095 photoreal s7 (ceci sparsi sul tavolo), 095
  painterly s7 (lagane rese letteralmente nastro di raso sul tavolo + semi di
  peperoncino sparsi). Ora in `settings.DISH_NEGATIVE_PROMPT` («scattered
  food on the table, ingredients outside the plate») e nel Must-not-show del
  brief giudice (`pipeline/judge.py`); 40 test verdi. I verdetti del casting
  usavano il brief vecchio: il grid resta valido per lo stile, il brief
  nuovo vale dal tune v3 in poi.
- **DIREZIONE TERZA STRADA (interesse del direttore, 20 dic)**: illustrato
  con resa fotorealistica dei MATERIALI del piatto + **grounding dei
  componenti**: il planner produce il gloss per-ricetta (`components:
  nome+aspetto`, es. lagane = tagliatelle larghe spezzate in pasta corta con
  bordi ondulati), revisione UNA volta dal direttore → colonna `components`
  nel CSV come canone (rule 7: la canone culinaria è autorità dell'utente);
  dish prompt montato PER COMPONENTI (anti-collapse) + brief giudice =
  checklist per componente. Tune v3 proposto: 041/053/095, S3a ibrido
  materiali-foto / S3b più spinto / storybook riferimento, 2 semi = 18
  render ≈ 0.2-0.3 USD — al «via».
- **TUNE V3 ESEGUITO 20 dic pomeriggio** (`scripts/tune_style_v3.py`, run
  `casting/runs/20261220T142719Z-tune-v3/`, 18 render 0.169 USD + giudici in
  resume judge-only zero-GPU; bug mio: append a to_judge mancante nel loop
  render — corretto, e il sistema receipts ha assorbito il crash gratis).
  **Risultati**: (1) LA TERZA STRADA È REALE — 041 s3a_hybrid s7 dimostra
  che scena illustrata + materiali fotorealistici del piatto convivono in
  un'immagine sola (custard vero, bokeh credenza, zucchero matte); (2) il
  GROUNDING HA FIXATO IL COLLAPSE — 095 storybook s8 ha lagane+ceci INSIEME
  nella ciotola (nel casting erano ceci soli), nessuna istanza di cibo
  sparso sul tavolo in 18 immagini (la regola nuova tiene, giudice non la
  ha mai citata); (3) ma **0/18 PASS**: il giudice all-or-nothing su
  must-show è il collo — componenti PICCOLI spariscono (chili «whisper»
  mancante in 4/6 lagane, acciuga invisibile in 5/6 orecchiette), la
  fedeltà di forma resta debole (orecchiette→tortellini/conchiglie,
  lagane→garganelli), e la geometria fetta-vs-torta di 041 ignora
  l'istruzione (torta intera con fetta togliuta = il gap vuoto). Tally:
  s3a 0/6, s3b 0/6, storybook 0/6. Costo oggi totale ≈ 0.63 USD GPU.
  **Decisione al direttore**: (a) brief severo invariato → il loop 8-opzioni
  assorbe, costo per asset accettato onesto ma alto; (b) brief A LIVELLI —
  componenti definienti (forma pasta, ingredienti principali) vs garnish
  (chili, acciuga): RETRY solo sui definienti, garnish = PASS con nota nel
  trace; (c) prominenza nel prompt (chili generoso, acciuga a filanti
  visibili) come scelta canonica. Raccomandazione: (c)+(b) insieme, poi
  tune v4 di conferma.

## Decisioni direttore 20 dic sera + Tune v4 (pronto al «via»)

- **Calibrazione giudice: SOLO opzione (b)** — giudice a DUE LIVELLI, niente
  esaltazione di ingredienti (rifiutata la (c)). CODIFICATO in
  `pipeline/judge.py`: `dish_brief(record, tiers)` e
  `image_judge_for(record, tiers)` con sezioni Defining (RETRY se mancante/
  sbagliato) vs Garnish (PASS con `garnish_notes`, mai RETRY);
  `Review.garnish_notes` nuovo campo (default []). Test aggiornato, 41 verdi.
- **HOT/COLD E FUMO ELIMINATI dal contratto visivo** (rendering del vapore
  spesso deludente, soprattutto nel deep): `{hot}` tolto dal brief standard,
  riga «no steam, vapor or heat cues» nell'istruzione dish_prompt del
  planner. La colonna `hot` del CSV resta come dato.
- **Verdetto di stile in formazione**: storybook ESCE dal confronto; il deep
  è preferibile nel complesso; il hybrid di 095 «non regge il confronto».
- **TUNE V4 ESEGUITO 20 dic sera** (`scripts/tune_style_v4.py`, run
  `casting/runs/20261220T152519Z-tune-v4/`, 12 render 0.168 USD + giudici).
  **Risultati: 2/12 PASS (17%) contro 0/42 dei giri precedenti** — il
  giudice a due livelli + steam fuori + correzione fetta hanno sbloccato il
  first-PASS. Il meccanismo funziona come progettato: 053 s3b_deep s7 PASS
  con 3 garnish_notes (acciuga debole, chili a filamenti, cime poco
  intrecciate — qualità documentata senza costo retry); i RETRY sono tutti
  su definienti con il giudice che SPIEGA il perché (041: torta intera
  integra blocca la vista del custard nel taglio = definiente); le regole
  compongono correttamente (zucchero sul piatto = must-not-show, non
  garnish). **Segnale di calibrazione**: il PASS di 095 s3a s8 è borderline
  (nastri da stoffa, piatto non ciotola, texture secca) — il due livelli
  rischia il clemente dall'altra parte: il discorso golden set M4 con
  l'occhio del direttore resta la chiusura. deep 1/5, hybrid 1/6 (+1
  pending in resume): differenza nel rumore, la decisione di stile resta
  estetica (direttore: deep preferibile, 095 hybrid debole). Giudice = collo
  di velocità confermato coi numeri (render 2 s/uno = 24 s totali; giudici
  ~15-25 s + 529 backoff) → **batch: giudizi PARALLELI (5-8 concorrenti) +
  cache per hash + judge_ms nel trace** (il p95 per asset deve contare la
  latenza giudice, non solo la GPU).
  Griglia: deep vs hybrid × 041/053/095 × semi 7/8, gloss componenti SENZA
  fumo, giudice a due livelli.
  **VERDETTO STILE 20 dic sera: DEEP**, col giudice a due livelli. 095
  resta il piatto più difficile da rendere anche in v4 (1/6 deep, 1/6
  hybrid — la pari: la scelta è estetica del direttore, che preferisce il
  deep). Tune v4 completo 12/12 verdetti (pending risolto dal resume).

## Ordine del giorno del 20 dic (stato al 21 dic sera: vedi «Stato adesso»)

Lo stile è deciso (deep), il giudice è a due livelli, il grounding dei
componenti è provato. L'ordine del giorno del batch 100, in sequenza:

1. **Canone componenti nel CSV**: `PlannerPlan.components` (gloss
   nome+aspetto per ricetta) + colonna `components` in `recipes_100.csv` —
   il planner scrive il draft, l'utente lo revisiona UNA volta (regola 7),
   i TIERS (definienti/garnish) viaggiano col canone. Il gloss delle 3
   ricette di tune è già in `scripts/tune_style_v4.py::COMPONENTS/TIERS`
   come esempio di forma.
2. **Driver batch** (state machine HW3 a livello record, receipts,
   ondate, `--dry-run`): dish su Endpoint col prompt deep + negativi v2 +
   grounding, giudice a due livelli IN PARALLELO (5-8 concorrenti) con
   cache per hash, `judge_ms` nel trace.
3. **Interruzione → resume documentata** sulla run reale (criterio
   Reliability) + summary.json schema HW3 (costo per asset accettato,
   resume = startup intero).
4. **Golden set 30 + accordo giudice-umano + SLO** (M4) — qui si chiude la
   calibrazione (il PASS borderline di 095 s3a s8 in v4 è il caso da
   etichettare).
5. LinkedIn post periodici (#prodmediagenzoomcamp) + blog post finale
   (criterio Sharing: 2 punti = blog dettagliato + link social).

I PNG dei giri di casting/tune del 20 dic restano LOCALI (gitignore: sono
media; i manifests sono tracciati). Costo totale della giornata ≈ 0.97 USD
GPU, 54 render giudicati, 2 crash reali assorbiti dal sistema receipts.
  **CANONE APPROVATO 20 dic sera con CORREZIONE 1**: la fetta singola NON è
  essenziale per 041 — scende in garnish («whole tart with a slice cut from
  it is equally acceptable»); il chili resta garnish per richiesta esplicita
  del direttore (preoccupazione di rendering). 041 defining = frolla+custard
  nel taglio, pinoli; 053 e 095 come proposto.

## Decisioni pre-via (20 dic)

- **Default di design approvato**: dish su Endpoint, state machine HW3 al
  livello record (receipt completa = skip); l'agente PydanticAI resta
  l'orchestratore per-record.
- **RITOCCO: bando SCOPIFICATO** (utente 20 dic, chiarimento): il bando vale
  per le IMMAGINI DISH del batch (rotte: contratto prompt + rigenerazione +
  giudice). Per i KEYFRAME VIDEO il fotoritocco per eliminare firme è
  AMMESSO — il repair triage del transfer 8 vale lì.
- **Post-training e keyframe** (risposta all'utente 20 dic): un adapter
  anti-firme su Sana NON tocca Qwen-Edit (modello diverso); il beneficio
  trasferisce solo VIA INPUT — dish pulito in ingresso = meno artifact
  copiati nel keyframe. Il resto del keyframe si copre col proprio
  contratto negativo + ritocco (ora ammesso).
- **QUESTIONE STILE APERTA** (utente 20 dic): piatti FOTOREALISTICI
  (riconoscibilità ≫) su tavolo + credenza, col personaggio che resta
  storybook — brand «cucina vera presentata da un cast illustrato».
  Conseguenze mappate: negativi globali dish («photographic» da TOGLIERE),
  linguaggio motion_prompt, keyframe/clip = mixed media (dispositivo di
  cornice/vignetta da valutare per rendere il mix intenzionale; morph FLF2V
  da pilota su 1 record), continuità di set = template fotografico fisso
  (Sana non accetta reference immagini), documenti da riaggiornare se
  sceglie fotorealismo. Proposta: STYLE CASTING (mini design loop, 2–3
  stili × 2–3 piatti, centesimi di USD) prima del batch, poi brief
  congelato.
- **Post-training anti-firme** (domanda utente 20 dic): famiglia esistente
  (Diffusion-DPO con coppie sintetiche timbrate, DDPO/AlignProp con
  reward-detectore, ESD, LoRA positivo-only — `train_sana_lora.py` in
  diffusers, supporto ufficiale Sana). Su Nebius = training in GPU Job +
  Endpoint custom container (pista sancita). DECISO: NON bloccante per il
  batch 100 — prima le leve a costo zero (negativi v2 + brief-checklist),
  misura first-PASS su gruppo pilota, esperimento eventuale DOPO (citabile
  nel README o guscio Research). Rischi: drift stile vs brand, pin
  adapter, container serving extra.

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
**AGGIORNAMENTO 20 dic: il ritocco è BANNATO nel capstone (utente) —
rotte ammesse: contratto nel prompt + rigenerazione + giudice; Qwen-Edit
sui keyframe resta generazione (due reference), non riparo.**

**9. Riuso diretto consigliato.** `hw3_common.py` (submit_group mascherato,
current_spot_rate, finished_time_safe), la macchina a stati di `run.py`, il
costrutto judge + cache, summarize con la proof — adattando il worker (dish
Endpoint vs santa-worker Job) e i limiti al passo 1 (100 record). Budget
suggerito per il batch capstone: leggerlo dal rate live, non dall'intuizione.

**Aggiornamento 22 dic: revisione del canone in italiano.** Il direttore
revisiona il canone leggendo e scrivendo in italiano: mirror di lavoro in
`data/components_review_it.md` (100 blocchi, i 28 senza garnish marcati
`⚠ NESSUNA GARNISH`, vocabolario italiano standard). L'operativo
`data/components_review.md` resta intoccato finché la revisione non chiude:
a quel punto le decisioni tornano in inglese (solo le righe D:/G:, che
entrano verbatim nel prompt e nel brief del giudice), poi `canon.py check`
e `apply` sul via. Regola di formulazione: nome specifico della pasta solo
come etichetta per il giudice, la descrizione visiva fa il lavoro per il
generatore (nomi regionali = token deboli; falso amico maccheroni/macaroni).

**22 dic, proseguo: provenienza del testo del canone.** La formulazione
italiana del mirror è passata per una revisione sistematica del vocabolario
(segnalazione del direttore: «orecchiello», «girotondo», «vescicata»,
«puntinata», «una sparsa», «trascinati» ecc. non erano italiano standard;
39 sostituzioni applicate, struttura riverificata invariata: 100 blocchi,
stessi D:/G:, 28 marker). Catena di provenienza documentata: bozza planner
(21 dic, inglese) → mirror italiano (ZCode) → completamento dei garnish con
modello di frontiera esterno (scelta del direttore: riceve il mirror
italiano PER INTERO, struttura intatta; aggiunge solo i garnish mancanti,
sulle righe D:/G: esistenti si limita a PROPORRE in sezione finale, la
decisione è del direttore; mandato scritto nell'header del mirror;
l'estratto `components_review_it_28.md` è stato ritirato) → revisione
umana finale del direttore → revisione e riporto in inglese di ZCode →
`canon.py check` e `apply` sul via.

**22 dic, sera: garnish applicati e scrematura delle proposte.** Il modello
esterno ha restituito `components_review_it_completato.md` (+1 riga G per
ciascuno dei 28 blocchi, nessuna riga esistente toccata, intestazioni e
fatti `>` intatti — verificato) e `proposte_revisione_DG.md` (~60 proposte
non banali, il resto era «confermare»). Direttore: completamenti approvati
in blocco, scrematura delle proposte delegata a ZCode (criterio: solo ciò
che aiuta la generazione del media, non variazioni soggettive). Applicato
sul mirror: 28 righe G, marker `⚠` rimossi (nessun blocco è più senza
garnish), e 6 proposte accettate — 010 polpa delle vongole in vista;
013 glassa ridondante (ripeteva la salsa definente) sostituita da
basilico; 027 osso della costina sulla cotoletta milanese; 036 scelta del
caramello (l'«o» in riga rompe il controllo del giudice); 073 gubana =
pasta dolce lievitata, non sfoglia (errore di traduzione ZCode corretto);
082 tolto «opaco», in contrasto con la velatura d'olio approvata. Tutto il
resto rifiutato: no-op già soddisfatte, condizionali su record che non
specifica, soggettive, o contrarie al record (es. 090 porceddu in piedi È
la piattatura del record; 095 il confronto con le tagliatelle aiuta il
token debole; 056 le fossette sarebbero sbagliate per la barese).
Da ridiscutere in revisione finale: 021 e 072 garnish quasi-duplicati di
righe D:; 008 e 077 garnish tradizionali non nel record; 045 rischio
D «cuore di ragù» vs G «intera e intatta». I due file ChatGPT restano in
data/ come traccia della catena di provenienza.

**22 dic, sera II: decisioni del direttore su 045/021/072.** 045: G ora
«l'arancina unica, aperta a metà nel piatto» (risolve il contrasto col
cuore di ragù definente; nota per il direttore: un'arancina disegnata
intera fallirebbe comunque la D «cuore di ragù» — se si vuole tolleranza
anche sulla versione intera, l'apertura dovrebbe salire a D). 021: G ora
«gocce di formaggio fuso che colano nel piatto» (via il quasi-duplicato
della superficie già ambrata). 072: correzione tecnica del direttore — la
paprika è una polvere, non una patina lucida: D ora «una polvere rossa di
paprika sulla superficie della salsa»; la G duplicata (spolverata di
paprika) tolta, quindi 072 torna blocco senza G (3 D: il giudice è severo
sulla paprika per scelta del direttore). Approvati anche parmigiano sulla
stracciatella (008) e rosmarino sugli arrosticini (077).

**22 dic, sera III: 045 promossa a D, 095 riscritta.** 045 arancina: tolta
la contraddizione «intatta su un piattino» dalla riga di lettura del record
(override del direttore annotato nella riga stessa, per provenienza) e
«aperta a metà nel piatto» promossa da G: a D: — il blocco ora è 4 D senza
G (aperta a metà e cuore di ragù sono definenti e coerenti fra loro).
072 confermata dal direttore. 095 lagane e ceci: il direttore non ha mai
visto bene la formulazione (problema radice: comprensione di «lagane» dal
generatore); riscritta su proposta ChatGPT con immagine di riferimento
verificata da ZCode (copia in data/, poi RIMOSSA dal repo su segnala-
zione del direttore per igiene di licenza MIT: il riferimento vive fuori
dal repo, in ~/coding/cuoco-factory-refs/lagane-e-ceci-chatgpt-reference.png —
originale dell'utente in ~/Downloads).
Nuova struttura 3 D + 2 G: nastri larghi/piatti/spessi tagliati a mano,
bordi irregolari e ondulati; spezzati corti e irregolari, ogni pezzo piatto
e aperto, ben più largo di uno spaghetto; ceci interi con buccia; G tocco
misurato di peperoncino; G sovrapposizione naturale dei nastri con ceci in
cima. Adattamenti ZCode alla proposta (vincoli del parser): la D di
ChatGPT (~50 parole) spezzata in due righe; «not rolled or curled»
riformulato in positivo («flat and open») — le negazioni sono rifiutate da
parse_components. Nota per la revisione finale: nell'immagine ChatGPT ci
sono peperoncini interi secchi accanto alla ciotola, non richiesti dal
canone — decidere se volerli come G.

**22 dic, notte: canone passato in inglese, check verde.** Il mirror
italiano è stato riportato in `data/components_review.md`: le righe mai
toccate sono tornate identiche all'inglese precedente (zero ritraduzione),
mentre 13 righe sono state modificate (8 sostituzioni in posto + il blocco
095 riscritto in 5 righe) e 27 righe G sono state aggiunte (i completamenti
del modello esterno, meno la paprika del 072 rimossa dal direttore). Aggiornate
anche le note di contesto `>` del 045 (override del direttore) e della 095
(riscrittura con immagine di riferimento). Validazioni: conteggi identici al
mirror, niente duplicati, nessuna riga oltre le 20 parole, tutte affermative;
`canon.py check` = 100/100 blocchi, ready to `apply`. Il vecchio inglese è
salvo in `data/components_review.pre-inglese.bak.md` (file non tracciato da
git). PROSSIMO PASSO: `canon.py apply` sul via del direttore — scrive la
colonna `components` di `data/recipes_100.csv`; poi la run dei 100 è
sbloccata lato canone (restano la voce a gruppi da provare e la decisione
sul must-not-show del zucchero a velo).

**22 dic, notte II: canone APPLICATO.** `canon.py apply` sul via del
direttore: colonna `components` scritta per 100/100 record di
`data/recipes_100.csv`. Verificato a campione: 045 con l'arancina aperta a
metà come D:, 072 con la polvere di paprika, 095 con le lagane descritte
dalla forma, nessuna negazione nella colonna. Rimosso il backup
`components_review.pre-inglese.bak.md` (annunciato); il mirror italiano e
i due file ChatGPT restano in data/ come traccia di revisione. IL CANONE È
CHIUSO: la run dei 100 è sbloccata lato canone. Restano prima della run:
(1) voce a gruppi da provare (driver, script e Job scritti, 99 test non la
coprono), (2) decisione sul must-not-show del zucchero a velo nel brief
del giudice, (3) README sezione Status, (4) commit — non fatto, su
richiesta del direttore.

**22 dic, notte III: albero consegnato — 6 commit, pushati su origin/main.**
Suite 99/99 (un test aggiornato per premissa superata, non per bug: la
colonna components non è più «3 approvate, 97 in attesa» ma «100
revisionate e applicate» — test rinominato
test_the_records_file_carries_a_reviewed_canon_for_every_record). Commit:
587f989 canon core+wiring (planner/agent/card/trace, csv), 4f15d1b
provenienza revisione (mirror italiano + due file ChatGPT), c2d93e5 judge
overload+prices live, 9af5b78 batch+resume+evidenze (summary.json e 3
trace.json — i media restano locali per policy .gitignore), dfb0e52 voce a
gruppi (scritta, NON provata), 4c05ecd docs. Push 67ce7f9..4c05ecd.
Prossimo candidato deciso col direttore: eventuale test live della 095
riscritta sul driver reale — `uv run python scripts/batch_100.py --records
095 --live --budget-usd 1` (una riga, centesimi, stesso percorso provato
ieri) — in attesa di via.

**22 dic, notte IV: must-not-show rafforzato (segnale golden set, approvato
dal direttore).** Il brief del giudice già vietava gli ingredienti sparsi
fuori dal piatto, ma il giudice incanalava l'osservazione nelle
garnish_notes quando l'ingrediente era anche un garnish del canone (lo
zucchero a velo della 041). Fix in pipeline/judge.py, solo brief: la riga
garnish ora dice «Garnish sits on the dish; anything scattered around or
beside it is a Must-not-show violation, not a garnish note», e must_not
nomina gli ingredienti-trappola (flour, icing sugar, chili flakes) e le
superfici (table, board, cloth). 99/99 verdi, commit e push. La run 095 in
corsa usa il brief precedente (già caricato): la regola varrà dalla run
successiva. Nota: dopo il re-login Nebius (profilo serverless scaduto,
pattern noto) la run 095 è ripartita — endpoint in avvio, esito in arrivo.

**22 dic, primo pomeriggio: VOCE A GRUPPI PROVATA LIVE + sonda fotoreal.**
Secondo bug voce trovato e fixato (stessa famiglia: `(out / "latency.json")`
con nome nudo nel template — il Job moriva DOPO aver sintetizzato e scritto
il WAV; audio perso nel fallimento). Fix + test esteso (niente nomi nudi nel
composito), 100/100, pushati. **PROVA: run fotoreal
`runs/20261222T114930Z-batch` — dish 095 accettata al primo batch (seed 7)
e voice Job COMPLETED (5.1 min, 0.168 USD, voice.wav 2.5 s / 24 kHz);
voiced 1/1; 0.3156 USD totali, 11.5 min, giudice 1 chiamata zero 529.**
La voce a gruppi è ora provata end-to-end. Il giudice ha APPLICATO la
regola erbe nuova («No unbriefed herb sprigs...» nel verdetto) e la regola
scattered. SULLO STILE FOTOREAL (verdetto direttore pendente): il MONDO è
fotografico (cucina, tavolo, luce, bokeh ✓), il MATERIALE del cibo resta
semi-ceroso (soffitto Sana 1600M), e il chili è reso come strano rametto
con bacche rosse — il giudice l'ha letto come «restrained cluster of red
chilies» e accettato (generoso: possibile affinamento del brief chili).
Confronti: deep seed 7 (mattina) in runs/20261222T111846Z-batch, fotoreal
seed 7 in runs/20261222T114930Z-batch, riferimento ChatGPT fuori repo
(cuoco-factory-refs). Decisione aperta: (A) accettare / (B) sonda
guidance 6 / steps 30 prima della run dei 100. Anche deciso oggi
(architettura video): SPRITE LAYER per la nonna — Wan genera solo la scena,
nonna = sprite castato su layer sovrapposto, movimenti a pose alla Luzzati
(memoria capstone-video-keyframes).

**22 dic, chiusura di sessione — il direttore apre lo studio del MODULO 4**
(in una nuova chat, con richiamo a handoff-module3 per il lato corso).
**Decisione in sospeso che ne nasce**: quanto del M4 trasferire al capstone.
Sbirciata ZCode su `04-evaluation-observability-production/` (repo corso):
4 lezioni TUTTE in forma di stub (23-31 righe; README: «Lessons may still
change before the module starts»):
- **4.1 Evaluating media quality** = golden set + etichette umane + baseline
  del giudice → È un requisito esplicito della rubrica capstone («Evaluate
  quality against human-labelled examples...») — trasferimento quasi totale,
  e la coda capstone lo prevedeva già (golden set 30 + SLO).
- **4.2 Fine-Tuning for Consistent Style** (opzionale, la più costosa:
  LoRA su Jobs, golden set base vs tuned, REGRESSION GATE su
  stile/adesione/costo) → la lezione che il direttore ricordava come
  «style-transfer»: È l'esperimento post-batch già pianificato nel design
  (item 7: LoRA positivo-only anti-firme con `train_sana_lora.py`,
  «dopo il batch, citabile nel README o guscio Research»). Il regression
  gate del corso si innesta perfetto sul verdetto stile aperto (deep vs
  fotoreal vs tuned).
- 4.3 Tracing MLflow → il capstone ha trace proprio (schema 3): decidere
  se MLflow aggiunge o duplica.
- 4.4 Production readiness (SLO + go/no-go) → già in coda capstone.
**STATO DI CORSA ALLA CHIUSURA** (tutto committato e pushato):
- canone: chiuso, applicato 100/100 (viaggio completo: planner → mirror
  italiano → modello esterno → direttore → inglese → check → apply);
- run live: 095 deep accettata (seed 7), 095 fotoreal accettata (seed 7) +
  **voce a gruppi PROVATA END-TO-END** (Job completato, wav 2.5 s) dopo
  due bug di template trovati live e fixati con test di regressione;
- stile: pivot fotoreal-everything in settings (STYLE_PREFIX nuovo),
  giudice irrobustito (scattered-outside + erbe-solo-se-nel-brief);
  VERDETTO DIRETTORE PENDENTE: accettare il fotoreal così, o sonda
  guidance 6 / steps 30 prima della run dei 100;
- video: architettura SPRITE LAYER decisa (Wan scena sola, nonna sprite
  con alpha su layer, movimenti a pose alla Luzzati); bivio modello aperto:
  (A) FLF2V custom endpoint vs (B) I2V gestito con pilot su 1 record
  (consiglio) vs (C) Ken Burns fallback; rubrica video = binaria 0/1/2,
  lo sprite non tocca punti se documentato;
- niente risorse vive: endpoint chiusi dai driver, Jobs voce completati,
  Jobs falliti terminati.
**CODA AL RITORNO**: (1) verdetto stile → run dei 100; (2) pilot video B
o chiusura su A; (3) studio M4 (nuova chat) → decisione di trasferimento
(con la mappa qui sopra); (4) golden set + SLO (rubrica); (5) commit dei
media eletti, LinkedIn + blog post.

**22 dic, addendum: analisi di COPERTURA CODICE del M4** (richiesta del
direttore per studiare senza aspettare i markdown). Fonte:
`examples/mediafactory/` nel repo corso — l'implementazione di riferimento
dichiara esplicitamente i punti M4 (README: «finetune.py (M4.2)», layout
run «M4 Ready», checks deterministici a costo zero).
- **4.2 LoRA stile — COPERTURA ALTA (studiable subito)**:
  `workflows/finetune.py` (294 righe: prepare_dataset con dedupe SHA-256,
  caption via judge/VLM con flag di leak del trigger, contact_sheet +
  manifest; ticketed Job con timeout), `config/lora_config.yaml` completo
  (AI-Toolkit compatible; **base_model = Sana_1600M_1024px_diffusers,
  revision ac0da2ff — LO STESSO modello del capstone, stessa revision**),
  SPEC §8.4 normativa (3 fasi), integrazione app: style preset con
  `lora {uri, sha256, scale, trigger}`, spec_hash include il sha del LoRA,
  batch grouping per `(role, model, revision, lora_sha256)`. Manca il
  codice del confronto base-vs-tuned (la parte «regression gate» resta
  metodologia dallo stub).
- **4.1 golden set — COPERTURA PARZIALE**: rubric.yaml per applicazione +
  worker/checks.py (check deterministici $0: PNG/MP3/MP4 + Whisper ASR
  opzionale) + giudice M2; MANCA il codice golden set (label umane,
  confronto giudice-vs-umano, baseline) — ma è anche il pezzo che il
  capstone costruisce su misura (golden set 30 proprio).
- **4.3 MLflow — ZERO codice mlflow nell'esempio**: ciò che c'è è il
  CONTRATTO della tracciatura (§7.3 run folder: events.jsonl, metrics.json,
  summary.json con latency per ruolo {p50,p95,count}, dead_letter.jsonl) +
  cost.py + tickets.py. L'export MLflow è SDK boilerplate dai docs.
- **4.4 production readiness — COPERTURA BUONA**: summary.json «aligns
  with M3 HW3 & M4.4 SLO check» (pass rate, p50/p95, costi, kill/resume
  proof), due-level budget in batch.py, circuit breaker, recovery.
**Conclusione per lo studio**: LEGGERE PRIMA `examples/mediafactory/SPEC.md`
(§7 Contracts, §8.3 cost/budget, §8.4 fine-tune) — sostituisce gran parte
della prosa mancante; poi finetune.py + lora_config (4.2 è esercitabile
SUBITO sui render del capstone: stesso modello, stessa revision); 4.1 si
costruisce sui propri dati (metodologia mezza pagina); 4.3 = contratto qui
+ quickstart MLflow esterno.

**22 dic, correzione all'analisi M4 (catch del direttore)**: esiste ANCHE
`04-evaluation-observability-production/code/` su upstream/main — assente
nel clone locale (indietro con upstream; fetch già fatto). La cartella si
dichiara «Code for lessons 4.3 and 4.4» ed è COMPLETA:
- **4.3**: markdown vero (10.8 KB) + trace_run.py (run → MLflow, una trace
  per immagine, verdetto come feedback, idempotente) + trace_metrics.py
  (3 numeri cross-check col summary) + nb-tracing-mlflow.ipynb + MLflow
  Devlab su CPU (mlflow_devlab.sh: check/secret/up/status/ui/stop/down,
  ~8 min, token in ~/.config/media-course/mlflow.env) + fixture
  `data/m3-fake/` (una run M3 finti con reviews per hash).
- **4.4**: markdown vero (8.4 KB) + slo.py --check (exit 1 su fallimento)
  + slo.yaml (3 target con `why`: success_rate ≥0.90, p95 ≤60 s, costo
  ≤0.012 USD/asset) + readiness.md (tabella go/no-go a 5 righe:
  interruption recovery, safety, permissions/overspend, licenze modelli,
  marcatura AI-content EU AI Act Art. 50 + judge trust) + scan_secrets.py
  + prices.yaml + examples/m3-reference-run (esempio svolto).
- **4.1**: md stub (1 KB) MA con obiettivo e criterio di completamento
  («evals.json» con il tasso di accordo giudice/umano) + judge_live.py
  (7 KB: giudica live le immagini di una run M3 con tracing MLflow,
  gemma-3-27b, salva le reviews dove trace_run le raccoglie) + module3.py
  (lettore della run di riferimento). MANCA: il builder del golden set e
  il calcolo dell'accordo — si costruiscono (mezza pagina) sulle reviews
  per hash della fixture.
- **4.2**: UNICO buco vero — md stub (obiettivo: LoRA da recipe preparata
  + gate pass/fail su stile/adesione/costo) e NESSUN codice nel modulo.
  Il materiale migliore resta il workflow unificato di mediafactory
  (SPEC §8.4, finetune.py + lora_config.yaml) che dichiara di UNIFICARE i
  «four Lesson 4.2 scripts» (prepare_dataset.py, lora_config.yaml,
  train_lora_job.sh, finetune_tool.py) — script che su upstream M4 non
  sono presenti. Config già sul Sana del capstone, stessa revision.
Study order consigliata aggiornata: (1) 4.3 e 4.4 dai markdown + code
(sono completi, notebook inclusi, CPU-only); (2) 4.1 = stub + judge_live +
fixture, costruisci evals.json sulle reviews per hash; (3) 4.2 = mediafactory
finetune + AI Toolkit docs; gli obiettivi «You're done when» degli stub sono
i criteri di uscita di ogni lezione. Per studiare in locale: clone dietro
upstream — `git fetch upstream` già fatto; valutare merge di upstream/main
(verosimilmente pulito) o lettura via `git show upstream/main:<path>`.

**22 dic, sera: sonda parametri ESEGUITA — esito: i parametri NON muovono il
soffitto di materiale.** Run `runs/20261222T141101Z-batch` (095, fotoreal,
guidance 6 / steps 30, stessi seed 7-14, --no-voice): accettata al primo
batch (seed 7) ma con **7 chiamate giudice** (6 RETRY — contro 1 della
gamba 4.5/20 di mattina); 0.173 USD, 9.3 min. Confronto per-seed con la
gamba 4.5/20: atmosfera più cinematografica e forma lagane leggermente
meglio leggibile, ma il MATERIALE del cibo è identico (nastri ceralatici,
ceci cerei, chili stilizzato) — il soffitto È del modello (Sana 1600M),
non dei parametri di campionamento. Leve rimaste: aggettivi di materiale
nel canone per-record (es. «matte, flour-dusted» sulla pasta — piccolo
giro mirror), sperimento LoRA post-M4.2, cambio di classe di modello.
Per la run dei 100: tenere i pin 4.5/20 (metà tempo di campionamento,
giudice più Economico) è la raccomandazione ingegnere, salvo preferenza
estetica del direttore per l'atmosfera g6. Flag --steps/--guidance
aggiunti al driver per sonde future (override solo nuova run).

**22 dic, sera II: sonda STORYBOOK — VERDETTO DIRETTORE: RIFIUTATA A VISTA,
fotorealismo CONFERMATO.** Run `runs/20261222T142818Z-batch` (095, prefix
storybook verbatim del casting + canone di oggi, pin 4.5/20): 8 render,
poi il giudice è andato in loop su un NameError latente — il driver non
importava `log` da pipeline.batch e la callback anti-529 di
ride_out_overloads è l'UNICO posto che la chiama: mai fired finora (zero
overload in tutte le run di oggi) e il flapping del pomeriggio l'ha
esposta. FIX: `log` importato + test di regressione (il modulo driver
deve risolvere il suo helper di log). Run fermata a mano; nessun endpoint
orfano (il disegno render/giudici disaccoppiato ha funzionato: endpoint
già chiuso, zero GPU in billing). Il direttore ha GIUDICATO A VISTA i PNG
storybook e ha sepolto lo stile: seed 7 = illustrazione piatta coerente ma
composizione più vuota (un ceccio solo, chili quasi invisibile) e — prova
visiva decisiva — una FIRMA d'artista nell'angolo in basso a destra, il
comportamento che la coda anti-firma combatte e che il mood «da galleria»
invita (già documentato nel casting). Il fotorealismo resta lo stile:
«il riconoscimento viene dalla forma (canone), il fotoreal la rende
meglio». **RUN DEI 100 PRONTA**: pin confermati = fotoreal 4.5/20 (consiglio
ingegnere: giudice 1 chiamata vs 7 della gamba g6), via al direttore.

**22 dic, sera III: pilota video — 3 tentativi, coda di 3 bug diversi, sessione
fermata dal direttore (studio fatto, niente rilanci oggi).** I tentativi sono
una catena didattica: (1) export su `pilot.mp4.tmp` → imageio non ha backend
senza estensione mp4; (2) export su `.tmp.mp4` → il muxer mp4 ha bisogno di
file SEEKABILE: il mount S3 del bucket fallisce a trailer write (EINVAL);
(3) export su disco locale del contenitore + `shutil.copy` sul mount →
il mount RIFIUTA il chmod di copy dopo che i dati erano scritti
(PermissionError a copymode). FIX PRONTO NON LANCIATO: `shutil.copyfile`
(copia il contenuto, niente permessi). IL SAMPLING È PROVATO 3 VOLTE SU 3:
81 frame a 832×480 in ~77 s su H100 spot; pesi Wan2.2-I2V-A14B ~9 min di
download per Job (l'argomento ammortamento per un endpoint persistente);
model load ~538 s. Costo debug ≈ 1.2-1.5 USD. DOMANI: un solo comando
(`scripts/video_pilot.py`) col fix in, poi il clip si guarda — atterraggio
camera per lo sprite = la misura del bivio A/B. Il ramo personal del repo
corso è allineato a upstream (M4 in locale, uv.lock rigenerato post-merge).

**22 dic, CHIUSURA DEFINITIVA di sessione** (contesto chat al 50% — domani
si riparte da una CHAT FRESCA su questo handoff; leggere da § «Stato adesso»
più i blocchi datati 22 dic).

**VERDETTO CLIP PILOTA (direttore, dopo visione di pilot.mp4)**: centratura
del piatto e fluidità dello zoom-out BUONE; ma entro i ~5 s la camera
atterra a INQUADRATURA MEDIA — non c'è campo largo sufficiente per la nonna
a FIGURA INTERA a sinistra. Bivio di framing aperto (decisione domani):
- (i) **MEZZO BUSTO** (consiglio ingegnere): la nonna entra a busto dal
  bordo sinistro sul fondo sfocato della cucina — funziona con l'atterraggio
  ATTUALE, il volto Luzzati legge meglio, grammatica da reaction shot, pose
  facili. Prototipo da costruire: cutout alpha dell'anchor
  (casting/anchor/anchor-open.png) + overlay ffmpeg sul frame finale di
  `runs/video-pilot-095/095/media/pilot.mp4`.
- (ii) **SONDA CROP STRETTO**: primo frame ritagliato al centro (55-60%
  del piatto) → il medesimo zoom-out percorre più strada → atterraggio più
  largo; una generazione (~0.4 USD, `--style-prefix` non serve, serve solo
  il crop nel request del pilota). Se atterra largo: figura intera
  fattibile SENZA FLF.
- (iii) **FLF pinnato** su keyframe largo composito: in cassaforte (Q&A
  sancito), solo se (i) e (ii) non soddisfano.
Nota: lo sprite layer rende il bivio NON distruttivo — busto oggi, figura
intera domani via Qwen-Edit dell'anchor + ricomposizione.

**AL RITORNO — CODA (in ordine)**:
1. Verdetto framing video (i / ii / iii sopra) → prototipo busto o sonda
   crop;
2. «via» alla RUN DEI 100: `uv run python -u scripts/batch_100.py --live` —
   pin CONFIRMATI fotoreal 4.5/20 (già in settings; sonde g6/s30 e
   storybook rifiutate — vedi blocchi 22 dic), stima 10-20 USD,
   resume/receipts/voce a gruppi PROVATI;
3. In parallelo alla run: label del golden set (iniziato: seed 9 del 041)
   + SLO/readiness/licences dai TEMPLATE depositati in
   `04-evaluation-observability-production/code/` (clone corso ALLINEATO a
   upstream, ramo personal, uv.lock rigenerato);
4. CONGELATI fino a M4 completo (lezioni stub, materiale in arrivo
   dall'istruttore): 4.1 baseline formale del golden set, 4.2 LoRA+gate,
   4.3 MLflow, 4.4 go/no-go narrato — la mappa di trasferimento è nella §
   «chiusura di sessione».
Risorse vive: NESSUNA (endpoint chiusi, Jobs terminati, watchdog fermati).
Clip pilota: `runs/video-pilot-095/095/media/pilot.mp4` (locale + bucket).
