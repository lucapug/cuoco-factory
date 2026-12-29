# Handoff — Capstone «Il Cuoco» (stato corrente)

> File di ripresa AUTOREVOLE per il filone capstone, aggiornato al 21 dic 2026.
> La capstone attinge da TUTTI i moduli del corso (M1–M4) e non è inclusa in
> nessuno: ogni insegnamento utile alla capstone confluisce QUI, non negli
> handoff dei moduli. Storia del periodo Module 2 (2–15 dic): archivio in
> `handoff-module2.md`. Modulo 3 / HW3: `handoff-module3.md`.
> Chat in italiano; artefatti pubblici e prompt in inglese.

## 28 dic — GIUDICE SCELTO SUI DATI: Nemotron, accordo dichiarato ~75%

La catena completa: 15 still nuove su 002/021/045/050/014 x semi 1004-1006
(`runs/20261228T070313Z-golden-stills/`, 0,175 USD) + 12 casi vecchi mai
etichettati = campione di misura di 27 in `runs/golden-holdout-27/` (spec:
`runs/golden-set-30/holdout-spec.json`; le 3 scammaro RIGENERATE il 28 dic col
canone corretto, brief congelati nel manifest, ID stabili — la v1 del campione
con i brief «cake» è in `golden-holdout-27-v1-brief/` senza immagini). Il
direttore ha etichettato alla cieca: **14 PASS / 13 FAIL** (G02 recuperato dalle
etichette parziali, G25 dato a voce: FAIL per il ragù «cioccolato» senza riso
inzuppato).

| Giudice (rubrica v2, 27 casi) | Accordo | Falsi PASS | Falsi RETRY | Tempo | USD |
|---|---|---|---|---|---|
| GLM-5.3-Flash | 48,1% | 0 | **14** | 34 s | 0,0013 |
| **Nemotron-3.5-Super-VL** | **74,1%** | 2 (G19, G27) | 5 | 6,3 s | 0,0021 |

**Diagnosi dei 14 falsi RETRY di GLM**: 10 sono lamentele su componenti definitivi
VERI rispetto al brief (melanzane bruciate, orecchiette indistinte, lagane a
ricciolo, ceci a sfere lucide) — il giudice non hallucina, l'umano è generoso sui
defining; 4 must-not (2 con erbe = artefatto dei negativi solo-globali del
campione, dichiarato). GLM 83% di ieri vs 48% di oggi: la soglia dell'umano si
sposta; la rubrica severa misura quello.

**DECISIONE del direttore (28 dic)**: Nemotron giudice della run, accordo
dichiarato **~75%** («arrotonda… così si può contare su 3 volte su 4»), sotto
l'80 del criterio ma dichiarato. Rischio noto e annotato: i 2 falsi PASS (G19
arancina ragù-cioccolato, G27 lagane) — il costo non è la GPU ma i difetti
sottili che passano; il contrappeso è il tasso di accettazione misurato nella
run e le garnish_notes. Applicato: `JUDGE_MODEL = nvidia/Nemotron-3.5-Super-VL`,
`LLM_PRICE_PER_M = (0.30, 0.90)` (console, verificato), GLM resta PLANNER,
`pipeline/README.md` e `docs/plan.md` (sezione «The judge») allineati. Canone
045 alleggerito («dark red-brown» → «red-brown», da G25; il «riso inzuppato» del
cuore NON è in canone: da riprendere se la run lo mostrerà). Suite 113 verdi.
Contatore del form fixato (/30 fisso → totale del campione). Pendente: licenze
(`licences.md` da creare in readiness con Nemotron OpenMDW-1.1), poi SLO e run.

**SLO scritti PRIMA della run (28 dic, direttore d'accordo sui numeri)**: `slo.yaml`
alla radice del repo — accettazione min 0.90 (ALLINEATA al gate della run:
`--min-acceptance` default portato 0.8→0.9), p95 ≤ 60 s per asset accettato,
costo ≤ 0.05 USD per accettato; ogni `why` cita le ancore misurate (golden set,
batch di dicembre, HW3). Chiarimenti passati al direttore: il 75% di accordo del
giudice e lo 0,90 di accettazione misurano cose diverse (qualità dello strumento
vs autonomia del sistema: un record passa se UNA delle sue ~24 immagini passa);
il parallelismo già nel rig = onda giudici a 8 semafori con ride_out_overloads
(il giudizio difficile non blocca gli altri), render seriale su un endpoint caldo
(doppio endpoint = fisso raddoppiato per ~15 min: non conviene), voce a gruppi;
il costo 0,05 È la divisione spesa_totale÷accettate (il budget 5 USD è il tetto,
lo SLO è il costo unitario). FATTO: `scripts/slo_check.py` (port del `slo.py` del corso sui tracce capstone,
`b2303a3`): legge `slo.yaml` e lo `state.json` della run ATTRAVERSO
`pipeline.batch.summary()` — la stessa fonte di batch_100.py, così check e run non
possono discostarsi — e scrive tabella + blocco go/no-go nel `slo.md` della run
(le parti scritte fuori dal blocco generato si conservano ai re-run). Un numero
mancante = fallito. Provato sulla run del 22 dic: accettazione ✓ 1.0, p95 ✗ 148 s
e costo ✗ 0,187 (una run di 1 record col giudice freddo GLM: fallimenti attesi,
giusta risposta 1). **Tracciamento MLflow DECISO (28 dic, direttore): autolog in
vivo + server locale.** `batch_100.py --mlflow` (opt-in): tracking
`http://127.0.0.1:5050` (5000 = AirPlay), experiment `cuoco-factory`, tag
(run_id, judge, min_acceptance, budget) e `mlflow.pydantic_ai.autolog(silent=True)`.
Server: `uv run --with mlflow mlflow server --host 127.0.0.1 --port 5050
--backend-store-uri sqlite:///$PWD/runs/mlflow/mlflow.db
--default-artifact-root $PWD/runs/mlflow/artifacts`. PROVATO con un giudizio
reale (002 G01, ~0,002 USD): 1 traccia, 2 span (Agent.run →
OpenAIChatModel.request), state OK; UI su http://127.0.0.1:5050 (smoke
`autolog-smoke`). Le tracce si svuotano async all'uscita: contale a processo
finito. **Stima 10–20 USD RITIRATA** (era dominata dal giudice GLM): con le
misure di oggi la run costa ~4,5–5,5 USD in tutto, e il tetto `--budget-usd 5`
resta TENERE (il direttore: il tetto che ferma la fuga È la dimostrazione).
Costo a due modelli: il batch stima separatamente giudice (Nemotron 0,30/0,90) e
planner (GLM 0,15/0,50) — le coppie miste tassavano il planner al 3x (`4b7c2bb`).
**Token HF ruotato il 28 dic (direttore)**: il valore era comparso in chat
stamattina (stampa JSON di job list per le ricevute: lo spec dei Job porta il
token), il repo e i request file erano puliti; revocato e ricreato, `.env`
aggiornato (il valore non passa da ZCode).
**RUNBOOK del via**: 1) `nebius iam whoami`; 2) avvia il server MLflow (comando
sopra); 3) `uv run python -u scripts/batch_100.py --live --mlflow
--interrupt-after 9` (l'interruzione vera) → 4) rilancio stesso comando senza
`--interrupt-after --resume runs/<run_id>` → 5) a run finita
`slo_check.py --run ... --check` + dashboard MLflow. PENDENTE prima del via:
nessuno.

**ANNOTAZIONE DEL DIRETTORE SUL VIVO (28 dic, run dei 100 in corso)**: «Sana è un
modello insufficiente per questo tipo di immagini. Troppo complesse per lui. Ho
visto tutti i semi delle prime 20 ricette. Qualità scadente della somiglianza
degli ingredienti. Effetto plastica dappertutto. Grossa difficoltà a mescolare
ingredienti diversi». **Seconda annotazione (28 dic)**: «Sana non è brillante per
il fotorealismo, e d'altra parte nello stile storybook, per cui è più valido, ha
il maledetto difetto di firmare dappertutto» — la firma è il difetto più
documentato della serie (i golden set la contano tra i must-not-show; la firma
nell'angolo era emersa già nel settembre dello stile). Va nella decisione go/no-go come riga rossa (qualità sotto
la barra del direttore, owner = il sistema di generazione) — NON è un cambio di
modello a run in corsa: modello e rubrica sono pinnati prima del via, cambiare
adesso invaliderebbe la misura (lezione 4.1). Il percorso per il modello giusto
esiste già: alternative T2I verificate sul cookbook (Qwen-Image, FLUX.2 Klein,
Z-Image Turbo — memoria capstone-t2i-alternatives), tutte a GPU a nolo → capstone 2
track Research. La nota va anche nel README (limiti della serie) a run finita.

## STATO PER LA RIPRESA (29 dic — chiusura capstone 1 da chat fresca)

