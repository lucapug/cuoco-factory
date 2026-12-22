# Canone dei componenti — COPIA DI LAVORO IN ITALIANO

Questo è il mirror italiano di `data/components_review.md`, per la revisione del
direttore. **L'originale inglese non va toccato**: a fine revisione riporto le tue
decisioni in inglese nell'originale, che è il file operativo (entra verbatim nel
prompt del piatto e nel brief del giudice).

Provenienza del testo: bozza del planner (21 dic 2026, inglese) → traduzione in italiano e passata di revisione del vocabolario (ZCode, 22 dic, su segnalazione del direttore) → completamento dei garnish con modello di frontiera esterno (righe esistenti: solo proposte, non applicate) → revisione umana del direttore → riporto in inglese (ZCode).

## Mandato per il modello esterno (completamento garnish)

Il direttore ti consegna questo file PER INTERO. Il tuo mandato:

- Lascia la struttura intatta: titoli `##`, righe `>` e ordine delle righe
  esistenti non si toccano; non modificare l'intestazione del file.
- Intervieni SOLO sui garnish mancanti: aggiungi righe `G:` dove manca un
  decoro (i blocchi marcati `⚠ NESSUNA GARNISH` sono le lacune note).
- Le righe `D:`/`G:` GIÀ SCRITTE non si modificano: ogni eventuale modifica
  proposta va in una sezione finale «Proposte di revisione», una voce per
  blocco con motivazione in una riga — NON si applica direttamente al
  blocco. La decisione è del direttore.
- Regole di formulazione per le righe nuove: dicono cosa C'È sul piatto
  (mai cosa NON ci deve essere); se nomi una pasta specifica, affianca la
  descrizione visiva della forma — il nome aiuta il giudice, la descrizione
  guida il generatore (falso amico: maccheroni/macaroni); coerenti con i
  fatti del record (righe `>`); aggiungono informazione, non ripetono
  righe esistenti; ogni blocco conserva almeno una `D:`.
- Garnish tipici di questo canone: erbe sparse, formaggi grattugiati,
  peperoncino, filo d'olio o glassa in superficie, spolverate di zucchero
  o cacao, elementi di servizio quando sono parte dell'immagine attesa
  (piattino, tagliere, calice, spicchio di limone).
- Restituisci il file per intero, in italiano.

Come si revisiona (modifica solo le righe `D:` e `G:`):

- Riformula una riga, cambia il tag, cancella una riga, aggiungine una — scrivi
  in italiano, la traduzione in inglese la faccio io a fine revisione.
- `D:` è un componente **definente**: il giudice rifiuta l'immagine se manca o è
  palesemente sbagliato. `G:` è un **decoro**: se manca è un PASS con nota.
- Le righe `>` sono i fatti del record (dal CSV): leggile come riferimento, le
  modifiche lì non hanno effetto sulla pipeline.
- Le righe `D:`/`G:` dicono cosa C'È sul piatto, mai cosa NON ci deve essere
  (niente «senza…», «no…»). Ogni blocco deve avere almeno una `D:`.
- I blocchi marcati `⚠ NESSUNA GARNISH` sono i 28 dove oggi ogni riga è `D:`:
  per quei piatti il giudice rifiuta se manca anche un solo componente. Sono il
  focus di questa revisione.
- Se durante la revisione ti accorgi che qualcosa NON deve apparire (es.
  zucchero a velo attorno al piatto): qui non si può scrivere — segnalamelo a
  parte, si gestisce nel brief del giudice.

Quando il file ti torna, io: riporto le decisioni in inglese in
`data/components_review.md`, poi `canon.py check` e (su tuo via) `apply`.

## 001 · carbonara (lazio, primo)
> ingredienti chiave: guanciale; tuorlo d'uovo; pecorino romano; pepe nero; salsa gialla cremosa e lucida; no panna
> piattatura: mazzetto di pasta attorcigliata; superficie gialla lucida; corona di guanciale croccante in cima
D: un mazzetto attorcigliato di spaghetti alla carbonara
D: una crema gialla lucida di tuorlo d'uovo e pecorino che fa brillare ogni filo
D: una corona di guanciale croccante in cima, rosata e punteggiata di oro
G: una fine spolverata di pepe nero sulla superficie gialla

## 002 · cacio e pepe (lazio, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: pecorino romano; pepe nero; salsa bianca cremosa
> piattatura: mazzetto cremoso attorcigliato in una ciotola bassa tiepida; puntini di pepe nero visibili
D: cacio e pepe, spaghetti attorcigliati in un compatto mazzetto cremoso in una ciotola bassa
D: una salsa avorio-bianca di pecorino, lucida, che aderisce a ogni filo
D: fini puntini di pepe nero spruzzati nella crema chiara
G: una lieve velatura di pecorino grattugiato finissimo, raccolta al centro del mazzetto

## 003 · amatriciana (lazio, primo)
> ingredienti chiave: guanciale; salsa di pomodoro rossa; pecorino; peperoncino
> piattatura: spaghetti rossi attorcigliati; pezzi di guanciale croccante in cima; ciotola profonda
D: amatriciana di spaghetti attorcigliati, rivestiti di salsa di pomodoro rossa lucida, a mucchio in una ciotola profonda
D: pezzi di guanciale croccante dai bordi dorati in cima
G: una leggera spolverata di pecorino bianco grattugiato fine
G: sottili anelli di peperoncino rosso sparsi sopra

## 004 · supplì al telefono (lazio, antipasto)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: crocchetta di riso; fritta dorata; filante di mozzarella fusa; cuore di ragù rosso
> piattatura: tagliata a metà; lungo filo di mozzarella che collega le due metà; cuore di ragù rosso visibile
D: un supplì fritto dorato, una crocchetta di riso ovale con crosta di panatura croccante
D: la crocchetta tagliata a metà, le due metà appoggiate separate nel piatto
D: un lungo filo di mozzarella bianca fusa teso tra le due metà
D: un cuore di ragù rosso di pomodoro visibile al centro di ogni metà
G: poche briciole dorate di panatura sparse nel piatto accanto alle due metà

## 005 · saltimbocca alla romana (lazio, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: fettine di vitello; prosciutto; foglie di salvia; glassa di burro
> piattatura: due fettine di vitello sovrapposte; corone di salvia e prosciutto; glassa lucida che si raccoglie
D: saltimbocca alla romana, due sottili fettine chiare di vitello sovrapposte nel piatto
D: ogni fettina sormontata da una foglia di salvia verde brillante e da una sottile fetta rosa di prosciutto
D: una glassa dorata di burro, lucida, che si raccoglie attorno alle fettine
G: qualche goccia di fondo di cottura bruno-dorato raccolta attorno alle fettine

## 006 · carciofi alla giudia (lazio, contorno)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: carciofo fritto; foglie dorate croccanti aperte come un fiore
> piattatura: un carciofo fritto in piedi; foglie dorate spalancate come un fiore
D: carciofi alla giudia, un carciofo intero fritto croccante
D: foglie dorate e croccanti spalancate come un fiore
D: il carciofo in piedi nel piatto
G: un filo sottile d'olio d'oliva dorato sulle punte croccanti delle foglie

## 007 · gnocchi alla romana (lazio, primo)
> ingredienti chiave: dischi di gnocchi di semola; crosta al forno dorata; burro fuso
> piattatura: dischi di semola al forno leggermente sovrapposti in fila; cime con crosta dorata
D: gnocchi alla romana, dischi piatti di semola giallo pallido leggermente sovrapposti in fila
D: una crosta al forno bruno-dorata che copre la cima di ogni disco
G: una patina lucida di burro fuso sulla crosta dorata

