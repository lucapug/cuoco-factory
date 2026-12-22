# Component canon: review file

One block per recipe: the record's own facts to check against, then the dish as its parts.

`D:` is a DEFINING part. The judge rejects an image where it is missing or plainly wrong.
`G:` is a GARNISH part. Its absence is a PASS with a note.

Every line is used verbatim twice: in the dish prompt (all the lines, in
order) and in the judge's brief (split by tag). To review a block: edit a
line, change its tag, delete it, add one. When the whole file reads right:

    uv run python scripts/canon.py check    # every block must parse
    uv run python scripts/canon.py apply    # writes the `components` column of data/recipes_100.csv

Drafted by the planner on 2026-12-21. Blocks marked "approved in tune v4" were
rendered and judged on 2026-12-20: their tiers are the director's, the wording
is worth one more look.

## 001 · carbonara (lazio, primo)
> key ingredients: guanciale; egg yolk; pecorino romano; black pepper; glossy creamy yellow sauce; no cream
> plating: twirled pasta mound; glossy yellow sheen; crisp guanciale crown on top
D: a twirled mound of carbonara pasta strands
D: a glossy creamy yellow egg-yolk and pecorino sauce sheening every strand
D: a crown of crisp guanciale on top, rosy-red flecked with gold
G: a fine dusting of black pepper over the yellow surface

## 002 · cacio e pepe (lazio, primo)
> key ingredients: pecorino romano; black pepper; creamy white sauce
> plating: creamy twirled mound in a warm shallow bowl; black pepper flecks visible
D: cacio e pepe, pasta strands twirled into a tight creamy mound in a shallow bowl
D: a glossy ivory-white pecorino sauce clinging to every strand
D: fine black pepper flecks speckled through the pale cream
G: a light veil of finely grated pecorino gathered at the center of the mound

## 003 · amatriciana (lazio, primo)
> key ingredients: guanciale; tomato sauce red; pecorino; chili
> plating: twirled red spaghetti; crisp guanciale pieces on top; deep bowl
D: amatriciana of twirled spaghetti strands coated in glossy red tomato sauce, mounded in a deep bowl
D: crisp golden-edged guanciale pieces on top
G: a light dusting of finely grated white pecorino
G: thin red chili rings scattered over

## 004 · supplì al telefono (lazio, antipasto)
> key ingredients: rice croquette; golden fried; melted mozzarella stretch; tomato ragù heart
> plating: cut in half; long mozzarella thread linking the two halves; red ragù heart visible
D: a golden-fried supplì, an ovoid rice croquette with a crisp crumbed crust
D: the croquette cut in half, the two halves resting apart on the plate
D: a long thread of melted white mozzarella stretching between the two halves
D: a red tomato ragù heart visible at the center of each half
G: a few golden crumbs of breading scattered on the plate beside the two halves

## 005 · saltimbocca alla romana (lazio, secondo)
> key ingredients: veal slices; prosciutto; sage leaves; butter glaze
> plating: two overlapping veal slices; sage and prosciutto crowns; glossy pan glaze pooling
D: saltimbocca alla romana, two thin pale veal slices overlapping on the plate
D: each slice crowned with a bright green sage leaf and a thin pink slice of prosciutto
D: a glossy golden butter glaze pooling around the slices
G: a few drops of golden-brown pan drippings pooled around the slices

## 006 · carciofi alla giudia (lazio, contorno)
> key ingredients: fried artichoke; golden crispy leaves open like a flower
> plating: one fried artichoke standing upright; golden leaves splayed open like a flower
D: carciofi alla giudia, one whole artichoke fried crisp
D: golden crispy leaves splayed open like a flower
D: the artichoke standing upright on the plate
G: a thin drizzle of golden olive oil over the crisp leaf tips

## 007 · gnocchi alla romana (lazio, primo)
> key ingredients: semolina gnocchi discs; golden baked crust; melted butter
> plating: baked semolina discs slightly overlapping in a row; golden crust tops
D: gnocchi alla romana, flat pale-golden semolina discs slightly overlapping in a row
D: a deep golden-brown baked crust covering each disc's top
G: a glossy sheen of melted butter over the golden crust

## 008 · stracciatella alla romana (lazio, primo)
> key ingredients: golden broth; ribbons of whisked egg
> plating: fine golden egg ribbons swirling on the surface; clear golden broth
D: stracciatella alla romana, thin ribbons of whisked egg suspended through a clear golden broth
D: silky pale-yellow egg ribbons, fine and ruffled, swirling across the surface
D: a translucent golden broth, clear and glinting beneath the floating egg shreds
G: a very fine dusting of grated parmigiano over the broth's surface

## 009 · pizza margherita (campania, lievitato)
> key ingredients: tomato sauce red; mozzarella white pools; basil leaves green; charred puffy crust
> plating: whole round pizza seen from above; red sauce; white mozzarella pools; green basil
D: a whole round pizza margherita with a puffy charred crust rim
D: a layer of bright red tomato sauce spread across the base
D: white pools of melted mozzarella scattered over the red sauce
G: a scattering of green basil leaves on top

## 010 · spaghetti alle vongole (campania, primo)
> key ingredients: clams in shells; white wine; parsley; glossy light broth; no tomato
> plating: wide shallow bowl; open clam shells standing in glossy broth; parsley scattered
D: spaghetti alle vongole, long thin strands twirled in a wide shallow bowl
D: open clams with rough beige shells standing upright in the broth, the flesh in view
D: a glossy light white-wine broth pooled around the strands
G: chopped green parsley scattered over the top