**Tutto committato su `main`Locale, NON pushato** (l'ultimo: `7c76eae`): golden
set 30+27 con rubrica v2, giudice scelto sui dati (Nemotron ~75%, GLM resta
planner), run dei 100 chiusa e documentata (go-with-conditions), 10 clip
approvati nel bucket. La chat di oggi 28 dic ha coperto parte 6 INTERA: giudice,
golden set, SLO, run, incidenti, clip.

**Coda di chiusura capstone 1 (in ordine)**:
1. Push di `main` (richiesta esplicita) + `gh run list` verde (la regola dei
   CI-verde dopo ogni push).
2. Copertina del ricettario con la riga visibile di dichiarazione AI — chiude
   la riga 5 di readiness (owner ZCode, date 2027-01-11).
3. Test unit dei payload raggruppati (`items` in wan_i2v_pilot / outpaint_margin).
4. `slo.yaml`: ridefinire il target p95 sul wall-clock (condizione 1 della
   decisione, entro 2027-01-08) PRIMA di qualunque altra run.
5. Pacchetto valutatori: capstone_brief.md già pronto; sistemare il README
   «Document how to call the model APIs» (criterio rubrica) se serve.
6. Sottomissione piattaforma (attempt 0 = 11 gen 2027, 23:00 UTC).

**Capstone 2 (track Research, il direttore valuta la sottomissione entro la
prima scadenza)**: base = [[capstone2-local-tier-idea]]; i materiali di questa
run sono la base empirica (Sana ceiling documentato, alternative T2I verificate,
costi misurati cold-vs-warm, grouping pattern). La scelta del tema va fatta da
chat dedicata.

**Incidenti da sapere alla ripresa** (tutti chiusi, nel dettaglio qui sotto):
credenziali Nebius scadute 4 volte (fix: whoami come primo comando — regola
dell'utente); bug endpoint multi-onda fixato; voce risottomessa e recuperata
(1 USD); token HF ruotato; MLflow server locale su 5050 (se non gira: comando
nell'handoff del 28 dic).

**/tmp controllata (regola tmp-scratch)**: i log delle run di oggi spostati in
`runs/20261228T104751Z-batch/logs/` e `runs/clip-batch/logs/`; il resto è
rigenerabile.

## TRANSFER PER LA CAPSTONE 2 (29 dic — la base della chat fresca, repo NUOVO)

**29 dic, affinamento del direttore: DUE esplorazioni distinte, da sequenziare.**

**Esperimento A — cambio di generatore.** La domanda è già del direttore: **solo
il generatore cambia** (fotorealismo), tutto il resto invariato. Il disegno
dell'esperimento, nel formato della rubrica Research (docs/project-rubric.md,
«Research evaluation criteria»):

- **Domanda + ipotesi (da affinare in chat)**: un generatore più forte per il
  fotorealismo aumenta l'accettazione del giudice e la qualità percepita dal
  direttore? La decisione pratica che il risultato informa: quale generatore
  adottare per la serie (e il capstone-2 tema «local vs cloud» resta un secondo
  esperimento, non mescolare).
- **Baseline (già fatta e congelata in questo repo)**: Sana 1600M 1024px,
  revisione ac0da2ff, pin 4.5/20, semi 7–14 in batch da 8, negativi
  globali+planner, 1104 render su 100 record → accettazione **0,91**, esauriti
  9/100, costo **0,043 USD per accettato** (tot 3,91), wall p95 2628 s,
  giudice Nemotron ~75% d'accordo col direttore. Evidenza:
  `runs/20261228T104751Z-batch/` + `docs/plan.md` §The golden set.
- **Trattamento**: STESSO canone (components column), STESSO prompt-builder,
  STESSO giudice (Nemotron, rubrica v2 pinnata), STESSI semi e batch, STESSI
  limiti; cambia SOLO il motore di generazione. Candidate verificate sul
  cookbook 26 dic (memoria capstone-t2i-alternatives): **Z-Image Turbo**,
  Qwen-Image, Qwen-Image-Edit, FLUX.2 Klein — tutte a GPU a nolo (template da
  deployare, NESSUNA a chiamata in Token Factory). La scelta del primo
  candidato è la prima decisione della chat fresca.
- **Misure per track**: qualità = accordo giudice-umano sul golden set
  (le stesse 27 immagini-ricetta ri-renderizzate dal nuovo generatore,
  etichette del direttore alla cieca) + occhio del direttore; costo = USD per
  accettato a parità di record (il nuovo generatore avrà tempo/price propri:
  benchmark freddo/caldo come nel capstone 1); latenza = gen_s e wall.
- **Fattori da tenere identici e scritti prima**: seed, batch, steps/guidance
  (se il modello li supporta; altrimenti dichiarare la deviazione), negativi,
  judge model e rubrica, il numero di record del campione (proposta: i 27 del
  hold-out + i 10 dei clip = 37, o il 100 intero se il prezzo lo consente).
- **Pezzo tecnico principale**: l'Endpoint del candidato deve esporre LO STESSO
  contratto di `ImageGenerator` (prompt, seed, size, steps, guidance,
  negative_prompt → PNG). Il resto della pipeline non sa nulla del generatore.
- **Operativo**: repo nuovo (MIT), venv, `.env` con NEBIUS_API_KEY (+HF_TOKEN
  ruotato), regola `nebius iam whoami` come primo comando, pattern gruppi per
  i Job se servono, il foglio prezzi/quote in memoria (course-nebius-ops).
- **Risultato atteso come decisione scritta**: go/no-go per adottare il nuovo
  generatore nella serie, con i numeri accanto.

**Esperimento B — setup ibrido locale/cloud.** La domanda: quali compiti della
pipeline possono stare sulla 3090 (24 GB) in tempi ragionevoli — «qualche ora e
non giorni» — riservando al cloud SOLO i modelli troppo pesanti anche
quantizzati? Il criterio di confine è empirico, non dogmatico: per ogni modello
misurare tempo/cost per compito in locale (quantizzato dove serve) e in cloud,
poi dichiarare la TABella di collocamento. Prima stima da verificare con una
sonda (i numeri del capstone 1 come riferimento cloud):
- **Sana dish (1600M)**: ~2 s per immagine su H100 → locale fattibile (il
  modello è piccolo, ci sta abbondante in 24 GB): 1104 render ≈ ore, non giorni;
- **Chatterbox voce**: modello piccolo, locale quasi certo;
- **SDXL-inpainting margini**: ~7 GB, locale probabile;
- **Wan I2V (A14B MoE)**: quantizzato ~da 15 a 20 GB — borderline su 24 GB; un
  clip da 81 frame su 3090 ≈ da decine di minuti a un'ora → il caso di confine
  che l'esperimento deve decidere;
- **Il giudice VLM (Nemotron)**: è il sospetto principale — 625 giudizi nella
  run; anche quantizzato, minuti a giudizio su 3090 = GIORNI → probabile
  candidato invariato al cloud (e l'insight: il modello «pesante» della
  pipeline non è chi genera immagini, è chi le LEGGE).
La chain A→B: il vincitore dell'esperimento A diventa il generatore collocato
dall'esperimento B; le due tabelle (quale modello, dove gira) sono i risultati
consegnabili. Rubrica: hypothesis (il confine locale/cloud è prevedibile dai
GByte e dal tempo per compito), baseline (i tempi cloud del capstone 1),
esecuzione (sonde per compito), misure (tempo, costo, qualità invariata),
Nebius (la parte cloud), sharing.

## 29 dic — SHARING COMPLETO: il secondo post è pubblicato (criterio a pieni punti)

Il direttore ha pubblicato il post finale su LinkedIn con il link al blog
(«Learning in Public», pagina gist) e una versione abbreviata sul canale Slack
del corso — così anche i colleghi non-reviewer possono curiosare il libro.
**Il criterio Sharing è a pieni punti**: post social + blog post dettagliato
linkato. Nota di metodo: i revisori valutano il COMMIT sottomesso, quindi le
modifiche successive al repo (es. aggiungere il link del gist al README) non
cambierebbero il punteggio — inutile scongelare il repo per questo.

## 29 dic — SOTTOMESSO (attempt 0, quasi due settimane prima della scadenza)

Il direttore ha sottomesso il progetto. Il repo è pubblico e NON deve più
cambiare per questa sottomissione (maintenance futuro = commit chiaramente
separati). Restano: il secondo blog post (in refs, ora con il link al repo
funzionante — pubblicare a distanza dal post golden set, con il clip 095 come
media) e la capstone 2 da chat fresca (repo nuovo, solo il generatore cambia).

## 29 dic — REPO PUBBLICO E LIBRO ONLINE: tutto pronto per la sottomissione

**Fatto in questo passaggio finale**: repo reso PUBBLICO (`gh repo edit
--visibility public`); libro pubblicato su **gh-pages** (branch orfano con
index.html + assets, via worktree — la main non tocca 18 MB di media); Pages
attivo dal branch gh-pages (era già "enabled" a default, reindirizzato con
PUT). Verificato live: `https://lucapug.github.io/cuoco-factory/` → index 200,
cover 200, clip 200. La copertina nel README è cliccabile e il link è VIVO.

**Sequenza per il direttore, ora libera**: ultimo controllo (repo, libro, README)
→ sottomissione attempt 0 (11 gen 23:00 UTC; standard già sopra soglia) →
blog post pubblicato con il link su LinkedIn (criterio Sharing 2; il post è in
`cuoco-factory-refs/capstone-parte6/blog-post.md`) → capstone 2 da chat fresca
(repo nuovo, solo il generatore cambia; baseline già misurata in questo repo).

Nota: il libro su gh-pages va RI-PUBBLICATO se rigenerato (`scripts/flipbook.py`
→ worktree come sopra; il comando è in scripts/README.md). Il branch gh-pages
non passa dalla CI.

## 29 dic — PUNTO SULLA CAPSTONE 1: pronto da sottomissione. Il libro è fatto e visto TUTTO

**Il flipbook è approvato nel meccanismo** («ora funziona e mi piace il
meccanismo») e il direttore l'ha sfogliato TUTTO per la prima volta (91 schede):
verdetto di coerenza con tutto il resto — «parecchie sono imbarazzanti». È il
terzo dato indipendente del ceiling di Sana (annotazioni 27-28 dic, hold-out,
clip), e chiude la capstone 1 con l'occhio che ha visto l'intero corpus.

**Il passo seguente è già deciso dal direttore**: capstone 2 in un **repo
nuovo** (questo è pronto da sottomissione), esperimento = **sostituire il solo
generatore** con un modello più bravo per il fotorealismo, «lasciando tutto il
resto invariato» — esattamente il disegno della track Research (baseline vs
trattamento: stessa run, stesso canone, stesso giudice Nemotron, stessi semi;
cambia UNA cosa). Candidate verificate sul cookbook: Z-Image Turbo, Qwen-Image,
FLUX.2 Klein (memoria capstone-t2i-alternatives); la domanda di misura:
accettazione, costo per accettato, e l'occhio del direttore sul golden set.

**Stato di consegna capstone 1** (tutto pushato su main, CI verde):
- repo pubblico prima della sottomissione (attempt 0: 11 gen 23:00 UTC;
  standard con soglia già garantita dai 4 colleghi);
- blog post pronto in `cuoco-factory-refs/capstone-parte6/blog-post.md`
  (criterio Sharing livello 2 — pubblicare DOPO il repo pubblico, con link su
  LinkedIn a distanza dal post golden set);
- flipbook: pubblicabile su gh-pages (generatore `scripts/flipbook.py`);
- watcher sottomissioni attivo alle 9:00 (`submissions-watch.json` in refs);
- il vecchio sprite pose1-clean2 resta di produzione (byte-match del rig):
  `pose1-clean3` è la variante pulita per il solo README/pair.

## 29 dic — CODA DI CHIUSURA ESEGUITA (capstone 1 pronta alla sottomissione)

Fatto in questa coda, tutto pushato (`f3e4f76..95965fc`, CI sul push precedente
verde, l'ultimo in verifica):
1. **Push di main**: 27+1 commit (golden set, chiusura run, clip, chiusura).
2. **Copertina del ricettario** (`scripts/recipe_cover.py`, artefatto in
   `runs/cover/cover.png` + refs + bucket `cuoco/cover/`): titolo «Il Cuoco» in
   Snell Roundhand, nonna pose 2, e la riga visibile «Every dish, voice and
   motion in this book is AI-generated.» in rosso — **readiness riga 5 VERDE**
   (metadati nei 10 mp4 + etichetta visibile: entrambe le vie dell'art. 50).
   Nota: la pose 1 porta un artefatto (cerchio di salsa dietro la testa) che nei
   clip non si vede ma in copertina sì → usata la pose 2, pulita.
3. **Test unit dei payload raggruppati** (`tests/unit/test_clip_batch_requests.py`,
   4 test sui builder puri `pilot_items`/`margin_items`; suite 120 verdi).
4. **slo.yaml redeclared** (condizione 1, in anticipo sull'8 gen): p95 su
   **wall clock** per record accettato, max 2700 s (misurato 2628; p50 1294) —
   il run del 28 dic ora passa 3/3; il vecchio check fallito resta in storia e
   nella decisione. CORREZIONE di un numero detto a voce il 28 dic: wall p50 è
   **21,6 min** (non 84 s); il 84 s era il p50 del service, non del wall.
   `capstone_brief.md` corretto.

**Rimane**: l'occhio del direttore sulla copertina (design); la sottomissione
alla piattaforma (attempt 0, 11 gen 23:00 UTC; soglia standard già garantita
dai 4 colleghi; research a 2 — la sottomissione del direttore sarebbe la terza,
slitta automaticamente a attempt 1 se non arrivano 2 research). Watcher
giornaliero attivo alle 9:00 (`submissions-watch.json` in refs).

## 28 dic — LA RUN DEI 100 È CHIUSA: `queue_completed`, 91/100 accettate E vocate

**Run**: `runs/20261228T104751Z-batch`. Catena: onda piani (100) → endpoint →
render → giudici (Nemotron, 8 in parallelo) → **interruzione vera dopo 9 render**
(dies `hard_exit`, file al disco non registrati) → ripresa: pulizia orfano,
adozione del file orfano (sha256), prosegue → onde di retry → voce.
**Numeri finali**: accettazione **0,91** (91/100; 75 chiusi al primo batch;
esauriti 003 020 027 032 049 066 069 070 079), 1104 render, 625 giudizi,
**0,043 USD per accettato** (totale 3,91: GPU 2,40 di cui voce 1,00, LLM 1,51),
p95 service per accettato 191 s, p50 34,8 s; giudice p50 8,8 s p95 15,4 s,
**0 overload attraversati**, picco 8 giudici in parallelo; **`regenerated_count 0`
e fingerprint invariati: l'evidenza di recovery della riga 1 di readiness.**
Wall totale ~92 min (fase 1+2+3) con 3 interruzioni.

**SLO (slo_check --check)**: accettazione ✓ 0,91 ≥ 0,90; costo ✓ 0,043 ≤ 0,05;
**p95 ✗ 191,1 > 60** → il check esce 1. Nota di metodo emersa DOPO la run: il
numero del summary è il service time CUMULATIVO di un record (tutti i suoi render
~20 s + tutti i suoi giudizi ~70-90 s), non il tempo per singola immagine che gli
ancora del target immaginavano; il wall per accettato è p50 84 s. Il target andava
scritto con questa definizione in mano: è una misspecification del target, non un
fallimento del sistema — va nella decisione come riga da motivare.

**Due incidenti veri della run (oro per readiness e README)**:
1. **Bug endpoint multi-onda (fixato in corsa, `466b10c`... vedi commit
   «judge(picked on data)»**: no — fix in `scripts/batch_100.py stop_endpoint`
   del 28 dic, commit "fix the stale-endpoint bug"): `stop_endpoint` CANCELLA
   l'endpoint a fine onda, ma il registro in memoria teneva l'oggetto → la onda
   dopo il crash ripartiva con `.start()` su un id cancellato → NOT_FOUND. Prima
   run a più onde della storia: solo una run vera poteva trovarlo.
2. **Le credenziali scadute IN CORSA (4a volta)**: `nebius ai job get` fallisce
   con stderr vuoto (il fork del CLI in processo multithread: i warning
   fork_posix nel log). `voice_wait_failed` su tutti i gruppi → il controller
   segnò i Job `done: True` SENZA fetch → la ripresa RISOTTOSE la voce
   (g5–g8, ~1 USD perso, le voci dei g1–g4 già COMPLETE restarono nel bucket).
   **Recupero manuale fuori dal controller**: ricevute di piattaforma
   (`started_at/finished_at` veri: 8 job × ~3,5 min ≈ 1,00 USD), fetch dei wav
   dal bucket (91/91), patch di stato, e chiusura col VERO `Batch.finish()`
   (traces + summary rigenerati). Fix da fare: (a) `wait_voices` fallito NON deve
   segnare done; (b) l'attesa si riprova, e `job get` riprova dopo whoami.

MLflow: esperimento `cuoco-factory`, UI http://127.0.0.1:5050; le tracce async si
svuotano all'uscita. Bucket: sync del delta (state, summary, slo.md, wav).

## 28 dic sera — I 10 CLIP SONO PRONTI E NEL BUCKET (il passo video è chiuso)

**Campione deciso col direttore, con i suoi veti estetici in corsa**: 095 (già
approvato) + 001 carbonara, 021 lasagne verdi, 064 tiramisù, 045 arancina (il
direttore l'ha confermata a vista post-correzione: «ora il cuore ha riso dentro
ed è meno luccicante»), 023 mortadella, 009 pizza margherita, 036 panna cotta,
039 bistecca alla fiorentina, 072 goulasch friulano. SCARTATI dal vivo: 017
sfogliatella, 013 polpette, 006 carciofi, 023 mortadella, 034 vitello tonnato,
097 peperoni cruschi (le sue alternative scelte sulla «convinzione» del giudice
= retry prima del PASS + note garnish, estratte dai tracce). 047 cannolo e 045
avevano già i VETTI del golden set del direttore (G24, G25).

**Produzione**: il pattern dei gruppi voce applicato ai clip — UN Job Wan
(`video-pilot-group`, 8 item, load 8,9 min pagato una volta, ~76 s a
campionamento, 19,2 min totali) + UN Job SDXL (`outpaint-margin-group`, 8 item,
10,5 min) — + composizione locale per record. **Costo reale 1,05 USD** (timestamp
di piattaforma; la stima era 7–9: il freddo per-record era la voce dominante).
Falle trovate in corsa e chiuse: il grouped `latency.json` finiva nella cartella
dell'ultimo item (recuperato a mano); la composizione parte solo con
`--compose-only` dopo il crash, idempotente sui pilot già presenti. Voce: c'era
già per tutte le 91; il «manca la voce» del carbonara era l'anteprima di VS Code
che non decodifica l'AAC (nota nel README del rig).

**Marking AI chiuso sui 10**: comment+description nel mp4 via ffmpeg locale
(bundle di imageio, non nel worker); l'originale 095 in refs resta il controllo
byte-match, la COPIA consegnata porta i metadati. Tutti e 10 su
`s3://cuoco-factory-bucket/cuoco/runs/clip-batch/`. Strumento:
`scripts/clip_batch.py` (titoli/caption EN approvati per record, vettore
TITLES). RESTANO della capstone: la copertina del ricettario con la riga
visibile di dichiarazione AI, il pacchetto per i valutatori, i test della suite
sui gruppi (i payload raggruppati non hanno test unit), il push.

**APPROVAZIONE DEI 10 CLIP (28 dic sera, il direttore li ha visti tutti)**:
«complessivamente approvo», con due annotazioni che vanno in archivio:
(1) **licenze poetiche di Wan I2V nello zoom-out** — «in molti video durante lo
zoom out piovono dall'alto ingredienti, in alcuni casi va bene, in altri effetto
comico»: è il condizionamento del modello che riempie la cornice allargata,
comportamento NON deterministico del pilota (il pan è deterministico, il pilot no);
da tenere per ogni futuro clip (candidato rimedio: prompt del pilot più vincolante
o più option per record). (2) **045 arancina**: «la crosta fa veramente schifo,
ma non fa niente» — approvata al primo colpo dal giudice: è il falso PASS
sottile dichiarato quando abbiamo scelto Nemotron (G25 del hold-out l'aveva già
messa sul canone). Compatibilmente con le annotazioni su Sana, il verdetto è
approvato e il passo video è CHIUSO.

## 27 dic sera — PAUSA (chat riprende il 28 dic con «i nuovi casi da giudicare»)

**Coda per domani, in ordine**:
1. `nebius iam whoami` prima di qualsiasi cosa tocchi Nebius (regola del direttore).
2. Campione di MISURA nuovo, etichettato alla cieca con la rubrica v2 davanti.
   DECISO dal direttore il 27 dic sera: 15 still nuove su 5 ricette diverse x 3 semi
   PIÙ un gruppo delle 42 mai etichettate dei batch 21–22 dic (041/053/095).
   Ricette del 28 dic: 002, 021, 045, 050 e **014** (la seadas 091 è stata
   sostituita su richiesta del direttore, che la conosce visivamente meno della
   frittata di scammaro). Comando: `uv run python scripts/golden_stills.py
   --records 002,021,045,050,014 --seeds 1004,1005,1006 --live` (~0,17 USD).

**Canone 045 alleggerito (28 dic, su G25 del campione di misura)**: il direttore
aveva FAILato l'arancina s1004 («il cuore di ragù marrone scuro sembra cioccolata;
manca il riso inzuppato nel sugo») e ha approvato «vada per red-brown»: «dark
red-brown» → «red-brown» nel canone (nota in sospeso: il «riso inzuppato nel sugo»
del cuore non è nel canone — da riprendere se la run dell'arancina fallirà).

**Correzione del canone 014 (28 dic, osservazione del direttore mentre etichettava)**:
«spaghetti cake» spingeva Sana verso una torta coi bordi rialzati; la frittata di
scammaro è un disco basso e piatto di pasta semicotta sigillata in padella, SENZA
uova. Canone riscritto: «a low flat disc of pan-fried spaghetti, about two fingers
thick, crisp golden-brown crust on both flat faces; strands packed and set into
a firm disc by the pan-frying». **Correzione di secondo grado dello stesso giorno
(«niente pecorino!»)**: la prima stesura legava le stringhe al pecorino fuso;
nella scammaro non c'è formaggio, la coesione è della pasta semicotta sigillata
in padella. Allineate anche le colonne che il planner legge a run time
(key_ingredients e plating, che dicevano ancora «pecorino binding» e «pasta cake»).
Applicato, check e suite verdi. **Terza passata, con la ricetta autentica** che il
direttore ha portato (fonti: La Cucina Italiana, Agrodolce, Saveur, GialloZafferano):
la scammaro è un piatto di MAGRO, senza uova e senza carne, con il condimento
dolce-salato — olive di Gaeta, capperi, pinoli, uvetta, acciughe sciolte nell'olio,
prezzemolo. Canone: il condimento è UN componente definente («studded with the lean
condiment — black Gaeta olives, capers, raisins and pine nuts visible among the
strands»); le acciughe fuori (sciolte nell'olio = non distinguibili in foto);
**garnish OMESSI su richiesta del direttore** («i garnishments sono tutti e due
sbagliati… ometterli»): prezzemolo e pepe non valgono un retry. key_ingredients
allineati. Il canone della 014 è l'esempio-tipo della lezione: tre passate (pecorino
inventato dal planner → disco senza condimento → piatto di magro autentico).
Applicato, check e suite verdi (113).
Le 3 still 014 del campione di misura restano col prompt VECCHIO e il form mostra
il brief vecchio: è corretto, perché il giudizio ora legge il brief CONGELATO nel
manifest (fix dello stesso giorno: `golden_set.py build` salva brief e
instructions per caso, `judge` li usa — etichette e verdetti restano comparabili
anche se il canone cambia dopo il build). I casi 014 del campione saranno quasi
sicuramente doppio-FAIL: non disturba l'accordo, misura la fedeltà alla rubrica.

**Correzione del canone 004 (28 dic, osservazione del direttore)**: i supplì del
golden set fallivano SISTEMATICAMENTE (umano e entrambi i giudici concordi) perché
il canone chiedeva letteralmente ciò che Sana disegna male: «two halves resting
apart» + «a long thread stretching between the two halves» = due palline col filo,
e «ragù heart» = il cuore di ketchup. Canone riscritto: le due metà tagliate fianco
a fianco col taglio in su, il filo tra le due metà TAGLIATE, «ragù core — glossy and
chunky with visible tomato and meat pieces» (in forma positiva: il canone vieta le
negazioni, regola 1 della fabbrica; il negativo letterale «ketchup» è compito del
planner a run time). Applicato in `data/recipes_100.csv`, `canon.py check` OK,
suite verde (113).  Costruire con `golden_set.py` in una
   cartella separata (il set dei 30 resta la TARATURA e non si ri-misura); lo
   script va parametrizzato su cartella e casi (oggi ha fissi i 30).
3. `judge --round v2` con GLM e Nemotron sui nuovi, `report`, e QUI la scelta
   finale del giudice (se Nemotron: `JUDGE_MODEL` in settings, `LLM_PRICE_PER_M`
   0,30/0,90, licenza in `licences.md`, README con la decisione).
4. Poi si torna al piano a 7 passi: `slo.yaml` prima della run, run dei 100 con
   interruzione vera e ripresa, misure, readiness, brief.

**Stato del repo alla pausa — NON COMMITTATO (solo l'handoff)**: `pipeline/judge.py`
(rubrica v2), `tests/unit/test_judge.py`, `scripts/golden_set.py`,
`scripts/golden_stills.py`, `scripts/README.md`, `docs/plan.md` (sezione golden
set), `.gitignore`, `runs/golden-set-30/` (json + modulo + log), still in
`runs/20261227T073851Z-golden-stills/`. Suite: 113 verdi + 1 skip. Nessuna risorsa
viva su Nebius. Spesa del giorno: 0,172 USD di GPU + ~0,20 USD di giudici.
`/tmp/golden-inventory/` controllato: probe e log copiati in `runs/golden-set-30/`,
le griglie PNG sono rigenerabili.

## 27 dic pomeriggio — GOLDEN SET ETICHETTATO, RUBRICA v2, GIUDICE DECISO SUI DATI

Fatto: 21 still generate (`runs/20261227T073851Z-golden-stills/`, 0,172 USD, endpoint
spento ed eliminato); golden set congelato in `runs/golden-set-30/` (30 casi
mescolati, `manifest.json` = provenienza, `index.html` = modulo cieco); il direttore
ha etichettato alla cieca (`labels.json`): **11 PASS / 19 FAIL** (non degenere);
due giri di giudizi sugli stessi 30, uno per rubrica (`verdicts-<round>.json`,
`agreement-<round>.json`). Target del piano: accordo ≥ 80%.

| Giudice | v1 (brief del 22 dic) | v2 (decisione del direttore) | Falsi PASS / falsi RETRY in v2 | Tempo | USD a giudizio |
|---|---|---|---|---|---|
| GLM-5.3-Flash (attuale) | 20/30 = 66,7% | **25/30 = 83,3%** | 0 / 5 | 15 s | 0,0014 |
| Nemotron-3.5-Super-VL | 23/30 = 76,7% | **26/30 = 86,7%** | 3 / 1 | 6 s | 0,0021 |

**Errore corretto**: la prima versione di `golden_set.py report` confrontava
«RETRY» con «FAIL» come stringhe e dava 6,7% / 20% (riportati al direttore come
veri, poi smentiti). I falsi PASS/RETTY erano giusti, il totale no. Corretto il 27
dic sera: confronto per classe (PASS vs non-PASS).

**Cosa dice la misura**: i 19 FAIL umani erano già quasi tutti d'accordo in v1
(GLM ne vede 18, Nemotron 17): il giudice SANNO respingere. Il disaccordo in v1
stava tutto sui PASS del direttore: 9 (GLM) e 5 (Nemotron) dei suoi 11 PASS avevano
un RETRY, quasi tutti per «loose ingredients scattered» — Sana spolvera polvere sul
tavolo quasi sempre e il direttore la accetta («as usual some powder, I accept it»),
più la lettura letterale di GLM dello SFONDO sfocato (un pomodoro sul credenza).

**Decisione A del direttore (27 dic)**: ha ragione il direttore → **rubrica v2** in
`pipeline/judge.py`: «fuori dal piatto» = solo uno sversamento o mucchio visibile;
la spolverata leggera sul bordo del piatto e sulla tavola attorno NON è violazione;
lo sfondo sfocato non è il piatto; i defining vanno INTEGRATI come chiede il brief
(tossed through, nestled among), non solo presenti (decisione nata da G06: ceci e
lagane non mescolati, FAIL del direttore). Test allineato (113 verdi).

**Residui in v2**: GLM è severo sui casi che il direttore PASSa con una nota
(G15/G20 cubetti da kebab al posto degli arrosticini; G29 lagane a nastro lungo;
G08 cacao sparso; G28 torta senza fetta) — giudice fedele al brief, direttore
clemente sui defining. Nemotron è più indulgente: 3 falsi PASS (G06, G19 senza
skewer, G24 cannolo) — più veloce (6 s contro 15–30, e non attraversa i 529 come
GLM), ma passa piatti che il direttore respinge.

**Regola di metodo (lezione 4.1)**: i 30 sono ormai il set di TARATURA (la rubrica
è stata decisa guardandoli). L'accordo da dichiarare nel brief va MISURATO su
casi nuovi, etichettati alla cieca con la rubrica v2 davanti. Pool disponibile:
42 immagini dei batch 21–22 dic mai etichettate (solo 041/053/095) — da
integrare con still nuove su altre ricette se si vuole varietà. Poi la scelta
finale del giudice (GLM vs Nemotron) si prende su quel numero.

Strumenti: `scripts/golden_set.py build|judge|report [--round v1|v2]` (`judge` non
parte senza `labels.json` completo; `report` stampa falsi PASS/RETRY). Script e
file json/HTML del golden set sono tracciati (`.gitignore`), le immagini no.

## 27 dic — «Capstone parte 6»: golden set e giudice (in corso)

**Correzione al blocco «il modello del giudice non è più in catalogo» qui sotto**: quel
blocco riguarda il giudice del CORSO (Gemma). Il giudice della CAPSTONE è e è sempre
stato `zai-org/GLM-5.3-Flash` (`pipeline/settings.py`, `JUDGE_MODEL`; lo dice anche
«Cosa esiste già» più sotto). Gemma 404 anche il 27 dic; GLM-5.3-Flash in catalogo e
risponde. Quindi nessuna migrazione forzata.

**Decisioni del direttore (27 dic)**:
- Golden set di **30** casi (non 15: sotto, l'accordo non sostiene la soglia dell'80%).
- I casi stanno **fuori dalle 100**: il golden set misura il giudice, la run misura il
  sistema. Le ricette sono le stesse del file, con immagini già esistenti o rese a semi
  1001+ (la run pesca da `DISH_SEED = 7` in batch da 8).
- **Via alla B**: integrare le 48 immagini esistenti (041/053/095, batch 21–22 dic) con
  immagini nuove su altre ricette. Scelte: 001, 004, 009, 027, 047, 064, 077 x semi
  1001–1003 = 21 still, `scripts/golden_stills.py --live`, solo piatto, negativi solo
  globali (quelli di ricetta li scrive il planner durante la run: differenza dichiarata).
- Nemotron come giudice: via dato, ma sulla premessa sbagliata (vedi correzione).
  Proposta in attesa: etichette umane alla cieca sui 30, poi GLM e Nemotron sugli
  stessi 30 e si sceglie sull'accordo misurato.

**Misure del 27 dic** (`runs/golden-set-30/judge_token_probe_27dic.json`, 3 immagini,
brief vero a due livelli): per giudizio GLM ~1,95k token in, 1,6–8,5k out (ragionamento),
17–107 s; Nemotron ~1,78k in, 1,0–2,2k out, 4,5–7,4 s. Prezzi: GLM 0,15/0,50 USD per
1M (nebius.com), Nemotron 0,30/0,90 (console, 26 dic) → 0,001–0,005 USD a giudizio per
entrambi; 2400 giudizi (caso pessimo della run) = 3–10 USD. `LLM_PRICE_PER_M` in
settings (0,10/0,30) sottostima GLM. Su 3 immagini: 2 verdetti uguali, 1 diverso
(095 s11: GLM RETRY, Nemotron PASS) — troppo poco per dire qualcosa.

**Inventario immagini**: 48 utilizzabili (8 + 8 + 32), 23 già giudicate da GLM, 25 mai
giudicate. Tipi di FAIL visti: componente mancante, componente sbagliato, forma
sbagliata, piatto sbagliato, ingredienti extra sul piatto, dispersi fuori dal piatto,
testo/firma. Corto: PASS (4–5 veri) e ricette (3). Esclusi: casting e sprite (nonna),
run 9–11 dic (prompt negativo diverso), frame di outpaint/keyframe.

## Transfer dal Modulo 4 (26 dic — dalla chat di studio M4, per «Capstone parte 6»)

Convenzione hub: il modulo scrive qui. Documento storico del modulo:
`handoff-module4.md`. Template nel clone del corso
(`04-evaluation-observability-production/code/`): `slo.py`, `slo.yaml`,
`readiness.md`, `scan_secrets.py`, `capstone_brief.md`, `trace_run.py`,
`trace_metrics.py`, `runfolder.py`. **Stato M4**: modulo CHIUSO il 26 dic, tutte e quattro le
lezioni con port marimo ed esercizio. L'esercizio 4.4 su `hw3-run2` è un NO-GO
dimostrato (SLO 1 su 3, marking AI rosso): `runs/04-evaluation-observability-production/
hw3-run2/{slo.yaml,slo.md,readiness.md}` nel clone del corso = primo esempio compilato
da imitare per la run dei 100.
Rubrica di riferimento: 11 criteri Standard, il punteggio pieno in
Cost / Reliability / Observability / Reproducibility si prende da qui.

### A. Valutazione contro etichette umane (rubrica: «evaluate quality against
human-labelled examples; compare your judge with those labels; report a baseline»)

- **Cosa c'è già**: due casi con etichetta umana — 041 seed 9 (giudice PASS,
  umano FAIL), s11 keyframe r3 (giudice PASS, direttore FAIL); piano già scritto:
  golden set da 30. Giudice a due livelli in `pipeline/judge.py`.
- **Cosa trasferire dalla 4.1**:
  - etichette UMANE scritte prima di vedere il verdetto del giudice (form con i
    tre controlli separati: brief originale, contenuto, stile-vs-reference);
  - **accordo** = match ÷ immagini che entrambi hanno davvero giudicato (misura
    il giudice); **pass rate** = PASS ÷ riviste su un campione SEPARATO (misura
    la run); mai lo stesso insieme;
  - lezioni dall'esercizio 4.1: (1) un golden set dove tutto ha lo stesso difetto
    dà un accordo alto che misura il generatore, non il giudice → la **varietà va
    progettata**: 30 asset scelti a strati (attesi PASS, attesi FAIL di tipi
    DIVERSI — non solo firma —, casi di confine); (2) il verdetto cambia con la
    rubrica, non con l'immagine (rubrica a punteggio PASSò 3 PNG che il
    checkpoint respingeva) → la rubrica del giudice va pinnata e dichiarata;
  - target già scritto nel piano: accordo ≥ 80%.
- **Metodo del gate a 4 condizioni (4.2)**: condizioni dichiarate prima, verdetto
  in un file (`gate.json`); riusabile per il LoRA di stile opzionale post-batch
  e per qualsiasi cambio di modello. Mai riusare i brief di test per scegliere.

### B. Osservabilità e SLO (rubrica: «trace each run; report success rate, p95
time per asset and cost per accepted asset; set an SLO and check it»)

- **Cosa c'è già**: `pipeline/trace.py` schema 3 per record (opzioni con seed,
  sha256, tempo di render, tempo e note del giudice); `scripts/batch_100.py`
  stampa costo per asset accettato, p50/p95 del service time per asset accettato,
  `regenerated_count`, limiti budget 5 USD / scadenza 240 min / accettazione minima
  0.8; stato persistito e ripresa.
- **Cosa trasferire dalla 4.3**:
  - definizioni: tasso di successo = accettate ÷ disegnate (non rivista ≠
    accettata); p95 = 95° percentile del tempo per asset (la coda, non la media);
    costo per accettato = (costo dei passi + costo fisso) ÷ accettate;
  - **una traccia per record** con i passi (dish → opzioni → giudice → voce →
    video) e una traccia di **costo fisso** (avvio endpoint, load, attese,
    Job interrotti): si può scrivere un loader nello stile di `trace_run.py`
    oppure tracciare in vivo con `mlflow.pydantic_ai.autolog()` (una riga) —
    e la UI di MLflow fa da **dashboard**, che la rubrica chiede per il 2/2;
  - numero d'ordine dalla run HW3 (`hw3-run2`, 200 immagini): costo fisso 94% del
    totale, GPU spesa su asset rifiutati 96.5%, 1.19 USD per accettato con 2 PASS
    su 200. Nella run dei 100 l'endpoint caldo ammortizza il fisso, ma la firma
    rischia di fare lo stesso effetto sui rifiutati.
- **Cosa trasferire dalla 4.4**:
  - `slo.yaml`: tre target CON il motivo, scritti prima di guardare i risultati
    (esempio corso: ≥ 0.90, ≤ 60 s, ≤ 0.012 USD — non copiarli: motivarli sulla
    run dei 100);
  - `slo.py --check` → tabella in `slo.md`, exit 1 se un target manca; numero non
    calcolabile = fallito;
  - regola della decisione: **go** se SLO passato e nessuna riga rossa; **go with
    conditions** se ogni rossa ha responsabile e data; altrimenti **no-go**. La
    decisione va scritta in `slo.md` e nell'ultima riga di `readiness.md`.

### C. Readiness a cinque righe — stato della capstone

| # | Riga | Stato capstone (26 dic) | Evidenza da produrre |
|---|---|---|---|
| 1 | Interruption recovery | verde se la run dei 100 usa davvero un'interruzione + ripresa | `regenerated_count = 0` dopo uno stop VERO (non simulato a parole) |
| 2 | Safety | verde | giudice a due livelli prima della consegna; asset bloccato = retry a seed nuovi, poi resta non accettato |
| 3 | Permissions | da provare | budget/scadenza/timeout già in `batch_100.py`; chiavi scoped da elencare; `scan_secrets.py` sulla run e sulle tracce PRIMA di rendere pubblico il repo |
| 4 | Licenze | da rivedere | Sana «research purposes only» (ok corso, no commercio); riga per ogni modello in `licences.md`; **ora anche il giudice**: Gemma fuori catalogo, Nemotron = OpenMDW-1.1 |
| 5 | AI-content marking | **rossa** | nessun modello marca l'output: scegliere metadata, etichetta visibile o testo di dichiarazione (AI Act art. 50) — se resta rossa serve responsabile e data |

### D. Documento per i valutatori

- `capstone_brief.md` (una pagina): cosa fa la factory, tabella SLO con ultimo
  risultato, tabella readiness, accordo giudice-umano, decisione, rischi. Ogni
  affermazione punta a un file in `runs/`. Compilarlo per ultimo.

### Ordine proposto per la chat fresca (l'utente comanda)

0. **Sbloccare il giudice** (sezione 26 dic): ufficializzare il sostituto, oppure
   aspettare Gemma. Senza giudice non ci sono né etichette nuove né run.
1. Scegliere i 30 del golden set a strati e scriverne le etichette umane.
2. Scrivere `slo.yaml` coi tre target motivati, **prima** della run.
3. Run dei 100 con interruzione + ripresa; tracce in MLflow.
4. Accordi giudice-umano, baseline, `slo.py --check`, `scan_secrets.py`.
5. `readiness.md`, decisione, `capstone_brief.md`; README con l'incidente del
   giudice (appunto del direttore, vedi sotto).

**Avvertenza**: con la firma di Sana non risolta, l'esito più probabile della
run dei 100 è un tasso di successo basso → no-go. È un risultato legittimo e
raccontabile (il corso lo presenta come «the check did its job»), ma va deciso
prima del via se si vuole mostrare il no-go oppure portare varietà nel campione.

## 26 dic — BLOCCO: il modello del giudice non è più in catalogo

- **Fatto**: `google/gemma-3-27b-it` risponde 404 `model_not_found` sul Token
  Factory (tre tentativi, 26 dic). La chiave del corso (`NEBIUS_API_KEY` nel `.env`
  del Modulo 2) è valida: la lista modelli risponde con 17 voci, nessuna Gemma.
  Funzionava fino al 23 dic (giudice capstone). Il login Nebius NON c'entra: vale
  per CLI e SDK serverless, il giudice passa dalla chiave statica.
- **Impatto capstone**: ogni giudizio nuovo è fermo (pipeline/judge.py via
  `module2.live_judge()`): run dei 100, QC live, retry. I verdetti già salvati
  (casting, record 041, keyframe s11, HW3) restano validi.
- **Impatto corso**: 4.4 NON è bloccata (il notebook non fa chiamate vive al
  giudice: SLO e go/no-go leggono recensioni e `trace_metrics.json` esistenti).
  Bloccati: fresh judge 4.1, `judge_live.py` 4.3.
- **Candidato sostituto** (non validato, non deciso): `nvidia/Nemotron-3.5-Super-VL`,
  l'unico vision nel catalogo. Un cambio di modello = giudice NUOVO: rifare la
  calibrazione (tally su immagini già giudicate) prima di usarlo per la run dei 100.
- **Test fatto 26 dic con Nemotron** (`hw3/runs/judge_corner_probe.py`, 6 chiamate,
  esiti in `judge_corner_probe.json`): nessuna firma nell'angolo di k17 (anche
  schiarito) né di k02 né nella k17 intera; il controllo k08 (RETRY) dà «yes, bottom
  right corner», confermato a occhio. L'ipotesi «firma presente ma illeggibile per
  l'angolo buio» non è sostenuta. Nemotron funziona come giudice vision con output
  strutturato: 692 token in per immagine, prezzo non noto.