## 008 · stracciatella alla romana (lazio, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: brodo dorato; straccetti di uovo sbattuto
> piattatura: fini straccetti d'uovo dorati che turbinano in superficie; brodo dorato limpido
D: stracciatella alla romana, sottili straccetti di uovo sbattuto sospesi in un brodo dorato limpido
D: straccetti d'uovo giallo pallido, setosi, fini e sfrangiati, che turbinano sulla superficie
D: un brodo dorato trasparente, limpido e scintillante sotto gli straccetti d'uovo galleggianti
G: una spolverata finissima di parmigiano grattugiato sulla superficie del brodo

## 009 · pizza margherita (campania, lievitato)
> ingredienti chiave: salsa di pomodoro rossa; pozzette bianche di mozzarella; foglie di basilico verdi; cornicione gonfio e bruciacchiato
> piattatura: pizza tonda intera vista dall'alto; salsa rossa; pozzette di mozzarella bianca; basilico verde
D: una pizza margherita intera e tonda con il cornicione gonfio e bruciacchiato
D: uno strato di salsa di pomodoro rosso brillante steso su tutta la base
D: pozzette bianche di mozzarella fusa sparse sulla salsa rossa
G: qualche foglia di basilico verde sparsa in cima

## 010 · spaghetti alle vongole (campania, primo)
> ingredienti chiave: vongole in guscio; vino bianco; prezzemolo; brodo chiaro e lucido; no pomodoro
> piattatura: ciotola larga e bassa; valve di vongole aperte in piedi nel brodo lucido; prezzemolo sparso
D: spaghetti alle vongole, fili lunghi e sottili attorcigliati in una ciotola larga e bassa
D: vongole aperte con conchiglie ruvide beige in piedi nel brodo
D: un brodo chiaro e lucido al vino bianco raccolto attorno ai fili
G: prezzemolo verde tritato sparso in cima

## 011 · gnocchi alla sorrentina (campania, primo)
> ingredienti chiave: gnocchi di patata; salsa di pomodoro rossa; fior di latte fuso; basilico
> piattatura: piccola pirofila da forno; salsa rossa che sobbolle; fior di latte bianco fuso sopra gli gnocchi di patata
D: gnocchi alla sorrentina, piccoli gnocchi ovali di patata paffuti, dalle forme arrotondate e giallo pallido
D: salsa di pomodoro rosso brillante che riveste gli gnocchi, lucida e densa
D: fior di latte bianco fuso in pozzette liquide e fili filanti che calano sulla cima
G: foglie di basilico verde fresco sparse in cima
D: una piccola pirofila da forno, salsa rossa lucida raccolta sui bordi

## 012 · pasta alla genovese (campania, primo)
> ingredienti chiave: ragù di cipolle; bruno-dorato profondo; nastri di pasta
> piattatura: nastri di pasta sotto una montagnetta di cipolle bruno-dorate; brillante da cottura lenta
D: pasta alla genovese, nastri di pasta raccolti sotto un mucchio bruno-dorato intenso di ragù di cipolle a cottura lenta
D: cipolle sfatte in un ragù denso bruno-dorato intenso, lucido della cottura lenta
G: nastri di pasta visibili attorno al bordo del mucchio, lucidi della cottura lenta

## 013 · polpette al sugo (campania, secondo)
> ingredienti chiave: polpette; fritte dorate; salsa di pomodoro rossa
> piattatura: tre polpette tonde ammucchiate in una pozzetta bassa di salsa di pomodoro rossa
D: tre polpette tonde ammucchiate insieme, ognuna con crosta fritta croccante bruno-dorata
D: una pozzetta bassa di salsa di pomodoro rossa lucida che si stende sotto e attorno al mucchio
G: una sottile glassa rossa di salsa di pomodoro che aderisce alla base di ogni polpetta

## 014 · frittata di scammaro (campania, primo)
> ingredienti chiave: tortino di spaghetti fritto; crosta dorata croccante; pecorino fuso che lega; pepe nero
> piattatura: tortino tondo di pasta dorato; uno spicchio tagliato che mostra i fili di spaghetti legati
D: una frittata di scammaro tonda, un tortino spesso di spaghetti fritto con crosta croccante bruno-dorata
D: fili di spaghetti lucidi legati nel pecorino fuso chiaro, visibili nel lato tagliato
G: uno spicchio tagliato dal tortino
G: puntini di pepe nero spezzato sparsi sulla crosta

## 015 · linguine alla puttanesca (campania, primo)
> ingredienti chiave: olive nere; capperi; salsa di pomodoro rossa; aglio
> piattatura: spaghetti rossi attorcigliati; olive nere e capperi sparsi in cima
D: linguine, fili piatti e chiari attorcigliati in un nido lucido
D: salsa di pomodoro rosso brillante che riveste ogni filo
D: olive nere paffute, intere e ovali, sparse in cima
G: piccoli capperi tondi sparsi come puntini sul rosso

## 016 · mozzarella in carrozza (campania, antipasto)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: panino di pane fritto; crosta dorata; filante di mozzarella bianca
> piattatura: rettangolo fritto dorato; lungo filante di mozzarella da un angolo
D: mozzarella in carrozza, un panino di pane fritto tagliato in un rettangolo dorato ordinato
D: una crosta fritta croccante di oro profondo che avvolge ogni fetta di pane
D: un lungo filante bianco di mozzarella che si stira in fili lucidi da un angolo
G: alcune briciole di panatura dorata sul piatto accanto al rettangolo fritto

## 017 · sfogliatella (campania, dolce)
> ingredienti chiave: pasta a conchiglia; creste stratificate croccanti; ripieno di ricotta
> piattatura: una sfogliatella in piedi; strati rigidi croccanti; spolverata di zucchero a velo
D: una sfogliatella a conchiglia in piedi nel piatto
D: creste stratificate croccanti bruno-dorate che si aprono a ventaglio sulla conchiglia come pieghe
D: un ripieno cremoso di ricotta bianca incastonato nella conchiglia
G: una leggera spolverata di zucchero a velo bianco sulle creste

## 018 · babà al rum (campania, dolce)
> ingredienti chiave: pan di spagna al rum; sciroppo dorato lucido
> piattatura: piccola cupola su un piattino; brillante ambrato lucido ovunque
D: un piccolo babà a cupola, il pan di spagna al rum dorato e umido
D: sciroppo ambrato lucido che avvolge la cupola, brillante ovunque
G: il babà appoggiato su un piattino

## 019 · tagliatelle al ragù (emilia, primo)
> ingredienti chiave: nastri di pasta all'uovo fresca; ragù di carne rosso-bruno ricco; parmigiano
> piattatura: nastri larghi piegati piatti; ragù rosso-bruno ricco raccolto in cima
D: tagliatelle, larghi nastri piatti di pasta all'uovo fresca di un giallo dorato caldo, piegati su se stessi nel piatto
D: ragù di carne rosso-bruno ricco raccolto sopra i nastri, denso e lucido
G: una leggera spolverata di parmigiano grattugiato fine, avorio pallido, sul ragù

## 020 · tortellini in brodo (emilia, primo)
> ingredienti chiave: anelli ripieni di carne; brodo dorato limpido
> piattatura: tre anelli ripieni che galleggiano in un brodo dorato limpido
D: tre tortellini in brodo, piccoli anelli di pasta ripieni di carne con pieghe pizzicate
D: brodo dorato limpido servito in ciotola, così trasparente che gli anelli si vedono sotto la superficie
G: gli anelli galleggianti liberi sulla superficie del brodo, distanziati

