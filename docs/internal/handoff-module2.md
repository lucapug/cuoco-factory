# Handoff — periodo Module 2 (2–15 dic 2026) — ARCHIVIO delle sessioni

> ARCHIVIO cronologico del periodo Module 2: studio delle lezioni, HW2 e le
> prime fasi capstone (skeleton 041, casting voce/piatto, riorganizzazione del
> repo). Lo STATO CORRENTE della capstone è in `docs/internal/handoff-capstone.md`;
> per il Modulo 3 (lezioni + HW3) vedere `docs/internal/handoff-module3.md`.
> Utente: Luca — corso DataTalksClub "Production AI Agents for Generative
> Media", capstone privato in parallelo. Chat in italiano, artefatti pubblici
> e prompt in inglese.

## Stato corrente della capstone — spostato

Lo stato autorevole della capstone vive in `docs/internal/handoff-capstone.md`
(16 dic: la capstone attinge da TUTTI i moduli e non è inclusa in nessuno —
il suo stato non sta più in questo file, che resta cronologia del periodo
Module 2). Blocco «prossima sessione» qui sotto congelato al 13 dic per
riferimento storico.

## PROSSIMA SESSIONE — capstone fermo fino al Live Q&A di mercoledì 16 dic (17:00 CET) [STORICO]