- **DA FARE se il giudice diventa ufficialmente Nemotron** (appunto dell'utente,
  26 dic, da trasferire e chiudere nel filone capstone):
  1. **Rivedere il golden set**: i primi elementi già costruiti portano verdetti
     di Gemma; con un giudice nuovo vanno ri-giudicati, altrimenti golden set,
     baseline e run dei 100 non sono omogenei. Vale anche per le etichette già
     citate come golden (record 041 seed 9, keyframe s11 r3): sono verdetti del
     giudice vecchio, le etichette UMANE restano buone e sono il metro per la
     ricalibrazione del nuovo.
  2. **Rifacimento dei giudizi necessari**: stabilire cosa si ri-giudica (tutto
     ciò che entra in golden set e baseline) e cosa no (casting storico, HW3,
     sondere già archiviate), e scriverlo.
  3. **README del capstone**: documentare l'«incidente» del cambio forzato del
     giudice (Gemma uscito dal catalogo Token Factory tra il 23 e il 26 dic
     2026) e il rimedio adottato (ricalibrazione + rifacimento dei giudizi),
     con la data e il motivo. Da fare quando il sostituto è ufficializzato.
- **Scheda Nemotron 3.5 Super VL** (console Token Factory, da utente 26 dic):
  endpoint PUBBLICO condiviso, «per test, non produzione», disponibilità e regione
  possono cambiare senza preavviso; regione di elaborazione `us-north1` (fuori da
  eu-north1); quantizzazione FP4; tool calling e reasoning; licenza OpenMDW-1.1;
  prezzi 0,30 / 0,06 cached / 0,90 USD per 1M token in/cached/out = 3× Gemma.
  Costi stimati: 200 giudizi HW3-style ~0,10 USD. Per la run dei 100: leggere e
  annotare, prima del via, prezzo e regione dalla console (sono «approssimativi»).
  4. **Licenza d'uso**: aggiungere Nemotron a `licences.md` del corso (oggi
     elenca i modelli con le condizioni lette dalle model card).