## 021 · lasagne verdi (emilia, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: strati di pasta verde; besciamella bianca; ragù rosso-bruno; superficie al forno dorata
> piattatura: porzione quadrata tagliata; strati di pasta verdi alternati a bianco e rosso
D: lasagne verdi, una porzione tagliata a quadrato di sfoglie verdi piatte stratificate in pila, con lati netti e dritti
D: besciamella bianca e ragù rosso-bruno in fasce regolari alternate tra le sfoglie verdi
D: una superficie al forno dorata, ambrata su tutta la parte superiore
G: una leggera gratinatura bruno-dorata e irregolare sulla superficie delle lasagne

## 022 · prosciutto e melone (emilia, antipasto)
> ingredienti chiave: fettine di prosciutto rosa; spicchi di melone arancione
> piattatura: fettine di prosciutto rosa drappeggiate su spicchi di melone arancione; piatto bianco tondo
D: prosciutto e melone, sottili fettine di prosciutto rosa rosato con bordi di grasso bianco pallido, drappeggiate in pieghe morbide e traslucide
D: spicchi spessi di melone arancione con facce tagliate lucide e umide, semi-nascoste sotto le fettine
G: un piatto bianco tondo e semplice

## 023 · mortadella con pistacchio (emilia, antipasto)
> ingredienti chiave: mortadella rosa; granelli verdi di pistacchio
> piattatura: fettine sottili rosa disposte a rosa; granella di pistacchio verde in cima
D: mortadella con pistacchio, sottili fettine rosa flessibili e lucide, arrotolate in una rosa compatta nel piatto
D: piccoli granelli di pistacchio verde incastonati nelle fettine rosa pallido come puntini
G: una spolverata di granella di pistacchio verde schiacciato sulla rosa

## 024 · zuppa inglese (emilia, dolce)
> ingredienti chiave: pan di spagna al liquore rosso; crema gialla; spolverata di cacao
> piattatura: servita in un bicchiere; strato di pan di spagna rosso sotto la crema gialla; cacao in cima
D: zuppa inglese servita in un bicchiere trasparente, pan di spagna rosso sotto la crema gialla in due strati netti
D: lo strato inferiore di pan di spagna al liquore, di un rosso rubino profondo
D: lo strato superiore di crema gialla liscia, steso a livello sopra il pan di spagna
G: una leggera spolverata di cacao marrone sulla superficie della crema

## 025 · risotto alla milanese (lombardia, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: risotto allo zafferano; giallo dorato profondo
> piattatura: risotto giallo profondo steso in un'onda piatta e lucida su un piatto ampio
D: risotto alla milanese, chicchi di riso paffuti legati in una massa cremosa e morbida
D: una tinta giallo dorato profonda dello zafferano che satura ogni chicco
D: il risotto steso in un'onda piatta e lucida su un piatto ampio
G: una piccola noce di burro fuso lucido al centro dell'onda di risotto

## 026 · ossobuco (lombardia, secondo)
> ingredienti chiave: stinco di vitello brasato; midollo; gremolata verde
> piattatura: uno stinco brasato in piedi; foro del midollo aperto verso l'alto; gremolata verde in cima
D: ossobuco, una grossa fetta trasversale di stinco di vitello brasato, in piedi, con l'osso al midollo al centro
D: carne tenera rosolata che aderisce all'osso, lucida dei succhi di brasato
D: il foro del midollo aperto verso l'alto, midollo chiaro e cremoso che luccica dentro
G: una spolverata di gremolata verde brillante in cima

## 027 · cotoletta alla milanese (lombardia, secondo)
> ingredienti chiave: cotoletta sottile impanata; fritta dorata
> piattatura: cotoletta intera sottile impanata distesa piatta; panatura dorata uniforme; spicchio di limone accanto
D: una cotoletta alla milanese intera e sottile distesa piatta nel piatto
D: una crosta di panatura dorata uniforme, croccante e a briciole fini su tutta la superficie
G: uno spicchio di limone giallo appoggiato accanto alla cotoletta

## 028 · polenta taragna (lombardia, secondo)
> ingredienti chiave: polenta scura di grano saraceno; formaggio fuso
> piattatura: montagnetta scura e spessa su un tagliere di legno; strisce di formaggio fuso che scendono
D: un mucchio spesso e scuro di polenta taragna, polenta di grano saraceno grigio-bruna densa dalla superficie ruvida
D: strisce di formaggio fuso lucide che serpeggiano nel mucchio e scendono lungo i lati
G: il mucchio servito su un tagliere di legno

## 029 · risotto ai funghi porcini (lombardia, primo)
> ingredienti chiave: funghi porcini marroni; riso cremoso
> piattatura: montagnetta di risotto cremoso con fette di porcini marroni disposte apertamente in cima
D: risotto ai funghi porcini, una montagnetta tonda e morbida di riso cremoso, chicchi lucidi che tengono appena insieme
D: ampie fette di porcini marroni, piatte e carnose, disposte apertamente in cima
G: il riso che scorre in onde morbide e dense, una patina cremosa chiara ai bordi della montagnetta

## 030 · panettone (lombardia, dolce)
> ingredienti chiave: pane alto a cupola; arancia candita; uvetta
> piattatura: panetto alto a cupola in piedi; uno spicchio tagliato che mostra la mollica gialla alta e ariosa
D: un panettone alto a cupola con crosta bruno profondo, in piedi
D: scorze d'arancia candite ambrate incastonate nella mollica
D: uvetta scura e paffuta a puntini nella mollica
D: la mollica gialla, alta e ariosa, rivelata nella faccia tagliata
G: uno spicchio tagliato dal panettone

## 031 · scaloppine al limone (lombardia, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: fettine di vitello; glassa al limone e burro; giallo brillante
> piattatura: fettine di vitello a ventaglio in una pozzetta di glassa gialla al limone e burro
D: scaloppine, sottili fettine di vitello dalla superficie leggermente rosolata e dorata
D: una glassa giallo brillante al limone e burro in una pozzetta lucida sotto le fettine
D: le fettine disposte a ventaglio, punta contro punta, i bordi intinti nella glassa gialla
G: sottili rondelle di limone giallo disposte accanto alle scaloppine

## 032 · tajarin al ragù (piemonte, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: tagliolini all'uovo dorati sottili; ragù di carne
> piattatura: nido compatto attorcigliato di fili dorati sottili; corona di ragù scuro centrata
D: tajarin, tagliolini all'uovo dorati sottilissimi, con fili snelli e uniformemente gialli
D: i tagliolini attorcigliati in un nido tondo e compatto nel piatto
D: un ragù di carne scuro a mucchio, corona decisa centrata sul nido
G: una spolverata leggera di parmigiano grattugiato fine sul ragù

## 033 · agnolotti del plin (piemonte, primo)
> ingredienti chiave: pasta piccola pizzicata; ripieno di carne; burro alla salvia
> piattatura: piccoli cuscini pizzicati in un piatto basso; burro alla salvia lucido che si raccoglie
D: agnolotti del plin, piccoli cuscini rettangolari di pasta, ognuno chiuso da una cucitura pizzicata a pieghe
D: i cuscini paffuti e tesi per il ripieno di carne
D: burro alla salvia dorato e lucido raccolto attorno ai cuscini in un piatto basso
G: piccole foglie di salvia verdi sparse in cima

