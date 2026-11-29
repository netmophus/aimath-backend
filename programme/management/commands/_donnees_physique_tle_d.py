"""Données officielles — Physique, Terminale D (95 h).

Source : « Nouveaux programmes d'enseignement du second cycle », classe de
Terminale D, Physique (pages imprimées 329 à 345 ; pages 334 à 350 du PDF).

Même format que PHYSIQUE_TLE_C : un chapitre porte directement les trois
colonnes officielles (1 chapitre = 1 notion). Les 5 thèmes sont fournis,
Mécanique comprise.

Conventions de transcription :
- contenus : un item par ligne, précédé de « - » ;
- objectifs : un objectif par ligne ;
- commentaires : un paragraphe par ligne ;
- formules réécrites en texte lisible (ΣF = m·a_G, e = −dΦ/dt, ...) ; les
  grandeurs F, p, a, v, E, B, l, n, OM y sont des vecteurs.

Thème 5 : le programme officiel ne numérote aucun chapitre ; le contenu
unique est intitulé « Radioactivité ».
"""

PHYSIQUE_TLE_D = [
    {
        "theme": "Mécanique",
        "volume_horaire": 28,
        "chapitres": [
            {
                "titre": "Cinématique",
                "contenus": (
                    "- Repère, vecteur vitesse, vecteur accélération ;\n"
                    "- Étude cinématique de quelques mouvements: mouvement rectiligne uniforme, mouvement rectiligne uniformément varié, mouvement circulaire uniforme."
                ),
                "objectifs": (
                    "Caractériser les référentiels courants: de Copernic, géocentrique, terrestres ;\n"
                    "Repérer la position d'un mobile ponctuel par son vecteur position et par son abscisse curviligne ;\n"
                    "Donner l'expression du vecteur vitesse en fonction de ses cordonnées cartésiennes et de son abscisse curviligne ;\n"
                    "Donner l'expression du vecteur accélération dans un repère cartésien fixe et dans le repère de Freinet ;\n"
                    "Reconnaître un mouvement rectiligne uniforme, un mouvement circulaire uniforme ;\n"
                    "Définir et reconnaître un mouvement rectiligne uniformément varié (accéléré ou retardé) ;\n"
                    "Utiliser un enregistrement de trajectoire pour déterminer le vecteur vitesse d'un mobile et son vecteur accélération."
                ),
                "commentaires": (
                    "Le professeur consacrera au maximum huit semaines à l'étude de la dynamique.\n"
                    "Ce chapitre fait référence à des notions connues depuis la première: repère, vecteur position, vecteur vitesse. Il s'agit de les ordonner dans un raisonnement plus global introduisant notamment la dérivation vectorielle; cette démarche permet d'introduire le vecteur accélération à partir de l'hodographe.\n"
                    "La position du mobile peut être repérée par les coordonnées de son vecteur position ou par son abscisse curviligne.\n"
                    "La vitesse peut être exprimée en fonction de la dérivée par rapport au temps des coordonnées du vecteur position ou par la dérivée de l'abscisse curviligne.\n"
                    "A l'occasion de l'étude du mouvement circulaire uniforme on introduira les coordonnées polaires et les notions de vecteur vitesse et accélération angulaires.\n"
                    "L'élève connaîtra les composantes de l'accélération dans le repère de Freinet.\n"
                    "Les mouvements rectilignes uniformes et uniformément variés devront être parfaitement connus. On les étudiera également en utilisant des enregistrements. On mettra en évidence dans le cas du mouvement rectiligne uniformément varié la progression arithmétique des espaces parcourus pendant des intervalles de temps égaux."
                ),
            },
            {
                "titre": "Mouvement du centre d'inertie d'un solide",
                "contenus": (
                    "- Relation ΣF = dp/dt ;\n"
                    "- Théorème du centre d'inertie : ΣF = m·a_G."
                ),
                "objectifs": (
                    "Définir un repère galiléen et justifier les approximations faites dans l'utilisation d'un repère géocentrique ou d'un repère terrestre ;\n"
                    "Énoncer le théorème du centre d'inertie dans le cas d'un solide ;\n"
                    "Connaître la méthode de mise en œuvre de la relation ΣF = m·a_G dans le cas d'un solide."
                ),
                "commentaires": (
                    "L'importance du centre d'inertie vient du fait qu'il a un rôle privilégié dans l'étude du mouvement du solide; ainsi le mouvement quelconque apparemment complexe d'un solide glissant en tournant sur lui-même sur un coussin d'air illustre le rôle particulier joué par ce point dont le mouvement reste simple. On a vu en première que c'est le centre d'inertie. La relation barycentrique sera connue des élèves. On rappellera à partir de celle-ci que la quantité de mouvement du solide est le produit de sa masse par le vecteur vitesse de son centre d'inertie : p = m·v_G.\n"
                    "Il conviendra d'insister sur le fait que le principe d'inertie déjà connu n'est valable que dans un repère galiléen (repère de Copernic et tout repère en translation à vitesse uniforme par rapport à celui-ci). Le repère géocentrique est approximativement galiléen. Les repères terrestres (dont le repère du laboratoire) ne peuvent être assimilés à des repères galiléens que pour des expériences de courtes durées. Le principe de l'action et de la réaction (ou principe des interactions), vu en seconde, sera rappelé sous sa forme la plus générale.\n"
                    "La relation ΣF = dp/dt (appelée parfois relation fondamentale) permet d'étudier le mouvement du centre d'inertie d'un système quelconque (et donc d'un solide) sous l'action des forces qui lui sont appliquées (forces extérieures).\n"
                    "Cette relation peut s'écrire dans le cas d'un système à masse constante ΣF = m·a_G (théorème du centre d'inertie).\n"
                    "Elle n'est valable que dans un repère galiléen. Le professeur indiquera que le mouvement d'un point quelconque du solide est composé du mouvement du centre d'inertie et d'un mouvement de rotation de ce point autour du centre d'inertie (cas d'une bille par exemple).\n"
                    "La méthode de mise en œuvre de la relation ΣF = dp/dt (ou ΣF = m·a_G) dans le cas d'un solide est: définir le repère, préciser le solide choisi comme système, faire l'inventaire des forces appliquées à ce système, et appliquer la relation.\n"
                    "Le théorème de l'énergie cinétique se déduit de la relation fondamentale (on peut aisément le démontrer dans le cas d'un solide en translation). Il permet souvent de simplifier la résolution des problèmes. Les forces d'Inertie ne sont pas au programme. On appliquera le théorème du centre d'inertie à quelques situations physiques classiques: monte charge, solide glissant sur un plan incliné, véhicule dans un virage, systèmes à poulie avec masse négligeable (du type machine d'Atwood), pendule conique, solide glissant sur une sphère..."
                ),
            },
            {
                "titre": "Mouvement dans le champ de pesanteur terrestre",
                "contenus": (
                    "- Attraction gravitationnelle, champ de gravitation, champ de gravitation terrestre ;\n"
                    "- Champ de pesanteur terrestre ;\n"
                    "- Mouvement des satellites ;\n"
                    "- Chute libre, projectiles."
                ),
                "objectifs": (
                    "Enoncer la loi de Newton sur la gravitation universelle ;\n"
                    "Définir le champ de gravitation ;\n"
                    "Donner l'expression du vecteur champ gravitationnel G en fonction de l'altitude ;\n"
                    "Distinguer champ de gravitation et champ de pesanteur ;\n"
                    "Donner les expressions de la vitesse et de la période d'un satellite à trajectoire circulaire ;\n"
                    "Énoncer et appliquer la troisième loi de Képler ;\n"
                    "Définir \"satellite géostationnaire \" ;\n"
                    "Déterminer les équations du mouvement de chute libre et du mouvement parabolique ;\n"
                    "Calculer les caractéristiques du mouvement parabolique : flèche, portée."
                ),
                "commentaires": (
                    "On énoncera la loi de Newton pour la gravitation et on définira le champ gravitationnel G . On admettra sans démonstration qu'une répartition de masse à symétrie sphérique crée le même champ à l'extérieur que si la masse était concentrée au centre de la répartition. Le vecteur champ de pesanteur terrestre peut être confondu dans les applications courantes avec le vecteur champ de gravitation.\n"
                    "Le vecteur accélération d'un mobile soumis à la seule action de la pesanteur s'identifie au vecteur champ de pesanteur.\n"
                    "On remarquera que le mouvement d'un corps quelconque soumis aux seules forces de gravitation est indépendant de la masse de ce corps. Parmi les applications, on développera particulièrement l'étude du mouvement rectiligne uniformément varié ou parabolique d'un projectile lancé dans le champ de pesanteur supposé uniforme.\n"
                    "Si a = F/m = Cte, on établira que OM = ½·a·t² + v₀·t + OM₀.\n"
                    "Pour le mouvement circulaire des satellites, on établira, entre autres, la 3e loi de Kepler T²/r³ = Cte (valable également dans le cas d'orbites elliptiques). On mentionnera l'importance de cette loi qui permet de déterminer la masse d'une planète, possédant des satellites."
                ),
            },
            {
                "titre": "Mouvement de particules chargées dans un champ électrique uniforme",
                "contenus": (
                    "- Equations du mouvement d'une particule chargée dans un champ électrique uniforme ;\n"
                    "- Application à l'oscillographe : description et fonctionnement."
                ),
                "objectifs": (
                    "Déterminer les équations du mouvement d'une particule chargée dans un champ électrique uniforme ;\n"
                    "Calculer la vitesse maximale d'un électron accéléré par une différence de potentiel V ;\n"
                    "Calculer la déviation d'un faisceau de particules sous l'action d'une tension de déflexion ;\n"
                    "Expliquer sommairement le fonctionnement de l'oscillographe."
                ),
                "commentaires": (
                    "Les particules chargées peuvent être des électrons ou des ions soumis à une force électrique F = q·E.\n"
                    "Le Champ uniforme est produit par un condensateur plan.\n"
                    "Les applications supposent négligeable le poids des particules devant la force électrique. On montrera que dans le cas de déviation celle-ci est proportionnelle à la tension appliquée.\n"
                    "Le professeur fera une description sommaire de l'oscilloscope et de son fonctionnement: émission d'électrons par effet thermoélectronique et accélération par un champ électrique, dans un canon à électrons, déflexion horizontale et déflexion verticale sous l'action de deux condensateurs. L'application d'une tension en dent de scie au premier condensateur produit un déplacement horizontal du faisceau proportionnel au temps créant ainsi une base de temps. L'application d'une tension quelconque au deuxième condensateur se traduit par un déplacement vertical proportionnel à cette tension. L'application des deux se traduira par une courbe U = f (t)."
                ),
            },
            {
                "titre": "Oscillateurs mécaniques de translation",
                "contenus": (
                    "- Le pendule élastique vertical: étude dynamique, le mouvement rectiligne sinusoïdal ;\n"
                    "- Le pendule élastique horizontal: étude dynamique, étude énergétique."
                ),
                "objectifs": (
                    "Définir un oscillateur mécanique ;\n"
                    "Etablir l'équation différentielle du mouvement d'un oscillateur harmonique par application du théorème du centre d'inertie ;\n"
                    "Donner la solution d'une équation du type x'' + ω²x = 0 ;\n"
                    "Reconnaître les concepts: élongation, période, fréquence, pulsation, phase ;\n"
                    "Exprimer la conservation de l'énergie du pendule élastique horizontal."
                ),
                "commentaires": (
                    "Le modèle de l'oscillateur harmonique se rencontre dans de nombreux domaines de la physique. L'équation du mouvement du pendule élastique est similaire à celle des oscillations d'un circuit L, C ou à celle des vibrations d'une molécule diatomique. Le professeur privilégiera l'étude du pendule élastique horizontal sans frottement, dont l'interprétation du mouvement est particulièrement simple. On vérifiera que x = Xm cos(ωt + φ) est solution de l'équation x'' + ω²x = 0 avec ω² = k/m.\n"
                    "On montrera que la quantité E = ½·m·x'² + ½·k·x² est constante au cours du temps, vérifiant en cela la conservation de l'énergie mécanique. Pour un système amorti, on montrera qualitativement, que du fait des phénomènes dissipatifs, l'amplitude des oscillations et corrélativement l'énergie mécanique diminuent. Le professeur étudiera des exemples où le solide est lié à 2 ressorts en série et en parallèle."
                ),
            },
        ],
    },
    {
        "theme": "Vibration et propagation",
        "volume_horaire": 23,
        "chapitres": [
            {
                "titre": "Généralités",
                "contenus": (
                    "- Phénomènes périodiques, phénomènes vibratoires ;\n"
                    "- Vibrations sinusoïdales vecteur de Fresnel ; déphasage entre deux fonctions ; décalage horaire ;\n"
                    "- Etude expérimentale des phénomènes périodiques : observation à l'oscillographe et au stroboscope."
                ),
                "objectifs": (
                    "Définir et donner des exemples de phénomènes périodiques et de phénomènes vibratoires ;\n"
                    "Attribuer un caractère sinusoïdal à la vibration sonore obtenue à l'aide d'un diapason ou d'un haut-parleur branché sur un GBF ;\n"
                    "Donner la nature et les caractéristiques du son: source, récepteur, hauteur, fréquences audibles, ultra et infrasons ;\n"
                    "Utiliser un stroboscope ;\n"
                    "Interpréter quantitativement une immobilité ou un ralenti apparent (stroboscopie) ;\n"
                    "Associer à une fonction sinusoïdale un vecteur de Fresnel ;\n"
                    "Définir: en phase, en opposition de phase, en quadrature avance ou retard ;\n"
                    "Définir le décalage horaire ;\n"
                    "Utiliser le vecteur tournant de Fresnel pour tracer une fonction sinusoïdale du temps de pulsation ω ;\n"
                    "Utiliser un GBF et un haut-parleur pour produire un son de fréquence donnée ;\n"
                    "Utiliser un microphone relié à un oscillographe pour déterminer la fréquence d'un son ;\n"
                    "Déterminer une période, une fréquence, une amplitude à partir d'un oscillogramme."
                ),
                "commentaires": (
                    "L'étude des oscillateurs a permis d'introduire la notion de phénomènes périodiques, le professeur élargira cette étude à d'autres exemples de la vie courante (écoulement goutte à goutte, rotation des pales d'un ventilateur..).\n"
                    "L'analyse des phénomènes périodiques vibratoires visibles se fera directement au stroboscope. On en introduira la théorie à partir de l'étude de l'immobilité ou du mouvement apparent d'un rayon peint sur un disque en rotation. L'élève devra pouvoir justifier par la théorie l'immobilité ou le mouvement lent direct ou rétrograde du dispositif observé. On évitera tout développement excessif; en particulier, au niveau des exercices, on se limitera aux exemples suivants: immobilité (N = k·Ne, k ∈ ℕ*) ou mouvement apparent pour une fréquence des éclairs voisine de la fréquence propre du phénomène observé, dans le cas d'un disque à un rayon (ou l'équivalent), ou dans le cas d'un vibreur. L'utilisation de l'oscillographe se fait par l'intermédiaire d'un capteur traduisant le signal en tension. Un haut-parleur peut, comme un microphone, jouer le rôle de capteur.\n"
                    "Le domaine du son (audible ou non) est particulièrement riche à exploiter (observation au stroboscope des vibrations de la membrane d'un haut-parleur ou d'une branche de diapason, affichage à l'oscillographe du signal capté par un microphone ...)\n"
                    "A une fonction sinusoïdale du temps on associe une image, le vecteur tournant de Fresnel. On l'utilisera pour tracer correctement une sinusoïde. Le passage de la fonction sinusoïdale à cette représentation doit être parfaitement connu des élèves."
                ),
            },
            {
                "titre": "Propagation d'un phénomène vibratoire",
                "contenus": (
                    "- Propagation d'un ébranlement, célérité ;\n"
                    "- Onde progressive, longueur d'onde."
                ),
                "objectifs": (
                    "Citer des exemples d'ébranlement (ou de signaux) transversaux, longitudinaux ;\n"
                    "Définir la propagation d'un ébranlement comme un transport d'énergie et non de matière ;\n"
                    "Définir la célérité C d'un ébranlement ;\n"
                    "Donner un ordre de grandeur de la célérité du son dans l'air ;\n"
                    "Citer des exemples d'ondes progressives: rectiligne, plane, circulaire, sphérique ;\n"
                    "Définir la longueur d'onde ;\n"
                    "Utiliser la relation : λ = C·T ;\n"
                    "Reconnaître la direction de propagation d'une onde (perpendiculaire aux lignes d'onde ou aux surfaces d'onde) ;\n"
                    "Etablir et exploiter l'équation de la double périodicité : y_M = y_max cos 2π(t/T − x/λ) ;\n"
                    "Déterminer, sur un document, la direction de propagation, la longueur d'onde, les lignes d'ondes ;\n"
                    "Donner la méthode de mesure de la célérité du son à partir des oscillogrammes de l'onde émise et de l'onde captée."
                ),
                "commentaires": (
                    "La propagation d'un ébranlement ou signal s'accompagne d'une modification temporaire locale d'une propriété ou d'un ensemble de propriétés de l'espace; cette modification en un point donné est variable dans le temps et, à un instant donné, dépend de la position du point.\n"
                    "Certains signaux nécessitent un milieu de propagation (ex : le son) d'autres peuvent se propager dans le vide (ex : la lumière) ; dans tous les cas leur célérité dépend de la nature du milieu de propagation. L'éventail des célérités est très large. On retiendra deux ordres de grandeur : célérité du son dans l'air (35°C, 10⁵ Pa) 350 m.s⁻¹ ; célérité de la lumière dans le vide, 3.10⁸ m.s⁻¹ (d'où l'utilisation de l'année lumière pour mesurer des distances astronomiques). L'ébranlement mécanique est très bien illustré par la propagation d'une vague à la surface de l'eau. L'enregistrement de l'émission et de la réception d'un signal sonore sur un oscillographe à écran rémanent permet une mesure simple de la vitesse du son.\n"
                    "Une onde progressive est le phénomène résultant de la progression dans un milieu d'une succession périodique de signaux émis par un système appelé source (ou émetteur).\n"
                    "Un vibreur sur une cuve à onde produit une onde dont l'éclairage stroboscopique permet de voir la propagation ralentie. On en profitera pour faire observer la réflexion, la réfraction et la diffraction d'ondes circulaires ou planes, bien que ces phénomènes ne soient pas au programme.\n"
                    "Une goutte à goutte produit également à la surface de l'eau une onde. On vérifiera l'équidistance des crêtes de vagues, mettant ainsi en évidence la notion de longueur d'onde : λ = C·T. La diminution de la hauteur des vagues correspond essentiellement à une répartition de l'énergie sur une circonférence plus grande (dilution). On expliquera de même l'affaiblissement du son avec la distance à la source (répartition de l'énergie sur une sphère). On observera à l'oscillographe les vibrations électriques recueillies par un microphone captant des sons de diverses fréquences produits soit à l'aide d'un haut parleur alimenté par un GBF soit par des diapasons; un son simple se traduit par une vibration sinusoïdale de fréquence donnée. La fréquence caractérise la hauteur d'un son. Le déplacement relatif d'une période de l'oscillogramme d'un signal sonore émis par un haut parleur par rapport à celui reçu par un microphone correspond à une variation d'une longueur d'onde de la distance séparant l'émetteur et le récepteur; on dispose ainsi d'une méthode de détermination de la longueur d'onde et de la fréquence de l'onde. On en déduit la célérité de propagation. Soit une grandeur y caractérisant le signal (ce peut être la tension recueillie à l'oscillographe, proportionnelle aux variations de pressions caractérisant le son) ; si en un point A cette grandeur a pour expression y_A = f(t), en un point M distant de x de A suivant la direction de propagation, elle aura pour expression y_M = f(t − x/c) ; le signal en M est celui qui était passé en A à la date t − x/c. On obtient dans le cas d'une vibration sinusoïdale l'équation de « double périodicité » : y_M = y_max cos ω(t − x/c) ou y_M = y_max cos 2π(t/T − x/λ).\n"
                    "Elle représente soit, en différents points, l'état vibratoire à une date donnée, soit en un point donné les vibrations de la grandeur y. Le professeur fera remarquer qu'une vibration complexe peut se décomposer en une somme de fonctions sinusoïdales ce qui montre l'intérêt de l'étude de la propagation d'une onde sinusoïdale."
                ),
            },
            {
                "titre": "Superposition de deux phénomènes vibratoires",
                "contenus": (
                    "- Principe de la superposition des petits mouvements ;\n"
                    "- Interférence d'ondes mécaniques : à la surface d'un liquide, expérience de Melde."
                ),
                "objectifs": (
                    "Enoncer le principe de la superposition des petits mouvements (ou signaux) ;\n"
                    "Définir le phénomène d'interférence et donner des exemples d'interférences mécaniques ;\n"
                    "Définir sources synchrones ;\n"
                    "Utiliser la règle de Fresnel ;\n"
                    "Définir les lieux des maxima et des minima de vibration ;\n"
                    "Réaliser et interpréter des expériences d'interférences mécaniques ;\n"
                    "Réaliser l'expérience de Melde et interpréter le phénomène d'ondes stationnaires observées."
                ),
                "commentaires": (
                    "Avant d'aborder le phénomène d'Interférence on fera observer la superposition en un point de deux ébranlements allant à la rencontre l'un de l'autre et continuant leur propagation de part et d'autre du point de croisement. Ceci suggère le principe de superposition qui suppose que la présence du premier signal ne modifie pas la propagation du second (et Inversement).\n"
                    "On réalisera à l'aide d'un dispositif approprié (cuve à ondes,…) la superposition de deux vibrations à la surface de l'eau, dont la figure d'interférence est particulièrement claire en éclairage rasant. L'éclairage stroboscopique montre la superposition des deux ondes progressives.\n"
                    "La superposition constructive ou destructive d'ondes sinusoïdales en un point donnant des maxima ou des minima de vibration s'explique sans étude analytique à partir de la valeur de la différence des distances de ce point aux sources. Le professeur utilisera également la construction de Fresnel; Dans le plan d'observation les franges d'interférences constituent des familles d'hyperboles.\n"
                    "Les ondes stationnaires acoustiques ne sont pas au programme."
                ),
            },
            {
                "titre": "Interférences d'ondes lumineuses",
                "contenus": (
                    "- Etude expérimentale (fentes de Young) ;\n"
                    "- Interprétation, aspect ondulatoire de la lumière ;\n"
                    "- Interfrange ;\n"
                    "- Domaine de la lumière dans les ondes électromagnétiques."
                ),
                "objectifs": (
                    "Donner le schéma de principe et expliquer le dispositif des fentes de Young ;\n"
                    "Définir \"sources monochromatiques cohérentes \" ;\n"
                    "Associer la présence de franges à la nature ondulatoire de la lumière ;\n"
                    "Etablir et appliquer l'expression de la différence de marche ;\n"
                    "Etablir et appliquer l'expression de l'interfrange ;\n"
                    "Donner l'ordre de grandeur des longueurs d'onde des radiations visibles et situer l'ultraviolet et l'Infrarouge par rapport au visible ;\n"
                    "Citer des exemples d'ondes électromagnétiques ;\n"
                    "Réaliser une expérience d'interférences en utilisant une source laser ;\n"
                    "Mesurer l'interfrange."
                ),
                "commentaires": (
                    "L'objet de ce chapitre est de justifier la nature ondulatoire de la lumière par observation de franges d'Interférence à partir de deux sources cohérentes et non de s'attacher à l'étude d'un dispositif expérimental particulier.\n"
                    "L'utilisation d'un laser comme source monochromatique dans le dispositif de Young (tout autre dispositif est hors programme) rend l'expérience particulièrement aisée; on élargira le faisceau laser en interposant un oculaire de microscope ou tout simplement un agitateur en verre entre la source et les fentes, ce qui permet d'obtenir des franges allongées bien observables. Dans une expérience purement qualitative, il peut être intéressant d'étaler la figure par inclinaison de l'écran. Celui ci peut d'ailleurs être déplacé pour une meilleure observation (les franges sont délocalisées).\n"
                    "Cette expérience apparemment simple impose des contraintes techniques: nécessité d'une onde monochromatique, fentes très fines et parallèles.\n"
                    "On insistera sur la notion d'Interférences destructives et d'interférences constructives particulièrement bien illustrées par la présence alternative de lumière et d'obscurité dans le champ d'interférence (lumière + lumière = obscurité).\n"
                    "La superposition de franges de diverses couleurs et le spectre cannelé en lumière blanche ne sont pas au programme.\n"
                    "Le professeur exposera brièvement la nature et le domaine des ondes électromagnétiques (ondes hertziennes, IR, lumière visible, U.V, rayonnement X, rayonnement γ)."
                ),
            },
        ],
    },
    {
        "theme": "Électromagnétisme",
        "volume_horaire": 25,
        "chapitres": [
            {
                "titre": "Champ magnétique",
                "contenus": (
                    "- Mise en évidence expérimentale: par orientation d'une aiguille aimantée ;\n"
                    "- Vecteur champ magnétique B ;\n"
                    "- Unité du champ magnétique : le tesla (T) ;\n"
                    "- Spectres magnétiques ;\n"
                    "- Champ magnétique terrestre ;\n"
                    "- Champ magnétique créé par un solénoïde."
                ),
                "objectifs": (
                    "Reconnaître la présence d'un champ magnétique à l'orientation d'une aiguille aimantée ;\n"
                    "Citer des dispositifs produisant un champ magnétique ;\n"
                    "Donner la topographie du champ d'un aimant droit, d'un aimant en U et d'un solénoïde ;\n"
                    "Définir le spectre magnétique ;\n"
                    "Caractériser un champ magnétique par le vecteur champ magnétique B ;\n"
                    "Citer l'unité de champ magnétique ;\n"
                    "Donner la correspondance aimant droit-bobine et le renforcement du champ magnétique d'une bobine par l'introduction d'un noyau de fer doux et (ou) par la multiplication du nombre de spires conductrices ;\n"
                    "Faire la somme vectorielle de deux champs magnétiques ;\n"
                    "Donner les caractéristiques du champ magnétique terrestre ;\n"
                    "Donner et utiliser l'expression du champ magnétique créé par un solénoïde ;\n"
                    "Déterminer les faces sud et nord d'une bobine à partir du sens du courant."
                ),
                "commentaires": (
                    "La présence d'un champ magnétique se détecte par la déviation d'une aiguille aimantée. Le spectre magnétique donne la topographie du champ magnétique. La limaille de fer utilisée s'oriente le long des lignes de champ. La modélisation du champ se fait par le tracé de quelques lignes de champ (il y en a une infinité) que l'on oriente conventionnellement suivant le sens sud-nord d'une aiguille aimantée. Quand les lignes de champ sont équidistantes, le champ est uniforme, quand elles convergent, le champ devient plus intense, quand elles divergent l'intensité du champ diminue. Les champs magnétiques s'additionnent vectoriellement. On peut donc calculer un champ magnétique à partir d'un autre en déterminant l'orientation du vecteur somme à l'aide d'une aiguille aimantée.\n"
                    "La sonde à effet Hall, actuellement d'utilisation courante, permet une mesure correcte des champs magnétiques. Sa théorie n'est pas au programme.\n"
                    "Un courant circulant dans un fil électrique produit un champ magnétique en son voisinage (expérience d'Oersted). On déterminera sa direction et son sens en un point donné par la règle des trois doigts de la main droite, du bonhomme d'Ampère ou de la main droite.\n"
                    "Lorsque ce fil est enroulé en n spires (bobine), l'effet est multiplié. Le professeur montrera que la présence d'un noyau de fer doux augmente l'intensité du champ magnétique. Une bobine présente une face nord et une face sud dépendant du sens du courant; la face sud est celle d'où l'on voit le courant circuler dans le sens des aiguilles d'une montre. La bobine se comporte ainsi comme un aimant, mais cette aimantation est commandée en sens et en intensité par le courant qui parcourt les spires de la bobine. L'analogie solénoïde aimant droit sera connue des élèves.\n"
                    "La formule du champ magnétique d'un solénoïde infiniment long, sans fer, ayant N/l spires par unité de longueur est B = μ₀·(N/l)·I avec μ₀ = 4π.10⁻⁷ S.I (perméabilité magnétique du vide)."
                ),
            },
            {
                "titre": "Force de Lorentz",
                "contenus": (
                    "- Mouvement d'une particule chargée dans un champ magnétique uniforme ;\n"
                    "- Applications : spectrographe de masse, et filtre de vitesses."
                ),
                "objectifs": (
                    "Donner l'expression de la force électromagnétique f = q·v ∧ B et l'interpréter ;\n"
                    "Justifier le fait que la puissance développée par cette force est nulle ;\n"
                    "Démontrer que le mouvement est circulaire uniforme dans le cas où la vitesse est orthogonale au champ magnétique ;\n"
                    "Calculer le rayon de la trajectoire ;\n"
                    "Expliquer la déflexion, le principe du spectrographe de masse et du filtre de vitesses."
                ),
                "commentaires": (
                    "On admettra que dans un champ magnétique, la force de Lorentz appliquée à une particule chargée en mouvement (électron ou ion) est f = q·v ∧ B.\n"
                    "Le professeur définira le produit vectoriel et le trièdre direct (matérialisé par la règle des trois doigts de la main droite). La puissance f·v de la force électromagnétique est nulle; en l'absence de toute autre force, l'énergie cinétique de la particule est constante.\n"
                    "La présentation expérimentale se fera à l'aide de l'appareil à faisceau d'électrons avec les bobines de Helmholtz et on ne considérera que les cas de v et B perpendiculaires ou parallèles. On vérifiera que ces observations sont compatibles avec une loi du type f = q·v ∧ B. On n'étudiera quantitativement que le cas de la trajectoire circulaire pour laquelle on établit la relation R = m·v/(q·B). Les applications sont nombreuses; on étudiera en exercice la déflexion magnétique, le spectrographe de masse et le filtre de vitesses."
                ),
            },
            {
                "titre": "Force de Laplace",
                "contenus": (
                    "- Action d'un champ magnétique sur un élément de circuit parcouru par un courant: loi de Laplace ;\n"
                    "- Applications : rails de Laplace, balance de Cotton, roue de Barlow, moteur électrique, haut-parleur."
                ),
                "objectifs": (
                    "Donner l'expression de la loi de Laplace F = I·l ∧ B et l'interpréter ;\n"
                    "Donner le principe du fonctionnement d'un moteur à courant continu et celui d'un haut-parleur ;\n"
                    "Réaliser une expérience mettant en évidence la force de Laplace ;\n"
                    "Calculer l'intensité d'un champ B."
                ),
                "commentaires": (
                    "La relation de Laplace sous la forme F = I·l ∧ B donne la force appliquée à un conducteur rectiligne de longueur l parcouru par un courant d'intensité i et soumis à un champ magnétique uniforme B. Le vecteur l est orienté dans le sens du courant. La force de Laplace, somme de forces réparties en volume, s'applique au milieu du conducteur.\n"
                    "Il s'agit de la traduction macroscopique des forces de Lorentz. On l'illustrera par l'expérience classique du conducteur vertical mobile, soumis à un champ horizontal B ou à défaut avec les rails de Laplace. On étudiera, en application, les rails de Laplace, la balance de Cotton, la roue de Barlow, le principe du fonctionnement du moteur électrique, le principe de haut-parleur.\n"
                    "La position d'équilibre d'un aimant droit dans un champ magnétique est celle pour laquelle l'axe orienté sud-nord de l'aimant est parallèle et dans le sens des lignes de champ.\n"
                    "L'étude des appareils magnétoélectriques n'est pas au programme."
                ),
            },
            {
                "titre": "Induction électromagnétique",
                "contenus": (
                    "- Notion de flux. Règle du flux maximum ;\n"
                    "- Unité de flux d'un champ magnétique : weber (Wb) ;\n"
                    "- Phénomènes d'induction : loi de Lenz ;\n"
                    "- Force électromotrice d'induction : formule de Faraday : e = −dΦ/dt ;\n"
                    "- Applications : alternateurs et transformateurs."
                ),
                "objectifs": (
                    "Donner la convention d'orientation de la normale d'un circuit plan ;\n"
                    "Définir la grandeur flux d'un champ magnétique uniforme B à travers un circuit plan parcouru par un courant ;\n"
                    "Donner l'unité du flux d'un champ magnétique ;\n"
                    "Enoncer la règle du flux maximum ;\n"
                    "Donner des exemples de production de courant induit et faire la liaison avec une variation de flux ;\n"
                    "Énoncer et utiliser la loi de Lenz ;\n"
                    "Exprimer et utiliser la formule de Faraday ;\n"
                    "Expliquer le fonctionnement d'un transformateur ;\n"
                    "Citer quelques applications industrielles du phénomène d'induction."
                ),
                "commentaires": (
                    "La notion de flux nécessite une convention d'orientation de la normale n au plan du circuit. Le flux est algébrique, de la forme Φ = N·S·n·B ; N représente le nombre de spires du circuit.\n"
                    "La règle de flux maximum sera introduite à partir de l'observation de la rotation d'une bobine ou d'un solénoïde dans un champ magnétique uniforme.\n"
                    "A partir de deux expériences judicieusement choisies (déplacement d'un aimant devant une bobine, variation de courant dans une bobine inductrice par exemple), on observera que toute variation de flux (inducteur) à travers un circuit (induit) produit aux bornes de ce circuit une force électromotrice, appelée force électromotrice d'induction. Elle s'oppose par ses effets à la variation de flux inducteur, c'est une loi de modération.\n"
                    "Dans le cas du déplacement d'un conducteur rectiligne dans un champ uniforme, qui lui est perpendiculaire, on montrera que les électrons se déplaçant à la vitesse v dans le champ magnétique B sont soumis chacun à une force de Lorentz, produisant ainsi une accumulation de charges aux extrémités du conducteur, qui se traduit par une différence de potentiel. La notion de champ électromoteur n'est pas au programme.\n"
                    "La formule de Faraday s'exprime par e = −dΦ/dt. Le professeur justifiera l'existence du signe − qui traduit la loi de Lenz. On décrira succinctement les deux applications industrielles, alternateurs et transformateurs, et on signalera l'existence des courants de Foucault dans les masses métalliques soumises à des variations de flux."
                ),
            },
            {
                "titre": "Auto-induction",
                "contenus": (
                    "- Mise en évidence expérimentale du phénomène d'auto-induction ;\n"
                    "- Flux propre d'une bobine ;\n"
                    "- Force électromotrice d'auto-induction;\n"
                    "- Inductance. Cas du solénoïde ;\n"
                    "- Unité de l'inductance : le henry (H) ;\n"
                    "- Étude énergétique."
                ),
                "objectifs": (
                    "Réaliser une expérience d'auto-induction ;\n"
                    "Donner des exemples de phénomènes d'auto-induction ;\n"
                    "Donner l'expression du flux propre ;\n"
                    "Exprimer la force électromotrice d'auto-induction ;\n"
                    "Calculer l'inductance d'un solénoïde ;\n"
                    "Citer l'unité de l'Inductance ;\n"
                    "Exprimer l'énergie stockée dans une bobine."
                ),
                "commentaires": (
                    "On pourra constater expérimentalement que dans un circuit fermé constitué par un générateur de tension continu, une bobine contenant un noyau de fer doux et une ampoule, il y a un retard à l'établissement du courant. Dans un circuit comportant un GBF fournissant une tension en créneaux et alimentant en série une bobine à noyau de fer doux et un conducteur ohmique, on observe sur l'écran d'un oscillographe branché aux bornes du conducteur ohmique, un retard à l'établissement du courant et à sa rupture: l'intensité n'est jamais discontinue. L'étude théorique de l'oscillogramme obtenu n'est pas au programme.\n"
                    "Ce phénomène sera expliqué par l'existence d'une f.e.m induite produite par la variation du flux propre de la bobine. En l'absence de noyau ferromagnétique ce flux est proportionnel à l'intensité du courant (on rappellera la proportionnalité de B et i dans le cas du solénoïde). On écrira Φ = L·i, L étant le coefficient d'auto-induction ou inductance.\n"
                    "On établira l'expression de la f.e.m d'auto-induction e = −L·di/dt. Sa représentation sera connue des élèves. On calculera l'Inductance d'un solénoïde. La loi d'Ohm aux bornes de la bobine est en convention récepteur u = R·i + L·di/dt (d'après u_AB = R·i_AB − e). La puissance reçue est p = R·i² + d(½·L·i²)/dt. On en conclura que ½·L·i² représente l'énergie magnétique emmagasinée dans la bobine. La détermination graphique de l'inductance est hors programme."
                ),
            },
        ],
    },
    {
        "theme": "Oscillations électriques",
        "volume_horaire": 9,
        "chapitres": [
            {
                "titre": "Circuit oscillant LC",
                "contenus": (
                    "- Oscillations libres ;\n"
                    "- Observations d'oscillations amorties."
                ),
                "objectifs": (
                    "Réaliser un circuit oscillant et l'étudier à l'aide d'un oscillographe ;\n"
                    "Représenter l'allure de la décharge d'un condensateur en régime pseudo-périodique, apériodique et critique ;\n"
                    "Etablir l'équation différentielle d'un circuit LC et en donner la solution ;\n"
                    "Donner l'expression de la fréquence propre du circuit oscillant LC ;\n"
                    "Exprimer la conservation de l'énergie et la vérifier à partir de l'expression de l'intensité i."
                ),
                "commentaires": (
                    "L'équation L·q'' + q/C = 0 sera établie en identifiant les différences de potentiel aux bornes d'un condensateur et d'une bobine montée en circuit fermé. La solution est sinusoïdale : q = Qm cos(ω₀t + φ) avec ω₀ = 1/√(LC).\n"
                    "On en déduit l'expression de la tension aux bornes de la bobine u = Um cos(ω₀t + φ) et de l'intensité i = Im cos(ω₀t + φ − π/2) ; i est en quadrature retard par rapport à u.\n"
                    "Le condensateur chargé par un circuit extérieur possède l'énergie électrostatique E = ½·q²/C.\n"
                    "Il se décharge dans la bobine qui stocke cette énergie sous forme d'énergie électromagnétique ½·L·i². Celle-ci rend alors son énergie au condensateur, il y a entre les deux un échange alternatif d'énergie. On vérifiera la conservation de l'énergie totale E = ½·q²/C + ½·L·i². On notera l'analogie avec un oscillateur mécanique.\n"
                    "La résistance du circuit n'est en général pas négligeable; le professeur fera observer à l'oscillographe l'amortissement de l'oscillation aboutissant aux régimes pseudopériodique, apériodique ou critique suivant la valeur de la résistance (on ne fera aucun calcul). C'est pour la résistance critique que la décharge est la plus rapide.\n"
                    "En dehors des circuits supraconducteurs, les phénomènes dissipatifs sont toujours présents; les oscillations demandent à être entretenues par apport extérieur d'énergie. Cet entretien peut se faire à l'aide d'un montage avec amplificateur opérationnel (ce montage n'est pas au programme)."
                ),
            },
            {
                "titre": "Circuit en régime sinusoïdal forcé",
                "contenus": (
                    "- Oscillations forcées en régime sinusoïdal d'un circuit RLC série ; Impédance, résonance d'intensité, bande passante, facteur de qualité, phénomène de surtension ;\n"
                    "- Puissance, facteur de puissance. Energie échangée."
                ),
                "objectifs": (
                    "Etablir l'équation différentielle générale d'un circuit RLC série ;\n"
                    "Utiliser la représentation de Fresnel pour un circuit RLC série ;\n"
                    "Déterminer l'impédance et la phase pour des circuits RLC, RC, RL série ;\n"
                    "Définir la résonance d'intensité ;\n"
                    "Définir, mesurer et calculer une bande passante ;\n"
                    "Expliquer l'influence de la résistance dans la résonance ;\n"
                    "Exprimer le facteur de qualité ;\n"
                    "Expliquer le phénomène de surtension ;\n"
                    "Tracer et interpréter une courbe de résonance d'intensité par variation de la fréquence N ;\n"
                    "Faire un montage et utiliser l'oscillographe pour comparer tension et intensité aux bornes d'un dipôle ;\n"
                    "Calculer la puissance moyenne dépensée dans un dipôle RLC série alimenté « en alternatif » ;\n"
                    "Exprimer le facteur de puissance ;\n"
                    "Expliquer l'intérêt du facteur de puissance."
                ),
                "commentaires": (
                    "On admet que pour un courant de fréquence peu élevée et en particulier pour la fréquence Industrielle de 50 hertz, les lois de courant continu peuvent s'appliquer aux grandeurs Instantanées u (t) et i (t).\n"
                    "Le professeur se souviendra que dans une telle étude on ne s'intéresse qu'aux solutions particulières de l'équation différentielle générale du circuit, correspondant au régime stationnaire d'oscillations forcées; le régime transitoire de mise en place du courant est de très faible durée.\n"
                    "Dans le cas d'un circuit RLC série la loi d'Ohm entre grandeurs instantanées s'écrit : u = R·i + L·di/dt + (1/C)·∫i dt.\n"
                    "L'utilisation de la construction de Fresnel permet de trouver les solutions particulières de cette équation dans le cas où la variation forcée est sinusoïdale. Elle utilise la représentation géométrique des grandeurs complexes. On trouve entre valeurs efficaces U = ZI, Z (en ohm) est appelé impédance.\n"
                    "Z = √(R² + (Lω − 1/(Cω))²).\n"
                    "La phase φ, angle entre u et i, est telle que tan φ = (Lω − 1/(Cω))/R et cos φ = R/Z. Z et φ représentent le module et l'argument de la grandeur complexe Z. L'inverse de l'impédance est l'admittance (en siemens). A tension constante et fréquence variable l'intensité passe par un maximum; on a la résonance d'intensité. On procédera à l'étude expérimentale des oscillations forcées d'un circuit RLC série: on considérera la réponse en intensité de ce circuit alimenté par un GBF en une tension efficace constante et de fréquence variable. On mettra ainsi en évidence le phénomène de résonance obtenu pour LCω² = 1, ω étant égal à la pulsation propre ω₀ du circuit oscillant LC. L'influence de la résistance se fait sentir dans l'acuité de la résonance et la largeur de la bande passante.\n"
                    "Le facteur de qualité Q = Lω₀/R sera connu; il caractérise l'acuité de la résonance. Le phénomène de surtension à la résonance dans un élément du circuit sera expliqué.\n"
                    "On calculera la puissance moyenne dépensée dans un dipôle RLC : P = UI cos φ en watt. UI est la puissance apparente (en V.A). Le professeur expliquera l'importance du facteur de puissance. On démontrera que P = RI². L'énergie reçue par le dipôle pendant un intervalle de temps δt est : u·i·δt = δ(½·L·i²) + R·i²·δt + δ(½·q²/C). On expliquera la signification physique de chacun des trois termes. On voit que le facteur de qualité est le rapport de l'énergie emmagasiné à l'énergie consommée en une période lorsque ω = ω₀."
                ),
            },
        ],
    },
    {
        "theme": "Phénomènes corpusculaires",
        "volume_horaire": 10,
        "chapitres": [
            {
                "titre": "Radioactivité",
                "contenus": (
                    "- Définition de la radioactivité ;\n"
                    "- Différents types de radioactivité : α, β⁻, β⁺ et γ ;\n"
                    "- Loi de décroissance radioactive ;\n"
                    "- Période ou demi-vie d'un radioélément ;\n"
                    "- Applications."
                ),
                "objectifs": (
                    "Définir une réaction radioactive ;\n"
                    "Equilibrer l'équation-bilan d'une réaction radioactive ;\n"
                    "Donner les différents types de radioactivité ;\n"
                    "Démontrer la loi de décroissance radioactive et en représenter la courbe ;\n"
                    "Définir la demi-vie d'un radioélément ;\n"
                    "Utiliser la relation de décroissance radioactive sous sa forme différentielle ou intégrale ;\n"
                    "Donner quelques exemples d'application de la radioactivité."
                ),
                "commentaires": (
                    "On citera les expériences historiques de transmutation et on donnera leurs propriétés. Le professeur expliquera les émissions α, β⁻, β⁺ et γ. L'émission γ accompagne l'émission d'une particule α, d'un électron ou d'un positron et correspond au passage d'un état excité du noyau à un autre état. Pour la radioactivité β on associera l'émission d'un électron ou d'un positron (ou positon) d'une part à celle d'un neutrino d'autre part, particules de masse nulle de vitesse c. Dans toutes les réactions nucléaires les grandes lois de conservation sont respectées: conservation de la charge, du nombre de nucléons, de l'énergie, de la quantité de mouvement; ainsi dans l'émission β⁺.\n"
                    "La loi de décroissance sera connue sous ses formes différentielle et Intégrale.\n"
                    "La notion de demi-vie (ou période) n'a de sens que pour une collection suffisamment importante d'atomes.\n"
                    "On signalera l'indépendance des propriétés nucléaires et des propriétés chimiques, ce qui explique la datation par mesure de la radioactivité ou l'utilisation de traceurs en biologie."
                ),
            },
        ],
    },
]