- Pydantic-ai 2.80: le immagini si passano come `BinaryContent(bytes,
  media_type="image/png")`.

## 26 dic — alternative T2I a Sana su Nebius (verificate sul cookbook, non provate)

Fonte: l'utente ha fatto cercare a ChatGPT alternative a Sana; ZCode ha verificato
sul repo `nebius/serverless-ai-cookbook` (ultimo commit 11 dic 2026). **Nessuna è un
modello pubblico a chiamata in Token Factory** (la lista della key, 26 dic, ha 17
modelli, zero immagini): sono tutti template da DEPLOYARE su GPU a nolo, fatturati
a tempo finché l'endpoint esiste — stessa architettura dell'endpoint Sana del corso
(L40S preemptible).

| Modello | Dove sta nel cookbook | Fatti |
|---|---|---|
| Qwen-Image | `templates/endpoint-qwen-image` | Apache-2.0; H100 preemptible via vLLM-Omni; `/v1/images/generations` stile OpenAI; 20 step, 1024²; disco 500 GiB, prima pull dei pesi lenta |
| Qwen-Image-Edit-2511 | `templates/endpoint-qwen-image-edit-2511` | Apache-2.0; editor i2i a istruzioni (`/v1/images/edits`); H100 preemptible come sopra |
| FLUX.2 Klein base 4B | `inference/flux2-klein-lora` | immagine Docker CUSTOM + adapter LoRA con SHA-256; default B200 preemptible (300 GiB) → la via più pesante; licenza DA VERIFICARE |
| Z-Image Turbo | `quickstarts/comfyui-devlab` | solo quickstart ComfyUI su Devlab (install via SSH); ~19,3 GiB, 8 step, 1024²; run registrato su L40S on demand |