## 034 · vitello tonnato (piemonte, secondo)
> ingredienti chiave: fettine di vitello; salsa cremosa al tonno e capperi; capperi
> piattatura: fettine rosa sottili sovrapposte sotto salsa chiara cremosa; capperi sparsi in cima
D: vitello tonnato, sottili fettine rosa di vitello distese piatte e sovrapposte nel piatto
D: una salsa liscia chiara e cremosa al tonno e capperi che riveste le fettine in un sottile strato lucido
G: piccoli capperi verdi sparsi sulla salsa

## 035 · bagna cauda (piemonte, antipasto)
> ingredienti chiave: salsa calda aglio e acciughe; verdure invernali crude
> piattatura: ciotola calda centrale; bastoncini di verdure crude a ventaglio attorno
D: una ciotola centrale di bagna cauda calda, la salsa avorio-dorata ad aglio e acciughe dalla superficie liscia e lucida
D: verdure invernali crude tagliate a bastoncini croccanti, disposte a ventaglio in cerchio attorno alla ciotola
G: minuscoli puntini chiari di aglio e acciuga disciolti, sospesi nella salsa

## 036 · panna cotta (piemonte, dolce)
> ingredienti chiave: cupola di crema bianca; topping al caramello o ai frutti di bosco
> piattatura: cupola bianca sformata; topping lucido che scende lungo i lati
D: una panna cotta sformata, una cupola di crema avorio-bianca liscia con lati tesi e dolcemente arrotondati
G: una salsa lucida al caramello o rosso bacca profonda, che scende in rivoli lungo i lati della cupola
G: una pozzetta bassa di salsa che si stende attorno alla base della cupola nel piatto

## 037 · zabaione (piemonte, dolce)
> ingredienti chiave: crema d'uovo dorata e spumosa in un bicchiere
> piattatura: calice alto; crema dorata spumosa che supera il bordo
D: zabaione, una crema d'uovo dorata e spumosa montata in una schiuma leggera piena di bollicine
D: un calice alto con coppa snella e trasparente che sostiene la crema
G: la crema spumosa che supera il bordo in una cupola morbida a punta

## 038 · ribollita (toscana, primo)
> ingredienti chiave: zuppa di pane densa; cavolo nero; fagioli bianchi
> piattatura: ciotola di terracotta rustica; zuppa scurissima e densa; filo di olio in cima
D: ribollita, una zuppa di pane scurissima e densissima ammucchiata in un mucchio compatto in una ciotola di terracotta rustica
D: foglie di cavolo nero verde scuro e lucide, appassite nella zuppa
D: fagioli bianchi morbidi, avorio pallido, incastonati nel corpo scuro
G: un filo di olio d'oliva dorato-verde raccolto in superficie

## 039 · bistecca alla fiorentina (toscana, secondo)
> ingredienti chiave: t-bone spessa; centro rosa rosato; crosta bruciacchiata
> piattatura: t-bone spessa con una fetta distesa accanto; centro rosa rosato; crosta bruciacchiata
D: una bistecca alla fiorentina t-bone spessa, con crosta scura marcata dalla brace
D: il centro della carne rosa rosato e succoso, visibile nel lato tagliato
G: una fetta spessa distesa accanto alla t-bone intera

## 040 · pappa al pomodoro (toscana, primo)
> ingredienti chiave: pane e pomodoro; rosso; basilico; olio d'oliva
> piattatura: ciotola bassa di texture rossa brillante e densa; corona di basilico fresco in cima
D: una ciotola bassa di pappa al pomodoro, una pappa densa rosso brillante di pane e pomodoro dalla texture morbida e grezza
D: pane morbido inzuppato nel pomodoro, che dà un corpo di pappa grezzo e irregolare
G: una corona di basilico verde fresco posta in cima
G: un filo di olio d'oliva dorato in superficie
## 041 · torta della nonna (toscana, dolce)
> approvata in tune v4 (2026-12-20) — i livelli sono del direttore, la formulazione merita un altro sguardo
> ingredienti chiave: crostata alla crema; pignoli; zucchero a velo
> piattatura: fetta a spicchio nel piatto; strato di crema visibile; pignoli sulla cima dorata
D: una torta della nonna tonda con coperchio di pasta frolla bruno-dorato, lo strato spesso di crema giallo pallido visibile nel lato tagliato
D: pignoli snelli color avorio incastonati nella crosta ambrata
G: una leggera spolverata asciutta di zucchero a velo bianco sul coperchio
G: una fetta tagliata dalla torta

## 042 · cantucci e vin santo (toscana, dolce)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: biscotti alle mandorle; bicchiere di vino dorato dolce
> piattatura: gruppetto di biscotti alle mandorle in piedi; piccolo bicchiere di vino dorato accanto
D: un gruppetto di cantucci bruno-dorati, biscotti ovali allungati alle mandorle in piedi nel piatto
D: mandorle a lamelle chiare incastonate nella mollica densa di ogni fetta di biscotto
D: un piccolo calice di Vin Santo dorato in piedi accanto ai cantucci
G: alcune briciole di cantuccio sul piatto accanto ai biscotti e al calice

## 043 · peposo (toscana, secondo)
> ingredienti chiave: stufato di manzo al pepe; salsa scura al vino rosso
> piattatura: servito in una piccola pentola di terracotta; stufato scuro lucido; grani di pepe visibili
D: peposo, pezzi di manzo tenero in una salsa scura al vino rosso, densa e lucida
D: la salsa raccolta rosso-bruno scuro attorno alla carne
D: una piccola pentola di terracotta, il suo orlo rossastro di coccio attorno allo stufato
G: grani interi di pepe nero a puntini sulla superficie lucida

## 044 · pappardelle al cinghiale (toscana, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: nastri larghi; ragù di cinghiale rosso-bruno scuro
> piattatura: nastri larghissimi drappeggiati in un nido alto; ragù scuro che aderisce
D: pappardelle al cinghiale, nastri larghissimi e piatti drappeggiati in un nido alto
D: ragù di cinghiale rosso-bruno scuro che aderisce ai nastri
D: grossi pezzetti di carne di cinghiale nella salsa
G: una leggera spolverata di pecorino grattugiato fine sui nastri al ragù

## 045 · arancina (sicilia, antipasto)
> ingredienti chiave: palla di riso arancione; fritta dorata; cuore di ragù
> piattatura: servita intera; crosta scabrosa oro profondo; intatta su un piattino
D: un'arancina tonda con crosta fritta profondamente dorata e scabrosa, ruvida e solcata
D: chicchi di riso arancione visibili nelle fessure scabrose della crosta
D: un cuore di ragù rosso-bruno scuro al centro della palla
G: la palla unica servita intera e intatta su un piattino

## 046 · pasta alla Norma (sicilia, primo)
> ingredienti chiave: melanzane fritte; salsa di pomodoro rossa; ricotta salata; basilico
> piattatura: mucchio di pasta rosso; fette di melanzana fritte dorate distese in cima; neve di ricotta grattugiata
D: un mucchio di pasta alla Norma, ogni pezzo lucido di salsa di pomodoro rosso brillante
D: fette di melanzana fritta bruno-dorata distese in cima
G: una neve di ricotta salata bianca grattugiata sulle fette
G: foglie di basilico verde fresco sparse in cima

## 047 · cannolo siciliano (sicilia, dolce)
> ingredienti chiave: tubo croccante; crema di ricotta bianca; pistacchio; ciliegia candita
> piattatura: un tubo disteso piatto; ricotta bianca che spunta da entrambe le estremità; pistacchio in polvere
D: un tubo fritto croccante bruno-dorato, con creste bombate e piene di bolle, disteso piatto nel piatto
D: crema di ricotta bianca e liscia che spunta da entrambe le estremità aperte
G: una spolverata verde pallido di granella di pistacchio sulla ricotta in vista
G: una ciliegia candita rossa lucida