## 011 · gnocchi alla sorrentina (campania, primo)
> key ingredients: potato gnocchi; red tomato sauce; melted fior di latte; basil
> plating: small baking dish; red sauce bubbling; melted white fior di latte over potato gnocchi
D: gnocchi alla sorrentina, small plump oval potato dumplings with softly rounded pale-golden forms
D: bright red tomato sauce coating the gnocchi, glossy and thick
D: melted white fior di latte in molten pools and stretchy strands draped over the top
G: fresh green basil leaves scattered on top
D: a small baking dish, glossy red sauce pooling at its edges

## 012 · pasta alla genovese (campania, primo)
> key ingredients: onion ragout; deep golden brown; pasta ribbons
> plating: pasta ribbons under a deep golden-brown onion heap; slow-cooked shine
D: pasta alla genovese, pasta ribbons pooled under a deep golden-brown heap of slow-cooked onion ragout
D: onions melted down to a dense deep golden-brown ragout, glossy with slow-cooked shine
G: pasta ribbons showing around the edge of the heap, glossed with slow-cooked shine

## 013 · polpette al sugo (campania, secondo)
> key ingredients: meatballs; golden fried; red tomato sauce
> plating: three round meatballs piled in a shallow pool of red tomato sauce
D: three round polpette piled together, each with a crisp golden-brown fried crust
D: a shallow pool of glossy red tomato sauce spreading beneath and around the pile
G: fresh basil leaves scattered over the red sauce

## 014 · frittata di scammaro (campania, primo)
> key ingredients: fried spaghetti cake; golden crispy crust; melted pecorino binding; black pepper
> plating: round golden pasta cake; one wedge cut showing bound spaghetti strands
D: a round frittata di scammaro, a thick fried spaghetti cake with a crisp golden-brown crust
D: glossy spaghetti strands bound in pale melted pecorino, visible in the cut side
G: a single wedge cut from the cake
G: specks of cracked black pepper scattered over the crust

## 015 · linguine alla puttanesca (campania, primo)
> key ingredients: black olives; capers; tomato sauce red; garlic
> plating: twirled red spaghetti; black olives and capers scattered on top
D: linguine, flat pale strands twirled into a glossy nest
D: bright red tomato sauce coating each strand
D: plump black olives, whole and oval, scattered on top
G: tiny round capers dotted across the red

## 016 · mozzarella in carrozza (campania, antipasto)
> key ingredients: fried bread sandwich; golden crust; white mozzarella stretch
> plating: golden fried rectangle; long mozzarella pull from one corner
D: mozzarella in carrozza, a fried bread sandwich cut into a neat golden rectangle
D: a crisp deep-gold fried crust sheathing each slice of bread
D: a long white mozzarella pull stretching in glossy strands from one corner
G: a few golden crumbs of breading on the plate beside the fried rectangle

## 017 · sfogliatella (campania, dolce)
> key ingredients: shell pastry; crispy layered ridges; ricotta filling
> plating: one shell pastry standing upright; crisp ridged layers; powdered sugar dusting
D: a shell-shaped sfogliatella standing upright on the plate
D: crisp golden-brown layered ridges fanning across the shell like pleats
D: creamy white ricotta filling nestled inside the shell
G: a light dusting of white powdered sugar over the ridges

## 018 · babà al rum (campania, dolce)
> key ingredients: rum-soaked sponge; golden glossy syrup
> plating: small dome on a saucer; glossy amber syrup shine all over
D: a small dome-shaped babà, the rum-soaked sponge golden and moist
D: glossy amber syrup coating the dome, shining all over
G: the babà set on a small saucer

## 019 · tagliatelle al ragù (emilia, primo)
> key ingredients: fresh egg pasta ribbons; rich red-brown meat ragù; parmigiano
> plating: wide ribbons folded flat; rich red-brown ragù pooled on top
D: tagliatelle, wide flat fresh egg pasta ribbons in a warm golden yellow, folded flat on the plate
D: rich red-brown meat ragù pooled on top of the ribbons, thick and glossy
G: a light dusting of finely grated parmigiano, pale ivory, over the ragù

## 020 · tortellini in brodo (emilia, primo)
> key ingredients: meat-filled rings; golden clear broth
> plating: three stuffed rings floating in clear golden broth
D: three tortellini in brodo, small meat-filled pasta rings with pinched folded seams
D: clear golden broth served in a bowl, transparent enough to show the rings beneath its surface
G: the rings floating free on the broth's surface, spaced apart

## 021 · lasagne verdi (emilia, primo)
> key ingredients: green pasta layers; white béchamel; red-brown ragù; golden baked top
> plating: square portion cut out; green pasta layers alternating with white and red
D: lasagne verdi, a square-cut portion of flat green pasta sheets layered in a stack with clean straight sides
D: white béchamel and red-brown ragù in even alternating bands between the green layers
D: a golden baked top browned across the whole surface
G: drops of melted cheese dripping onto the plate

## 022 · prosciutto e melone (emilia, antipasto)
> key ingredients: pink prosciutto slices; orange melon wedges
> plating: pink prosciutto slices draped over orange melon wedges; round white plate
D: prosciutto e melone, thin rosy-pink prosciutto slices with pale white fat edges draped in soft translucent folds
D: thick orange melon wedges with glossy moist cut faces half-hidden beneath the slices
G: a plain round white plate

## 023 · mortadella con pistacchio (emilia, antipasto)
> key ingredients: pink mortadella; green pistachio bits
> plating: thin pink slices arranged as a rose; green pistachio crumbs on top
D: mortadella con pistacchio, thin pink slices pliable and glossy, coiled into a tight rose on the plate
D: small green pistachio bits studded through the pale-pink slices like speckles
G: a scattering of crushed green pistachio crumbs over the rose