**Stato al 13 dic sera** (dettagli in «Sessione 13 dic»): il record 041 è
CHIUSO e confermato dall'utente (piatto seed 9, voce in-loop, caption);
l'allineamento M1-M2 è chiuso dall'11 dic (piano eseguito: dish a opzioni a
seed variato, primo record verticale completo, `caption_en` nel planner —
«Record 041 completo»); riorganizzazione del repo, test e CI fatti l'11 dic
(sezione sotto).
**Rubrica aggiornata**: upstream dal 9-10 dic ha DUE track (Standard e
Research) e una rubrica a 11 aree — sincronizzate in `personal` il 13 dic
(merge `68a0475`). Il 16 dic è un Live Q&A, non uno streaming: porta le 2
domande in «Sessione 14 dic».
**VINCOLO UTENTE: NON correre avanti su M3/M4** (batch 100 record, golden set,
passo video) finché il Q&A non chiarisce cosa si può rilassare nella Research
track e come viene valutato un progetto Standard + esperimento.
**STRATEGIA (utente, 14 dic — prima era solo parere non deciso)**: si lavora
come capstone STANDARD-conforme, con gli esperimenti che emergono citati nel
README (con eventuale nota della track); la scelta della track è rimandata a
quando i criteri arrivano — niente domande su «cosa si può rilassare».
**Da fare (utente)**: Q&A del 16 dic con le 2 domande. Prossimo impegno del
corso: HW3 «Factory Scale Challenge» (scadenza 21 dic 23:59 UTC = 22 dic
00:59 CET): 200 record su 10 Job spot con kill e resume, chiede quota di
almeno 10 preemptible VM e 10 dischi; `hw3/` non esiste ancora nel repo del
corso. Lunedì 14 dic: sync upstream di routine (l'ultimo è del 13 dic).

## Sessione 13 dic — rubrica a 11 aree, verdetti del record 041, direzione del video

**Sync upstream anticipato (via dell'utente)**: `personal` da `9e4bca7` a
`68a0475`, 8 commit di upstream (dal 9 dic), merge pulito, pushato. Porta solo
documentazione e un workflow (`course-repository-webhook.yml`: parte solo su
push a `main`, quindi sul fork non fa nulla). Cosa cambia per il capstone:
- `projects/README.md` — DUE track. Standard: seguire i moduli e i requisiti.
  Research: «design your project around an experiment» (ipotesi, baseline, una
  modifica, stessi input, un check di qualità e una misura di costo o
  latenza). Scritto come NON ancora definito: quali requisiti Standard si
  possono rilassare nella Research e se userà una rubrica separata.
- Rubrica da 8 a **11 aree** (0-2 punti l'una, massimo 22): immagini, audio e
  video sono aree separate (0 punti per il tipo di media omesso: senza video il
  massimo è 20), più l'area nuova «Problem description». L'elenco dei requisiti
  Standard è rimasto identico.
- Calendario: fine dell'insegnamento 27 dic (era 20); consegne invariate (15 gen
  2027, secondo tentativo 29 gen).
- Nuovo `projects/ideas.md`: idee e prompt per scegliere il problema PRIMA del
  Live Q&A del 16 dic (17:00 CET).
- DA ALLINEARE DOPO IL Q&A: `docs/project-rubric.md` nel capstone è ancora la
  copia a 8 aree; `docs/proposal.md` indica ancora Kokoro per la voce e TI2V-5B
  per il clip, e dà la battuta «by the chef»; il `motion_prompt` in
  `pipeline/planner.py` anima ancora «the dish image».

**Capstone fra le due track — prima inquadratura (13 dic, solo analisi)**.
Requisiti Standard già soddisfatti: «almeno 2 modelli GPU media» (Sana +
Chatterbox) e «Nebius» (il codice è MIT, il repo è ancora privato). Mancano, e
sono M3 e M4 applicati al capstone (i «Capstone Step» dei due moduli): carico
asincrono con stato persistito e ripresa (M3); batch da 100 immagini e audio e
10 video con un'interruzione e ripresa (M3); golden set con etichette umane e
baseline di qualità (M4, 4.1); successo, p95 e costo per asset accettato per
run (M3 e M4, 4.3); SLO e go/no-go (M4, 4.4). Esperimenti già dentro il
progetto, candidati per la Research:
1. L'anchor tiene l'identità della nonna: keyframe senza anchor contro con
   anchor, stesse ricette; misura = identità sopravvissuta e costo per keyframe
   accettato (è la tesi della proposal).
2. Le opzioni a seed variato spendono meglio della riscrittura del prompt: 9 dic
   (1 PASS su 10) contro 11 dic (PASS alla terza recensione); oggi n = 1
   ricetta.
Parere dell'assistente: Standard come base ed esperimento sopra — ogni
esperimento ha bisogno comunque di batch, giudice validato e costo per asset
accettato, quindi nulla si spreca in nessuna delle due track.

**2 domande per il Live Q&A del 16 dic** (set finale 14 dic, revisione utente;
alcuni istruttori lavorano in Nebius, fare pure domande tecniche):
1. Quota — "If the quota increase is needed for HW3, can we count on approvals
   arriving before the Dec 21 deadline? For reference: my Dec 4 request was
   declined (VMs and disks, 8 -> 10)." Riformulata SENZA il contrasto
   repo-vs-piattaforma su decisione dell'utente: non vuole segnalare il
   disallineamento, vuole la garanzia di approvazione compatibile con la
   deadline (contesto 14 dic: il README GitHub chiede l'aumento «before the
   homework week», la pagina piattaforma M3 dice di stare dentro la quota
   esistente; il chatbot Nebius Docs conferma endpoint custom da container).
2. Video — "Does Nebius Serverless AI support video models conditioned on more
   than one keyframe, for example first and last frame? Which model IDs?"
   Dietro, catena verificata il 14 dic: `Wan2.1-FLF2V-14B-720P` open-weight
   (Wan2.2 NON ha FLF2V; ha S2V-14B), nessun template FLF nel cookbook Nebius
   (solo wan21-t2v-1.3b e wan22-i2v-a14b), endpoint custom da container
   documentato con pesi via bucket volume ro ed esempio docs su `gpu-h100-sxm`.
   È una mossa capstone post-Q&A: l'HW3 ha modelli FISSI.
TAGLIATE (revisione utente 14 dic): (a) «Standard + esperimento, come
valutato» — non serve il permesso: si lavora Standard-conforme e gli
esperimenti si raccontano nel README (vedi STRATEGIA sopra); (b) «punteggio
sufficiente» — la farà qualcun altro, euristica DTC = soglia ≈ metà del
massimo (11/22, da conferma in streaming); (c) «rilassamenti Research» —
l'info arriva comunque, non si chiede permesso di fare meno.

**Verdetti dell'utente sul record 041 (13 dic) — il record è CHIUSO**
- **Voce** (`voice-20261211-165439.wav`, il primo take nato in-loop): chiarezza
  ed enfasi buone → take valido; il timbro resta quello di una donna giovane.
  **DECISO: voce fuori campo giovane** — le battute sono esclamate da una
  seconda persona, non in prima persona dalla nonna. Verificato su
  `data/recipes_100.csv`: su 100 battute 98 sono esclamazioni impersonali sul
  piatto, 2 in prima persona (075, 081), 1 parla della nonna in terza persona
  (041) → da riscrivere al massimo 075 e 081, se l'utente vuole (non fatto).
  Conseguenze da fare: proposal e README («a short spoken line in Italian by
  the chef»), `docs/voice-selection.md` («Not elderly yet» non è più un
  difetto). Scartata per ora l'alternativa di invecchiare la prosodia; pista
  non verificata: `Wan-AI/Wan2.2-S2V-14B` (immagine + audio → personaggio che
  parla).
- **Piatto** (seed 9): immagine VALIDA, ma PASS clemente → il 9 resta il piatto
  del record. Il caso è la **prima etichetta umana del golden set: giudice
  PASS, umano FAIL** (il brief chiede «wedge slice on a plate», l'immagine è la
  torta intera con una fetta tolta). Il brief del giudice era giusto: `plating`
  e prompt non si toccano. È una falsa accettazione, l'errore che pesa di più
  (lezione 2.4).

**Direzione del video (utente, 13 dic) — annotata; NON progettare prima del Q&A**
- **Stile**: la nonna vincitrice è flat 2D e questo è lo spunto per il tipo di
  animazione: 2D d'autore sul modello del *Pulcinella* di Giulio Gianini ed
  Emanuele Luzzati (1973, sulle musiche di Rossini: *Il turco in Italia* per la
  scheda MUBI, fonte unica da confermare prima di citarla in pubblico).
  Sostituisce la motion spec del casting (giravolte + inchino teatrale), ancora
  scritta in `casting/anchor/SELECTION.md`, `README.md` e `docs/proposal.md`
  («dance clip»).
- **Struttura**: il clip nasce da un PERCORSO di keyframe, non da un solo
  frame. Vocabolario: ANCHOR (reference) = esempio che trasmette l'identità,
  non è un frame del video; KEYFRAME = frame fissato prima di generare, il
  video deve passare per lì. L'utente chiamava «seed image» l'anchor: nelle
  docs usare anchor/reference («seed» nel capstone è già il seed numerico).
- **Dinamica scelta (utente, sera)**: primo piano iniziale del piatto → la
  camera si allontana → la nonna ENTRA nel campo → si muove verso un inchino
  LEGGERO, non troppo teatrale. Non deve essere già inclinata in una posa
  statica: l'inchino è un movimento ripreso. La frase (voce fuori campo) cade
  sull'inchino. Due keyframe: primo piano del piatto, campo largo con la nonna.
  Nota di etichette: l'utente l'ha chiamata «V1», ma è la variante a due
  battute (nel tavolo del 13 dic era «V2»): vale la descrizione, non
  l'etichetta. Restano annotati il campo largo con il piatto alle spalle della
  nonna e la variante a tre battute (largo → primo piano → largo).
- **Fatti**: clip da 5 s (proposal, helper del corso), non 3; battute di 4-8
  parole (media 5,4) = circa 1-3 s. Il passo keyframe (Qwen-Edit con due
  reference) non è ancora in `pipeline/`. Parere dell'assistente: il primo
  keyframe dev'essere il piatto GIUDICATO, collocato nella cucina della nonna.
- **Aperto → verificato il 14 dic**: la variante first-last-frame open-weight
  è `Wan-AI/Wan2.1-FLF2V-14B-720P` (Wan2.2 NON ha FLF2V; ha `Wan2.2-S2V-14B`).
  Nebius: nessun template FLF gestito, ma endpoint custom da container
  documentato (pesi via bucket volume, esempio docs `gpu-h100-sxm`). Dettagli
  e fonti: file memoria `capstone-video-keyframes`. È la domanda 2 del Q&A.

## RIORGANIZZAZIONE PER I REVIEWER, TEST, CI (11 dic, sera) — FATTO

**Perché**: la struttura del repo non era amichevole per chi giudicherà il
capstone (peer reviewer umani). Ora codice, script, test, dati ed evidenze
hanno ciascuno una cartella; la mappa è nel `README.md` della radice (cosa fa
oggi, quickstart, test, stato) e i dettagli in `pipeline/README.md` +
`scripts/README.md`.
**Layout**: `pipeline/` (solo codice, importato e mai lanciato; `jobs/` =
script iniettati nei Job) · `scripts/` (tutto ciò che si lancia a mano e costa
soldi) · `tests/` (`unit/`, `integration/`) · `data/` ·
`assets/voice/nonna-ref.wav` · `casting/` (stage 0, invariato) · `docs/`
(+ `docs/internal/` = questo file) · `runs/<run_id>/` (in git: trace, tune,
cast, audio selezionato; `media/`, log e request solo locali). `uv sync`
installa il pacchetto → `import pipeline` funziona da qualsiasi cartella.
**Commit, in ordine**: `24e1a52` feat (opzioni dish + caption + record 041) ·
`89030d3` docs handoff · `77e6fbd` chore (scratch dei run fuori da git) ·
`fb6c4c7` refactor del layout (40 mosse con `git mv`: la storia segue i
rename) · `716981d` test (pytest canonico + CI) · `adcde2d` docs (README +
handoff) · `f9dc876` ci (pin di setup-uv, vedi sotto).
**Comandi**: `uv sync` · `uv run pytest` (39 test in ~1 s, SENZA chiavi) ·
`uv run python scripts/run_041.py` (dry) · `… --live`. Il vecchio
`test_voice.py` (sonda live a pagamento) è `scripts/check_voice_job.py`.
**Test a tre livelli** (canone dell'utente: unit + integration ripetuti in
CI/CD; le sonde nate in fase di costruzione non sono test):
- unit, `tests/unit/` — ogni regola in codice piano: gate, seed e batch delle
  opzioni dish, caption, path che la pipeline raggiunge (+ fail-fast: un
  input del Job mancante ferma PRIMA di sottoporre qualcosa).
- integration, `tests/integration/` — gli agenti VERI end-to-end (la stessa
  chiamata di `run_041.py`) su modelli scriptati con `FunctionModel` e GPU
  finta: PASS → voce; nessuna PASS → il gate rifiuta la voce anche se
  l'agente la chiede; batch di retry con seed nuovi sullo stesso endpoint;
  3 batch esauriti; trace salvata e caricata con gli asset. Ogni script si
  carica senza partire; il dry run non avvia nulla.
- live: NESSUN test oggi. Il marker `live` è registrato e deselezionato di
  default (`uv run pytest -m live` per lanciarlo); `--strict-markers` fa
  fallire un marker scritto male.
**Prova che siano test di regressione**: 26 mutazioni nel sorgente (11
regole dei singoli pezzi, 15 nel cablaggio: tool registrati, piano salvato,
immagine mostrata al giudice, trace, costi, script) — 26 intercettate. Script
`mutate2.py` fuori dal repo (workspace ZCode, `rehearsal/`).
**CI**: `.github/workflows/ci.yml` — `uv sync --locked` + `uv run pytest` a
ogni push e PR, Python 3.12 e 3.14, NESSUN segreto (nulla può spendere).
Verificato in camera pulita — clone senza `.env` da un'altra cartella — su
entrambe le versioni, prima del push (quella verifica ha trovato un errore
che sul portatile non si vedeva: `monkeypatch.delenv` senza `raising=False`
fallisce dove le chiavi non ci sono).
**Su GitHub: VERDE** l'11 dic (run `48842608707`: 39 test su 3.12 e 39 su
3.14, ~15 s per job, runner ubuntu). La prima run (`48842282710`) era fallita
in «Set up job»: `astral-sh/setup-uv@v10` non esiste (quell'azione non
pubblica tag major floating) → pinnata al commit della release `v10.4.2`.
**Regola prima di pushare un workflow**: risolvere OGNI `uses:` con
`gh api repos/<owner>/<repo>/commits/<ref> --jq .sha` — un 404 stampa un
JSON che inizia con `{`: non è un ok (me l'ero letto come ok).
**Cose da sapere**:
- `Card.media_dir` è obbligatorio: il default `Path("out")` scriveva relativo
  alla cartella di lancio, e un test ha scritto un file nella radice del repo.
- I modelli si costruiscono senza `NEBIUS_API_KEY` (`"not-set"`): test e dry
  run girano senza `.env`; una run live si ferma prima, in
  `settings.require_env`.
- Il media del record 041 (8 PNG + WAV) è solo locale in
  `runs/20261211T155006Z/media/` e nel bucket: in git c'è la sola
  `trace.json` (scelta: il repo tiene le evidenze, non i media).
- Le evidenze vecchie committate NON sono state riscritte: conservano i path
  di quando sono state scritte (`…/pipeline/runs/…` in
  `runs/20261209T154426Z-tune/tune.json`) e path assoluti locali
  (`/Users/lucapug/…` in quel file e in 2 trace) — da valutare prima del
  passaggio a public.

## Record 041 completo (11 dic) — il piano eseguito: in codice 1→3→2, sul campo 1→2

**Esito: primo record verticale completo, run `20261211T155006Z`** — dish PASS
→ voce castata in-loop (prima volta) → caption it/en con SRT → trace schema 2
su bucket (11 oggetti). GPU ≈ **0.39 USD** (stima della pipeline,
conservativa: endpoint 310 s = 0.19 · Job voce 323 s wall = 0.20; H100 spot a
2.189, L40S spot ancora senza capacity). LLM: 8 richieste, 18.9k token.
Run totale 651 s; cleanup pulito (endpoint eliminato, Job COMPLETED).
- **Dish = opzioni a seed variato** (pattern options 2.3): un batch = 8 render
  dello stesso prompt, seed espliciti `DISH_SEED + i` (7–14), una request
  ciascuno — l'endpoint accetta `n` 1–4 ma il suo codice non è nel repo; con
  seed espliciti ogni opzione è tracciata in trace. `review_dish()` senza
  argomenti: il giudice recensisce in ordine e si FERMA alla prima PASS (le
  successive restano senza verdetto; si possono recensire una a una passando
  il path). Retry = batch con seed nuovi (15–22, poi 23–30), max 3 batch.
  Sul campo: 8 render in 14 s su endpoint caldo (~2 s l'uno); seed 7 e 8
  RETRY, **seed 9 PASS** → 3 chiamate al giudice, nessun retry necessario.
- **Verifica a vista (DECISO il 13 dic: immagine valida, PASS clemente — vedi
  «Sessione 13 dic»)**: i due RETRY sono confermati (7 =
  slab a strati tipo millefoglie; 8 = pinoli sul piatto, non sul top). Il
  seed 9 è la torta INTERA con una fetta tagliata, taglio con spesso strato
  di crema, pinoli e zucchero a velo sul top: identità del piatto chiara, ma
  la PASS è clemente su un punto del brief («wedge slice on a plate»). A
  vista, nessuno dei 5 seed non recensiti (10–14) supererebbe i criteri con
  cui il giudice ha respinto 7 e 8.
- **Bug latente trovato e fixato** (prova generale con GPU e giudice finti,
  solo token LLM): le istruzioni dicevano di passare a
  `generate_voice(text)` il `voice_line` del record, ma il record sta in
  `deps`, che il modello NON vede → l'agente passava la caption inglese. Fix:
  `generate_voice()` senza argomenti, il codice legge `voice_line` verbatim.
  Regola: i valori di proprietà del record li legge il codice, l'agente non
  li ritipa. Mai emerso prima perché la voce non era mai entrata in-loop.
- **Caption**: `caption_en` quarto campo del PlannerPlan (validatore: una
  riga non vuota); sidecar `captions` nella trace = {default: en, it
  verbatim dal CSV, en, duration_s, srt_it, srt_en}; timing = un cue lungo
  quanto il WAV (1.5 s, letto dall'header). Take in-loop: 1.5 s, picco 0.35
  (il take del test era 1.4 s: Chatterbox non è deterministico — è il WAV su
  bucket a fissare il take, non un seed).
- **Test offline nuovi** (no LLM, no GPU): `test_dish_options` (seed, batch,
  arresto alla prima PASS), `test_captions` (SRT, sidecar, trace JSON),
  `test_gates` esteso (la voce parla la riga del record). Prova generale
  dell'agente vero con finti, scenari passa/retry/mai: tutti corretti (script
  `rehearse.py` + `sheet.py` per la tavola di contatto, fuori repo nello
  workspace ZCode della sessione).

## VOCE CASTATA (11 dic) — produzione attiva

**Chatterbox Multilingual** (MIT, `chatterbox.mtl_tts` PyPI 0.1.7), clone dalla
reference sintetica `assets/voice/nonna-ref.wav` (af_bella che
legge una riga EN — mai voci di persone reali), `exaggeration=0.8`, coda
tagliata col gate di energia (il vocoder continua oltre il testo). Decisione +
3 round documentati in `docs/voice-selection.md`. Take di produzione
verificato live (1.4 s): `runs/20261211T145025Z-voicetest/media/`.
`run_voice_job` instrada da settings (`VOICE_MODEL=chatterbox`), fallback
Kokoro `im_nicola` (maschile — solo plumbing test). Round 2 nel bucket:
`runs/20261211T135316Z/chatterbox-f/` (if_sara esiste: voce IT
femminile ma giovane; il direttore ha scelto il timbro af_bella ex0.8-trim).
Gotha nuovi: **inject_files cap 64 KiB/file** (la reference viaggia nel
bucket, montato su /data); **scala int16** — read_samples non normalizzato +
save_wav = file saturo a muro (fix: normalizzare a [-1,1] alla lettura).
Job freddo ~0.17 USD/riga; per il batch cuocere chatterbox+pesi in un'immagine
worker dedicata (mossa HW3).

## HW2: CHIUSO (9 dic) — post pubblicato + form sottomesso dall'utente

6 MCQ risposte con run live (`hw2/runs/` su fork, commit `a1718be` + `9e4bca7`):
**Q1=3 · Q2=4 · Q3=$0.03 (0.0319 misurato, Job freddo 222 s) · Q4=2 ·
Q5=15/15 · Q6=2, `card.clips=None`**. Evidenza in `hw2/ANSWERS.md`.
Metodo: driver headless cella-per-cella (`hw2/runs/q*.py`) + port marimo con
le modifiche HW committate; gate `marimo check` verde. Token Factory OK
(GLM-5.3-Flash giudice perfetto su Q5: 15/15). GPU spesa ≈ 0.43 USD
(endpoint 304 s + 2 Job 222 s ciascuno, a 2.07 USD/h). Cleanup OK: endpoint
della run ELIMINATO, tutti i Job COMPLETED, nulla RUNNING.
**Learning in Public fatto lato asset** (`hw2/runs/lip_nonna.py`): idea nonna,
Job 4 opzioni, giudice col brief nonna = **0/4 PASS** — ha beccato la firma
nell'angolo (image-1) e la ciotola di uova mancante/sparsa (image-2: uova sul
tavolo ma non IN ciotola → falso rifiuto da letteralismo, verificato a vista).
⚠️ NOTA CAPSTONE (9 dic): le 4 nonne di questa sessione sono materiale SOLO
per il post HW2 — NON entrano nel capstone. Il casting è già CHIUSO con la
sua vincitrice (`casting/anchor/anchor-open.png`, nonna v2, Sana seed 7, run
`20261130T155009Z-open`), che nessuna delle 4 replica. Il passo capstone
dopo l'HW2 resta lo **skeleton per-ricetta su ricetta 041 (torta della
nonna)**, dove si introducono i pattern del Module 2 (agente su GPU
endpoint/Job, giudice separato nel loop, Card come ledger per-run).
**Da fare (utente)**: 1) post LinkedIn con 4 asset `hw2/runs/lip-assets/` +
bozza pronta (in chat 9 dic), tag @DataTalksClub @Nebius; 2) submit form
datatalks con Q1-Q6 + link `github.com/lucapug/dtc-media-agents/tree/personal/hw2`.
Deadline: 14 dic 23:59 UTC (15 dic 00:59 CET).
**CHIUSO 9 dic**: post pubblicato + form sottomesso (utente).