## 048 · caponata (sicilia, antipasto)
> ingredienti chiave: melanzane fritte; salsa agrodolce rosso-bruna; sedano; olive
> piattatura: piatto di ceramica basso; mucchio rosso-bruno a pezzi e lucido; sedano e olive visibili
D: un mucchio a pezzi rosso-bruno lucido di caponata, servita in un piatto di ceramica basso
D: pezzi di melanzana fritta morbida bruno-dorata, glassati nella salsa densa agrodolce
G: sedano verde pallido tagliato a corte mezze lune costolute, visibili nel mucchio
G: olive verdi intere e lucide distribuite nella salsa rosso-bruna scura

## 049 · pasta con le sarde (sicilia, primo)
> ingredienti chiave: sarde; finocchietto selvatico; uvetta; giallo zafferano; pangrattato
> piattatura: mucchio tondo di pasta; filetti di sarde visibili; spolverata di pangrattato dorato in cima
D: un mucchio tondo di pasta con le sarde, la pasta lucidata da una salsa giallo zafferano
D: filetti di sarde argentati visibili, distesi attraverso e ripiegati nel mucchio
D: finocchietto selvatico verde scuro appassito, saltato nella pasta
G: uvetta ambrata paffuta sparsa tra i fili
G: una spolverata di pangrattato dorato tostato in cima

## 050 · parmigiana di melanzane (sicilia, secondo)
> ingredienti chiave: strati di melanzane fritte; pomodoro rosso; formaggio fuso; basilico
> piattatura: porzione quadrata tagliata; fette di melanzana dorate stratificate con salsa rossa in mezzo
D: una parmigiana di melanzane con fette di melanzana fritte dorate, impilate in strati piatti sovrapposti
D: salsa di pomodoro rossa visibile come sottili giunzioni tra gli strati di melanzana
D: formaggio fuso avorio pallido con chiazze leggermente ambrate, sopra gli strati
G: foglie di basilico verde fresco sparse in cima
G: una porzione quadrata ritagliata dalla parmigiana

## 051 · cassata siciliana (sicilia, dolce)
> ingredienti chiave: pan di spagna; ricotta bianca; marzapane verde; frutta candita
> piattatura: una fetta a spicchio; fascia di marzapane verde visibile; frutta candita sopra la ricotta bianca
D: una fetta a spicchio di cassata siciliana, strati di pan di spagna giallo pallido attorno a un ripieno spesso di ricotta bianca
D: una fascia liscia di marzapane verde che cinge la fetta, visibile nel lato tagliato
G: pezzi di frutta candita brillante incastonati nella cima di ricotta bianca

## 052 · granita con brioche (sicilia, dolce)
> ingredienti chiave: granita al limone ghiacciata; brioche dorata
> piattatura: granita al limone gelata ammucchiata in un bicchiere; calotta di brioche dorata appoggiata sopra
D: granita con brioche, granita al limone ghiacciata ammucchiata in un bicchiere trasparente
D: una texture granulosa e semisciolta, il ghiaccio scintillante giallo pallido
D: una calotta di brioche dorata a cupola appoggiata sopra la granita
G: una leggera brina bianca sul bicchiere ghiacciato

## 053 · orecchiette alle cime di rapa (puglia, primo)
> approvata in tune v4 (2026-12-20) — i livelli sono del direttore, la formulazione merita un altro sguardo
> ingredienti chiave: pasta a forma di orecchia; cime di rapa verdi; peperoncino; acciuga
> piattatura: orecchiette saltate con cime di rapa verde scuro; mucchio in una ciotola bassa
D: orecchiette a forma di piccola orecchia, ogni pezzo con la concavità impressa col pollice e il dorso leggermente a cupola
D: cime di rapa verde scuro, appassite e lucide, saltate nella pasta
D: un ammonticchio di pasta servito in una ciotola bassa
G: listarelle di acciuga fusa che brillano d'ambra tra le verdure
G: sottili anelli di peperoncino rosso sparsi in cima

## 054 · panzerotti (puglia, antipasto)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: piccole mezzelune fritte; dorate e piene di bolle; pomodoro e mozzarella dentro
> piattatura: tre piccole mezzelune; una aperta che mostra pomodoro rosso e mozzarella bianca
D: tre panzerotti piccoli, ognuno una mezzaluna fritta e paffuta
D: crosta dorata piena di bolle, la superficie fritta croccante
D: un panzerotto aperto, che mostra il ripieno di pomodoro rosso e mozzarella bianca dentro
G: poche foglie di basilico fresco accanto ai panzerotti sul piatto

## 055 · tiella barese (puglia, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: pasticcio a strati; riso; patate; cozze
> piattatura: spicchio tagliato dal pasticcio; strati di riso e patate; valve di cozze in cima
D: uno spicchio tagliato dalla tiella barese, un pasticcio a strati di riso, patate e cozze
D: il lato tagliato che mostra sottili fette di patata giallo pallido tra gli strati di riso bianco
D: valve di cozze nere lucide incastonate nella cima, la loro carne in vista
G: una sottile crosta dorata di pangrattato tostato sulla superficie della tiella

## 056 · focaccia barese (puglia, lievitato)
> ingredienti chiave: focaccia spessa dorata; pomodorini; olive; rosmarino
> piattatura: focaccia alta e dorata; pomodorini lucidi incassati nella cima; rametto di rosmarino
D: una focaccia barese alta e dorata
D: pomodorini ciliegia rosso brillante e lucidi incassati nella cima
D: olive nere lucide incastonate su tutta la cima, accanto ai pomodorini
G: un rametto di rosmarino verde fresco posato in cima

## 057 · ciceri e tria (puglia, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: ceci; pasta; metà delle strisce fritte dorate
> piattatura: pasta attorcigliata con ceci; strisce di pasta fritte croccanti in piedi in cima
D: ciceri e tria, strisce di pasta attorcigliate in un mucchio paffuto
D: ceci interi giallo pallido sparsi tra le attorcigliature
D: strisce di tria fritte, croccanti e dorate, in piedi in cima
G: un filo d'olio d'oliva dorato che lucida le strisce di pasta e i ceci

## 058 · taralli (puglia, antipasto)
> ingredienti chiave: biscotti salati ad anello; dorati
> piattatura: catasta informale di anelli dorati su un tagliere di legno rustico
D: taralli, piccoli biscotti salati ad anello con crosta dura cotta al dorato, ognuno un anello liscio e chiuso attorno a un buco
D: una catasta informale di anelli dorati ammucchiati su un tagliere di legno rustico
G: qualche anello appoggiato di lato alla base della catasta

## 059 · calzone fritto (puglia, lievitato)
> ingredienti chiave: pizza piegata fritta; dorata; pomodoro e mozzarella dentro
> piattatura: una grande mezzaluna gonfia servita intera su carta
D: un calzone fritto grande e gonfio, pasta fritta dorata piegata a mezzaluna
D: pomodoro rosso e mozzarella bianca piegati e sigillati dentro la pasta
G: una cucitura dorata spessa lungo il bordo piegato
G: il calzone intero appoggiato su un foglio di carta

## 060 · risi e bisi (veneto, primo)
> ingredienti chiave: riso; piselli freschi verdi; cremoso
> piattatura: mucchio di riso cremoso; piselli verde brillante sparsi dentro e sopra
D: risi e bisi, un mucchio di riso cremoso con chicchi morbidi e lucidi
D: piselli verde brillante sparsi nel riso
G: piselli verde brillante sparsi a piccoli punti in cima

