"""Données officielles — SVT, Terminale D (125 h).

Source : « Nouveaux programmes d'enseignement du second cycle », classe de
Terminale D, SVT (pages imprimées 404 à 415 ; pages 409 à 420 du PDF).
Volumes horaires : ceux des intitulés de thèmes, confirmés par la
progression officielle (page imprimée 416).

Un chapitre porte directement les trois colonnes officielles
(1 chapitre = 1 notion).

Le programme est en deux parties : « L'information génétique » (thèmes 1
à 5) et « Physiologie de l'organisme » (thèmes 6 à 9).

Conventions de transcription :
- contenus et commentaires : un item par ligne, précédé de « - » ; les
  sous-items sont indentés et précédés de « · » ;
- objectifs : un objectif par ligne.

Thème 8 : le programme écrit seulement « CHAPITRE : », sans titre. Le titre
« Méthodes contraceptives et stérilité » est déduit du contenu.
"""

SVT_TLE_D = [
    {
        "theme": "Le support de l'information génétique",
        "volume_horaire": 10,
        "chapitres": [
            {
                "titre": "Notion de l'information génétique",
                "contenus": (
                    "- Clonage et clone : notion de reproduction conforme d'un programme génétique\n"
                    "- Localisation de l'information génétique"
                ),
                "objectifs": (
                    "Définir : programme génétique, clone, clonage ;\n"
                    "Expliquer l'existence d'une information génétique qui se transmet des parents aux descendants ;\n"
                    "Localiser l'information génétique dans la cellule."
                ),
                "commentaires": (
                    "- Activités réalisables pour traiter ce thème : analyse de documents, interprétation des résultats d'expériences etc.\n"
                    "- Pour faire comprendre aux élèves la notion de reproduction conforme il faut faire la comparaison avec la reproduction sexuée.\n"
                    "- La reproduction conforme est un type de reproduction au cours duquel un individu donne plusieurs individus tous identiques entre eux et identiques au parent. Ces individus forment un clone ;\n"
                    "- La reproduction sexuée est un type de reproduction au cours duquel deux parents différents donnent des descendants qui ne sont ni identiques entre eux ni identiques à leurs parents.\n"
                    "- Quel que soit le mode de reproduction dont il est issu, un organisme reçoit de son ou de ses parents tout ou partie d'une «information biologique» qu'il transmettra lui aussi, en totalité ou en partie, à sa descendance: cette information, qui gouverne les «caractères» transmissibles d'une génération à l'autre, est appelée information génétique."
                ),
            },
            {
                "titre": "Nature chimique et structure de l'information génétique : la molécule d'ADN",
                "contenus": (
                    "- Ultrastructure et composition chimique du noyau\n"
                    "- Nature chimique de l'information génétique\n"
                    "- Structure et composition chimique de l'ADN\n"
                    "- Localisation des acides nucléiques"
                ),
                "objectifs": (
                    "Déterminer la nature de l'information génétique ;\n"
                    "Décrire la structure de la molécule ADN ;\n"
                    "Schématiser une molécule d'ADN ;\n"
                    "Localiser les acides nucléiques ;\n"
                    "Déterminer la composition chimique du noyau."
                ),
                "commentaires": (
                    "- L'information génétique est localisée dans le noyau de la cellule et matérialisée par la molécule d'ADN\n"
                    "- La localisation des acides nucléiques se fera à partir des tests chimiques (Brachet, Feulgen)"
                ),
            },
        ],
    },
    {
        "theme": "La transmission de l'information génétique",
        "volume_horaire": 10,
        "chapitres": [
            {
                "titre": "La reproduction conforme",
                "contenus": (
                    "- La mitose : étapes et rôles\n"
                    "- Chromosomes et ADN : chromatine - structure d'un chromosome et permanence de l'ADN dans le noyau\n"
                    "- Le caryotype : définition et modalités d'établissement\n"
                    "- Le maintien du patrimoine génétique"
                ),
                "objectifs": (
                    "Réaliser des expériences de mise en évidence des étapes de la mitose à partir des préparations de méristème de racine d'oignon ou d'ail ;\n"
                    "Décrire les étapes de la mitose ;\n"
                    "Définir la mitose ;\n"
                    "Déterminer les rôles de la mitose ;\n"
                    "Expliquer la relation ADN- chromatine-chromosomes ;\n"
                    "Décrire le principe d'établissement du caryotype humain ;\n"
                    "Etablir la formule chromosomique des espèces."
                ),
                "commentaires": (
                    "- Activités réalisables pour traiter ce thème :\n"
                    "  · Observation d'images ou figures de la mitose à partir de préparation de méristème de racine d'oignon (ou d'ail) ou en s'appuyant sur des documents et des résultats d'expériences diverses\n"
                    "  · Réalisation de préparations et (ou) observation microscopique de cellules en mitose. Analyse de l'expérience de Meselson et Stahl\n"
                    "- Les cellules (procaryotes ou eucaryotes) issues les unes des autres par divisions successives possèdent toutes la même quantité d'ADN.\n"
                    "- La mitose aboutit à la transmission à chacune des cellules filles d'une «copie» complète de l'information génétique de la cellule mère.\n"
                    "- Le chromosome comprend en général, selon la phase de mitose, une ou deux chromatides composée chacune de deux bras séparés par le centromère\n"
                    "- NB : l'étude du déterminisme de la mitose est hors programme"
                ),
            },
            {
                "titre": "Notion de cycle cellulaire et évolution de la quantité d'ADN au cours du cycle",
                "contenus": (
                    "- Notion de cycle cellulaire\n"
                    "- Evolution de la quantité d'ADN au cours du cycle\n"
                    "- La réplication de l'ADN - conservation de l'information génétique"
                ),
                "objectifs": (
                    "Caractériser les différentes phases du cycle cellulaire ;\n"
                    "Expliquer le mécanisme de la réplication de l'ADN ;\n"
                    "Expliquer la variation de la quantité d'ADN au cours de la mitose."
                ),
                "commentaires": (
                    "- Durant l'interphase qui précède une mitose, chaque molécule d'ADN est répliquée mais les deux «copies» ne se séparent pas totalement; elles restent unies au niveau du centromère.\n"
                    "- La duplication de l'ADN ou réplication se fait selon un mode semi-conservatif.\n"
                    "- Chez les procaryotes la réplication débute en un seul point de la molécule d'ADN à partir duquel deux fourches de réplication progressent en sens opposés jusqu'à se rejoindre lorsque la totalité de la molécule a été répliquée.\n"
                    "- Chez les eucaryotes, la réplication débute en de nombreux points de la molécule d'ADN."
                ),
            },
        ],
    },
    {
        "theme": "L'expression de l'information génétique dans la cellule",
        "volume_horaire": 10,
        "chapitres": [
            {
                "titre": "Protéines",
                "contenus": (
                    "- Composition chimique et structure des protéines\n"
                    "- Importance des protéines dans le fonctionnement cellulaire et leur influence sur le phénotype"
                ),
                "objectifs": (
                    "Décrire la structure des protéines ;\n"
                    "Déterminer la composition chimique des protéines ;\n"
                    "Expliquer l'importance des protéines dans le fonctionnement cellulaire et leur influence sur le phénotype."
                ),
                "commentaires": (
                    "- Chaque individu présente un certain nombre de «caractères» directement observables : un phénotype\n"
                    "- Le phénotype dépend étroitement de la présence ou de l'absence d'une protéine donnée, le plus souvent une enzyme"
                ),
            },
            {
                "titre": "Mécanismes d'expression des gènes : la synthèse des protéines",
                "contenus": (
                    "- Transcription de l'ADN en ARN\n"
                    "- Traduction : structure des ribosomes, le code génétique, initiation - élongation – terminaison.\n"
                    "- Relation gènes - protéines\n"
                    "- Les mutations géniques et notion d'allèles\n"
                    "- Devenir des protéines : rôle de l'appareil de Golgi, du réticulum endoplasmique, du lysosome et de l'exocytose"
                ),
                "objectifs": (
                    "Décrire les étapes de la synthèse des protéines ;\n"
                    "Localiser les sièges des étapes de la synthèse des protéines ;\n"
                    "Montrer la nécessité d'un code génétique lors de la synthèse des protéines ;\n"
                    "Expliquer les propriétés du code génétique ;\n"
                    "Montrer que la séquence des acides aminés dans une protéine dépend de la séquence des nucléotides dans une molécule d'ADN ;\n"
                    "Déterminer les différents types de mutations géniques et leurs conséquences ;\n"
                    "Définir un allèle ;\n"
                    "Expliquer le rôle des organites tels que l'appareil de Golgi, le réticulum endoplasmique, le lysosome dans le devenir des protéines synthétisées."
                ),
                "commentaires": (
                    "- Le gène est défini comme la plus petite fraction d'ADN capable de diriger la synthèse d'une protéine.\n"
                    "- Le passage de l'ordre du gène (enchaînement de 4 nucléotides différents) à l'ordre de la protéine (enchaînement de 20 acides aminés différents) fait nécessairement intervenir un système de correspondance que l'on appelle code génétique\n"
                    "- La synthèse d'une protéine fait toujours intervenir deux opérations successives:\n"
                    "  · une transcription de l'ADN en ARN messager (ou ARNm) dans le noyau,\n"
                    "  · une traduction de l'ARN messager en protéine dans le cytoplasme.\n"
                    "- NB : chez les procaryotes les étapes se déroulent dans le cytoplasme\n"
                    "- L'ordre dans lequel s'enchaînent les acides aminés dans une chaîne polypeptidique est déterminé par l'ordre dans lequel s'enchaînent les nucléotides dans l'ADN\n"
                    "- Les mutations ponctuelles (substitution, addition, délétion et inversion) peuvent ou non avoir des conséquences sur la protéine, et donc sur le phénotype. Elles sont responsables de l'apparition de nouvelles versions de gène appelées allèles\n"
                    "- L'unité de code génétique ou codon est une séquence de trois nucléotides ou triplets adjacents."
                ),
            },
        ],
    },
    {
        "theme": "Reproduction sexuée et brassage génétique",
        "volume_horaire": 24,
        "chapitres": [
            {
                "titre": "Reproduction sexuée",
                "contenus": (
                    "- Etude du cycle de développement\n"
                    "  · cas d'un organisme haploïde (exemple de moisissures),\n"
                    "  · cas d'un organisme diploïde (exemple de l'Homme)\n"
                    "  · Place et rôle de la méiose et de la fécondation dans le cycle de développement\n"
                    "- La méiose :\n"
                    "  · étapes de la méiose\n"
                    "  · variations de la quantité d'ADN au cours de la méiose\n"
                    "  · conséquences de la méiose"
                ),
                "objectifs": (
                    "Décrire le cycle de développement d'un organisme diploïde et celui d'un organisme haploïde ;\n"
                    "Etablir le cycle chromosomique d'un organisme diploïde et celui d'un organisme haploïde ;\n"
                    "Expliquer les rôles de la méiose et de la fécondation dans un cycle de développement ;\n"
                    "Distinguer les différents types de cycles de développement ;\n"
                    "Décrire les étapes de la méiose ;\n"
                    "Expliquer les conséquences de la méiose ;\n"
                    "Montrer que la méiose assure le brassage de l'information génétique issue des deux parents ;\n"
                    "Expliquer les variations de la quantité d'ADN au cours de la méiose."
                ),
                "commentaires": (
                    "- Pour traiter cette partie on s'appuiera sur les résultats d'expériences et l'exploitation de documents.\n"
                    "- Dans cette partie l'objectif est de montrer que la succession méiose /fécondation est un système qui permet au cours de la reproduction sexuée, de maintenir le nombre caractéristique de chromosomes au sein d'une espèce de génération en génération.\n"
                    "- Le cycle de développement est la succession des étapes suivies par les organismes depuis la formation de l'œuf jusqu'à l'état adulte et la formation d'une nouvelle génération à partir des gamètes parentaux.\n"
                    "- La méiose disjoint les allèles alors que la fécondation les réunit dans la même cellule diploïde.\n"
                    "- Méiose et fécondation assurent au cours de la reproduction sexuée un important brassage des chromosomes ;\n"
                    "- Chez un haploïde, la conséquence de la méiose est la disposition de spores dans les asques pré et post-réduits ;\n"
                    "- Dans l'étude des cycles de développement, la méiose est abordée en considérant son rôle réductionnel du nombre de chromosomes."
                ),
            },
            {
                "titre": "Brassage des gènes",
                "contenus": (
                    "- chez un organisme haploïde\n"
                    "- chez un organisme diploïde\n"
                    "  · cas du monohybridisme (autosomal et gonosomal, gène létal)\n"
                    "  · cas du dihybridisme (gènes indépendants, liés avec ou sans crossing over)\n"
                    "- Notion de distance génétique-carte factorielle."
                ),
                "objectifs": (
                    "Expliquer les différents cas de brassage des gènes chez un organisme haploïde ;\n"
                    "Expliquer les différents cas de brassage des gènes chez un organisme diploïde ;\n"
                    "Expliquer les notions de : dominance, de récessivité et de codominance ;\n"
                    "Calculer les distances génétiques et les pourcentages de recombinaison à partir d'exemples ;\n"
                    "Expliquer en quoi la méiose et la fécondation augmentent la diversité des individus ;\n"
                    "Expliquer la méthode de résolution d'un exercice de génétique formelle (mendélienne)."
                ),
                "commentaires": (
                    "- La méiose en tant que mécanisme qui brasse l'information génétique (les gènes) sera traitée dans le point « Etude des étapes de la méiose » ;\n"
                    "- La fécondation n'est pas abordée comme mécanisme de rencontre aléatoire de gamètes mais comme système de rétablissement de la diploïdie. Dans le brassage, la fécondation permet d'expliquer l'augmentation de la variabilité des individus\n"
                    "- Le professeur doit amener les élèves à maîtriser la méthode de résolution d'un exercice de génétique classique en insistant sur les opérations suivantes : noter les phénotypes des parents et des descendants, déduire le type de croisement (mono ou di hybridisme), la dominance ou la codominance allèlique pour chaque gène. A partir des pourcentages des hybrides issus des divers croisements, déduire s'il s'agit d'une hérédité autosomale ou hétérosomale, s'il s'agit d'un croisement simple ou d'un test cross et vérifier si la liaison est totale ou partielle (cas de dihybridisme à gènes liés)\n"
                    "- NB :\n"
                    "  · Concernant le brassage des gènes chez un haploïde, on étudiera un seul gène (un couple d'allèles)\n"
                    "  · Les cas d'hérédité influencée par le sexe, de polygénie et de pléiotropie sont hors programme,"
                ),
            },
        ],
    },
    {
        "theme": "Hérédité et génétique humaine",
        "volume_horaire": 10,
        "chapitres": [
            {
                "titre": "Transmission des caractères héréditaires chez l'Homme",
                "contenus": (
                    "- Hérédité autosomale à allèle récessif : cas de la drépanocytose\n"
                    "- Hérédité autosomale à allèle dominant : cas de brachydactylie\n"
                    "- Hérédité gonosomale à allèle récessif: cas de l'hémophilie\n"
                    "- Hérédité gonosomale à allèle dominant : cas du rachitisme familial\n"
                    "- Groupes sanguins (ABO et rhésus)"
                ),
                "objectifs": (
                    "Etablir un arbre généalogique ;\n"
                    "Déterminer si l'hérédité est autosomale ou gonosomale ;\n"
                    "Expliquer les étapes à suivre pour résoudre un exercice de génétique humaine ;\n"
                    "Identifier à l'aide d'exemples les caractéristiques des différents types d'allèles : dominant, récessif et codominant ;\n"
                    "Calculer la probabilité de survenance d'un risque génétique."
                ),
                "commentaires": (
                    "- L'étude de la génétique humaine nécessite souvent la réalisation d'un arbre généalogique ou pedigree pour suivre le caractère envisagé sur plusieurs générations.\n"
                    "- Etapes à suivre pour la résolution des exercices de génétique humaine :\n"
                    "  · 1. Détermination des caractéristiques de chaque allèle (dominant, récessif ou codominant) ;\n"
                    "  · 2. Détermination de la localisation du gène :\n"
                    "  · Gène autosomal\n"
                    "  · Gène porté par les hétérochromosomes\n"
                    "  · Gène porté par Y. Seuls les individus de sexe masculin portent l'allèle considéré et chaque garçon atteint a un père atteint.\n"
                    "  · Gène porté par X.\n"
                    "  · Allèle dominant : père et fille ont le même phénotype quel que soit l'ovule.\n"
                    "  · Allèle récessif : mère homozygote donc mère et fils ont même phénotype."
                ),
            },
            {
                "titre": "Anomalies chromosomiques",
                "contenus": (
                    "- Syndrome de Down\n"
                    "- Syndrome de Turner\n"
                    "- Syndrome de Klinefelter"
                ),
                "objectifs": (
                    "Identifier chaque anomalie chromosomique à partir de l'étude des caryotypes ;\n"
                    "Expliquer l'origine de chacune de ces anomalies chromosomiques."
                ),
                "commentaires": (
                    "- L'étude des anomalies chromosomiques se fera à partir des caryotypes\n"
                    "- Au cours de la méiose certains chromosomes homologues peuvent ne pas se disjoindre et se retrouvent alors ensemble dans un gamète. Si ce dernier participe à une fécondation le caryotype sera alors anormal. La trisomie 21 est la plus courante de ces aberrations, on en connait d'autres portant sur d'autres paires, y compris celle des chromosomes sexuels, garçons ayant un X supplémentaire (XXY), filles n'ayant qu'un seul X (XO),…\n"
                    "- NB : L'étude génétique de translocation, de délétion et d'épistasie est hors programme"
                ),
            },
        ],
    },
    {
        "theme": "Communication par voies nerveuse et humorale",
        "volume_horaire": 30,
        "chapitres": [
            {
                "titre": "Tissu nerveux et notions de réflexes",
                "contenus": (
                    "- Nerf, moelle épinière ;\n"
                    "- Ultrastructure de la cellule nerveuse\n"
                    "- Notion de chaîne nerveuse ;\n"
                    "- Propriétés\n"
                    "- Réflexes innés et conditionnés ;\n"
                    "- Arc réflexe : récepteur sensoriel - effecteur moteur- centre nerveux - influx nerveux – conducteurs ;"
                ),
                "objectifs": (
                    "Rappeler les notions de réflexes, de l'arc réflexe et de l'organisation du système nerveux ;\n"
                    "Schématiser la structure d'un neurone ;\n"
                    "Expliquer les propriétés du tissu nerveux (excitabilité et conductibilité) ;\n"
                    "Expliquer le processus du conditionnement ;\n"
                    "Réaliser des expériences de mise en évidence d'un réflexe de flexion chez la grenouille ;\n"
                    "Déterminer les caractéristiques des réflexes innés et conditionnés ;\n"
                    "Réaliser les schémas fonctionnels des arcs réflexes inné et conditionné ;\n"
                    "Schématiser le trajet de l'influx nerveux à l'échelle cellulaire dans un acte réflexe médullaire simple."
                ),
                "commentaires": (
                    "- A partir du réflexe de flexion chez la grenouille, le professeur fera l'étude détaillée de la communication nerveuse.\n"
                    "- Les notions de réflexes, d'arc réflexe, d'organisation du système nerveux sont étudiées en classe de troisième ; il s'agit ici de les rappeler brièvement.\n"
                    "- En s'appuyant sur les comportements d'élèves, la notion d'activité réflexe innée est à dégager. L'activité réflexe est innée, stéréotypée, inéluctable, prévisible.\n"
                    "- Le réflexe conditionné est acquis et nécessite un apprentissage. Il présente les caractéristiques suivantes :\n"
                    "  · Généralisation : La réponse conditionnelle (RC) est non seulement obtenue avec un stimulus précis, mais avec des éléments qui ont une certaine ressemblance avec ce stimulus conditionnel (SC).\n"
                    "  · Discrimination : La réponse conditionnelle (RC) est obtenue dans une situation avec des stimuli bien spécifiques et ne l'est pas dans d'autres semblables.\n"
                    "  · Extinction : La réponse conditionnelle (RC) peut diminuer et disparaître lorsque le stimulus conditionnel (SC) est présenté trop souvent sans le stimulus inconditionnel (SI).\n"
                    "  · Récupération spontanée : Une réponse conditionnelle (RC) réapparaît après une période d'extinction.\n"
                    "  · Acquisition : Dans le conditionnement classique, l'acquisition représente le temps pendant lequel une première RC apparaît et augmente en fréquence."
                ),
            },
            {
                "titre": "Messages nerveux",
                "contenus": (
                    "- Genèse et propagation des messages nerveux au niveau d'un neurone : le potentiel d'action - détail de ces phénomènes au niveau de la membrane plasmique ;\n"
                    "- Propagation du message nerveux au niveau d'un nerf ;\n"
                    "- Naissance d'un message nerveux au niveau d'un récepteur sensoriel (la peau) ;\n"
                    "- Synapses et transmission synaptique\n"
                    "  · Définition\n"
                    "  · Différents types de synapses\n"
                    "  · Exemple de fonctionnement : la plaque motrice ;"
                ),
                "objectifs": (
                    "Expliquer l'origine du potentiel de repos ;\n"
                    "Analyser les phases du potentiel d'action ;\n"
                    "Interpréter les résultats d'expériences de mise en évidence du potentiel d'action d'un neurone ;\n"
                    "Analyser et interpréter les résultats d'expériences de conduction de l'influx nerveux au niveau d'un nerf ;\n"
                    "Expliquer la nature de l'influx nerveux ;\n"
                    "Expliquer le mécanisme de propagation de l'influx nerveux ;\n"
                    "Déterminer les caractéristiques d'une plaque motrice ;\n"
                    "Expliquer le fonctionnement d'une plaque motrice."
                ),
                "commentaires": (
                    "- Il existe des dispositifs expérimentaux qui permettent l'enregistrement des mécanismes de conduction et de transmission de messages nerveux à l'échelle du nerf et de la fibre nerveuse.\n"
                    "- L'étude des échanges ioniques au niveau de la fibre ainsi qu'au niveau de la synapse nécessite des connaissances préalables de la structure de la membrane plasmique et de la nature des échanges cellulaires\n"
                    "- L'étude du fonctionnement de la plaque motrice ne doit pas amener l'enseignant à aborder la structure et le fonctionnement de la fibre musculaire"
                ),
            },
            {
                "titre": "La glycémie",
                "contenus": (
                    "- La constante glycémique dans l'organisme : notions d'hypoglycémie et d'hyperglycémie\n"
                    "- Les organes de stockage du glucose : muscles - tissus adipeux - foie\n"
                    "- Rôle particulier du foie : libération du glucose dans le milieu intérieur\n"
                    "- La régulation de la glycémie : le système hypoglycémiant - le système hyperglycémiant – autorégulation\n"
                    "- Le dysfonctionnement du système de régulation : les deux types de diabètes"
                ),
                "objectifs": (
                    "Définir les termes : glycémie, glycogénogenèse, glycogénolyse, néoglucogenèse ;\n"
                    "Déterminer les rôles du foie et du pancréas dans la régulation de la glycémie ;\n"
                    "Annoter le schéma de la coupe transversale du pancréas ;\n"
                    "Définir la notion d'hormone et la notion de constante glycémique ;\n"
                    "Expliquer les différents mécanismes de régulation de la glycémie ;\n"
                    "Déterminer les troubles liés à l'hyperglycémie et à l'hypoglycémie ;\n"
                    "Expliquer le mode d'action des hormones du pancréas dans la régulation de la glycémie ;\n"
                    "Caractériser les deux formes de diabète ;\n"
                    "Expliquer l'origine des deux formes de diabète ;\n"
                    "Déterminer les causes du dysfonctionnement du système de régulation de la glycémie."
                ),
                "commentaires": (
                    "- Il s'agira de traiter un exemple de communication par voie humorale : la régulation de la glycémie.\n"
                    "- L'étude de la régulation de la glycémie est un exemple de mécanisme mis en jeu par l'organisme pour assurer l'homéostasie ;\n"
                    "- La glycémie est relativement constante et est égale à environ 1 g/l (ou 5,5 mmol/l).\n"
                    "- Le foie, le pancréas, les muscles et le tissu adipeux sont les principaux organes qui interviennent dans la régulation de la glycémie.\n"
                    "- Le diabète sucré peut être dû à l'insuffisance de la production d'insuline (insulinodépendante) ou à l'insuffisance du nombre de récepteurs (insulinorésistant). Seul le premier cas peut être traité par l'injection d'insuline"
                ),
            },
        ],
    },
    {
        "theme": "Fonctionnement des appareils génitaux et leur régulation",
        "volume_horaire": 15,
        "chapitres": [
            {
                "titre": "Les appareils génitaux et leur fonctionnement",
                "contenus": (
                    "- Organisation des appareils génitaux\n"
                    "- Gonades :\n"
                    "  · organisation et structure\n"
                    "  · fonctions\n"
                    "  · Gamétogenèse (spermatogenèse et ovogenèse)\n"
                    "  · Production d'hormones sexuelles"
                ),
                "objectifs": (
                    "Décrire l'organisation des appareils génitaux de l'homme et de la femme ;\n"
                    "Annoter les schémas des appareils génitaux de l'homme et de la femme ;\n"
                    "Décrire les étapes de la formation des gamètes masculin et féminin ;\n"
                    "Déterminer les caractéristiques de l'activité testiculaire ;\n"
                    "Préciser les effets biologiques des hormones sexuelles sur le fonctionnement des appareils génitaux."
                ),
                "commentaires": (
                    "- Quelques activités réalisables :\n"
                    "  · Dissection de l'appareil génital de la souris\n"
                    "  · Observations microscopiques de coupes d'ovaires et d'utérus\n"
                    "  · Analyses d'expériences relatives au rôle endocrine des ovaires et au contrôle exercé par le complexe hypothalamo-hypophysaire\n"
                    "  · Observations microscopiques des spermatozoïdes\n"
                    "- L'étude de la gamétogenèse (spermatogenèse et ovogenèse) sera l'occasion de réinvestir les notions sur la méiose ;\n"
                    "- Chez l'homme la production des gamètes est continue de la puberté jusqu'à la fin de la vie. L'activité testiculaire est sous le contrôle du complexe hypothalamo-hypophysaire.\n"
                    "- Chez la femme, à partir de la puberté jusqu'à la ménopause, la physiologie sexuelle s'inscrit dans un cycle menstruel."
                ),
            },
            {
                "titre": "Régulation du fonctionnement des organes génitaux",
                "contenus": (
                    "- Les cycles sexuels chez la femme et leur régulation\n"
                    "  · cycle ovarien,\n"
                    "  · cycle utérin\n"
                    "  · cycle de la glaire cervicale\n"
                    "  · La régulation des cycles sexuels chez la femme\n"
                    "- L'activité testiculaire et son contrôle hormonal"
                ),
                "objectifs": (
                    "Expliquer la régulation de l'activité testiculaire ;\n"
                    "Expliquer la régulation de l'activité ovarienne ;\n"
                    "Déterminer les caractéristiques des cycles ovarien et utérin ;\n"
                    "Expliquer la synchronisation des cycles ovarien et utérin ;\n"
                    "Expliquer les modifications de la glaire au cours du cycle sexuel ;\n"
                    "Expliquer la sécrétion cyclique des hormones hypophysaires ;\n"
                    "Expliquer le mécanisme de rétrocontrôle ;\n"
                    "Expliquer le déterminisme des cycles sexuels."
                ),
                "commentaires": (
                    "- L'activité ovarienne est sous le contrôle du complexe hypothalamo-hypophysaire dont le fonctionnement est contrôlé par l'ovaire lui-même (rétrocontrôle exercé par les hormones ovariennes) et des stimuli d'origine interne ou externe.\n"
                    "- L'ovaire contrôle le cycle utérin, ce qui synchronise l'ovulation et la réceptivité utérine à l'implantation de l'embryon.\n"
                    "- L'augmentation préovulatoire de la sécrétion des oestrogènes exerce un rétrocontrôle positif sur l'axe hypothalamo-hypophysaire et permet d'assurer le synchronisme entre la maturation folliculaire et la commande hypophysaire de l'ovulation"
                ),
            },
            {
                "titre": "De la fécondation à la nidation",
                "contenus": (
                    "- La fécondation\n"
                    "  · Définition, localisation,\n"
                    "  · Etapes et effets sur le cycle sexuel\n"
                    "  · Œuf : définition\n"
                    "- Devenir de l'œuf\n"
                    "  · Migration et premières divisions cellulaires\n"
                    "  · Nidation"
                ),
                "objectifs": (
                    "Décrire les étapes de la fécondation ;\n"
                    "Expliquer les conséquences de la fécondation sur le cycle sexuel ;\n"
                    "Expliquer le maintien de la sécrétion de la progestérone au début de la grossesse ;\n"
                    "Définir la fécondation ;\n"
                    "Localiser le lieu de la fécondation ;\n"
                    "Décrire le devenir de l'œuf."
                ),
                "commentaires": (
                    "- Activités envisageables :\n"
                    "  · Etude de la fécondation en s'appuyant sur des films\n"
                    "  · Exploitation de documents divers\n"
                    "- La rencontre de gamètes est conditionnée au moins en partie par la qualité de la glaire cervicale\n"
                    "- La fécondation a lieu dans le tiers supérieur des trompes et n'est possible que pendant une brève période après l'ovulation\n"
                    "- Après fécondation et nidation, la sécrétion de l'hormone HCG par le tout jeune embryon permet la poursuite de l'activité du corps jaune et par conséquent la sécrétion de progestérone indispensable au maintien de la muqueuse utérine au début de la grossesse"
                ),
            },
        ],
    },
    {
        "theme": "Régulation des naissances",
        "volume_horaire": 4,
        "chapitres": [
            {
                "titre": "Méthodes contraceptives et stérilité",
                "contenus": (
                    "- Les méthodes contraceptives\n"
                    "  · Méthodes naturelles\n"
                    "  · Méthodes mécaniques\n"
                    "  · Méthodes chimiques\n"
                    "- Principales causes de stérilité\n"
                    "  · Stérilité chez la femme\n"
                    "  · Infertilité masculine"
                ),
                "objectifs": (
                    "Expliquer en quoi la connaissance des mécanismes hormonaux liés à la reproduction a permis la mise au point des méthodes de régulation des naissances ;\n"
                    "Expliquer le mode d'action des pilules ;\n"
                    "Enumérer les autres méthodes de planification des naissances ;\n"
                    "Expliquer la fiabilité des différentes méthodes contraceptives ;\n"
                    "Citer quelques causes de stérilité ;\n"
                    "Distinguer les différents types de stérilité chez l'homme et chez la femme ainsi que leurs causes."
                ),
                "commentaires": (
                    "- La contraception hormonale féminine s'appuie sur l'ensemble des connaissances sur le déterminisme hormonal de la physiologie sexuelle\n"
                    "- La contraception hormonale masculine est encore à l'état de recherche. On ne peut donc parler d'application médicale. Outre la prise d'une contraception hormonale par la femme, le couple peut utiliser d'autres moyens contraceptifs visant à empêcher la rencontre des gamètes ou l'implantation de l'embryon.\n"
                    "- Les causes d'infertilité d'un couple sont diverses et touchent aussi bien l'homme que la femme. Les dosages hormonaux fournissent des renseignements sur l'activité des gonades et du complexe hypothalamo- hypophysaire\n"
                    "- Stérilités chez la femme : stérilités hormonales, stérilités mécaniques et troubles de réceptivité des spermes\n"
                    "- Infertilité masculine : les anomalies dans le nombre, la forme et la mobilité des spermatozoïdes"
                ),
            },
        ],
    },
    {
        "theme": "Mécanismes de l'immunité",
        "volume_horaire": 12,
        "chapitres": [
            {
                "titre": "Le soi et le non-soi",
                "contenus": (
                    "- Les marqueurs biologiques du soi\n"
                    "  · système ABO,\n"
                    "  · CMH (HLA)\n"
                    "- Le non-soi : les antigènes"
                ),
                "objectifs": (
                    "Distinguer le soi du non soi ;\n"
                    "Expliquer en quoi le système ABO, l'antigène HLA ou complexe majeur d'histocompatibilités sont des marqueurs de soi ;\n"
                    "Expliquer les réactions d'agglutination ;\n"
                    "Montrer la diversité du non- soi ;\n"
                    "Illustrer la notion d'antigène à l'aide d'un exemple ;\n"
                    "Expliquer la notion de déterminant antigénique."
                ),
                "commentaires": (
                    "- L'organisme possède ou est capable d'acquérir les moyens de lutte lui permettant de maintenir son intégrité et de reconnaître le soi."
                ),
            },
            {
                "titre": "Les réponses immunitaires",
                "contenus": (
                    "- Le système immunitaire :\n"
                    "  · Cellules du système immunitaire\n"
                    "  · Organes du système immunitaire\n"
                    "- Les réponses immunitaires :\n"
                    "  · non spécifiques\n"
                    "  · spécifiques (à médiations humorale et cellulaire)"
                ),
                "objectifs": (
                    "Distinguer les cellules de l'immunité par observation du frottis sanguin coloré ;\n"
                    "Expliquer l'origine des cellules du système immunitaire ;\n"
                    "Expliquer les rôles des organes immunitaires dans la formation et/ou la maturation des cellules de l'immunité ;\n"
                    "Définir le système immunitaire ;\n"
                    "Décrire les différentes étapes de la phagocytose ;\n"
                    "Expliquer le caractère non spécifique de la phagocytose ;\n"
                    "Expliquer l'importance de la phagocytose dans la réponse immunitaire spécifique ;\n"
                    "Distinguer les deux familles de lymphocytes (T et B) ;\n"
                    "Décrire la structure de l'immunoglobuline G (IgG) ;\n"
                    "Schématiser l'immunoglobuline G (IgG) ;\n"
                    "Expliquer le rôle des anticorps ;\n"
                    "Définir le complexe immun ;\n"
                    "Expliquer les modalités d'intervention des lymphocytes T et B ;\n"
                    "Distinguer l'immunité à médiation cellulaire de l'immunité à médiation humorale ;\n"
                    "Expliquer le déroulement d'une réaction immunitaire spécifique ;\n"
                    "Expliquer la coordination de défense de l'organisme ;\n"
                    "Expliquer la mémoire immunitaire."
                ),
                "commentaires": (
                    "- Les cellules du système immunitaire : granulocytes, monocytes, macrophages et les lymphocytes (T, B, les plasmocytes) : origine et différenciation. Les réactions immunitaires non spécifiques seront opposées aux réactions spécifiques en décrivant les principaux effecteurs de ces réactions et leurs caractéristiques.\n"
                    "- La réaction immunitaire spécifique à médiation cellulaire se distingue de la réaction immunitaire spécifique à médiation humorale par les cellules intervenant au départ, leurs effecteurs\n"
                    "- Chacune des réponses spécifiques se déroule en trois phases (induction, amplification et la phase effectrice), et les deux sont régulées par les LT4 ;\n"
                    "- Les organes de l'immunité seront situés et on abordera la notion de coopération cellulaire et quelques-unes des principales modalités.\n"
                    "- Les facteurs permettant la reconnaissance et l'activité des cellules ou des substances produites seront signalés.\n"
                    "- Les caractéristiques de la structure de la molécule d'anticorps permettant d'expliquer sa spécificité et les mécanismes essentiels par lesquels elle assure la défense de l'organisme seront présentés.\n"
                    "- L'origine et le mode de formation des anticorps seront expliqués simplement\n"
                    "- L'étude des réactions immunitaires vis-à-vis d'éléments étrangers sera complétée par celle des mécanismes de discrimination du soi et du non-soi.\n"
                    "- Les antigènes des groupes sanguins et ceux d'histocompatibilité seront définis et localisés.\n"
                    "- Les méthodes interactives sont recommandées"
                ),
            },
            {
                "titre": "Le dysfonctionnement du système immunitaire : cas du VIH/SIDA",
                "contenus": (
                    "- Signification de SIDA et VIH ;\n"
                    "- Aperçu sur la structure du virus ;\n"
                    "- Mode de contamination, prévention, dépistage, évolution de la maladie;\n"
                    "- Mode d'action du virus"
                ),
                "objectifs": (
                    "Décrire la structure du virus responsable du SIDA ;\n"
                    "Schématiser le virus VIH ;\n"
                    "Expliquer les sigles SIDA et VIH ;\n"
                    "Expliquer les modes de transmission, de non transmission ;\n"
                    "Expliquer les moyens de prévention du VIH/SIDA ;\n"
                    "Expliquer la différence entre séropositivité et SIDA maladie ;\n"
                    "Décrire les différents moyens de prévention ;\n"
                    "Enumérer les principales manifestations du VIH/SIDA ;\n"
                    "Expliquer les étapes de l'évolution de la maladie ;\n"
                    "Expliquer le mode d'action du virus (infection des LT4 et ses conséquences)."
                ),
                "commentaires": (
                    "- VIH désigne le Virus de l'Immunodéficience Humaine. Il est transmis par voie sexuelle, sanguine, et de la mère à l'enfant. Il cible les lymphocytes T, cellules essentielles au bon fonctionnement du système immunitaire. Sur le long terme, le VIH affaiblit le système immunitaire et les personnes infectées développent de graves maladies. Ces maladies sont qualifiées de «maladies opportunistes» car elles sont causées par des micro-organismes habituellement combattus par le système immunitaire des personnes non infectées.\n"
                    "- Le syndrome de l'immunodéficience acquise (sida) est le dernier stade de l'infection par le VIH. Il correspond au développement d'une ou de plusieurs maladies opportunistes chez les personnes infectées.\n"
                    "- Etre séropositif au VIH veut dire qu'on est infecté par le VIH. Cela ne signifie pas pour autant qu'on est arrivé au stade du sida. On ne peut pas savoir que l'on est séropositif si on n'a pas fait un test de dépistage du VIH et que ce test s'est avéré positif.\n"
                    "- Dans un premier temps la personne infectée peut rester asymptomatique ou bien développer les symptômes d'une phase appelée primo-infection.\n"
                    "- Après la primo-infection débute une phase asymptomatique qui peut durer plusieurs années. Sans traitement, la maladie évolue vers le Syndrome de l'Immunodéficience Acquise, dit sida, stade ultime de l'infection par le VIH."
                ),
            },
        ],
    },
]
