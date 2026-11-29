"""Données officielles — Chimie, Terminale D (40 h).

Source : « Nouveaux programmes d'enseignement du second cycle », classe de
Terminale D, Chimie (pages imprimées 346 à 354 ; pages 351 à 359 du PDF).

Même format que CHIMIE_TLE_C : un chapitre porte directement les trois
colonnes officielles (1 chapitre = 1 notion).

Conventions de transcription :
- contenus : un item par ligne, précédé de « - » ; les intertitres du
  programme (« Réactions : », ...) sont sur une ligne sans tiret ;
- objectifs : un objectif par ligne ;
- commentaires : un paragraphe par ligne ;
- formules chimiques réécrites en Unicode (H₃O⁺, CH₃COO⁻, ⇌, ...).

Fidélité au texte officiel : dans « Acides α-aminés », le programme écrit
« le cation en milieu basique pH > pKa₁, l'anion en milieu acide
pH < pKa₂ ». La phrase est reproduite telle quelle bien qu'elle soit
chimiquement inversée (le cation prédomine en milieu acide).
"""

CHIMIE_TLE_D = [
    {
        "theme": "Chimie générale : acides et bases en solution aqueuse",
        "volume_horaire": 16,
        "chapitres": [
            {
                "titre": "Solutions aqueuses",
                "contenus": (
                    "- Eau solvant ionisant ;\n"
                    "- Dissociation ionique de l'eau pure; produit ionique de l'eau, pH de l'eau ;\n"
                    "- Solutions acides, solutions basiques ;\n"
                    "- pH d'une solution."
                ),
                "objectifs": (
                    "Expliquer la dispersion des ions lors de la dissolution dans l'eau d'un composé ionique ;\n"
                    "Expliquer l'ionisation d'un composé moléculaire polaire en présence de molécules d'eau ;\n"
                    "Exprimer l'électroneutralité d'une solution aqueuse ;\n"
                    "Expliquer la dissociation ionique de l'eau ;\n"
                    "Donner Ke et pKe à 25 °C ;\n"
                    "Définir le pH d'une solution ;\n"
                    "Passer du pH aux concentrations en ions H₃O⁺ et OH⁻ et inversement ;\n"
                    "Mesurer un pH à l'aide d'un pH-mètre."
                ),
                "commentaires": (
                    "Du fait de sa forte constante diélectrique l'eau affaiblit les liaisons ioniques. Le cristal ionique s'effondre et les ions se dispersent; Les molécules d'eau polaires se fixent sur les ions par attraction électrostatique; c'est l'hydratation. Avec les molécules polaires comme HCl on assiste dans le solvant eau à une accentuation de la polarisation jusqu'à rupture de la liaison. Les ions Cl⁻ et H⁺ se séparent puis s'hydratent; L'ion H⁺ s'associe par une liaison covalente (dative) à une molécule d'eau pour donner l'ion hydronium stable H₃O⁺, qui lui même s'hydrate en H₃O⁺, nH₂O. Il n'est en général pas fait mention des molécules d'eau fixées par attraction électrostatique du type ion-dipôle car ce type de liaison est faible. Parfois on ajoute pour faire état de cette hydratation la mention aqueux : ex Cu²⁺aq, H₃O⁺aq. L'élève doit faire une distinction nette entre la concentration initiale notée C et la concentration effective dans la solution en une espèce donnée notée [A] pour une espèce A.\n"
                    "On rappellera la réaction extrêmement limitée d'autoprotolyse de l'eau (vue en classe de seconde) dont l'expression numérique est le produit ionique de l'eau. Celui-ci s'exprime sous la forme a(H₃O⁺) × a(OH⁻) = Ke ; il s'agit d'un produit d'activités, grandeur unité dont la valeur numérique, aux concentrations rencontrées dans le programme (10⁻¹ mol.L⁻¹), est sensiblement égale à la concentration exprimée en mol.L⁻¹. On écrira donc en terminale [H₃O⁺] × [OH⁻] = Ke, [H₃O⁺] et [OH⁻] exprimés en mol.L⁻¹, Ke sans unité.\n"
                    "On affirmera que dans toute solution aqueuse ce produit ionique reste constant à une température donnée : 10⁻¹⁴ à 25 °C, 10⁻¹⁵ à 0 °C, 10⁻¹³ à 60 °C. Le professeur s'assurera de la bonne connaissance par les élèves de la grandeur pH et de l'échelle des pH. La mesure du pH se fera avec un pH-mètre, à défaut le professeur utilisera le papier pH."
                ),
            },
            {
                "titre": "Solutions aqueuses d'acide chlorhydrique et d'hydroxyde de sodium",
                "contenus": (
                    "- Définitions : selon Brönsted ; caractères d'un acide fort et d'une base forte ;\n"
                    "- Application des formules pH = −log C (acides forts) et pH = 14 + log C (bases fortes) ;\n"
                    "- Caractéristiques de la réaction entre le chlorure d'hydrogène et l'eau.\n"
                    "- Dilution d'une solution d'acide ou d'une base."
                ),
                "objectifs": (
                    "Définir selon Brönsted un acide et une base ;\n"
                    "Définir les caractères d'un acide fort et d'une base forte ;\n"
                    "Appliquer les formules pH = −log C (acides forts) et pH = 14 + log C (bases fortes) ;\n"
                    "Reconnaître le caractère de la réaction entre le chlorure d'hydrogène et l'eau ;\n"
                    "Calculer une concentration à partir d'un pH (et inversement) par utilisation d'une calculatrice ou à défaut d'une table de correspondance concentration-pH ;\n"
                    "Réaliser une dilution en partant d'une solution concentrée d'acide chlorhydrique ou d'une masse donnée de soude."
                ),
                "commentaires": (
                    "D'une façon générale dans toute l'étude des solutions aqueuses acides et basiques les solutions utilisées ne seront ni trop concentrées ni trop diluées afin de pouvoir confondre les valeurs numériques de l'activité et de la concentration et de négliger dans le bilan total les ions apportés par la dissociation de l'eau. Pour cela on se limitera à des solutions acides et basiques de concentrations comprises entre 10⁻¹ et 10⁻⁶ mol.L⁻¹ près. On se gardera de donner une précision excessive aux concentrations traduites des mesures de pH (exprimées à 0,1 unité pH). En effet Δ[H₃O⁺]/[H₃O⁺] = 2,3·ΔpH, soit dans notre cas une incertitude relative de 23 %. On se rappellera également que toute mesure de pH avec le pH-mètre est dépendante de la qualité de la solution d'étalonnage.\n"
                    "On écrira la réaction du chlorure d'hydrogène avec l'eau. On admettra qu'aux concentrations envisagées précédemment la réaction est totale; on établira la relation entre le pH et la concentration; on en fera la vérification expérimentale. On fera la même vérification avec des solutions de soude. Dans le cas de ces solutions acides et basiques on pourra remarquer qu'une dilution de 1 à 10 se traduit par une variation de pH de 1 unité. Cette propriété ne se trouve pas, bien évidemment, dans le cas des acides et bases faibles."
                ),
            },
            {
                "titre": "Couples acide-base",
                "contenus": (
                    "- Constante d'acidité, pKa, coefficient d'ionisation, domaine de prédominance ;\n"
                    "- Classification des couples acide-base en solution aqueuse ;\n"
                    "- Nivellement par les couples de l'eau dans le cas des acides et des bases fortes ;\n"
                    "- Couple d'un indicateur coloré."
                ),
                "objectifs": (
                    "Expliquer le caractère limité et réversible de la réaction d'un acide faible ou d'une base faible avec l'eau ;\n"
                    "Exprimer la constante d'acidité d'un couple acide/base ;\n"
                    "Calculer un pKa à partir du Ka ;\n"
                    "Donner les couples acide-base des acides et bases au programme ;\n"
                    "Donner les deux couples acide-base de l'eau ;\n"
                    "Comparer la force des acides et des bases de plusieurs couples à partir de leur Ka ou pKa ;\n"
                    "Recenser les espèces chimiques dans une solution ;\n"
                    "Appliquer les relations d'électroneutralité et de conservation de la matière ;\n"
                    "Calculer le coefficient d'ionisation ;\n"
                    "Reconnaître les espèces majoritaires, minoritaires, ultra minoritaires ;\n"
                    "Déterminer les formes prédominantes d'une espèce donnée ;\n"
                    "Connaître que le seul acide présent dans une solution d'acide fort est l'ion H₃O⁺ et que la seule base présente dans une solution de base forte est l'ion OH⁻ ;\n"
                    "Expliquer l'équilibre d'un indicateur coloré acido-basique."
                ),
                "commentaires": (
                    "Le concept de couple acide-base sera introduit à partir d'une étude expérimentale sur le couple acide éthanoïque / ion éthanoate ; on montrera d'abord que la réaction de l'acide éthanoïque avec l'eau est une réaction limitée et réversible. On définira ainsi l'acide éthanoïque comme un acide faible. Le caractère limité de la réaction peut être mis en évidence par des mesures comparatives de pH entre des solutions d'acide éthanoïque et d'acide chlorhydrique de même concentration.\n"
                    "Le caractère réversible lié à la réaction de l'ion acétate sur l'ion hydronium peut être mis en évidence par l'action de l'acide chlorhydrique sur l'ion, réaction qui se traduit par une diminution de la concentration en H₃O⁺. On peut ajouter une même quantité d'acide à une solution d'éthanoate de sodium et à une solution de chlorure de sodium de même concentration et comparer les pH. Ceci suggère la réaction équilibrée : CH₃COOH + H₂O ⇌ CH₃COO⁻ + H₃O⁺. On se trouve en présence de deux couples acide-base : le couple CH₃COOH / CH₃COO⁻ et le couple H₃O⁺/H₂O. La réaction également équilibrée de l'ammoniac sur l'eau NH₃ + H₂O ⇌ NH₄⁺ + OH⁻ permet d'introduire le couple NH₄⁺ / NH₃. L'ion ammonium est un acide de Brönsted.\n"
                    "On admettra, qu'à une température donnée il existe entre les concentrations des différentes espèces une relation du type : [Base]·[H₃O⁺]/[Acide] = Ka ; on établira : pH = pKa + log([Base]/[Acide]). Ka est la constante d'acidité du couple acide/base ; pKa = −log Ka.\n"
                    "L'acide est d'autant plus fort que sa constante Ka est plus grande, donc que son pKa est plus faible. On définira les domaines de prédominance. Pour pH <pKa la forme prédominante est l'acide; pour pH >pKa la forme prédominante est la base, Une variation de une unité pH autour du pKa suffit à rendre une forme minoritaire par rapport à l'autre, On utilisera avec profit les notions d'espèces majoritaires, minoritaires, ultra minoritaire.\n"
                    "Dans le cas des acides et des bases fortes l'équilibre est totalement déplacé vers la droite. Le seul acide existant dans la solution est l'ion H₃O⁺, la seule base est l'ion OH⁻. De ce fait tous les acides forts se comportent de la même façon; il en est de même pour les bases fortes; l'eau nivelle les acides et les bases forts.\n"
                    "Les élèves utiliseront lors des exercices les équations d'électroneutralité et de conservation de la matière, le produit ionique de l'eau et la constante d'acidité (ou le pKa). Ils devront à partir d'un pH exprimer les concentrations des diverses espèces. Le coefficient d'ionisation est au programme. Chaque fois que possible on privilégiera le raisonnement plutôt que le calcul; ainsi les déplacements de l'équilibre acido-basique par modification des paramètres pourront être abordés de façon simple par utilisation de la loi de modération (Le Chatelier). Les élèves devront connaître au moins les noms et les formules des acides: chlorhydrique, nitrique, bromhydrique, iodhydrique, sulfurique, éthanoïque, méthanoïque, monochloroéthanoïque, benzoïque, et des bases: hydroxyde de sodium, de potassium, de calcium, ammoniac, méthylamines, éthylamines, qu'ils sont susceptibles de rencontrer dans les exercices d'application. Un indicateur coloré acido-basique a une forme acide et une forme basique de couleurs différentes. L'espèce prédominante au pH considéré impose sa couleur."
                ),
            },
            {
                "titre": "Réaction acide-base",
                "contenus": (
                    "- Courbe pH = f(v), point d'équivalence, choix de l'indicateur coloré ;\n"
                    "- Dosage pour les cas suivants: acide fort- base forte, acide faible - base forte, base faible- acide fort."
                ),
                "objectifs": (
                    "Reconnaître une réaction acide-base ;\n"
                    "Reconnaître le tracé caractéristique des courbes pH = f(v) des dosages au programme ;\n"
                    "Tracer une courbe pH = f(v) ;\n"
                    "Interpréter une courbe pH = f(v) ;\n"
                    "Justifier le choix de l'indicateur coloré pour un dosage donné ;\n"
                    "Utiliser la méthode des tangentes pour déterminer le point d'équivalence ;\n"
                    "Déterminer le point de demi-équivalence."
                ),
                "commentaires": (
                    "La réaction acide base a dans tous les cas de figure pour équation-bilan : H₃O⁺ + OH⁻ → 2 H₂O. Cette réaction est pratiquement totale. Les ions H₃O⁺ et OH⁻ se neutralisent.\n"
                    "On étudiera la courbe pH = f(v) dans les cas suivants: acide fort- base forte, acide faible - base forte, base faible -acide fort. Le point d'équivalence sera déterminé par la méthode (approchée) des tangentes, qui donne des résultats satisfaisants. On s'intéressera à la pente tout au long de la courbe; elle mesure l'importance de la variation du pH en fonction du volume ajouté. Dans le cas des acides et des bases faibles on notera la présence d'un premier point d'Inflexion à pH = pKa. Au point d'équivalence (deuxième point d'inflexion) on a : n(H₃O⁺) = n(OH⁻).\n"
                    "Le professeur développera les raisons du choix de l'indicateur coloré pour un dosage donné. La normalité n'est pas au programme. Les concentrations choisies pour ces différents dosages seront de l'ordre de 10⁻² mol.L⁻¹. On se rappellera que la méthode volumétrique est une méthode précise pour déterminer une concentration. Les élèves devront savoir faire un dosage en choisissant l'indicateur approprié."
                ),
            },
            {
                "titre": "Solutions tampon",
                "contenus": (
                    "- Définition, propriétés ;\n"
                    "- Usage ;\n"
                    "- Exemples de solutions tampon."
                ),
                "objectifs": (
                    "Définir une solution tampon par ses propriétés ;\n"
                    "Reconnaître l'effet tampon sur une courbe de dosage acide faible- base forte ;\n"
                    "Donner au moins un exemple de solution tampon ;\n"
                    "Citer à partir d'un exemple, les méthodes de fabrication d'une solution tampon ;\n"
                    "Citer quelques applications de l'effet tampon."
                ),
                "commentaires": (
                    "La notion de solution tampon peut être introduite à partir de l'observation de la courbe de dosage de l'acide éthanoïque par la soude. On attirera l'attention des élèves sur la très faible variation du pH de part et d'autre du point de demi-équivalence. La solution autour de ce point est dite tamponnée.\n"
                    "Le pH d'une solution tampon reste pratiquement insensible, d'une part à la dilution, d'autre part à un ajout en quantité modérée d'une base ou d'un acide quelconque. On a un effet tampon.\n"
                    "A pH = pKa, la concentration en forme acide (CH₃COOH) est égale à la concentration en forme basique (CH₃COO⁻). On pourra réaliser la même solution à partir d'un mélange équimolaire acide éthanoïque - éthanoate de sodium. Le cas de la base faible - acide fort peut être étudié sous forme d'exercice."
                ),
            },
        ],
    },
    {
        "theme": "Chimie organique",
        "volume_horaire": 24,
        "chapitres": [
            {
                "titre": "Alcools",
                "contenus": (
                    "- Définition et nomenclature ;\n"
                    "- Trois classes d'alcool ;\n"
                    "- Méthodes de préparation: hydratation des alcènes, fermentation ;\n"
                    "- Quelques propriétés des alcools: réaction avec le sodium, déshydratation, oxydation des alcools primaires et secondaires ;\n"
                    "- Groupe carbonyle C=O des aldéhydes et cétones; caractère réducteur des aldéhydes ;\n"
                    "- Exemples de polyols: glycol, glycérol."
                ),
                "objectifs": (
                    "Définir un alcool et donner sa formule générale ;\n"
                    "Définir les trois classes d'alcools ;\n"
                    "Utiliser les règles de leur nomenclature ;\n"
                    "Nommer un alcool à partir de sa formule semi-développée ;\n"
                    "Donner la formule semi-développée d'un alcool dont on connaît le nom ;\n"
                    "Définir un carbone asymétrique ;\n"
                    "Représenter les énantiomères selon FISCHER ;\n"
                    "Citer les méthodes de préparation d'un alcool et la possibilité d'obtenir deux alcools isomères dans certains cas ;\n"
                    "Ecrire et utiliser l'équation de la réaction du sodium sur un alcool pur ;\n"
                    "Citer les réactions de déshydratation d'un alcool ;\n"
                    "Expliquer l'oxydation ménagée d'un alcool et l'influence de la classe de l'alcool ;\n"
                    "Distinguer expérimentalement aldéhydes et cétones ;\n"
                    "Donner les réactions mettant en évidence le caractère réducteur d'un aldéhyde ;\n"
                    "Nommer un aldéhyde et une cétone à partir de leur formule semi-développée ;\n"
                    "Donner la formule et le nom du glycol et du glycérol."
                ),
                "commentaires": (
                    "La construction de modèles moléculaires comportant un, puis deux atomes d'oxygènes, permettra aux élèves de trouver les enchaînements caractérisant un alcool, un éther-oxyde, un aldéhyde, une cétone, un acide, un ester, un chlorure d'acyle, un anhydride acide, dont on fera les représentations de Lewis.\n"
                    "On fera la distinction des trois classes d'alcool à partir de leur formule de Lewis. On montrera que leurs comportements chimiques sont différents. On réalisera l'oxydation de l'éthanol en utilisant différents dispositifs expérimentaux: lampe sans flamme avec un filament de cuivre ou de platine, dichromate de potassium à chaud ou à froid en milieu acide, permanganate de potassium en milieu acide, oxydation biologique. On montrera que les produits de l'oxydation dépendent des conditions opératoires, Les équations bilan seront obtenues par utilisation des demi réactions d'oxydoréduction.\n"
                    "L'utilisation de la dinitrophénylhydrazine (D.N.P.H) permet de caractériser le groupement C=O des aldéhydes et cétones. Le réactif de Schiff caractérise les aldéhydes. On en fera l'étude expérimentale. On ne donnera pas les formules de ces composés ni les équations bilan des réactions.\n"
                    "On donnera les équations bilan des réactions des aldéhydes avec la liqueur de Fehling et le nitrate d'argent ammoniacal (réactif de Tollens). Le professeur fera apparaître l'importance industrielle des différents composés: alcools, aldéhydes, cétones, et polyols."
                ),
            },
            {
                "titre": "Acides carboxyliques",
                "contenus": (
                    "Acides carboxyliques :\n"
                    "- Définition ;\n"
                    "- Formule ;\n"
                    "- Exemples ;\n"
                    "- Nomenclature ;\n"
                    "Réactions :\n"
                    "- Estérification ;\n"
                    "- Hydrolyse d'un ester ;\n"
                    "- Saponification ;\n"
                    "- Passage aux fonctions dérivées, anhydride d'acide et chlorure d'acyle, utilisation pour la synthèse des esters."
                ),
                "objectifs": (
                    "Définir un acide carboxylique et donner sa formule générale ;\n"
                    "Donner la formule développée du groupe carboxyle ;\n"
                    "Donner le nom d'un acide à partir de sa formule semi-développée (et inversement) ;\n"
                    "Donner la réaction d'estérification d'un monoacide organique par un monoalcool ;\n"
                    "Nommer un ester connaissant l'acide et l'alcool correspondants ;\n"
                    "Donner les caractères de la réaction d'estérification d'un acide organique ;\n"
                    "Expliquer l'équilibre chimique dynamique ;\n"
                    "Distinguer accroissement de la vitesse de réaction et déplacement de l'équilibre ;\n"
                    "Reconnaître l'influence de la température et du catalyseur dans l'accroissement de la vitesse ;\n"
                    "Donner un exemple de réaction de saponification ;\n"
                    "Définir les corps gras, tri esters du glycérol ;\n"
                    "Réaliser une estérification, une hydrolyse, une saponification ;\n"
                    "Donner les réactions de préparation des chlorures d'acyle et des anhydrides d'acide ;\n"
                    "Nommer un chlorure d'acyle et un anhydride d'acide ;\n"
                    "Expliquer l'intérêt des chlorures d'acyle et anhydrides d'acide dans la préparation des esters."
                ),
                "commentaires": (
                    "Le groupe carboxyle est le terme ultime de l'oxydation des alcools primaires, De nombreux acides organiques sont présents dans la nature. L'élève connaîtra au moins les acides méthanoïque, éthanoïque, propanoïque, butanoïque. Les huiles animales et végétales sont composées d'esters d'acides gras, acides organiques, saturés ou insaturés ayant une longue chaîne carbonée.\n"
                    "L'estérification permet d'introduire la notion d'équilibre chimique dynamique. On montrera que l'on obtient un même état final, que l'on parte d'un mélange équimoléculaire acide-alcool ou d'un mélange équimolaire eau-ester. On signalera qualitativement les possibilités de déplacement de l'équilibre par ajout ou retrait de l'un des réactifs ou produits, respectant en cela une loi de modération: le système étant en équilibre, toute modification d'un paramètre de l'équilibre se traduit par un déplacement de celui-ci s'opposant par ses effets à cette modification. On parlera de l'influence de la température et du catalyseur sur la vitesse de réaction.\n"
                    "Pour évaluer l'avancement de la réaction d'estérification on fait en général un dosage acide-base, Le professeur fera un bref retour sur les connaissances de seconde.\n"
                    "L'utilisation de chlorures d'acyle ou d'anhydrides d'acide permet la formation d'un ester par une réaction rapide et totale. L'accent sera mis sur l'importance industrielle des acides et de leurs dérivés,"
                ),
            },
            {
                "titre": "Amines",
                "contenus": (
                    "Amine :\n"
                    "- Définition d'une amine\n"
                    "- Formule générale\n"
                    "- Trois classes d'amines ;\n"
                    "- Nomenclature.\n"
                    "Quelques propriétés des amines :\n"
                    "- Caractère basique ;\n"
                    "- Caractère nucléophile (réaction avec les dérivés halogénés, passage aux amides) ;\n"
                    "- Amides : définition, nomenclature."
                ),
                "objectifs": (
                    "Définir une amine et donner sa formule générale ;\n"
                    "Reconnaître le groupe fonctionnel et la classe d'une amine dans sa formule semi-développée ;\n"
                    "Nommer les amines ;\n"
                    "Expliquer le caractère basique et d'une façon générale nucléophile des amines par la présence d'un doublet libre ;\n"
                    "Donner au moins un exemple de réaction exprimant le caractère basique d'une amine ;\n"
                    "Exprimer les couples acide/base des amines primaires, secondaires, tertiaires. Définir leur pKa ;\n"
                    "Donner au moins une réaction exprimant le caractère nucléophile d'une amine ;\n"
                    "Ecrire les équations bilan de formation des amides ;\n"
                    "Définir un amide ;\n"
                    "Nommer les amides."
                ),
                "commentaires": (
                    "Du fait des propriétés acido-basique des amines et des acides aminés, il est souhaitable de traiter cette partie après la chimie générale. La formule d'une amine s'obtient par remplacement d'un (ou plusieurs) atome(s) d'hydrogène d'une molécule d'ammoniac par un (ou plusieurs) groupe(s) alkyle. On citera les trois classes d'amines: primaire, secondaire, tertiaire.\n"
                    "Le doublet libre de l'azote peut intervenir dans de nombreuses réactions. L'amine a un caractère nucléophile et réagit facilement avec les composés électrophiles; pour les composés carbonés il en résulte une substitution si le carbone est saturé ou une addition s'il est insaturé. Le caractère acido-basique est un exemple du caractère nucléophile ; le doublet électronique de l'azote est toujours susceptible d'être utilisé pour fixer un proton. L'amine est un accepteur de protons donc une base. L'ion ammonium conjugué est un acide. L'action sur les dérivés halogénés en est un autre exemple; l'amine déplace l'halogène et se fixe sur le groupement électrophile restant. R-NH₂ + R'-Cl → R-NH-R' + HCl (alkylation) et R-NH₂ + R'-CO-Cl → R-NH-CO-R' + HCl (acylation) ..."
                ),
            },
            {
                "titre": "Acides α-aminés",
                "contenus": (
                    "Acide α-aminé :\n"
                    "- Définition d'un acide α-aminé;\n"
                    "- Formule générale ;\n"
                    "- Exemples ;\n"
                    "- Représentation de Fischer ;\n"
                    "- Existence de plusieurs formes.\n"
                    "Quelques propriétés des acides α-aminés :\n"
                    "- Liaison peptidique, passage aux protéines ;\n"
                    "- Importance des protéines en biochimie : cas des enzymes."
                ),
                "objectifs": (
                    "Définir et donner la formule générale d'un acide α-aminé ;\n"
                    "Faire la représentation de Fischer d'un acide α-aminé ;\n"
                    "Donner les couples acide-base : H₃N⁺-CHR-COOH / H₃N⁺-CHR-COO⁻ et H₃N⁺-CHR-COO⁻ / H₂N-CHR-COO⁻ ;\n"
                    "Trouver le domaine de prédominance de chacune des trois formes ioniques, connaissant les pKa des deux couples ;\n"
                    "Expliquer la liaison peptidique ;\n"
                    "Donner un exemple de réaction d'activation d'une fonction acide par transformation en chlorure d'acyle ;\n"
                    "Donner un exemple de «blocage» d'une fonction acide par sa transformation en une fonction amide ;\n"
                    "Donner le rôle des enzymes."
                ),
                "commentaires": (
                    "Les acides α-aminés ont une grande importance en tant que constituants des êtres vivants. La formule générale d'un acide α-aminé est H₂N-CHR-COOH. On présentera quelques noms et formules d'acides α-aminés. On citera la représentation de Fischer qui montre la possibilité, pour une même formule brute, de deux molécules images l'une de l'autre dans un miroir : il s'agit d'isomères optiques. On signalera l'importance de cette notion dans le monde de vivant. La mémorisation des formules chimiques des acides α-aminés est hors programme.\n"
                    "On représentera les différentes formes ioniques que peut prendre la molécule. Le zwitterion (ou amphion), la forme cationique ou la forme anionique. On n'évoquera pas la présence éventuelle de groupes acides ou basiques dans le radical R.\n"
                    "H₃N⁺-CHR-COOH (forme cationique).\n"
                    "H₃N⁺-CHR-COO⁻ (zwitterion). H₂N-CHR-COO⁻ (forme anionique). Toute molécule d'acide α-aminé présente donc deux couples acide-base. L'espèce prédominante dépend du pH ; c'est le cation en milieu basique pH > pKa₁, l'anion en milieu acide pH < pKa₂, le zwitterion aux pH intermédiaires. L'étude détaillée des propriétés acido-basiques est hors programme.\n"
                    "Les protéines sont des macromolécules formées par l'enchaînement d'acides α-aminés ; cet enchaînement est produit par élimination d'une molécule d'eau entre le groupe amine de l'un et le groupement acide de l'autre; on a la liaison peptidique : -NH-CHR-CO-NH-CHR'-CO-.\n"
                    "Les protéines sont des polyamides. Les enzymes sont des protéines qui ont un rôle catalytique."
                ),
            },
        ],
    },
]