## 061 · sarde in saor (veneto, antipasto)
> ingredienti chiave: sarde; cipolle agrodolci; uvetta; pignoli
> piattatura: piatto basso; rotoli di sarde sotto una coperta di cipolle agrodolci dorate
D: sarde in saor, filetti di sardina arrotolati in cilindri compatti e lucidi
D: una coperta di cipolle agrodolci morbide e dorate, drappeggiata sui rotoli in un piatto basso
G: uvetta scura e paffuta sparsa sulla coperta di cipolle
G: pignoli chiari cosparsi sopra le cipolle

## 062 · fegato alla veneziana (veneto, secondo)
> ingredienti chiave: fegato; cipolle caramellate dorate
> piattatura: fettine di fegato su un letto di cipolle caramellate; mucchio lucido in cima
D: fettine sottili di fegato, ambrate ai bordi, distese sopra il letto
D: un ampio letto di cipolle caramellate morbide bruno-dorate sotto le fettine
D: un mucchio lucido di cipolle ambra-dorate ammucchiate in cima
G: una leggera patina lucida di glassa di cipolla che riveste le fettine

## 063 · baccalà mantecato (veneto, antipasto)
> ingredienti chiave: baccalà montato; crema bianca; quadrati di polenta
> piattatura: mucchio a nuvola bianca montata; piccolo quadrato di polenta dorata appoggiato accanto
D: un mucchio a nuvola bianco di baccalà mantecato, il merluzzo salato montato in una crema chiara e densa
D: un piccolo quadrato di polenta dorata appoggiato al lato del mucchio
G: creste morbide a punta sulla superficie ariosa del mucchio

## 064 · tiramisù (veneto, dolce)
> ingredienti chiave: strati inzuppati di caffè; crema di mascarpone bianca; cacao
> piattatura: porzione quadrata tagliata dalla teglia; cima al cacao scuro; lati stratificati visibili
D: una porzione quadrata di tiramisù tagliata dalla teglia, i suoi lati stratificati ben visibili nel taglio
D: strati inzuppati di caffè, bruno scuro e umidi, in fasce regolari attraverso la fetta
D: crema di mascarpone bianca densa, liscia e chiara, che riempie le fasce tra gli strati inzuppati
G: una spolverata scura di cacao in cima

## 065 · risotto al radicchio rosso (veneto, primo)
> ingredienti chiave: radicchio rosso; riso cremoso
> piattatura: mucchio di riso cremoso chiaro con nastri di radicchio rosso profondo ripiegati dentro
D: risotto, riso cremoso e chiaro, ogni chicco paffuto rivestito e attaccato al successivo
D: nastri di radicchio rosso profondo ripiegati nel riso, i chicchi chiari striati di cremisi
D: un mucchio morbido e arrotondato di riso nel piatto, che tiene la sua forma cremosa
G: una leggera patina lucida sulla superficie del mucchio

## 066 · pesto genovese (liguria, primo)
> ingredienti chiave: salsa al basilico verde brillante; trofie; patate; fagiolini
> piattatura: mucchio di trofie attorcigliate rivestite di verde brillante; pezzi di patata e fagioli dentro
D: trofie, piccole spirali di pasta attorcigliata con punte snelle e affusolate
D: pesto al basilico verde brillante e lucido che riveste fittamente ogni torsione
D: pezzi di patata giallo pallido teneri mescolati nella pasta
D: segmenti corti di fagiolino verde vivace saltati tra le torsioni
G: un mucchio compatto della pasta nel piatto

## 067 · focaccia genovese (liguria, lievitato)
> ingredienti chiave: focaccia dorata all'olio d'oliva; cristalli di sale; fossette
> piattatura: sfoglia rettangolare dorata con fossette; brillante d'olio; cristalli di sale scintillanti
D: una focaccia genovese rettangolare dorata, una sfoglia lievitata all'olio d'oliva con fossette su tutta la cima
D: le fossette piene di olio d'oliva lucido, una patina bagnata sulla superficie
G: cristalli di sale bianchi scintillanti sparsi sulla crosta

## 068 · farinata (liguria, lievitato)
> ingredienti chiave: focaccia sottile dorata di ceci; pepe nero
> piattatura: focaccia tonda sottile dorata; puntini di pepe nero; uno spicchio sollevato su una paletta
D: una farinata tonda, sottile e dorata, la focaccia di ceci cotta al forno piatta in un disco ampio
G: fini puntini di pepe nero sparsi sulla cima dorata
G: uno spicchio tagliato dalla farinata, sollevato su una paletta

## 069 · torta pasqualina (liguria, antipasto)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: strati di pasta verde; biete e ricotta; uova intere
> piattatura: torta tonda; fetta tagliata che rivela uova intere e verdi scure dentro
D: una torta pasqualina tonda con crosta di pasta verde pallido a strati sottili
D: una fetta a spicchio tagliata, che mostra gli strati verdi impilati al suo bordo
D: uova intere compatte con tuorli gialli arrotondati, rivelate nella fetta
D: un ripieno cremoso chiaro di biete verde scuro appassite e ricotta bianca
G: una leggera doratura lucida sulla superficie della crosta superiore

## 070 · frittura di paranza (liguria, antipasto)
> ingredienti chiave: piccolo pesce misto fritto; dorato; limone
> piattatura: cestino foderato di carta; piccolo pesce fritto dorato ammucchiato alto; spicchi di limone
D: frittura di paranza, piccolo pesce misto fritto a croccante oro profondo, ammucchiato alto in un mucchio
D: un cestino foderato di carta che culla il mucchio, il bordo della fodera visibile attorno al pesce fritto
G: spicchi di limone giallo brillante accanto al mucchio

## 071 · frico (friuli, antipasto)
> ingredienti chiave: sfoglia croccante dorata di formaggio; oppure tortino patate e formaggio
> piattatura: sfoglia grande e sottile di formaggio dorato in piedi; bordi croccanti a pizzo
D: frico, una sfoglia grande e sottile di formaggio dorato in piedi nel piatto
D: frange croccanti a pizzo che orlano il bordo della sfoglia
G: la faccia della sfoglia appena gonfia di piccole bolle croccanti

## 072 · goulasch friulano (friuli, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: stufato di manzo alla paprika; rosso-bruno profondo; polenta
> piattatura: stufato rosso profondo; lucentezza di paprika; spicchio di polenta accanto
D: goulasch friulano, pezzi di manzo tenero in uno stufato denso rosso-bruno profondo alla paprika
D: una patina lucida di paprika sulla superficie della salsa
D: uno spicchio di polenta dorato posto accanto allo stufato
G: una spolverata discreta di paprika rossa sulla superficie dello stufato

## 073 · gubana (friuli, dolce)
> ingredienti chiave: pasta a spirale; frutta secca e uvetta
> piattatura: rotolo a spirale visto dall'alto; vortice dorato ad anello; leggera spolverata di zucchero
D: una gubana, un rotolo avvolto a spirale di pasta sfoglia bruno-dorata, sagomato ad anello
D: un ripieno a vortice di uvetta scura e frutta secca tritata, avvolto nella spirale
G: una leggera spolverata di zucchero bianco sulla crosta

## 074 · olive ascolane (marche, antipasto)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: olive ripiene; fritte dorate; ripieno di carne
> piattatura: tre ovali fritti dorati; uno tagliato che mostra l'anello di oliva verde attorno al ripieno
D: olive ascolane, tre ovali paffuti con una panatura fritta dorata e croccante
D: un'oliva aperta, un anello di oliva verde attorno al ripieno di carne al suo centro
D: gli altri due ovali interi, la loro panatura dorata indenne
G: alcune briciole di panatura dorata sparse attorno alle olive nel piatto

