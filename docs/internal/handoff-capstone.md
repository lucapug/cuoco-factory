# Handoff — Capstone «Il Cuoco» (stato corrente)

> File di ripresa AUTOREVOLE per il filone capstone, aggiornato al 16 dic 2026.
> La capstone attinge da TUTTI i moduli del corso (M1–M4) e non è inclusa in
> nessuno: ogni insegnamento utile alla capstone confluisce QUI, non negli
> handoff dei moduli. Storia del periodo Module 2 (2–15 dic): archivio in
> `handoff-module2.md`. Modulo 3 / HW3: `handoff-module3.md`.
> Chat in italiano; artefatti pubblici e prompt in inglese.

## Stato adesso (16 dic sera — POST Q&A)

- **Il Q&A è arrivato: i criteri sono pubblicati e chiari** (Standard e
  Research con rubriche proprie, attempt 0 entro 7 gen 2027 — dettagli su
  `projects/README.md` e `ideas.md` upstream, sincronizzati oggi pomeriggio).
  La capstone si può riprendere: la pianificazione si riapre al «via»
  dell'utente (protocollo: recap + proposta con default raccomandati, poi
  stop). **La condizione del vincolo dell'11 dic è arrivata (criteri
  pubblicati); la revoca formale spetta all'utente.**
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

## Da allineare (documenti stanti — DOPO il Q&A)

- `docs/proposal.md`: indica ancora Kokoro per la voce (→ Chatterbox),
  TI2V-5B per il clip (→ pista FLF2V), «by the chef» (→ voce fuori campo giovane).
- `docs/project-rubric.md`: ancora la copia a 8 aree (→ 11 aree, 2 track).
- `pipeline/planner.py` `motion_prompt`: anima ancora «the dish image».
- `casting/anchor/SELECTION.md` + `README.md`: motion spec vecchia
  (giravolte + inchino teatrale).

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
5. Allineare proposal, rubric, motion_prompt, SELECTION (lista sopra).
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