## 024 · zuppa inglese (emilia, dolce)
> key ingredients: red liqueur-soaked sponge; yellow custard; cocoa dust
> plating: served in a glass; red sponge layer under yellow custard; cocoa dust on top
D: zuppa inglese served in a clear glass, red sponge beneath yellow custard in two neat layers
D: the lower layer of liqueur-soaked sponge, a deep ruby red
D: the upper layer of smooth yellow custard, set level above the sponge
G: a light dusting of brown cocoa across the custard surface

## 025 · risotto alla milanese (lombardia, primo)
> key ingredients: saffron risotto; deep golden yellow
> plating: deep-yellow risotto spread in a flat glossy wave across a wide plate
D: risotto alla milanese, plump rice grains bound in a soft creamy mass
D: a deep golden yellow saffron tint saturating every grain
D: the risotto spread in a flat glossy wave across a wide plate
G: a small knob of glossy melted butter at the center of the risotto wave

## 026 · ossobuco (lombardia, secondo)
> key ingredients: braised veal shank; marrow; green gremolata
> plating: one braised shank upright; open marrow hole facing up; green gremolata on top
D: ossobuco, a thick round cross-cut of braised veal shank standing upright, the marrow bone at its center
D: tender browned meat clinging to the bone, glossy with braising juices
D: the open marrow hole facing up, pale creamy marrow glistening inside
G: a scatter of bright green gremolata on top

## 027 · cotoletta alla milanese (lombardia, secondo)
> key ingredients: thin breaded cutlet; golden fried
> plating: whole thin breaded cutlet lying flat; even golden breading; lemon wedge beside
D: a whole thin cotoletta alla milanese with the rib bone, lying flat on the plate
D: an even golden breadcrumb crust, crisp and finely crumbed across its whole surface
G: a yellow lemon wedge resting beside the cutlet

## 028 · polenta taragna (lombardia, secondo)
> key ingredients: dark buckwheat polenta; melted cheese
> plating: thick dark mound on a wooden board; melted cheese streaks running down
D: a thick dark mound of polenta taragna, dense grey-brown buckwheat polenta with a rough surface
D: glossy melted cheese streaks swirling through the mound and running down its sides
G: the mound served on a wooden board

## 029 · risotto ai funghi porcini (lombardia, primo)
> key ingredients: porcini mushrooms brown; creamy rice
> plating: creamy risotto mound topped with brown porcini slices arranged openly
D: risotto ai funghi porcini, a soft round mound of creamy rice, grains glossy and just holding together
D: broad brown porcini mushroom slices, flat and meaty, arranged openly across the top
G: the rice flowing in thick soft waves, a pale creamy sheen at the mound's edges

## 030 · panettone (lombardia, dolce)
> key ingredients: tall domed bread; candied orange; raisins
> plating: tall domed loaf standing; one wedge cut showing tall airy yellow crumb
D: a tall domed panettone with a deep brown crust, standing upright
D: amber candied orange peel studded through the crumb
D: dark plump raisins dotted through the crumb
D: the tall, airy, yellow crumb revealed in the cut face
G: a wedge slice cut from the loaf

## 031 · scaloppine al limone (lombardia, secondo)
> key ingredients: veal slices; lemon butter glaze; bright yellow
> plating: veal slices fanned in a bright yellow lemon-butter glaze pool
D: scaloppine, thin veal slices with a lightly seared golden surface
D: a bright yellow lemon-butter glaze in a glossy pool beneath the slices
D: the slices fanned tip over tip, edges dipped in the yellow glaze
G: thin yellow lemon slices laid beside the scaloppine

## 032 · tajarin al ragù (piemonte, primo)
> key ingredients: thin golden egg noodles; meat ragù
> plating: tight twirled nest of thin golden strands; dark ragù crown centered
D: tajarin, very thin golden egg-pasta noodles, their strands slender and uniformly yellow
D: the noodles twirled into a tight, compact round nest on the plate
D: a dark meat ragù mounded as a bold crown centered on the nest
G: a light dusting of finely grated parmigiano over the ragù

## 033 · agnolotti del plin (piemonte, primo)
> key ingredients: small pinched pasta; meat filling; sage butter
> plating: small pinched pillows in a shallow dish; glossy sage butter pooling
D: agnolotti del plin, small rectangular pasta pillows, each sealed with a pinched pleated seam
D: the pillows plump and taut with their meat filling
D: glossy golden sage butter pooling around the pillows in a shallow dish
G: small green sage leaves scattered on top

## 034 · vitello tonnato (piemonte, secondo)
> key ingredients: thin veal slices; creamy tuna-caper sauce; capers
> plating: overlapping thin pink slices under pale creamy sauce; capers scattered on top
D: vitello tonnato, thin pink veal slices laid overlapping flat on the plate
D: a smooth pale creamy tuna-caper sauce coating the slices in a thin glossy layer
G: small green capers scattered over the sauce

## 035 · bagna cauda (piemonte, antipasto)
> key ingredients: warm garlic-anchovy dip; raw winter vegetables
> plating: central warm dip bowl; raw vegetable spears fanned around it
D: a central bowl of warm bagna cauda, the pale-golden garlic-anchovy dip with a smooth glossy surface
D: raw winter vegetables cut into crisp spears, fanned in a circle around the bowl
G: tiny pale flecks of dissolved garlic and anchovy suspended in the dip

## 036 · panna cotta (piemonte, dolce)
> key ingredients: white cream dome; caramel or berry topping
> plating: unmolded white dome; glossy topping running down the sides
D: an unmolded panna cotta, a smooth ivory-white cream dome with taut, gently rounded sides
G: a glossy golden caramel sauce running in rivulets down the dome's sides
G: a shallow pool of sauce spreading around the dome's base on the plate