## 075 · vincisgrassi (marche, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: pasta a strati; ragù ricco; besciamella; cima dorata
> piattatura: porzione alta da un piatto tondo; tanti strati chiari; calotta spessa di crosta dorata
D: vincisgrassi, una porzione alta di pasta al forno a strati da un piatto tondo, sfoglie sottili e chiare impilate
D: besciamella avorio cremosa in strati morbidi e chiari tra le sfoglie
D: ragù di carne rosso-bruno ricco, in sottili linee scure tra gli strati
D: una calotta spessa di crosta al forno bruno-dorata sulla cima
G: una leggera spolverata di parmigiano grattugiato sulla crosta superiore

## 076 · brodetto (marche, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: stufato di pesce misto; brodo di pomodoro rosso
> piattatura: ciotola larga e profonda di brodo rosso; pezzi di pesce misto e gusci in piedi
D: brodetto, uno stufato di pesce misto servito in una ciotola larga e profonda
D: un brodo di pomodoro rosso, dalla superficie rosso profondo e lucida, che riempie la ciotola
D: pezzi di pesce misto in piedi nel brodo, la loro carne chiara sul rosso
D: gusci di crostacei in piedi tra il pesce, i bordi bagnati e scintillanti
G: foglie di prezzemolo fresco tritato sparse sulla superficie del brodo

## 077 · arrosticini (abruzzo, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: spiedini sottili di carne di pecora; bruciacchiati
> piattatura: spiedini sottili distesi in fila; bordi scuri bruciacchiati; tagliere di legno rustico
D: arrosticini, sottili spiedini di legno infilati con minuscoli cubetti densi di carne di pecora
D: bordi scuri bruciacchiati fino al nero attorno a ogni cubetto di carne
D: spiedini sottili distesi in fila ordinata su un tagliere di legno rustico
G: rametti di rosmarino fresco appoggiati lungo il bordo del tagliere

## 078 · pasta alla chitarra (abruzzo, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: spaghetti a sezione quadrata; ragù rosso d'agnello
> piattatura: nido alto di fili a bordi squadrati rivestiti di ragù rosso d'agnello
D: pasta alla chitarra, lunghi spaghetti a sezione quadrata con bordi piatti e squadrati, giallo pallido
D: un ragù rosso d'agnello denso che riveste ogni filo, lucido e rosso profondo
D: un nido alto di fili in piedi al centro del piatto
G: una spolverata leggera di pecorino grattugiato fine sul nido di pasta

## 079 · pallotte cacio e uova (abruzzo, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: polpette di cacio e uova; fritte dorate; salsa di pomodoro rossa; cuore fuso giallo pallido
> piattatura: tre pallotte nella salsa rossa; una aperta; cuore di formaggio fuso giallo pallido
D: tre pallotte cacio e uova, ognuna con una crosta fritta croccante oro profondo
D: salsa di pomodoro rosso mattone lucida, raccolta attorno alle pallotte
D: una pallotta aperta, che rivela un cuore di formaggio fuso giallo pallido
G: foglie di basilico fresco sparse sulla salsa di pomodoro

## 080 · sagne e fagioli (abruzzo, primo)
> ingredienti chiave: nastri piatti di pasta; fagioli bianchi; peperoncino rosso
> piattatura: corti nastri piatti drappeggiati sui fagioli bianchi interi; ciotola di terracotta rustica
D: sagne, corti nastri piatti di pasta dai bordi leggermente ondulati, drappeggiati sui fagioli
D: fagioli bianchi interi con la buccia intatta, raccolti sotto i nastri
G: un accenno di peperoncino rosso
G: il piatto servito in una ciotola di terracotta rustica

## 081 · parrozzo (abruzzo, dolce)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: dolce a cupola; dorato fuori; glassa di cioccolato scuro
> piattatura: dolce a cupola tondo; glassa di cioccolato scuro; fascia dorata in cima visibile
D: un parrozzo tondo, un dolce a cupola liscio con crosta dorata
D: una copertura di cioccolato scuro che avvolge la cupola in bruno profondo
D: una fascia del dolce dorato visibile alla cima della cupola
G: una sottile colata lucida di cioccolato fondente raccolta alla base della cupola

## 082 · strangozzi al tartufo (umbria, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: spaghetti spessi; scaglie di tartufo nero
> piattatura: spaghetti spessi e scuri in una ciotola bassa; scaglie di tartufo nero sparse in cima
D: strangozzi, spaghetti spessi, lunghi e scuri, ogni filo opaco e denso
D: un ammonticchio di pasta servito in una ciotola bassa
D: sottili scaglie di tartufo nero sparse in cima, listelle scure sugli spaghetti
G: una leggera velatura d'olio extravergine d'oliva che lucida gli spaghetti

## 083 · torta al testo (umbria, antipasto)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: pane piatto cotto sul testo; ripieno di verdure o salsiccia
> piattatura: pane tondo e piatto piegato a metà; ripieno verde che fuoriesce dal lato aperto
D: una torta al testo tonda, il pane piatto sottile cotto sul testo, dalla superficie giallo pallido con leggere bolle
D: il pane piegato a metà in una mezzaluna paffuta dai bordi dorati croccanti
D: un ripieno di verdure verde scuro appassite, lucido, che fuoriesce dal lato aperto
G: alcune foglie di verdura verde scuro del ripieno visibili accanto al pane sul piatto

## 084 · canederli (trentino, primo)
> ingredienti chiave: canederli di pane; brodo o burro fuso
> piattatura: tre canederli tondi e chiari in una pozzetta di burro dorato fuso
D: tre canederli tondi e chiari, canederli di pane morbidi dalla superficie ruvida punteggiata di pane grattugiato
G: una pozzetta bassa di burro fuso dorato sotto e attorno ai canederli
G: cime paffute e arrotondate che sporgono appena sopra la superficie del burro

## 085 · strudel di mele (trentino, dolce)
> ingredienti chiave: pasta arrotolata alle mele; cannella; uvetta
> piattatura: fetta diagonale; strati a spirale visibili; ripieno di mele a cubetti nel taglio; spolverata di zucchero
D: una fetta diagonale di strudel di mele, pasta sottile arrotolata in una spirale compatta di strati bruno-dorati
D: mele a cubetti, morbide e giallo pallido, che riempiono la spirale di pasta nel taglio
G: uvetta scura e rugosa incastonata nel ripieno di mele
G: puntini di cannella marrone calda distribuiti nelle mele
G: una leggera spolverata di zucchero a velo bianco sulla fetta

## 086 · casunziei (trentino, primo)
> ingredienti chiave: ravioli rossi alla barbabietola; semi di papavero; burro
> piattatura: ravioli a mezzaluna rossi disposti a rosetta; glassa chiara di burro che si raccoglie
D: casunziei, ravioli a mezzaluna paffuti di pasta rosso profondo alla barbabietola
D: una rosetta compatta di mezzelune rosse centrata nel piatto
D: burro fuso giallo pallido raccolto attorno alla rosetta, una patina lucida
G: una spolverata di minuscoli semi di papavero blu ardesia sulle mezzelune rosse

## 087 · fonduta valdostana (valle d'aosta, antipasto)
> ingredienti chiave: salsa di fontina fusa; dorata; bastoncini di pane
> piattatura: piccolo pentolino di rame al centro; bastoncini di pane in piedi attorno; lunga forchetta da intingere
D: fonduta valdostana, una salsa densa di fontina fusa in un piccolo pentolino di rame al centro
D: la superficie dorata della salsa liscia e lucida, che riempie il pentolino
D: sottili bastoncini di pane chiari in piedi attorno al pentolino
G: una forchetta lunga e sottile da intingere appoggiata accanto al pentolino