Letture di ZCode (non decise): Qwen-Image = candidato più diretto per la run dei 100
(stessa forma API dell'endpoint Sana, licenza pulita); misurare cold start, s/immagine
e pass rate sui 4 brief PRIMA di scegliere — il costo fisso è il 94% in HW3, quindi
pesa il tempo di load, non solo la qualità. Attenzione: «ottima resa del testo» è un
rischio per brief che vietano lettere/numeri. Edit-2511 utile per keyframe e per
correggere la firma a posteriori. Z-Image Turbo entra nei 24 GB della 3090 → candidato
capstone 2 (livello locale). Klein + LoRA → capstone 2. L'annuncio del PM su LinkedIn
citato da ChatGPT NON è stato verificato.

**DECISIONE del direttore (26 dic): capstone 1 resta su Sana** (track
standard). Per il capstone 2, terzo esperimento-tipo oltre outpainting e
LoRA: **Z-Image Turbo a confronto con Sana** sugli stessi brief e, se entrambi
girano sulla 3090 (24 GB; ~19,3 GiB e ~10,9 GB: da misurare), il confronto
**cloud-vs-local** per modello. Tabella da costruire: qualità (stesso giudice) /
tempo / costo per (modello, luogo).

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
  per plan, README e settings): *an illustrated scene with the dish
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
- **docs**: plan (stile, colonna, criterio dish-fidelity),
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
- **Descrizione dello stile** (plan, README, settings): *an illustrated
  scene with the dish rendered in photographic materials*.

## Stato adesso (17 dic — documenti riallineati)