## 037 · zabaione (piemonte, dolce)
> key ingredients: golden frothy egg custard in a glass
> plating: tall stemmed glass; golden frothy cream rising above the rim
D: zabaione, a golden frothy egg custard whipped to a light bubbly foam
D: a tall stemmed glass with a slim clear bowl holding the custard
G: the frothy cream rising above the rim in a soft peaked dome

## 038 · ribollita (toscana, primo)
> key ingredients: thick bread soup; black cabbage; white beans
> plating: rustic clay bowl; very thick dark soup mound; olive oil drizzle on top
D: ribollita, a very thick dark bread soup heaped in a dense mound in a rustic clay bowl
D: black cabbage leaves, dark green and glossy, wilted into the soup
D: soft white beans, pale ivory, studded through the dark body
G: a golden-green olive oil drizzle pooling on the surface

## 039 · bistecca alla fiorentina (toscana, secondo)
> key ingredients: thick t-bone; rosy pink center; charred crust
> plating: thick t-bone with one slice laid beside; rosy pink center; charred crust
D: a thick t-bone bistecca alla fiorentina with a deeply charred dark crust
D: rosy pink, juicy center of the meat showing at the cut side
G: one thick slice laid beside the whole t-bone

## 040 · pappa al pomodoro (toscana, primo)
> key ingredients: bread and tomato; red; basil; olive oil
> plating: shallow bowl of bright red thick texture; fresh basil crown on top
D: a shallow bowl of pappa al pomodoro, a thick bright-red bread-and-tomato porridge with a soft coarse texture
D: soft bread soaked into the tomato, giving a coarse, uneven porridge body
G: a fresh green basil crown set on top
G: a drizzle of golden olive oil on the surface

## 041 · torta della nonna (toscana, dolce)
> approved in tune v4 (2026-12-20)
> key ingredients: custard tart; pine nuts; powdered sugar
> plating: wedge slice on a plate; visible custard layer; pine nuts on golden top
D: a round torta della nonna with a golden-brown shortcrust lid, the thick pale-golden custard layer visible in the cut side
D: slim ivory pine nuts studded into the browned crust
G: a light dry dusting of white icing sugar over the lid
G: a slice cut from the tart

## 042 · cantucci e vin santo (toscana, dolce)
> key ingredients: almond biscotti; glass of golden sweet wine
> plating: cluster of almond biscotti standing upright; small glass of golden wine beside
D: a cluster of golden-brown cantucci, elongated oval almond biscotti standing upright on the plate
D: slivered pale almonds studded through the dense crumb of each biscotto slice
D: a small glass of golden Vin Santo standing beside the biscotti
G: a few cantuccio crumbs on the plate beside the biscotti and the glass

## 043 · peposo (toscana, secondo)
> key ingredients: peppery beef stew; dark red wine sauce
> plating: served in a small terracotta pot; glossy dark stew; peppercorns visible
D: peposo, chunks of tender beef in a thick, glossy dark red-wine sauce
D: the sauce pooling dark red-brown around the meat
D: a small terracotta pot, its reddish earthenware rim around the stew
G: whole black peppercorns speckling the glossy surface

## 044 · pappardelle al cinghiale (toscana, primo)
> key ingredients: wide ribbons; wild boar ragù dark red-brown
> plating: very wide ribbons draped in a high nest; dark ragù clinging
D: pappardelle al cinghiale, very wide flat ribbons draped in a high nest
D: dark red-brown wild boar ragù clinging to the ribbons
D: coarse flecks of boar meat through the sauce
G: a light dusting of finely grated pecorino over the ribbons