## 088 · carbonade valdostana (valle d'aosta, secondo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: manzo brasato al vino rosso; cipolle
> piattatura: fettine di manzo tenero su un letto di polenta; cipolle a confettura in cima
D: carbonade valdostana — fettine di manzo brasate al vino rosso, bruno mogano profondo e tenere
D: un letto di polenta giallo pallido sotto il manzo
D: cipolle a confettura in cima, morbide ambra-dorate e lucide
G: un filo lucido del fondo di brasatura rosso-bruno raccolto attorno alla carne e alla polenta

## 089 · malloreddus alla campidanese (sardegna, primo)
> ingredienti chiave: gnocchetti gialli allo zafferano; salsa rossa alla salsiccia
> piattatura: gnocchetti rigati giallo zafferano in una ciotola bassa; ragù alla salsiccia rosso che riveste
D: malloreddus, piccoli gnocchetti giallo zafferano con i lati rigati
D: un ragù di salsiccia rosso profondo e lucido che riveste ogni pezzo
D: una porzione ammucchiata in una ciotola bassa
G: pezzetti di salsiccia sbriciolata visibili nella salsa rossa

## 090 · porceddu (sardegna, secondo)
> ingredienti chiave: maialino arrosto; pelle croccante ambrata; mirto
> piattatura: piccolo arrosto intero in piedi su un vassoio; pelle ambrata croccante; rametti di mirto attorno
D: un porceddu intero e piccolo, maialino arrosto bruno-dorato profondo, in piedi su un vassoio
D: pelle tesa e croccante, crepata e lucida d'ambra sopra l'arrosto
G: rametti di mirto verde scuro sparsi attorno al vassoio

## 091 · seadas (sardegna, dolce)
> ingredienti chiave: pasta fritta; formaggio fuso dentro; filo di miele amaro
> piattatura: unico tondo fritto dorato; sottili linee di miele colato in cima
D: una seadas tonda di pasta fritta, paffuta con formaggio fuso dentro
D: crosta dorata croccante, con leggere bolle e gonfia dalla frittura
G: sottili linee lucide di miele amaro colato a fili in cima
G: l'unico tondo servito da solo nel piatto

## 092 · fregola con arselle (sardegna, primo)
> ⚠ NESSUNA GARNISH — ogni riga è D: il giudice rifiuta se manca anche un solo componente
> ingredienti chiave: perle di pasta tostate; vongole; giallo zafferano
> piattatura: mucchio di perle di pasta tostate; vongole aperte sparse dentro; giallo zafferano
D: fregola, piccole perle di pasta tonde dalla superficie tostata ruvida, ammucchiate in un mucchio
D: conchiglie di vongole aperte sparse tra le perle, le loro valve spalancate a mostrare la carne
D: giallo zafferano che impregna le perle, toni dorati profondi su tutto il mucchio
G: foglie di prezzemolo verde tritato sparse tra le perle di fregola e le vongole

## 093 · fileja all'nduja (calabria, primo)
> ingredienti chiave: pasta attorcigliata; salsa rossa piccante alla 'nduja
> piattatura: pasta a spirale attorcigliata rivestita di salsa rosso fuoco; lucentezza di peperoncino
D: fileja, lunghi fili sottili di pasta attorcigliati in spirali compatte
D: una salsa di 'nduja rosso fuoco che riveste ogni filo delle spirali
G: un riflesso lucido di peperoncino su tutta la salsa rossa

## 094 · cuzzupa (calabria, dolce)
> ingredienti chiave: pane di Pasqua intrecciato; uova intere nel guscio; coriandoli di zucchero colorati
> piattatura: pane intrecciato dorato; uova intere incastonate nei ricci; coriandoli di zucchero colorati
D: cuzzupa, un pane dolce intrecciato cotto a dorato profondo, con trecce paffute da corda
D: uova intere nel guscio incastonate nei ricci delle trecce
G: coriandoli di zucchero colorati a minuscoli puntini brillanti, sparsi sulla crosta

## 095 · lagane e ceci (basilicata, primo)
> approvata in tune v4 (2026-12-20) — i livelli sono del direttore, la formulazione merita un altro sguardo
> ingredienti chiave: nastri larghi e piatti di pasta; ceci; peperoncino rosso
> piattatura: nastri larghi intrecciati con ceci interi giallo pallido; texture densa e sostanziosa
D: lagane, larghi nastri piatti di pasta spezzati in pezzi più corti come tagliatelle larghe, dai bordi leggermente ondulati
D: ceci interi giallo pallido con la buccia intatta, accoccolati contro i nastri
G: un accenno di peperoncino rosso
G: densa e sostanziosa, alcuni nastri sollevati con ceci appoggiati sulle pieghe

## 096 · strascinati con mollica (basilicata, primo)
> ingredienti chiave: pasta strascinata a mano; pangrattato dorato; peperoni rossi fritti sbriciolati
> piattatura: dischi di pasta spessi strascinati a mano; pangrattato dorato con puntini di peperone rosso in cima
D: strascinati, dischi di pasta spessi strascinati a mano, dalla superficie ruvida segnata dallo strascinamento e dai dorsi morbidi a cupola
D: mollica, pangrattato dorato sparso in uno strato sbriciolato sui dischi
G: puntini di peperoni rossi fritti sbriciolati incastonati nel pangrattato dorato

## 097 · peperoni cruschi (basilicata, contorno)
> ingredienti chiave: peperoni dolci rossi fritti croccanti
> piattatura: piccolo mucchio di ricci di peperone rosso croccanti e lucidi su un piatto bianco
D: peperoni cruschi, ricci di peperone dolce fritto rosso profondo, dalla buccia croccante e lucida
D: un piccolo mucchio lasco di ricci croccanti ammucchiati su un piatto bianco
G: qualche riccio lucido sovrapposto alla cima del mucchio

## 098 · polpo alla lucana (basilicata, secondo)
> ingredienti chiave: stufato di polpo; salsa rossa al pepe di Senise
> piattatura: tentacoli di polpo avvolti in salsa di pepe rosso profondo densa
D: polpo alla lucana, tentacoli di polpo stufati teneri e avvolti in anelli a spirale compatti
D: salsa densa rosso profondo al pepe di Senise, raccolta attorno alle spirali
G: una glassa rossa lucida di salsa al pepe che aderisce alla carne dei tentacoli
G: ventose tonde e chiare puntinate sulla curva esterna di ogni spirale

## 099 · cavatelli e fagioli (molise, primo)
> ingredienti chiave: conchiglie tirate a mano; fagioli bianchi; peperoncino
> piattatura: piccola pasta a conchiglia in una ciotola profonda; fagioli bianchi sparsi; puntini di peperoncino
D: piccoli cavatelli tirati a mano, conchiglie corte e ricce con la cavità a fossetta
D: fagioli bianchi cremosi e interi sparsi tra le conchiglie
D: un ammonticchio di pasta servito in una ciotola profonda
G: puntini di peperoncino rosso sparsi in cima

## 100 · calcioni molisani (molise, dolce)
> ingredienti chiave: dolci fritti; ripieno di ricotta
> piattatura: piccoli ravioli fritti dorati spolverati di zucchero; uno tagliato che mostra la ricotta bianca
D: calcioni molisani, piccoli ravioli fritti con pasta croccante dorata
D: un pezzo aperto, il ripieno liscio di ricotta bianca visibile al suo centro
G: una leggera spolverata di zucchero bianco sulle cime dorate