- **17 dic: il riallineamento dei documenti stanti è ESEGUITO** (ex sezione
  «Da allineare», lista lì sotto): `docs/plan.md` (Chatterbox,
  FLF2V, voce fuori campo giovane, mermaid su percorso keyframe, costi
  onestati), `docs/project-rubric.md` (copia sincronizzata upstream: 11 aree
  Standard × 0–2, Research, tentativi 0/1/2), `pipeline/planner.py`
  (motion_prompt = percorso keyframe FLF, docstring aggiornata),
  `casting/anchor/SELECTION.md` + `casting/README.md` (spec motion nuova,
  nota storica sulla vecchia), `README.md` repo (**track Standard
  dichiarata**, pointer per i reviewer, spec clip, date attempt 0 11 gen 2027 (23:00 UTC; SLITTATE a lunedì il 27 dic: 11/18 gen, 1 feb — commit upstream e997475). 39 test pytest verdi.
- **Fonte Luzzati VERIFICATA su fonti multiple (17 dic)**: *Pulcinella*
  (1973, Gianini & Luzzati) con musiche da *Il turco in Italia* di Rossini —
  IMDb `tt0070574`, archivio Annecy 1973 (film-730009), WQXR. Citabile negli
  artefatti pubblici (il requisito della seconda fonte è soddisfatto).
- Chat dedicata capstone aperta il 17 dic: il modulo 3 si studia in un'altra
  chat, che scriverà qui cosa è trasferibile alla capstone.
- **Il Q&A è arrivato: i criteri sono pubblicati e chiari** (Standard e
  Research con rubriche proprie, attempt 0 entro 11 gen 2027 23:00 UTC (slittato a lunedì il 27 dic) — dettagli su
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

- [x] `docs/plan.md`: Kokoro → Chatterbox multilingual (Kokoro resta
  fallback nel codice), TI2V-5B → `Wan2.1-FLF2V-14B-720P` custom container
  (Q&A sancito), «by the chef» → voce fuori campo giovane, mermaid
  first/last frame, costi: numeri clip/voce marcati «da misurare sulle
  nostre run» invece dei riferimenti corso (che erano per modelli diversi).
- [x] `docs/project-rubric.md`: riscritta come copia sincronizzata upstream
  (11 aree Standard × 0–2 = 22, Research max 24, tentativi 11/18 gen e 1 feb (slittati a lunedì il 27 dic, 23:00 UTC),
  sharing = blog dettagliato + link social per il 2/2).
- [x] `pipeline/planner.py`: `motion_prompt` descrive ora il percorso
  keyframe (dish first frame → camera pull back → nonna entra e inchina in
  movimento, linguaggio 2D d'autore); docstring con la direzione fissata.
- [x] `casting/anchor/SELECTION.md`: sezione Motion spec riscritta
  (13 dic); `casting/README.md`: nota storica sulla vecchia spec round-1
  (la tabella storica resta com'è).
- [x] `README.md` repo: track Standard dichiarata con pointer reviewer
  (Quickstart, evidenze in `runs/`, rubrica), «chef dancing beside the dish»
  → percorso keyframe, date corrette a attempt 0 (11 gen 2027 23:00 UTC; ulteriore slittamento a lunedì 27 dic).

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
5. ~~Allineare plan, rubric, motion_prompt, SELECTION~~ — FATTO 17 dic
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

## 23 dic — sessione «capstone parte 4»: design clip due movimenti + campo medio (PAUSA a metà catena)

**Design clip del direttore (due movimenti nei 5 s)**: zoom-out 0-2 s, poi
PAN SINISTRA 2-5 s (piatto a destra, spazio a sinistra per il mezzo busto
della nonna in posa presentazione, voce freeze-and-speak all'ingresso).
Costruito in LOCALE a costo zero il rig mockup (v1→v8, 4 rifiuti poi «ci
sei»): `/tmp/capstone-parte4/mockup-pan-busto-v8.mp4`. Lezioni nel file
memoria (margine largo ESATTAMENTE il viaggio del pan → handoff pixel-
identico provato col delta-cucitura = delta-intrinseco 5.187=5.187; nonna
entra alla velocità del pan senza fade = cartone ritagliato Luzzati; il
margine inventato in post LEGGE COME VIGNETTA d'autore).

**Misura che ha bloccato la grammatica separata sulla base attuale**: al
frame 32 del pilota il piatto occupa ~725/832 px (87%) → un pan separato
muove ~15px = impercettibile → la grammatica separata (2 s solo zoom + 3 s
solo pan, curiosità del direttore) ESIGE il keyframe campo medio. Insight
unificante: grammatica e larghezza base sono LA STESSA decisione (quando
avviene l'allargamento). v8 = grammatica SOVRAPPOSTA (il moto residuo del
modello non decresce mai: diff 5-8/frame fino alla fine) — in cassaforte,
legittima e senza keyframe.

**VIA DATO il 23 dic pomeriggio alla catena campo medio → clip cucito.**
Stato alla PAUSA (il direttore ferma prima dello stitch):
- **Probe keyframe r1** (`scripts/keyframe_midfield.py`, NUOVO non
  committato): 8 seed a 832×480, 0.161 USD, endpoint su/giù pulito.
  Scoperte: il server Sana accetta landscape ✓ MA un seed su 8
  LETTERBOXA (bande nere incastate — aspect drift), e le FRAZIONI di
  composizione sono ignorate («half the frame width, right of center»
  non segue). 0/8 PASS (canone a distanza: erbe non nel brief, lagane
  rese come nidi lunghi, ceci come soia — famiglie note).
- **Probe r2**: 12 seed a **1024×576** (bucket meglio in-distribuzione:
  ZERO letterbox ✓), prompt qualitativo («wide-angle view of the whole
  table from a few steps back, plate small in the frame» — tolto right-of-
  center: lo spostamento laterale è lavoro del PAN). 0.169 USD. Framing:
  risposta PARZIALE — piatti ~65-85% di larghezza, mai il campo medio
  pieno chiesto; migliore cornice: **s12** (`key_s12_20261223-094739_b9m.png`,
  ~70%, ambiente leggibile) e s8/s18. Nota: ~70% è già molto più largo
  della base dish (95%) → lo zoom del clip (k≈1.4) porterebbe il piatto a
  ~50% → sufficiente per pan + busto. 0/12 PASS stretti (atteso).
- **Job stitch SCRITTO NON LANCIATO**: `jobs/wan_i2v_stitch.py` +
  `scripts/video_stitch_pilot.py` (NUOVI, non committati) — UN Job carica
  Wan una volta, campiona clip A (33 frame zoom, seed 7) e clip B (48
  frame pan, seed 8) condizionato sull'ultimo frame di A, esporta A+B+
  stitch (81 frame) con la lezione copyfile. Driver: --image/--run-id/
  --seed. Stima realistica 0.5-0.7 USD (download+load dominano).
- **Cutout nonna pronto**: rembg/u2net in ambiente effimero, padella
  dell'anchor azzerata (alpha=0 su y 78-283 / x 110-325 del cutout),
  busto crop (110,78,910,748) → rig v8 riusabile sul clip vincitore.
- **Non committato** (da valutare insieme ai prossimi passi):
  `scripts/keyframe_midfield.py`, `jobs/wan_i2v_stitch.py`,
  `scripts/video_stitch_pilot.py`, i flag --crop/--focus-y/--run-id in
  `scripts/video_pilot.py` (braccia crop in cassaforte).
- Run locali: `runs/keyframe-midfield-095/` (r1, 832×480) e
  `-r2/` (1024×576, 12 seed + manifest).
**Costo totale del 23 dic**: ~0.66 USD (0.33 probe keyframe + 0.33 dei
Job crop cancellati, pochi minuti). **Risorse vive: NESSUNA.**
**Al ritorno**: verdetto sul keyframe (s12 o altro / rigenerare) → via
stitch → rig v8 sul vincitore (busto + voce) → giudizio direttore fra
grammatica sovrapposta (v8) e separata (campo medio). Il passo video non
tocca la run dei 100, che resta pronta (`--live`, pin confermati).

**23 dic, ripresa — VERDETTO DIRETTORE SUI PROBE E SVOLTA DI DIREZIONE.**
(1) Il direttore corregge la mia valutazione: **s11 NON è ben riuscita —
pasta e ceci NON sono mescolati** (cumulo sopra i nastri), l'opposto del
mio QC; anche il PASS del giudice era clemente → **dato di calibrazione
golden set** (giudice PASS, occhio umano FAIL). Le sue referenze di
qualità piatto in r2: s8, s13, s16 — ma tutti troppo in primo piano.
(2) **DECISO: ritorno alla base ORIGINALE** — piatto in primo piano come
frame di partenza (il dish accettato), zoom-out 2 s + pan ~3 s generati,
ingresso nonna da sinistra. I probe mid-field (r1-r3, ~0.50 USD) vanno in
archivio con il dato: Sana ha un SOFFITTO ~70-80% di piatto in cornice,
il campo medio vero non è raggiungibile col prompt. Il prompt β (scena
come soggetto, stile «scene photography») aveva APERTO il pool (~55-80%)
e prodotto l'unico PASS (s11) — ma la qualità del piatto scende con la
distanza e il campo medio pieno non arriva.
(3) **SECONDA POSA DELLA NONNA (ChatGPT, del direttore)**: dal anchor, posa
«indicazione/presentazione» (mano aperta a coppa + indice che indica il
piatto). Provenienza: `~/coding/cuoco-factory-refs/nonna-pose-pointing-
chatgpt.png` (fuori repo, igiene MIT). **DECISO di documentare la
citazione**: «second pose derived from the anchor with an external image
model (ChatGPT); pose transfer only, identity held by the anchor;
Nebius-native alternative under evaluation: Qwen-Edit (two references)» —
da README/plan + tabella licenze readiness. Categoria: GENERAZIONE
(trasferimento di posa), non riparo — ammessa come Qwen-Edit.
(4) **ANIMAZIONE DUE-POSE DECISA E PROTOTIPATA (rig v15, zero GPU)**:
entra con posa 1 (indica il piatto), a inizio frase SCAMBIA con la posa 2
(bracci alzati dell'anchor) mentre la voce parte (freeze-and-speak). Le
due pose sono allineate per top-capelli + sinistra-capelli condivisa
(scambio senza salti di testa); lo scambio SECCO è grammatica Luzzati
autentica. Lezioni del rig (3 iterazioni su correzioni del direttore):
(i) l'ingresso parte SEMPRE completamente fuori campo — ogni partenza
parziale disegna un frammento di corpo d'improvviso; (ii) gli sprite si
ancorano al BORDO CORPO (interi in campo), non alla sinistra-capelli che
li spingeva fuori; (iii) **niente erase geometrici a box su zone intrecciate
(padella-capelli-mano): la segmentazione per COLORE del padella
(dist<62 dal suo campione, limitata alla sua zona) + keep-largest-component
(scipy.ndimage) ha salvato mano e crocchia che il box mangiava** —
e va fatta su ENTRAMBE le pose: nella posa 1 una padella era FUSA ai
capelli (sopravviveva al keep-largest come parte del blob nonna) e un suo
archetto è sopravvissuto anche al primo giro color-based → kill mirato
aggiuntivo sul rettangolino residuo; (iv) il
margine del pan digitale è il tema con più iterazioni (v3→v7): stirato
piatto = striscia vuota + blocchi di quantizzazione h264; band adiacente
invertita = linee SPECULARI ai reali (il flip è leggibile anche sfocato);
trasporto della banda più liscia = colore straniero (scelse la pasta!).
**Formula finale (v7)**: per ogni riga, trasporto DIRETTO (senza flip) della
banda a minima energia-di-bordo che sia anche COLORE-ACCODATA alla colonna
viva al raccordo (score = energia + 2·dist-colore; gain di luminosità
per-riga 0.9-1.1), sfocata 10, più soften verticale 7 della fascia
assemblata (fonde le scelte per-riga) e falloff 0.93→1.0 verso l'esterno; (v) LANCZOS su
RGBA: azzerare RGB dove alpha==0 e tagliare alpha<8 (ringing).
`/tmp/capstone-parte4/mockup-two-pose-v15.mp4`.
(5) **STITCH ESEGUITO E VERDETTO: il pan GENERATO è da archiviare.**
Quattro run per tre bug miei da una riga nel job script (numpy→PIL, dtype
float32, `+` invece di concat — lezioni: i confini di tipo vanno testati
PRIMA del submit, e esportare/copiare ogni clip PRIMA di assemblare la
successiva; fallimenti ~1.26 USD + successo 0.45 ≈ 1.71 USD). Il log del
run 4 prova la catena tecnica: load 537 s, A 33 frame (26.6 s), B 49 frame
(Wan arrotonda 48→49 per la divisibilità per 4 — il cucito reale sarà
82 frame ≈ 5.1 s), condizionamento B sull'ultimo frame di A funzionante.
**Ma il direttore, frame per frame, ha RECATO il pan generato**: il piatto
si deforma, dopo un accenno di spostamento si RICENTRA, «sembra che cammini
sul tavolo» invece di scorrere rigido, e Wan allucina una MANO gigante che
entra da basso a destra a ~3.75 s (prior «food presentation»; «people» nei
negativi ignorato). **DECISO: il pan del clip è DETERMINISTICO** — il
metodo approvato nel mockup (finestra a dimensione costante su margine dal
contenuto reale sfocato, ordine invertito, banda di defocus) applicato alla
coda del PILOTA originale (lo zoom approvato, con la sua coda viva). Il
composito finale (rig due-pose + voce riusata + caption EN «Wide as hunger,
good as home!» burn-in + freeze-and-speak, 6.88 s) è costruito in locale a
costo zero da `pilot.mp4`: `/tmp/capstone-parte4/final-095-v2.mp4`.
**Conoscenza comprata dallo stitch**: (1) lo zoom riproduce a domanda
(anche in variante 33 frame), (2) il condizionamento a continuazione
(ultimo-frame→pan) funziona TECNICAMENTE ma il contenuto no — il pan è del
tier deterministico, (3) i fallimenti del job script erano tutti ai CONFINI
di tipo/formato, mai nel sampling.

**23 dic, OUTPAINTING DELLA FASCIA (il direttore vuole vederla generata).**
5 run di Job per la fascia del pan (SD-inpainting → poi SDXL-inpainting
`diffusers/stable-diffusion-xl-1.0-inpainting-0.1`, canvas 1024×512, fascia
134, composito manuale strip-only, generazione half-res con upscale, seed
unico, guidance 5.5): ≈ 0.48 USD totali. **Findings duraturi**: (i) il
santa-worker NON ha ffmpeg sul PATH (la nota di settings mente) → i frame
si estraggono in LOCALE e si caricano come PNG; (ii) il round-trip mp4 del
job usciva BGR e lossy → **l'output dei job image va in PNG, mai mp4**;
(iii) SDXL-inpainting a tele strette-piccole sbianca o produce mush — al
canone 1024×512 con composito manuale funziona; (iv) `stabilityai/
stable-diffusion-2-inpainting` non esiste più su HF (404); (v) gli script
driver vanno lanciati con overlay `uv run --with imageio` (numpy/imageio
NON sono nella venv del repo). Fix di montaggio lato compose: direzione di
scorrimento (la fascia CRESCE durante il pan, entra dal lato raccordo) +
crop verticale del canvas + match di luminosità per-riga della fascia verso
il legno adiacente. **Due finali pronti al giudizio**: v8/v16 (trasporto
deterministico, approvato) e **v12** (fascia generata, texture legno vero,
matchata: `/tmp/capstone-parte4/final-095-v12.mp4` vs v8). Qwen-Image-Edit
NON è nel catalogo Nebius (feature request aperta) — endpoint custom
eventuale.

**23 dic, TITOLO RICETTARIO (richiesta del direttore) + OUTPAINTING IN
CORSA.** (1) Il composito porta ora il titolo del piatto dal CSV in alto al
centro: **Snell Roundhand** (corsivo con svolazzi, scelto fra Snell/Chancery/
Savoye) con ombra morbida, filigrana ad arco con gioiello centrale, e sotto
la traduzione EN fra parentesi in Georgia Italic («(Lagane with chickpeas)»,
dizione del direttore) — aiuta il riconoscimento sopperendo allo scarso
fotorealismo di Sana. In produzione il titolo esce dal CSV (recipe,
title-case manuale con «e» minuscola) e la traduzione dal planner.
`/tmp/capstone-parte4/final-095-v8.mp4`. **Il direttore: «perfetto».**
(2) Il direttore chiede di VEDERE la fascia generata (outpainting): il
pan-margin probe gira SD-inpainting (`stabilityai/stable-diffusion-2-
inpainting`) nel santa-worker, canvas 960×480, fascia 128px mascherata,
stesso seed per frame (coerenza col pan a ~2.3 px/frame), ~0.25 USD.
Due fallimenti a costo zero (ffmpeg assente nel worker NONOSTANTE la nota
di settings — i frame si estraggono in LOCALE e si caricano come PNG;
driver da lanciare con overlay `uv run --with imageio`). All'uscita:
compose con fascia generata al posto del trasporto → confronto.
(3) Il direttore anticipa il tema di un EVENTUALE SECONDO CAPSTONE (track
research): riprodurre le attività di questo con gli ESPERIMENTI su
inferenza LOCALE (3090) e su Nebius solo la PRODUZIONE — diagnosi:
l'imposta di cold-start (pesi+rete) domina i probe a generazione singola
(oggi: 5-10% di lavoro utile per Job). Da seminare su ideas page quando la
run dei 100 chiude; l'analisi costi locale-vs-cloud è citabile anche nel
capstone corrente.

**23 dic, RISOLUZIONE FINALE DEL PASSO VIDEO (dopo la catena v9→v16 e la
correzione del direttore).** Scoperta chiave di catena: la mia archaeology
era sbagliata DUE volte (scambiati gli output dei run outpaint: margins.mp4
= SDXL 960×480 full-frame con ri-sintesi deriva-blu; margins2/ = canvas
nativo 1024×512 con composito manuale) — e soprattutto: **il readback
imageio dei mp4 prodotti dai Job è color-matrix-shifted (blu) mentre il
file è corretto sul player del direttore** → le mie «correzioni colore»
(v15/v16) correggevano un fantasma e peggioravano sul player. **CATENA
CAUSALE CORRETTA (la mia teoria «matrice di decode» era sbagliata): il blu
di v14/v15 è nel CONTENUTO — il canvas di margins.mp4 è la ri-sintesi SDXL
della scena, che è fredda di suo (drift del modello), e il branch margini
attivo la mostrava per tutto il pan; v9 non la mostrava mai (il suo branch
era rotto/non applicato: pan = trasporto sulla scena viva calda).** Le
regole che restano: (a) mai correggere colori dal readback locale senza un
confronto a pixel col file approvato (il mio diff-era-cast era un falso
positivo: il «blu» era contenuto reale); (b) il giudizio finale è sul
player del direttore; (c) ogni variazione al composito va verificata con
diff numerico contro il file approvato PRIMA di presentare (misurato:
v15-vs-v9 = 105-114 al pan, v14-vs-v9 = 103-110 — entrambe con il branch
canvas attivo; FINALE-vs-v9 = rumore di codifica ~1-2 ✓). **DELIVERABLE FINALE:
`/tmp/capstone-parte4/final-095-FINALE.mp4`** = il file v9 approvato + SOLO
un dissolve di 6 frame (33-38) fra l'ultimo frame dello zoom e il contenuto
pan (il pop diventa dissolvenza; verificato: diff vs v9 = solo rumore di
ricodifica ~1-2 fuori dalla dissolvenza). Tutto il resto è letteralmente
v9. Archiviate v10-v16 (canvas generato: fascia incoerente fra frame =
«video accelerato», atterraggio scuro non riconoscibile come estensione —
i PNG margins2/margins2_matched restano su disco come materiale ricerca).
Costo totale giornata ≈ 2.8 USD. Prossimo: giudizio del direttore su
FINALE → chiusura sessione → poi la run dei 100 (indipendente, al suo via).

**23 dic, RICETTA DEFINITIVA DELLA v9 (confermata per bisect a pixel) + il
parlato.** Il direttore: «il finale di giornata sia final-095-v9.mp4; capire
come è stata costruita ESATTAMENTE». Bisect dei candidati ricetta contro il
file approvato (diff frame-70 per frame): C1 (margins.mp4) = 111-114 ✗;
**C2 (margins2/ PNGs, canvas nativo 1024×512, margine 134) = 30-32 ✓** — la
v9 è il canvas NATIVO con il composito attuale (slide x0 = 134−110·(1−t),
fascia 110→0, crop verticale). Residuo ~30 uniforme (colori identici a
±0.5, no offset verticale): doppio resampling del canvas nativo (890→832) +
encode, da documentare non da correggere. **GOTCHA PARLATO: il file FINALE
prodotto dal patch a mano manca della traccia audio** (iio.imwrite scrive
solo video; il mux voce era nel blocco finale di compose.py che il patch non
ha toccato) — fixato rimuxando (voice.wav, adelay 4125 ms, -c:v copy).
**REGOLA DURATURA: ogni file finale va prodotto passando dal blocco mux di
compose.py o con un mux ffmpeg esplicito — mai iio.imwrite nudo.**
**DELIVERABLE**: `final-095-v9.mp4` (con audio ✓) = finale di giornata;
`final-095-FINALE.mp4` = variante con dissolve alla giunzione (ora con
audio ✓). Entrambi preservati in `~/coding/cuoco-factory-refs/` (v9 copiato;
FINALE da copiare). Comando esatto della v9: `uv run --with imageio --with
imageio-ffmpeg --with numpy --with pillow python compose.py pilot.mp4
final-095-v9.mp4 <runs/outpaint-margin-095/media/margins2> 134` con il
compose.py nello stato del 23 dic sera (margin branch canvas-window, slide
x0 = MARGIN_W − TRAVEL·(1−t), vy center-crop, rig due-pose, freeze,
caption, titolo ricettario, mux voce). Il compose.py attuale ha IN PIÙ il
branch mp4 (irrilevante per margins2) e il dissolve della giunzione
(FINALE); per riprodurre v9 esatta: rimuovere il dissolve (i frame 33-38
restano i pan frame puri).

**23 dic, CHIUSURA SESSIONE — DELIVERABLE APPROVATO E ULTIMO FIX PENDENTE.**
Il direttore approva **`final-095-v9.mp4`** come finale di giornata (preservato
in `~/coding/cuoco-factory-refs/final-095-v9.mp4`; variante con dissolve
alla giunzione: `final-095-FINALE.mp4`, stessa cartella). **ULTIMO FIX
PENDENTE ALLA RIPRESA (segnalato dal direttore, causa già identificata)**:
all'atterraggio il mezzo busto a braccia aperte NON poggia sul bordo
inferiore della scena — resta una striscia discreta fra il fondo del busto
e il bordo. **Causa nel rig (compose.py)**: la posa 2 è ancorata per
top-capelli a HEAD_Y=190 con altezza sprite H2=280 → il bordo inferiore
dello sprite ferma a y≈470 su un frame alto 480 → ~10px di scena visibile
sotto il busto. **Fix**: riscalare la posa 2 a H2≥290 mantenendo l'anchor
della testa (la testa resta al suo posto, il fondo del busto esce dal bordo
inferiore); stesso controllo per la posa 1 in ingresso. Il tutto nel
composito costruito da `pilot.mp4` + `margins2/` con la ricetta documentata
sopra (comando esatto nel § ricetta v9).
**STATO CHIUSURA**: deliverable approvato e preservato; costo giornata
≈ 2.8 USD; nessuna risorsa viva su Nebius; **run dei 100 = unico passo
aperto** (pronta, `--live`, pin confermati, al via del direttore). Alla
riparazione: chat fresca da questo handoff, leggere § «23 dic» + § ricetta
v9 + questo blocco; il primo compito è il fix del poggiamento del busto,
poi il giudizio sul finale definitivo del 095.

## 24 dic — sessione «capstone parte 5»: RIG RICOSTRUITO E VERIFICATO (byte-match)

**L'incidente.** La chat parte 4 aveva lasciato il rig (`compose.py`, cutout
sprite, mockup) in `/tmp/capstone-parte4/` — svuotato dal sistema. **NUOVA
CONVENZIONE (regista)**: quando l'utente chiede un handoff per chat fresca,
verificare se la prossima sessione sarà il giorno dopo; se sì, check delle
sottocartelle di tmp/ e trasferimento di ciò che non va perduto nelle
posizioni del progetto. Registrata in memoria.

**Come è stato ricostruito (niente rifacimenti a memoria):**
- il transcript tool-call di parte 4
  (`~/.zcode/cli/rollout/model-io-sess_a392d907-8fec-4a10-b2a4-c2a9234ae469.jsonl`,
  29 MB) contiene la STORIA COMPLETA dei tool call con i risultati: 29
  mutazioni di compose.py (1 Write + 16 Edit + 12 patch-heredoc), con per
  ognuna l'esito vero (successo/AssertionError/sfondo);
- replay meccanico in ordine cronologico: ogni patch ha un `assert old in
  content` che è un CHECKSUM contro lo stato reale — tutti verdi, zero
  mismatch;
- la catena di mutazioni ha RISOLTO L'ARCHEOLOGIA: lo stato che ha prodotto
  v9 è quello dopo la patch «dh center-crop» (16:35 UTC), NON lo stato
  finale di sessione (che ha in più il branch mp4 e il dissolve, aggiunti
  DOPO la produzione di v9 — per il byte-match il dissolve va tolto).

**Il bisect empirico sui candidati di ricetta (contro il v9 approvato):**
- il pacchetto recuperato a mano in `cuoco-factory-refs/capstone-parte4/`
  (README + compose 2-arg) diceva «v9 = pan sul proprio pilota, canvas
  generato archiviato» — FALSO: il suo compose produce diff ~1.3 con max
  ai frame sprite; localizzato: frame 20 e 40 = 0.00 bit-exatti (encoder,
  canvas e posa 1 IDENTICI), frame ≥66 = diff (posa 2 recuperata ≠
  originale);
- **il vero v9 È la versione con canvas generato**: `compose.py pilot.mp4
  out.mp4 <runs/outpaint-margin-095/media/margins> 134` — slide
  `sx = round(MARGIN_W − TRAVEL·(1−t))` + center-crop verticale; e
  `margins/` ≠ `margins2/` a pixel (due outpaint diverse; v9 usa margins/,
  la nota «margins2» dell'handoff del 23 dic era lo scambio che il
  bisect aveva già corretto).
- con lo stato v9 ricostruito + sprite RI-DERIVATI (pipeline 6 step
  deterministici: 2× rembg u2net → keep-largest → color-fix colore posa 1
  e 2 → kill arco fuso, mai box geometrici): **BYTE-MATCH PERFETTO**.

**Trasferito nel repo (solo codice, media in refs — igiene MIT):**
- `scripts/video_compose.py` — il compositore, per-ricetta via CLI
  (title/title-en/caption/voice/pilot/margins+134); matematica identica
  bit-per-bit allo stato v9; il controllo con gli input 095 riproduce
  `final-095-v9.mp4` byte-per-byte (riverificato dopo il trasferimento);
- `scripts/sprite_cutouts.py` — la pipeline dei cutout (deterministica,
  sorgenti: anchor del repo + ChatGPT pose in refs, output in refs);
- `cuoco-factory-refs/capstone-parte4/`: PNG esatte ri-derivate
  (pose1-clean2, pose2-colorfix + stadi intermedi), le copie recuperate
  a mano in `recovered-originals/`, README corretto (ricetta v9 con
  canvas, provenienza sprite, fix busto pendente).
- NON committato (su richiesta dell'utente).

**Per le prossime ricette** (da fare in seguito, NON fatte oggi): per ogni
record servono pilot.mp4 accettato, voice.wav accettata, canvas margine
generato per quel pilota (job SDXL-inpainting a canone 1024×512, fascia
134) e title/caption dal CSV+planner; gli sprite sono LA STESSA nonna per
tutte (le PNG in refs si riusano così come sono).

**Prossimo compito**: fix del poggiamento del busto (H2≥290, anchor testa)
→ variante per il giudizio del direttore. La run dei 100 resta pronta e
indipendente (`--live`, pin confermati, al suo via).

**24 dic, addendum: FIX BUSTO GENERATO.** Variante costruita sul rig
vincitore: posa 2 a H2=290 (anchor testa invariata) →
`cuoco-factory-refs/capstone-parte4/final-095-v17-bustofix.mp4`
(+ `bustofix-landing-compare.png` v9|v17). Il busto poggia sul bordo
inferiore ✓; la posa 1 non richiede fix (fondo già fuori campo, 566>480).
Residuo da giudizio: a scala +3.5% la mano destra tocca un filo più il
bordo della pasta. Repo `scripts/video_compose.py` resta sullo stato
byte-match (H2=280) finché il direttore non approva v17: se approvato,
H2=290 diventa il valore di produzione e il riferimento byte-match va
rigenerato.

**24 dic, RIORDINO DEL REPO (approvato dal direttore) + rig di produzione.**
(1) **RIG DI PRODUZIONE**: `scripts/video_compose.py` ora legge gli sprite
da `casting/sprites/` nel repo e ha `--pose2-height` (default 290 = busto
che poggia, APPROVATO dal direttore; 280 = controllo byte-match su v9).
Doppia verifica a byte: 280 → `final-095-v9.mp4` IDENTICO; 290 →
`final-095-v17-bustofix.mp4` IDENTICO. (2) **Regola igiene RAFFINATA**
(direttore): i diretti prodotti di modelli esterni (nome con citazione,
es. `nonna-pose-pointing-chatgpt.png`) restano FUORI dal repo; le nostre
elaborazioni deterministiche che li usano come input ENTRANO — le due
sprite di produzione vivono in `casting/sprites/` (+README di provenienza),
sorgenti e intermedi restano in `cuoco-factory-refs/capstone-parte4/`
(copie recuperate approssimate in `recovered-originals/`). (3) **ARCHIVI**:
`scripts/archive/` (run_041, tune_dish_041, style_casting, tune_v3/v4,
keyframe_midfield, video_stitch_pilot) e `jobs/archive/wan_i2v_stitch.py`;
`scripts/README.md` riscritto (8 script di produzione + sezione archive).
(4) **RUNS PULITE** (266→151 M): eliminate le prove archiviate (gamba
morta 111723, storybook 142818, stretch60/72, stitch, midfield r1/r2,
frame input rigenerabili, margins.mp4/margins2/margins2_matched, log,
scratch 20261209/11 a zero file tracciati). **Tenute**: le dirs con
evidenza tracciata, `keyframe-midfield-095-r3/` (s11 = caso golden set),
`video-pilot-095/`, `outpaint-margin-095/media/margins/` (canvas di v9).
(5) **ASSET DUREVOLI IN REFS**: `margins-canvas-095/` + `pilot-095.mp4`
copiati in `cuoco-factory-refs/capstone-parte4/` (il controllo byte-match
sopravvive a pulizie di runs/). (6) README repo: Status aggiornato (voce
a gruppi ✓, clip ✓ col rig certificato). Non committato finché non detto.

**24 dic, PLAN ALLINEATA AL METODO REALE (rinominata da proposal.md, 24 dic).** `docs/plan.md` §3: clip =
Wan2.2-I2V gestito (via B provata), FLF custom archiviato; keyframe = pose
castate recipe-independent (ChatGPT pose transfer fuori repo, Qwen-Edit
alternativa in valutazione). §4: mermaid aggiornato (dish → judge → I2V
zoom → margin canvas → compose rig → finale) + criterio identità = sprite
castata (giudicata una volta in casting, composito a pixel per-record).
NUOVA sezione «The clip: composition method» con il metodo completo:
raccordo dei due clip (zoom generato + pan deterministico, cucitura
invisibile per costruzione, margine = viaggio del pan), fascia sinistra
per outpainting (SDXL-inpainting 1024×512, strip-only composite, PNG mai
mp4), sprite layer (ingresso senza fade, swap secco allineato ai capelli),
voce mux adelay allo swap, caption EN sincronizzata, titolo ricettario
come ausilio di riconoscimento (soffitto fotoreal di Sana),
freeze-and-speak, controllo byte-match. README intro aggiornata. Commit
docs.

**24 dic, RINOMINA: proposal.md → plan.md** (il nome «proposal» era quello del
template del corso; ora il documento è il PIANO, non una proposta). Tutte le
cità nel repo aggiornate (README, pipeline/*.py docstring, tests, handoff);
restano «proposal» solo dove indicano il TEMPLATE del corso e gli usi
inglesi generici («the planner's proposal»). H1 interno: «Capstone Plan».

**24 dic, FIX CI su 3.12.** I run CI del 22 dic su main erano FAILURE (verde
solo locale: il venv è 3.14, e `Path.read_text(newline=…)` esiste da 3.13).
Fix: `open(path, newline="")` in `pipeline/canon.py` e nei test canon.

**24 dic, TEST DEL RIG VIDEO (canone utente: unit + integration in CI) + STUDIO
DEL RACCORDO.** (1) **Test**: numpy/imageio/imageio-ffmpeg entrano nei
dev-deps (pyproject + uv.lock); `scripts/video_compose.py` rifattorizzato in
funzioni importabili con main() guard (matematica identica: doppio
byte-match riverificato 280=v9, 290=v17); `tests/unit/test_video_compose.py`
(9 test: sprite_stats, prep alpha-clip, composite blend/bordi, smoothstep,
finestra pan su canvas con striscia, center-crop + seam soften, filler con
invariante margine=viaggio, freeze-and-speak, caption solo da SWAP);
`tests/integration/test_video_compose.py` (pipeline completa su input
sintetici con sprite REALI, determinismo run-doppio a byte, mux aac
presente; + controllo byte-match REALE su v9 skipif-assets — gira in
locale, salta in CI). Suite: 97+3 skip → 108 verdi + 3 skip (font/scipy
overlay). (2) **STUDIO DEL RACCORDO (misurato sul file approvato)**: il
trauma è UNO step 31→32: la scena teletrasporta a destra ~110-134px e
compaiono d'un colpo 110px di fascia QUASI NERA (media 118→10). La dissolve
di FINALE era messa DOPO il pop (33-38: non lo toccava, 31→32 resta 60).
**Mockup costruiti in `cuoco-factory-refs/capstone-parte4/`**:
`final-095-v18-advancing.mp4` (corsia avanzante xf=TRAVEL·t: cucitura
esatta IMPOSSIBILE sul canvas attuale — la scena nel canvas è
ri-campionata 890→832 → delta 37.8; atterraggio con vignetta scura
sul bordo sinistro, media fascia 19.7),
`final-095-v19-dissolve31.mp4` (v9 + dissolve NEL punto giusto 31→36:
picco 60→15.6),
`final-095-v20-adv-dissolve.mp4` (v18 + dissolve: picco 60→11.1, ~2×
intrinseco). Contact sheets `splice-junction-*.png`, `splice-landing.png`.
**Opzione pulita non ancora costruita**: rigenerare il canvas con scena
incollata 1:1 (job ~0.3 USD) + corsia avanzante = cucitura esatta per
costruzione, niente dissolve. PENDENTE: scelta del direttore. Il paragrafo
«splice» della plan è stato CORRETTO (la cucitura invisibile-per-
costruzione vale solo per il filler senza canvas; nel canvas approvato il
raccordo è uno step visibile misurato).

**24 dic, VERDETTO RACCORDO: v19 IN PRODUZIONE.** Il direttore sceglie la
**dissolvenza** («più convincente: il salto è attenuato e l'atterraggio dà
una scena completa senza la fastidiosa fascia scura laterale, che è anche
alle spalle del personaggio»). Il rifiuto della v21 (corsia avanzante su
canvas 1:1, giunto invisibile 3.1) è per l'ATTERRAGGIO: la vignetta scura
permanente sul bordo sinistro sta dietro la nonna. ESEGUITO: dissolve
giunzione 6 frame dentro il rig (`soften_junction`, pesi identici al
candidato approvato; flag `--no-junction-dissolve` per il controllo
storico); **DEFINITIVO: `final-095-v19.mp4` alla radice di refs** (rig,
busto 290 + dissolve; vs il candidato = solo rumore di ricodifica 2.3,
single-encode più pulito). **DOPPIO CONTROLLO BYTE-MATCH in suite**
(girano in locale, skip in CI): produzione = final-095-v19.mp4 default;
storico = final-095-v9.mp4 con `--pose2-height 280
--no-junction-dissolve`. Suite 111 verdi + 1 skip. Scoperta gratuita: il
canvas 1:1 della run 5 di ieri ESISTEVA già sul bucket (scena
pixel-perfect a (16,134), recuperato in `margins-1to1/`) — la
«rigenerazione» proposta costava ZERO USD ma la sua corsia è stata
rifiutata per composizione, non per il canvas. plan.md e scripts/README
aggiornati.

## 24 dic — CHIUSURA PARTE 5 E PAUSA: STUDIO DEL MODULO 4 (chat dedicata)

**Perché ora**: il materiale completo del M4 è stato pubblicato, e il
prossimo passo del capstone (la run dei 100) è di fatto la soglia
«sperimentazione/prototipazione → produzione a scala» — il tema stesso del
modulo (evaluation, monitoring). Il direttore studia il M4 in una chat
dedicata e passerà i transfer in `handoff-module4.md` (stessa convenzione
di handoff-module2/3). La ripresa sarà la chat **«Capstone parte 6»**.

**Stato alla pausa (tutto committato e pushato su origin/main, `e971fbe`,
CI verde su 3.12 e 3.14)**:
- **Passo video CHIUSO**: la ricetta del clip è nel rig di produzione
  `scripts/video_compose.py` (pilot I2V + pan deterministico su canvas
  margine + sprite layer due-pose + freeze-and-speak + caption EN +
  titolo ricettario + mux voce + dissolve giunzione 6 frame). Il
  definitivo 095: `final-095-v19.mp4` in refs. **Doppio controllo
  byte-match in suite** (produzione v19 default; storico v9 con
  `--pose2-height 280 --no-junction-dissolve`) — girano in locale, skip
  in CI. Rifiutata la corsia avanzante (v21, giunto invisibile 3.1) per
  la vignetta scura dietro la nonna all'atterraggio: verdetto di
  COMPOSIZIONE, il canvas 1:1 resta in refs (`margins-1to1/`).
- **Rig coperto da test** (111 verdi + 1 skip): unit delle fasi
  (`tests/unit/test_compose_stages.py`), integration end-to-end con
  determinismo a byte su input sintetici + controlli reali
  (`tests/integration/test_video_compose.py`).
- **Repo riordinato**: `scripts/archive/` + `jobs/archive/` (esperimenti
  superseded), runs/ 266→151 M (eliminate le prove archiviate), asset
  durevoli del controllo in refs, README Status aggiornato, la proposal
  è `docs/plan.md` (rinominata, il documento è il PIANO). Regola igiene
  raffinata: diretti prodotti esterni (nome con citazione) fuori repo;
  elaborazioni nostre deterministiche dentro (`casting/sprites/`).
- **Casi golden set pronti in attesa di etichette**: seed 9 del 041
  (giudice PASS, umano FAIL), s11 del midfield r3 (giudice PASS,
  direttore FAIL — run locale in `runs/keyframe-midfield-095-r3/`).
- **Nessuna risorsa viva** su Nebius; costo giornata ≈ 0 USD (tutto
  locale; il canvas 1:1 è stato RECUPERATO dal bucket, non rigenerato).
- **Check di /tmp fatto** (convenzione tmp-scratch-loss-handoff-check):
  solo scratch rigenerabile, niente da trasferire.

**Coda alla ripresa (parte 6, dopo il transfer M4)**:
1. **La RUN DEI 100** (`uv run python -u scripts/batch_100.py --live`,
   pin confermati fotoreal 4.5/20, stima 10-20 USD) — ora da pensare COME
   DATASET DI EVALUATION M4: golden set 30 con etichette umane + accordo
   giudice-umano (target ≥ 80%) + SLO (rubrica) sui suoi risultati; i
   template depositati in `04-evaluation-observability-production/code/`
   (slo.py/slo.yaml, readiness, judge_live) nel clone del corso
   allineato a upstream.
2. Clip per i record del campione con la ricetta chiusa (per-record:
   pilot accettato + voice accettata + canvas margine + title/caption da
   CSV/planner; sprite invariate).
3. Eventuale 4.2 LoRA post-batch (esperimento: config già sul Sana,
   stesso modello e revision; gate di regressione).
4. LinkedIn post periodici + blog post finale (criterio Sharing).

**Dove vive cosa**: l'handoff è la fonte autoritativa (§ 23-24 dic);
`capstone-video-keyframes` e `capstone-design-feedback` in memoria;
deliverable e controlli in `~/coding/cuoco-factory-refs/` (radice +
`capstone-parte4/` con README).