## 045 · arancina (sicilia, antipasto)
> key ingredients: orange rice ball; golden fried; ragù center
> plating: craggy deep-golden crust; split open in half on the plate (original record: served whole, intact on a small plate — director's override, 2026-12-22)
D: a round arancina with a craggy deep-golden fried crust, rough and ridged
D: orange rice grains visible in the crust's craggy seams
D: a dark red-brown ragù heart at the center of the ball
D: the single arancina split open in half on the plate

## 046 · pasta alla Norma (sicilia, primo)
> key ingredients: fried eggplant; red tomato sauce; salted ricotta; basil
> plating: red pasta mound; golden fried eggplant slices laid on top; grated ricotta snow
D: a mound of pasta alla Norma, each piece glossy with bright red tomato sauce
D: golden-brown fried eggplant slices laid over the top
G: a snow of grated white salted ricotta over the slices
G: fresh green basil leaves scattered on top

## 047 · cannolo siciliano (sicilia, dolce)
> key ingredients: crispy tube; white ricotta cream; pistachio; candied cherry
> plating: one tube lying flat; white ricotta peeking from both ends; pistachio dust
D: a golden-brown crisp fried tube with blistered bubbled ridges, lying flat on the plate
D: smooth white ricotta cream peeking from both open ends
G: a pale-green dusting of pistachio crumbs on the exposed ricotta
G: one glossy red candied cherry

## 048 · caponata (sicilia, antipasto)
> key ingredients: fried eggplant; sweet-sour red-brown sauce; celery; olives
> plating: shallow ceramic dish; glossy chunky red-brown mound; celery and olives visible
D: a chunky glossy red-brown mound of caponata served in a shallow ceramic dish
D: soft golden-brown fried eggplant chunks glazed in the thick sweet-sour sauce
G: pale green celery cut into short ribbed crescents showing through the mound
G: whole glossy green olives dotted through the dark red-brown sauce

## 049 · pasta con le sarde (sicilia, primo)
> key ingredients: sardines; wild fennel; raisins; saffron yellow; breadcrumbs
> plating: round pasta mound; sardine fillets visible; golden breadcrumb dust on top
D: a round mound of pasta con le sarde, the pasta glossed with saffron-yellow sauce
D: silvery sardine fillets visible laid across and folded into the mound
D: wilted dark green wild fennel tossed through the pasta
G: plump amber raisins scattered through the strands
G: a dusting of golden toasted breadcrumbs over the top

## 050 · parmigiana di melanzane (sicilia, secondo)
> key ingredients: fried eggplant layers; red tomato; melted cheese; basil
> plating: square portion cut out; layered golden eggplant slices with red sauce between
D: a parmigiana di melanzane of golden fried eggplant slices stacked in flat overlapping layers
D: red tomato sauce showing as thin seams between the eggplant layers
D: melted cheese, pale ivory with lightly browned patches, over the layers
G: fresh green basil leaves scattered on top
G: a square portion cut out of the parmigiana

## 051 · cassata siciliana (sicilia, dolce)
> key ingredients: sponge; white ricotta; green marzipan; candied fruit
> plating: one wedge slice; green marzipan band visible; candied fruit over white ricotta
D: a wedge slice of cassata siciliana, layers of pale-golden sponge around a thick white ricotta filling
D: a smooth green marzipan band encircling the slice, visible on the cut side
G: bright candied fruit pieces studding the white ricotta top

## 052 · granita con brioche (sicilia, dolce)
> key ingredients: icy lemon granita; golden brioche
> plating: frosty lemon granita heaped in a glass; golden brioche cap resting on top
D: granita con brioche, icy lemon granita heaped in a clear glass
D: a coarse, slushy granular texture, the ice glistening pale yellow
D: a golden domed brioche cap resting on top of the granita
G: a light white frost rime on the chilled glass

## 053 · orecchiette alle cime di rapa (puglia, primo)
> approved in tune v4 (2026-12-20)
> key ingredients: ear-shaped pasta; green turnip tops; chili; anchovy
> plating: little ear-shaped pasta tossed with dark green turnip tops; shallow bowl mound
D: little ear-shaped orecchiette, each piece with a thumb-pressed hollow and a slightly domed back
D: dark green turnip tops, wilted and glossy, tossed through the pasta
D: a mounded toss served in a shallow bowl
G: slivers of melted anchovy glinting amber among the greens
G: thin red chili rings scattered on top

## 054 · panzerotti (puglia, antipasto)
> key ingredients: small fried half-moons; golden blistered; tomato and mozzarella inside
> plating: three small half-moons; one split open showing red tomato and white mozzarella
D: three small panzerotti, each a plump fried half-moon
D: golden blistered crust, its fried surface crisp with bubbles
D: one panzerotto split open, showing red tomato and white mozzarella filling inside
G: a few fresh basil leaves beside the panzerotti on the plate

## 055 · tiella barese (puglia, secondo)
> key ingredients: layered bake; rice; potatoes; mussels
> plating: wedge cut from the bake; layered rice and potatoes; mussel half-shells on top
D: a wedge cut from the tiella barese, a layered bake of rice, potatoes and mussels
D: the cut side showing thin slices of pale-yellow potato between layers of white rice
D: glossy black mussel half-shells set into the top, their flesh showing
G: a thin golden crust of toasted breadcrumbs over the tiella's surface

## 056 · focaccia barese (puglia, lievitato)
> key ingredients: thick golden focaccia; cherry tomatoes; olives; rosemary
> plating: thick golden slab; shiny cherry tomatoes pressed into the top; rosemary sprig
D: a thick golden slab of focaccia barese
D: shiny bright-red cherry tomatoes pressed into the top
D: glossy black olives studded across the top beside the tomatoes
G: a fresh green rosemary sprig laid on top

## 057 · ciceri e tria (puglia, primo)
> key ingredients: chickpeas; pasta; half fried strips golden
> plating: twisted pasta with chickpeas; crispy fried pasta strips standing on top
D: ciceri e tria, strips of pasta twisted into a plump mound
D: whole pale-yellow chickpeas scattered through the twists
D: golden crispy fried tria strips standing upright on top
G: a drizzle of golden olive oil glossing the pasta strips and the chickpeas

## 058 · taralli (puglia, antipasto)
> key ingredients: ring-shaped crackers; golden
> plating: casual stack of golden rings on a rustic wooden board
D: taralli, small ring-shaped crackers with a hard golden-baked crust, each a smooth closed ring around a hole
D: a casual stack of the golden rings piled on a rustic wooden board
G: a few rings resting on their sides at the foot of the stack

## 059 · calzone fritto (puglia, lievitato)
> key ingredients: fried folded pizza; golden; tomato and mozzarella inside
> plating: one large puffed half-moon served whole on paper
D: a large puffed calzone fritto, golden fried dough folded into a half-moon
D: red tomato and white mozzarella folded and sealed inside the dough
G: a thick golden seam along the folded edge
G: the whole calzone resting on a sheet of paper

## 060 · risi e bisi (veneto, primo)
> key ingredients: rice; fresh green peas; creamy
> plating: creamy rice mound; bright green peas scattered through and over the top
D: risi e bisi, a creamy rice mound with soft glossy grains
D: bright green peas scattered through the rice
G: bright green peas dotted over the top

## 061 · sarde in saor (veneto, antipasto)
> key ingredients: sardines; sweet-sour onions; raisins; pine nuts
> plating: shallow dish; sardine rolls under a blanket of sweet-sour golden onions
D: sarde in saor, rolled sardine fillets formed into tight glossy cylinders
D: a blanket of soft golden sweet-sour onions draped over the rolls in a shallow dish
G: plump dark raisins scattered across the onion blanket
G: pale pine nuts strewn on top of the onions

## 062 · fegato alla veneziana (veneto, secondo)
> key ingredients: liver; caramelized golden onions
> plating: liver slices on a bed of caramelized onions; glossy pile on top
D: thin slices of liver, browned at the edges, laid across the bed
D: a broad bed of soft golden-brown caramelized onions beneath the slices
D: a glossy pile of amber-gold onions heaped on top
G: a light gloss of onion glaze coating the slices

## 063 · baccalà mantecato (veneto, antipasto)
> key ingredients: whipped salt cod; white cream; polenta squares
> plating: white whipped cloud mound; small golden polenta square leaning beside
D: a white cloud mound of baccalà mantecato, the whipped salt cod beaten to a thick pale cream
D: a small golden polenta square leaning against the side of the mound
G: soft peaked ridges across the airy surface of the mound

## 064 · tiramisù (veneto, dolce)
> key ingredients: coffee-soaked layers; white mascarpone cream; cocoa
> plating: square portion cut from the tray; dark cocoa top; layered sides visible
D: a square portion of tiramisù cut from the tray, its layered sides clearly visible in the cut
D: coffee-soaked layers, dark brown and moist, running in even bands through the slice
D: thick white mascarpone cream, smooth and pale, filling the bands between the soaked layers
G: a dark dusting of cocoa powder over the top

## 065 · risotto al radicchio rosso (veneto, primo)
> key ingredients: red radicchio; creamy rice
> plating: creamy pale rice mound with deep red radicchio ribbons folded through
D: risotto, creamy pale rice, each plump grain coated and clinging to the next
D: deep red radicchio ribbons folded through the rice, the pale grains streaked with crimson
D: a soft rounded mound of rice on the plate holding its creamy shape
G: a light glossy sheen over the surface of the mound

## 066 · pesto genovese (liguria, primo)
> key ingredients: bright green basil sauce; trofie; potatoes; green beans
> plating: twisted trofie mound coated in bright green; potato and bean pieces mixed in
D: trofie, small twisted pasta spirals with thin tapered ends
D: glossy bright-green basil pesto coating every twist thickly
D: tender pale-yellow potato pieces mixed through the pasta
D: short vivid-green bean segments tossed among the twists
G: a compact mounded heap of the pasta on the plate

## 067 · focaccia genovese (liguria, lievitato)
> key ingredients: golden olive-oil focaccia; salt crystals; dimples
> plating: rectangular dimpled golden sheet; glossy olive-oil shine; salt crystals sparkling
D: a rectangular golden focaccia genovese, a leavened olive-oil sheet dimpled across its whole top
D: the dimples pooling with glossy olive oil, a wet sheen over the surface
G: sparkling white salt crystals scattered over the crust

## 068 · farinata (liguria, lievitato)
> key ingredients: thin golden chickpea pancake; black pepper
> plating: round thin golden pancake; black pepper speckles; one wedge lifted on a spatula
D: a round, thin golden farinata, the chickpea pancake baked flat into a wide disc
G: fine black pepper speckles scattered over the golden top
G: one wedge cut from the pancake, lifted on a spatula

## 069 · torta pasqualina (liguria, antipasto)
> key ingredients: green pastry layers; chard and ricotta; whole eggs
> plating: round pie; cut slice revealing whole eggs and dark greens inside
D: a round torta pasqualina with a pale-green, thinly layered pastry crust
D: a cut wedge slice showing stacked green layers at its edge
D: whole set eggs with rounded yellow yolks revealed in the slice
D: a creamy pale filling of dark green wilted chard and white ricotta
G: a light golden sheen over the surface of the top crust

## 070 · frittura di paranza (liguria, antipasto)
> key ingredients: mixed small fried seafood; golden; lemon
> plating: paper-lined basket; small golden fried fish piled high; lemon wedges
D: frittura di paranza, small mixed seafood fried to a deep golden crisp, piled high in a mound
D: a paper-lined basket cradling the pile, its liner's edge visible around the fried fish
G: bright yellow lemon wedges beside the mound

## 071 · frico (friuli, antipasto)
> key ingredients: crispy golden cheese wafer; or potato-cheese cake
> plating: large thin golden cheese wafer standing upright; crisp lace edges
D: frico, a large thin golden cheese wafer standing upright on the plate
D: crisp lacy frills edging the wafer's rim
G: the face of the sheet lightly blistered into small crisp bubbles

## 072 · goulasch friulano (friuli, secondo)
> key ingredients: paprika beef stew; deep red-brown; polenta
> plating: deep red stew; paprika sheen; polenta wedge beside
D: goulasch friulano, chunks of tender beef in a thick deep red-brown paprika stew
D: a red dust of paprika over the surface of the sauce
D: a golden polenta wedge set beside the stew

## 073 · gubana (friuli, dolce)
> key ingredients: spiral pastry; nuts and raisins
> plating: spiral coiled roll seen from above; golden ring swirl; light sugar dust
D: a gubana, a coiled spiral roll of golden-brown sweet leavened dough, shaped into a ring
D: a swirled filling of dark raisins and chopped nuts wound through the coil
G: a light dusting of white sugar over the crust

## 074 · olive ascolane (marche, antipasto)
> key ingredients: stuffed olives; golden fried; meat filling
> plating: three golden fried ovals; one cut showing green olive ring around the filling
D: olive ascolane, three plump ovals with a crisp golden fried coating
D: one olive cut open, a green olive ring around the meat filling at its center
D: the two remaining ovals whole, their golden coating unbroken
G: a few golden crumbs of breading scattered around the olives on the plate

## 075 · vincisgrassi (marche, primo)
> key ingredients: layered pasta; rich ragù; béchamel; golden top
> plating: tall portion from a round dish; many pale layers; thick golden crust cap
D: vincisgrassi, a tall portion of baked layered pasta from a round dish, thin pale sheets stacked
D: creamy ivory béchamel in soft pale layers between the pasta sheets
D: rich red-brown meat ragù seamed in thin dark lines between the layers
D: a thick golden-brown baked crust cap over the top
G: a light dusting of grated parmigiano over the top crust

## 076 · brodetto (marche, secondo)
> key ingredients: mixed fish stew; red tomato broth
> plating: wide deep bowl of red broth; mixed fish pieces and shells standing
D: brodetto, a mixed fish stew served in a wide deep bowl
D: a red tomato broth with a glossy deep-red surface filling the bowl
D: chunks of mixed fish standing in the broth, their pale flesh against the red
D: shellfish shells standing upright among the fish, edges wet and glistening
G: fresh chopped parsley leaves scattered over the broth's surface

## 077 · arrosticini (abruzzo, secondo)
> key ingredients: thin sheep skewers; charred
> plating: thin skewers laid in a row; charred dark edges; rustic wooden board
D: arrosticini, slim wooden skewers strung with tiny dense cubes of sheep meat
D: charred dark edges seared black around each meat cube
D: thin skewers laid in a neat row on a rustic wooden board
G: fresh rosemary sprigs laid along the edge of the wooden board

## 078 · pasta alla chitarra (abruzzo, primo)
> key ingredients: square-cut spaghetti; red lamb ragù
> plating: high nest of square-edged strands coated in red lamb ragù
D: pasta alla chitarra, long square-cut spaghetti strands with flat squared edges, pale golden
D: a thick red lamb ragù coating every strand, glossy and deep red
D: a high nest of strands standing tall at the center of the plate
G: a light dusting of finely grated pecorino over the pasta nest

## 079 · pallotte cacio e uova (abruzzo, secondo)
> key ingredients: cheese and egg balls; golden fried; red tomato sauce; molten pale-yellow center
> plating: three balls in red sauce; one cut open; molten pale-yellow cheese center
D: three pallotte cacio e uova, each with a crisp deep-golden fried crust
D: glossy brick-red tomato sauce pooling around the balls
D: one ball cut open, revealing a molten pale-yellow cheese center
G: fresh basil leaves scattered over the tomato sauce

## 080 · sagne e fagioli (abruzzo, primo)
> key ingredients: flat pasta ribbons; white beans; red chili
> plating: short flat ribbons draped over whole white beans; rustic clay bowl
D: sagne, short flat pasta ribbons with lightly rippled edges, draped over the beans
D: whole white beans with skins intact, cradled beneath the ribbons
G: a whisper of red chili
G: the dish served in a rustic clay bowl

## 081 · parrozzo (abruzzo, dolce)
> key ingredients: dome cake; golden outside; dark chocolate coating
> plating: round dome cake; dark chocolate coating; golden top band visible
D: a round parrozzo, a smooth dome cake with a golden crust
D: a dark chocolate coating sheathing the dome in deep brown
D: a band of the golden cake visible at the top of the dome
G: a thin glossy flow of dark chocolate pooled at the base of the dome

## 082 · strangozzi al tartufo (umbria, primo)
> key ingredients: thick noodles; black truffle shavings
> plating: thick dark noodles in a shallow bowl; black truffle shavings scattered on top
D: strangozzi, thick long dark noodles, each strand dense and rough
D: a mounded toss served in a shallow bowl
D: thin black truffle shavings scattered on top, dark slivers against the noodles
G: a light veil of olive oil sheening the noodles

## 083 · torta al testo (umbria, antipasto)
> key ingredients: flat griddle bread; greens or sausage filling
> plating: round flat bread folded in half; green filling spilling from the open side
D: a round torta al testo, the thin flat griddle bread with a pale golden, lightly blistered surface
D: the bread folded in half into a plump half-moon with crisp golden edges
D: dark green wilted greens filling, glossy, spilling from the open side
G: a few dark green filling leaves visible beside the bread on the plate

## 084 · canederli (trentino, primo)
> key ingredients: bread dumplings; broth or melted butter
> plating: three round pale dumplings sitting in a pool of melted golden butter
D: three round pale canederli, soft bread dumplings with a rough, breadcrumb-flecked surface
G: a shallow pool of melted golden butter beneath and around the dumplings
G: plump rounded tops rising just above the butter's surface

## 085 · strudel di mele (trentino, dolce)
> key ingredients: rolled apple pastry; cinnamon; raisins
> plating: diagonal slice; spiral layers visible; diced apple filling at the cut; sugar dust
D: a diagonal slice of strudel di mele, thin pastry rolled into a tight spiral of golden-brown layers
D: diced apples, soft and pale golden, filling the coil of pastry at the cut
G: dark wrinkled raisins studded through the apple filling
G: warm brown cinnamon flecks dotted through the apples
G: a light dusting of white icing sugar over the slice

## 086 · casunziei (trentino, primo)
> key ingredients: beetroot ravioli red; poppy seeds; butter
> plating: red half-moon ravioli arranged in a rosette; pale butter glaze pooling
D: casunziei, plump half-moon ravioli of deep-red beetroot pasta
D: a tight rosette of red crescents centered on the plate
D: pale golden melted butter pooling around the rosette, a glossy sheen
G: a scattering of tiny slate-blue poppy seeds over the red crescents

## 087 · fonduta valdostana (valle d'aosta, antipasto)
> key ingredients: melted fontina dip; golden; bread sticks
> plating: small copper pot in the center; bread spears standing around; long dipping fork
D: fonduta valdostana, a thick melted fontina dip in a small copper pot at the center
D: the dip's golden surface smooth and glossy, filling the pot
D: slender pale bread spears standing upright around the pot
G: a long thin dipping fork resting beside the pot

## 088 · carbonade valdostana (valle d'aosta, secondo)
> key ingredients: beef braised in red wine; onions
> plating: tender beef slices over a polenta bed; jammy onions on top
D: carbonade valdostana — slices of beef braised in red wine, deep mahogany-brown and tender
D: a pale-gold polenta bed beneath the beef
D: jammy onions on top, soft amber-gold and glossy
G: a glossy drizzle of red-brown braising liquid pooled around the beef and the polenta

## 089 · malloreddus alla campidanese (sardegna, primo)
> key ingredients: saffron gnocchetti yellow; red sausage sauce
> plating: ridged saffron-yellow shells in a shallow bowl; red sausage ragù coating
D: malloreddus, small saffron-yellow gnocchetti shells with ridged sides
D: a glossy deep-red sausage ragù coating every piece
D: a mounded serving in a shallow bowl
G: crumbled sausage pieces showing through the red sauce

## 090 · porceddu (sardegna, secondo)
> key ingredients: roast suckling pig; crispy amber skin; myrtle
> plating: small whole roast standing on a platter; crisp amber skin; myrtle sprigs around
D: a small whole porceddu, suckling pig roasted deep golden brown, standing upright on a platter
D: taut crisp skin, crackled and glossy amber over the roast
G: sprigs of dark green myrtle scattered around the platter

## 091 · seadas (sardegna, dolce)
> key ingredients: fried pastry; melted cheese inside; bitter honey drizzle
> plating: single golden fried round; thin honey drizzle lines across the top
D: a round seadas of fried pastry, plump with melted cheese inside
D: crisp golden crust, lightly blistered and puffed from the fry
G: thin glossy lines of bitter honey drizzled across the top
G: the single round served alone on the plate

## 092 · fregola con arselle (sardegna, primo)
> key ingredients: toasted pasta pearls; clams; saffron yellow
> plating: mound of toasted pasta pearls; open clams scattered through; saffron yellow
D: fregola, small round pasta pearls with a rough toasted surface, piled into a mound
D: open clam shells scattered through the pearls, their halves gaping to show the meat
D: saffron yellow suffusing the pearls, deep golden tones across the mound
G: chopped green parsley leaves scattered between the fregola pearls and the clams

## 093 · fileja all'nduja (calabria, primo)
> key ingredients: twisted pasta; spicy red nduja sauce
> plating: twisted spiral pasta coated in fiery red sauce; glossy chili shine
D: fileja, long thin pasta strands twisted into tight spirals
D: a fiery red 'nduja sauce coating every strand of the spirals
G: a glossy chili shine across the red sauce

## 094 · cuzzupa (calabria, dolce)
> key ingredients: braided easter bread; whole eggs in shell; colored sugar confetti
> plating: braided golden loaf; whole eggs nested in the loops; colored sugar confetti
D: cuzzupa, a braided sweet bread loaf baked deep golden with plump rope-like braids
D: whole eggs in their shells nested in the braided loops
G: colored sugar confetti in tiny bright dots scattered over the crust

## 095 · lagane e ceci (basilicata, primo)
> approved in tune v4 (2026-12-20)
> rewritten 2026-12-22 (director + ChatGPT, against the reference image)
> key ingredients: wide flat pasta ribbons; chickpeas; red chili
> plating: wide ribbons tangled with whole pale-yellow chickpeas; thick hearty texture
D: lagane, broad flat rather thick ribbons of hand-cut pasta, with slightly uneven, gently wavy edges
D: the ribbons broken into short irregular lengths, each piece flat and open, much wider than a noodle
D: whole pale-yellow chickpeas with skins intact, nestled among and against the flat pasta ribbons
G: a restrained touch of red chili pepper
G: several broad ribbons overlapping and folding naturally among the chickpeas, a few chickpeas resting on top

## 096 · strascinati con mollica (basilicata, primo)
> key ingredients: dragged pasta; golden breadcrumbs; crumbled fried red peppers
> plating: thick hand-dragged pasta discs; golden crumbs with red pepper flecks on top
D: strascinati, thick hand-dragged pasta discs with a rough drag-marked surface and softly domed backs
D: mollica, golden breadcrumbs scattered in a crumbly layer over the discs
G: flecks of crumbled fried red peppers studding the golden crumbs

## 097 · peperoni cruschi (basilicata, contorno)
> key ingredients: crispy fried sweet red peppers
> plating: small heap of glossy crispy red pepper curls on a white plate
D: peperoni cruschi, curls of deep-red fried sweet pepper with a crisp, glossy skin
D: a small loose heap of the crisped curls mounded on a white plate
G: a few glossy curls overlapping at the top of the heap

## 098 · polpo alla lucana (basilicata, secondo)
> key ingredients: octopus stew; red Senise pepper sauce
> plating: coiled octopus tentacles in thick deep-red pepper sauce
D: polpo alla lucana, octopus tentacles stewed tender and coiled into tight spiral rings
D: thick deep-red Senise pepper sauce pooling around the coils
G: a glossy red glaze of pepper sauce clinging to the tentacle flesh
G: pale round suckers studding the outer curve of each coil

## 099 · cavatelli e fagioli (molise, primo)
> key ingredients: hand-rolled shells; white beans; chili
> plating: small shell-shaped pasta in a deep bowl; white beans scattered; chili flecks
D: small hand-rolled cavatelli, short curled shells with a dimpled hollow
D: whole creamy white beans scattered between the shells
D: a mounded toss served in a deep bowl
G: flecks of red chili scattered over the top

## 100 · calcioni molisani (molise, dolce)
> key ingredients: fried sweets; ricotta filling
> plating: small golden fried ravioli dusted with sugar; one cut showing white ricotta
D: calcioni molisani, small fried ravioli with crisp golden pastry
D: one piece cut open, smooth white ricotta filling showing at its center
G: a light dusting of white sugar over the golden tops