## Skeleton 041 (9 dic) — la prima recita verticale del capstone

Costruito `pipeline/` in cuoco-factory (commit, vedi `pipeline/README.md`):
agente PydanticAI con tool GPU (Endpoint Sana + Job voce), giudice separato
nel loop (`zai-org/GLM-5.3-Flash` pinned), Card per-run con gate in codice
piano, planner sub-agent, trace per-record su `s3://cuoco-factory-bucket/cuoco/runs/<run_id>/`.
Bucket capstone DEDICATO `cuoco-factory-bucket` (plum-gull-bucket-1 resta
per gli esercizi). Run live eseguite: 2 run complete (~0.28 USD ciascuna,
2 batch l'una) + test voce dedicato (~0.09) + 2 partenze fallite
(preemption/fallimenti) ≈ **1.0 USD** la giornata.
- **Pipeline validata meccanicamente end-to-end**: gate voce rispettato
  (niente voce senza dish PASS), trace su bucket, cleanup pulito,
  preemption-aware start (poll CLI ogni 20 s: preempted → nuovo endpoint,
  max 2 tentativi), Job voce COMPLETED (Kokoro `im_nicola` lang `i` nel
  santa-worker, WAV 2.5 s @ 24 kHz).
- **CHIUSO 11 dic — dish fidelity su 041** (risolta dalle opzioni a seed
  variato, vedi «Record 041 completo»; qui la storia del 9 dic sera): 9 RETRY
  su 10
  render totali, giudice sempre confermato a vista (7 verifiche, 0 errori).
  Ingegneria del prompt FATTA (`scripts/tune_dish_041.py`): 4 varianti a
  seed fisso su endpoint caldo (0.19 USD) → **vinto il prompt BREVE** (v4
  PASS; i lunghi finivano in glassa o perdevano i pinoli) → regola di
  brevità 2-4 frasi + prompt-passante come target shape nel planner.
  Loop agente con **endpoint caldo durante il retry** (3 batch in una
  sessione = 0.16 USD; max_batches 3). Ma i render variano anche a seed
  uguale (inferenza server non deterministica) e il pass rate resta ~1/10.
  **PROSSIMA MOSSA (quella giusta): campionare SEED a prompt fisso** —
  N opzioni per lo stesso prompt (pattern "options" del corso 2.3, già in
  job_gen) e far scegliere al giudice; NON continuare a mutare il prompt.
  La voce è l'ultimo pezzo mai visto in-loop (Job plumbing ok in test
  dedicato: WAV 2.5 s im_nicola).
- **NOTA MOTION (utente, 9 dic)**: la motion spec di casting ("pirouette +
  inchino teatrale") va ripensata — un inchino profondo non è adatto alla
  nonna; e la vincitrice è volutamente un personaggio 2d-flat, quindi al
  momento del clip va pensata una dinamica da animazione 2D (non corpo 3D).
  Nota anche in `pipeline/planner.py` (docstring) e nella memoria.
- **REQUISITO UTENTE (9 dic, sera) — captions**: le voice line pronunciate in
  italiano devono avere CAPTIONS/sottotitoli nel prodotto. **Deciso con
  l'utente (stessa sera): audio in italiano + caption di default in INGLESE**
  (burn-in sugli asset condivisi — regola dura "shared → English"; i peer e
  il pubblico DTC sono internazionali), **caption italiana nel sidecar** della
  per-record trace per accessibilità. Implementazione: `caption_it` verbatim
  dal CSV + `caption_en` come terzo campo del PlannerPlan (traduzione LLM,
  pennies, pinata nel trace); timing SRT deterministico dalla durata del WAV.
- **VOCE — casting A/B in sospeso**: Kokoro 3 varianti OK e ascoltabili in
  `runs/20261209T162258Z/`; Chatterbox fallito 5 volte per una catena
  di cause tutte trovate e fixate localmente (venv senza pip → --without-pip +
  get-pip; classe multilingue in `chatterbox.mtl_tts` PyPI 0.1.7, non
  `chatterbox.tts`; path file passato come dir; **setuptools ≥81 ha rimosso
  pkg_resources** che perth richiede → pin `setuptools<81`; ultimo: manca il
  `mkdir` della dir di output — torchaudio.save non crea directory). XTTS-v2
  DROPPATO: Coqui TTS richiede Python <3.11 e licenza CPML. **FIX APPICATO MA
  NON RIESeguito** (fermo per fine giornata): un solo rerun
  `voice_casting --only chatterbox` a domani.

## Progetto: "Il Cuoco" — Italian Recipe Media Factory

Per 100 ricette italiane, la pipeline per-ricetta è:

**Planner LLM → Sana disegna il piatto → judge dish-fidelity → Qwen-Edit
keyframe con DUE reference (anchor + piatto) → Chatterbox voce (fuori campo,
deciso 13 dic) → Wan2.2 clip su un percorso di keyframe (direzione 13 dic:
primo piano del piatto → la camera si allontana → la nonna entra e si inchina
piano)**

Repos:
- `~/coding/cuoco-factory` — capstone, **private**, MIT, flip public prima
  della submission (**16 gen 2027, 00:59 CET**). Main allineato a
  `origin/main` (push dell'11 dic, sera).
- `~/coding/dtc/production-ai-agents-for-media-generation` — corso; fork
  `lucapug/dtc-media-agents` (branch `personal`, **public**), upstream sync
  fatto il 2 dic (+20 commit: Module 2 rilasciato intero).

## Dove siamo

- **Casting CHIUSO**: anchor-open.png = nonna **v2** (Sana, seed 7, run
  `20261130T155009Z-open`) — confermata dopo che la v3-open è stata
  rigettata (artifact occhi + design generico). anchor-frontier.png = nonna
  **v3 sorridente** (gpt-image-2.6-sunburst, run `20261201T133926Z-frontier`)
  — accettata per l'A/B. Storia completa: `casting/anchor/SELECTION.md`.
- **A/B armato** (ma la misura identity-survival è settimana 22–28 dic).
- **`data/recipes_100.csv` pronto**: schema v2
  `id/recipe/region/course/key_ingredients/plating/hot/voice_line`; la coda
  del prompt T2I è `"{recipe}, {key_ingredients}, {plating}"`. Ricetta #1
  dello skeleton: **041 torta della nonna** ("La nonna non sbaglia mai!").
- **HW1 CHIUSO** (sottomesso 1 dic, 7 giorni d'anticipo): post LinkedIn
  pubblicato, fork pubblico. Il vincitore del casting È il pezzo HW1.

## Provider / crediti (nessun segreto qui — le chiavi sono nei .env)

| Ruolo | Provider | Note |
|---|---|---|
| Dish/keyframe/voice/clip GPU | Nebius Serverless AI | L40S preemptible ≈ **0.65 USD/h** effettivi (misurati 1 dic, −58% vs regular) |
| Anchor frontier | OpenAI images API | **gpt-image-2.6-sunburst** (gpt-image-1 RITIRATO; `--model` knob nello script); key in `cuoco-factory/.env` (last4 CrHZ) |
| Agente LLM (HW2) | **Nebius Token Factory** — PydanticAI | credito **30 USD** (verificare scadenza in billing) |
| Judge VLM capstone | 2 candidati: Token Factory VLM vs Claude (credito 7.57 USD su platform.claude.com) | golden set 30 record decide (≥80% accordo) — A/B dei giudici |
| Coding | OpenCode GO (solo testo, NON usarlo come credito pipeline) | |

## Regole durabili (perché costano soldi/errori una volta)

1. **Negazioni ignorate da Sana** → usa `negative_prompt`; nel brief v3 solo
   frasi positive
2. **Le posa complesse non seguono in T2I** → vivono nei motion prompt
   (giravolte + inchino)
3. **Il brand è token espliciti**: il look cartoon di Sana era bias; brief v3
   dice "2d cartoon, caricature proportions, comic faces" (style_prefix)
4. **Stop endpoint SUBITO dopo la generazione**, prima dell'analisi
   (incidente 1 dic: ~1 h idle ≈ 0.70 USD)
5. **Spot API prima di ogni run batch** — H100 NVL eu-north1: 0.85 USD/h il
   30 nov, 1.20 il 2 dic, ≈0.91 il 3 dic (fluttua ogni giorno: check sempre)
6. **Quota: running O stopped consuma** — Job bloccati = cancel
7. Curriculum canon: le voice line sono in italiano (4–8 parole,
   Kokoro-safe); canone culinario = autorità dell'utente; mai citazioni
   culturali non verificate
8. Formattazione chat: MAI simboli `$` nudi (il renderer li fa diventare
   math: corsivo+spazi mangiate) → suffisso "USD" o backticks; niente `**`
   a inizio cella di tabella

## Il compito ora: Module 2 + walking skeleton = HW2

File (repo corso, `02-multi-agent-media-workflows/`):
- `01-environment-preparation.md` (74 r) — Sana + Wan2.2 Endpoints, `gen.py`
- `02-agent.md` (209 r) — agente PydanticAI (Nebius **Token Factory**),
  `NamedCallback` per ogni tool call
- `03-gpu-tools.md` (192 r) — l'agente avvia/ferma l'Endpoint, cleanup su
  break, keyframe options in un Job
- `04-judge-loop.md` (175 r) — judge validato su immagini a verdetto noto,
  judge come tool, solo l'approvato diventa video

**Stato 2.1–2.2: CHIUSE (3 dic)** — studio con protocollo lesson-summary +
notebook marimo `02-multi-agent-media-workflows/code/02-media-agent.py`
(guard `run_live`, import da `gen.py`/`agent_utils.py`) + run live completata
(endpoint stoppati subito). Costo reale ≈ **0.50 USD** la giornata: H100
Wan2.2 0.35 h = 0.32 · L40S Sana 0.21 h = 0.13 (+cpu/ram 0.02) · disco 0.03.
Token LLM agente esclusi (Token Factory, fuori da questo billing). Nota costi:
0.35 h H100 = start+load+3 clip ⇒ su endpoint caldo una clip costa pochi
minuti; la voce dominante resta il carico freddo (start+load).

**Stato 2.3: CHIUSA (studio 4 dic + live run COMPLETA 7 dic)** — port marimo
`code/03-gpu-tools-marimo.py` gate-verde (guard `run_live` + `cleanup_live`
INDIPENDENTE per il Clean up; env guard certificati SDK; pre-flight .env
4 righe incl. `HF_TOKEN`). Live 7 dic: sezione 1 OK (endpoint H100 creato
dall'agente, RUNNING in 165 s, keyframe generato 200 OK, stop pulito;
222 s ≈ 0.056 USD) + sezione 2 OK (UN Job spot, COMPLETED, 4 keyframe
options; metrics.json: load 51.9 s, generazione 5.9+0.6×3 s; 62 s ≈
0.016 USD — load 4× più veloce del riferimento lezione). Sessione intera
GPU ≈ **0.07 USD** + token LLM. Artefatti in `code/out/` (quickstart +
jobs/images-20261207-134018 + metrics.json). Fix infra del 4 dic validi:
cert symlink SDK nebius, `HF_TOKEN` via `env=` di `ns.Endpoint` (warning
HF sparito; 3 GB autenticati in ~1 min — il token ha fatto la differenza),
doppio interlock. Lezioni live-ops: il 503-at-load si aspetta (protocollo
Mikhail: wait, non inviare); il log "app not answering" stampa solo a
CAMBIAMENTO di codice HTTP (silenzio ≠ freeze). Fix del 7 dic applicati e
su fork (**commit `592ac48`** su `personal`): pre-flight CLI spostata sotto
lo switch (testo ⏸️ coerente) + `HF_TOKEN` anche nell'`env=` del `ns.Job`.
La cache `code/__marimo__/session/03-gpu-tools-marimo.py.json` resta LOCALE
(non committata): se alla riapertura compaiono output vecchi, cancellarla
e riaprire. Gotcha marimo in memoria (snapshot, edit-war,
cascata pigra, celle scratch con `_`).

**Stato 2.4: CHIUSA (7 dic)** — riassunto verificato (giudice separato PINNED
senza fallback, `Review` tipata `Literal` + `model_validator`, brief
must-show/must-not-show, false acceptance > false rejection, regole in
CODICE via ModelRetry, Card/deps = lavagnetta per-run spiegata); port marimo
`code/04-judge-loop-marimo.py` completo, gate-verde, pushed (**`17f08a6`** —
primo col pattern mo-in-cella-isolata; il gate test sezione 3 gira offline).
Mini-corso `notes/pydantic-ai-mini-course.md` aggiornato con 6 pattern
2.4 (**`bb41df3`**). Esecuzione live 2.4 opzionale e rimandata (~20
chiamate LLM, centesimi).

**HW2 — SPEC REALE (repo ufficiale allineato 9 dic: `cohorts/2026/homework/
02-multi-agent-media-workflows/homework.md` + `homework.yaml`)** — non è
uno skeleton da costruire: sono **6 MCQ da rispondere ESEGUENDO i notebook
ufficiali** `03-gpu-tools.ipynb` e `04-judge-loop.ipynb` nella project
folder di 2.3/2.4 (per Luca: **cartella `hw2/` alla radice repo corso** —
creata il 9 dic, commit `569a9ac`: scripts + notebook ufficiali + port
marimo + judge-fixtures + `.env` copiato e gitignored; impostazioni
INVARIATE —
H100 spot, Sana, 832×480, seed). Soggetto domande: **Leo, 9, bici rossa**
(IDEA sostitutiva data dall'homework). La nonna NON va nelle risposte.
- Q1 (2.3 §1, idea Leo): quante tool call? · Q2: `job_instructions` chiede
  6 prompt → ModelRetry → `len(options)`? · Q3: costo/immagine con formula
  DATA `seconds/3600 × 2.07 / 4` (usa 2.07 fisso, NON il 0.91 della cella
  Prices) · Q4 (2.4): brief ridotto senza "text/logos" dal Must-not-show,
  giudice = `MODEL_NAME`, 3 fixture → quanti PASS · Q5: brief completo,
  giudice ×5 per fixture (15 chiamate) → quanti matchano il reference ·
  Q6: `Card(max_batches=1)` → quante reviews in `card.reviews` + `card.clips`
- **Learning in Public (parte del submission)**: usare la PROPRIA idea
  dell'HW1 = **la nonna** — giudice col proprio brief, post con asset +
  una cosa colta/mancata dal giudice, tag @DataTalksClub @Nebius, link
  del post col form. IL TRASFERIMENTO CAPSTONE È PRESCRITTO QUI.
- Submission: risposte nel form + link al codice (i notebook con le run —
  i port marimo sul fork qualificano).
- **Deadline autorevole**: `2026-12-14T23:59:59Z` = **15 dic 00:59 CET**.
  Stima costo GPU: Q1 endpoint ~0.15 + Q2/Q3 Job ~0.12 + LiP a scelta.

**Protocollo di studio**: l'utente legge 2.1→2.4, porta il SUO riassunto →
l'assistente verifica punto per punto, completa ciò che manca, poi mermaid +
flash card (mnemonica in ordine di processo; analogie cucina/ristorante
funzionano).

**Dopo lo studio**: HW2 = 6 MCQ eseguendo i notebook 2.3/2.4 con soggetto
Leo+bici (spec reale, vedi blocco HW2 sopra) + Learning in Public con la
PROPRIA idea (nonna/capstone — prescritto dall'homework). Sviluppo a costo
zero con gli **offline fakes** del repo. Nuove deps:
`uv sync` in radice repo corso (pydantic-ai-slim 2.71, mcp, openai 3.x) +
`marimo` 0.26 nella extra `notebooks`.

**Deadline**: HW2 → 15 dic · HW3 (batch 200 kids, 10 Job spot, kill+resume)
→ 22 dic · HW4 (eval) → 28 dic · capstone → 16 gen 00:59 CET.

## Pending piccoli (utente)

1. Mini-push README hw1 sul fork del corso (a parte: `cuoco-factory` è
   allineato, push dell'11 dic sera)
2. **Quote CHIUSE (4 dic)**: `compute.instance.count` 8→10 ✅ approvata
   (+3 vpc allocations); `compute.instance.gpu.l40s` (regular VMs without
   reservations) ❌ DECLINED — resta 8. Impatto: zero fino all'HW3. Per
   l'HW3: verificare con un workload attivo QUALE riga quota consumano i
   Serverless (spot/preemptible vs regular), ripresentare richiesta con
   motivazione scritta (uso AI spot educativo, picco dicembre) oppure
   progettare il batch entro 8 GPU concorrenti (chunking — coerente col
   tema kill+resume della 3.x). Dischi già ok a 10. **HW3 yaml pubblicato
   (9 dic): deadline 21 dic 23:59 UTC (22 dic 00:59 CET); il README di
   Module 3 chiede ≥10 preemptible VMs + 10 dischi per 10 Job paralleli**
3. Billing OpenAI: 2 run frontier ≈ 0.60 USD attesi (conferma la tariffa
   reale del 2.6-sunburst, token-based)
4. Verificare scadenza credito Token Factory + presenza di un VLM nel
   catalogo (decide il judge candidate #1)
5. Ripetizioni in sospeso (SOLO se l'utente le chiede): lesson-04 #2–4,
   lesson-05 a–d
6. Notion sync del mini-corso: progetto pronto (memoria
   `pydantic-ai-minicourse.md`), in attesa che l'utente crei l'integrazione
   Notion e fornisca `NOTION_TOKEN` + pagina genitore. Nulla esiste ancora
   su Notion
7. Battute 075 e 081 (le uniche in prima persona): riscriverle solo se si
   vuole coerenza totale con la voce fuori campo — facoltativo (13 dic)

## Struttura capstone (per i percorsi)

```
~/coding/cuoco-factory/
├── README.md                  cosa fa oggi · quickstart · test · stato
├── pyproject.toml · uv.lock   progetto, pin, config pytest
├── .github/workflows/ci.yml   pytest a ogni push (3.12 + 3.14, senza segreti)
├── pipeline/                  agent · planner · judge · recipe_card · captions
│   │                          gpu_tools · gpu_utils · media · trace · settings
│   └── jobs/                  job_gen.py · openweights_tts.py (iniettati nei Job)
├── scripts/                   run_041 · tune_dish_041 · voice_casting · check_voice_job
├── tests/                     unit/ · integration/ · conftest.py (i finti)
├── data/recipes_100.csv       schema v2, 100 record
├── assets/voice/nonna-ref.wav reference sintetica della voce (pin)
├── casting/                   anchor/ (anchor-open · anchor-frontier · SELECTION.md)
│                              candidates.json · runs/ (manifest + sheet)
├── docs/                      proposal.md · project-rubric.md · voice-selection.md
│   └── internal/              handoff-module2.md (QUESTO file)
├── runs/<run_id>/             trace.json in git · media/ solo locale (+ bucket)
└── .env                       NEBIUS_API_KEY · BUCKET · HF_TOKEN (+ chiavi del casting)
```

Comandi: `uv sync` · `uv run pytest` · `uv run python scripts/run_041.py [--live]`.

HW1 (fork corso, `hw1/`): 7 risposte chiuse (median 2.67 s, ~0.0012 USD a
N=1000) — sottomesso.
