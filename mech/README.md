# VéloGPS : boîtier IP67

Modèle paramétrique FreeCAD : `velogps_case.py`. Toutes les cotes sont en tête du script.
Les interfaces carte viennent de `docs/pcb-interfaces.md` **v1.2 (mesurées sur le PCB placé)**. Le script lit le STEP réel `boards/velogps/velogps.step` (repère X = x_pcb, Y = −y_pcb, Z = 0 sur la face arrière du PCB) et ne revient aux blocs nominaux que si ce fichier manque (`VELOGPS_PCB_STEP=0` force les blocs).

```
env -u DISPLAY -u WAYLAND_DISPLAY QT_QPA_PLATFORM=offscreen timeout 600 /usr/bin/freecad mech/velogps_case.py   # STEP en couleurs
/usr/bin/freecadcmd -c "exec(open('mech/velogps_case.py').read())"                                            # rapide, sans couleurs
VELOGPS_DETAIL=0 …                                                                                             # blocs de base seulement
```

Les STEP d'ensemble (assemblage, vue éclatée, batterie + fils, coupes) ne sont pas versionnés : ils font jusqu'à 70 Mo. Les scripts ci-dessous les régénèrent.

| Fichier | Contenu |
|---|---|
| `velogps_case.FCStd` | Document FreeCAD : toutes les pièces, plus les deux coupes |
| `velogps_assembly.step` | Assemblage complet en couleurs |
| `velogps_case.step` | Les deux coques seules (source du fab.json) |
| `step/*.step` | Un STEP par pièce : coque_avant, coque_arriere, joint_torique, clavier_facade, membrane_laterale, retenue_clavier, lentille, lentille_serigraphie, adhesif_psa, joint_usb |
| `velogps_coupe_y.step`, `velogps_coupe_x.step` | Coupes : plan y = bouton latéral, plan x = axe USB-C |
| `velogps_check.json`, `velogps_case.log` | Interférences, masses, encombrement, calcul du joint |
| `renders/` | Rendus iso, face, dos, flanc, coupes |
| `velogps_case.fab.json` | Prototype des coques (MJF PA12) |
| `velogps_eclate.py`, `velogps_eclate.step` | **Vue éclatée** selon Z, avec repères numérotés en 3D. Nomenclature dans `velogps_eclate_nomenclature.md`, planche `renders/eclate_nomenclature.png` (générée par `velogps_eclate_planche.py`), rendus `renders/eclate_iso.png` et `eclate_face.png` |
| `velogps_batterie_vue.py`, `velogps_batterie_fils*.step` | Détail batterie + fils : avec la carte, avec les coques (sans carte), ou batterie seule. Rendus `renders/batterie_*.png` |
| `lentille_ctp_plan.py`, `lentille_ctp_plan.png/.svg` | Plan de principe de la lentille + tactile CTP pour le fournisseur, cotes reprises du script |
| `../extra/coupon_*.step` + `.fab.json` | Coupons d'essai : bas de coque avant (USB-C, joint, boutons) et fixation quart de tour (hauteurs sous pattes 1,8 / 2,0 / 2,2) |

Repère : origine au centre du boîtier, Z = 0 sur la face arrière (hors fixation), Z+ vers la vitre, Y+ vers la zone GNSS, X+ vers le bouton latéral.
Conversion depuis le repère PCB : x = x_pcb − 27,5 ; y = 46 − y_pcb.

## Empilement (Z, mm)

| Z | Élément |
|---|---|
| −3,6 → 0 | Fixation quart de tour (fût Ø24,9 et pattes Ø28,6), sous la coque arrière |
| 0 → 1,6 | Fond de la coque arrière |
| 1,6 → 1,9 | Mousse 0,3 |
| 1,9 → 8,9 | Batterie 704050 (7,0) |
| 8,9 → 9,1 | Jeu 0,2 |
| 9,1 → 10,1 | PCB 1,0 |
| 10,1 → 13,7 | Composants, 3,3 max (3,6 de jeu) |
| 13,7 → 15,34 | Écran Sharp LS027B7DH01 (1,64), posé sur les nervures |
| 13,8 → 15,5 | Plateau de la coque avant sous le bord de la lentille (1,7) |
| 15,5 → 15,7 | Adhésif PSA périphérique 0,2 |
| 15,7 → 17,2 | Lentille tactile 1,5, affleurante |
| 3,5 | **Plan de joint** entre la coque arrière (plate) et la coque avant (bac) |

Encombrement : **61,0 × 100,0 × 17,2 mm**, et 20,8 avec la fixation.
Masse estimée : **≈ 100 g**, dont batterie 29, lentille 15 (verre 1,5), carte réelle 14,9, coques 14,3 + 14,1 et écran ≈ 9,7 (estimé).
C'est 6 g au-dessus de la cible de 95 g. Pistes : verre 1,1 mm (−4 g), lentille PMMA/PC durcie (−8 g, mais le tactile GFF doit le permettre), batterie 603450 (−5 g).

## Coque avant (PC, ou PC/ABS)

- Bac de 3,5 à 17,2, paroi 1,7, dépouille 1° (extérieur et intérieur), congé avant R1.
- **Poche de lentille** 57,3 × 70,7 (jeu 0,15) pour une lentille de **57,0 × 70,4 × 1,5, R3**, de y −38,8 à +31,6. La lentille est plus large que les 52 mm suggérés : le bord latéral ne fait que 1,65 mm (recommandation UX : bord fin).
- **Adhésif PSA** 0,2 : bande de 1,6 en haut et sur les côtés, 1,2 en bas (place limitée par le clavier), retrait de 0,2 par rapport au bord de la lentille.
- **Sérigraphie noire** sur la lentille, avec 3 zones non peintes : zone active de l'écran (35,9 × 59,4, **décalée de 1,78 mm vers la droite** : la zone active du Sharp est excentrée à l'opposé de la nappe, 23,18 / 19,64 mm, LD-28305A fig. 8-1), **fenêtre ALS** Ø1,5 en PCB (8,5 ; 17,6) et **fenêtre LED** Ø1,5 en PCB (46,5 ; 17,6). Sous chaque fenêtre, un cache-lumière tubulaire Ø3/Ø1,6 descend jusqu'à 0,8 mm du PCB. Aucun perçage de la peau.
- **Plateau 1,7** sous le bord de la lentille : il porte l'adhésif. Il a une fenêtre écran de 43,1 × 63,1, une **entaille de 3 × 11,6 sur le bord gauche de la fenêtre** pour la sortie de la nappe de l'écran, et une fente pour la nappe tactile (x_pcb 11-17, nappe sortant par le haut de la lentille). Il est dégagé au-dessus du patch GNSS.
- **Nervures écran** (8, de 3 × 1,2, z de 2,8 à 3,6 au-dessus du PCB), placées pour les conflits C1/C3/C4 de pcb-interfaces.md : gauche y_pcb 27/**40**/62 (40 au lieu de 51,5 : sortie de la nappe de l'écran) ; droite 27/**50,3**/76 (déplacée de 51,5 en v1 pour dégager J101) ; haut x_pcb 8/43 ; bas x_pcb 25/47. Aucune nervure au-dessus de l'ESP32, de la nappe ou du buzzer.
- **Nappe de l'écran (d'après le plan Sharp LD-28305A p. 24)** : la nappe sort d'un **grand côté** (62,8), centrée, et dépasse de 13,63 ± 0,4 mm du verre. Elle fait ≈ 9,5 mm de large, avec un renfort de 4,5 mm et une zone de contacts de 5,5 mm (10P, pas 0,5). Le pli doit se faire entre 0,8 et 6 mm du verre, avec un rayon intérieur d'au moins 0,45, **sous** le panneau (jamais vers le polariseur avant).
  - En portrait, elle sort donc **à gauche**, en y_pcb ≈ 51,5. Il ne faut pas la sortir à droite : J101 gêne le pli de ce côté.
  - Modèle (`nappe_ecran`) : collage sur le verre TFT, pli à 1,2 du verre, retour sous le panneau, puis descente vers l'entrée de J401 en PCB (11,2 ; 51,5).
  - **J401 a été déplacé sur la carte (v1.2)** : HC-FPC-05-09-10RLTAG à contacts double face (le retournement de la nappe n'a donc pas d'effet), h 1,0, centre (13,5 ; 51,5), entrée côté −x. La microSD est partie en (10,5 ; 38,5). Il reste à confirmer sur échantillon de quel côté est la broche 1 de la nappe Sharp : le plan ne l'indique pas.
- **Nappe tactile** (`nappe_tactile`, lentille sur mesure, on choisit sa sortie) : elle sort du dessous de la lentille, en haut, à l'intérieur de l'adhésif. Elle descend par la fente du plateau, puis passe sous le bord haut de l'écran jusqu'à l'entrée de J402 en y_pcb 21,75.
- **Zone GNSS sans métal** au-dessus du patch : peau PC de 1,7 et plateau aminci à 1,1. Vis et bossages à plus de 15 mm du patch. **L'encre noire de la lentille ne doit pas être métallisée.**
- 6 **bossages** Ø4,4 avec avant-trou Ø1,7 de profondeur 4,6, pour vis auto-taraudeuse M2 pour plastique (type PT/Delta PT). Ils serrent le PCB sur les tubes de la coque arrière.
- **Dégagements dans le plateau (v1)** : 0,3 mm au-dessus du patch GNSS (h 4,55 mesuré, plateau aminci à 0,55 sur la bande y_pcb 13,4-18,5), au-dessus du connecteur batterie J101 (h 3,61) et au-dessus de l'arrière du corps USB-C (h 4,29).
- **Languette** du joint : 0,8 de large, 0,725 de haut, sous la paroi.
- Passage du câble batterie : la paroi droite est amincie à 1,0 sur y_case −13 à −7, ce qui laisse un couloir de 2,0 entre le PCB et la paroi, à côté du connecteur MX1.25 en (51,5 ; 56).

## Batterie et fils (modèle détaillé)

- **Cellule poche 704050 sans PCM** (7,0 × 40 × 50). La protection DW01A + FS8205A est sur la carte. La cellule est sous le PCB, en y_pcb 20,5-70,5.
  - Modélisation : corps à arêtes arrondies, plus une **tête scellée** de 4,5 × 3,6 du côté bas (y−), avec les 2 languettes repliées sur un **petit circuit de soudure**.
- **Fils AWG28** (Ø0,8 avec isolant) : **rouge = BAT+ (VBAT)**, **noir = BAT−**, longueur ≈ 60 mm. Leur trajet, depuis les pastilles du circuit de soudure :
  1. ils longent le flanc droit de la cellule à z ≈ 6,2, au-dessus des équerres de la poche ;
  2. ils font une **boucle de service** sous le bord droit du PCB ;
  3. ils montent dans le **chemin de câble** : paroi droite amincie, y_pcb 53-59, fils en x_case 28,65 entre le bord du PCB (27,5) et la paroi (29,5) ;
  4. ils finissent dans la **fiche MX1.25 2P** enfichée dans J101 par le côté +x.
- **Brochage J101** (corrigé par le fil carte) : broche 1 = BAT+ rouge en y_pcb 57,22, broche 2 = BAT− noir en y_pcb 55,98. Vu de face, fiche en place, le rouge est en bas.
- **Pas de pincement** (distances mesurées) :
  - fils / coque avant : ≥ 0,45 ;
  - fils / coque arrière : ≥ 2,3 ;
  - fils / joint torique : ≥ 3,0, car les fils restent au-dessus du plan de joint (z 3,5) ;
  - fiche / coque avant : 0,24.
- Pour le contrôle d'interférences, la fiche dans J101 et les soudures fils / pastilles comptent comme des contacts prévus.

## Carte microSD

Carte microSD standard (15 × 11, épaisseur 0,7 côté contacts et ≈ 1,0 côté préhension, encoche et chanfrein approchés), insérée dans le support J501 TF-018 : en PCB x 7,5-22,5, y 33-44, z +0,5…+1,3 (interfaces v1.3 §9). Le STEP de la carte ne contient que le support. Pour le contrôle, la carte dans le support compte comme un contact prévu. Dans la vue éclatée, c'est le repère 17, sortie du support vers +x.

## Coque arrière (PC)

- Plaque de 3,5 de haut au plan de joint, fond 1,6, dépouille 1°, congé R0,8.
- **Rainure du joint torique** : 1,3 × 1,5, axe à 1,3 mm du bord extérieur, lèvre extérieure 0,65, lèvre intérieure 0,8.
- 6 **tubes** : Ø4,6 en appui sous le PCB, embase Ø6, passage Ø2,3, **lamage Ø4,4 de profondeur 2,4** pour la tête M2 (dk 4,0), noyée de 0,2. Un **joint torique sous tête 2 × 0,8** (écrasé à 0,6) bouche le trou : la vis traverse la coque à l'intérieur du joint périmétrique.
- **Poche batterie** : 4 équerres à 0,3 mm de la 704050 (40 × 50), mousse 0,3 dessous, batterie centrée en y_case +0,5, soit y_pcb 20,5-70,5. Elle est donc hors de la broche du patch (y_pcb < 19) et hors du corps de l'USB-C (y_pcb > 84). La **603450** (6 × 34 × 50) se loge dans les mêmes équerres et se cale par l'adhésif double face de la mousse (jeu de 3 mm en x).
- **Évent ePTFE adhésif Ø6** en y_case (12 ; −32), en face du buzzer en PCB (39,5 ; 78). Logement de 0,2 pour l'évent, **trou Ø2** sous la zone respirante, et **chicane** : un canal de 0,8 × 0,7 mène à une sortie Ø1,2 décalée de 2,3 mm, sous l'anneau adhésif. Un jet direct frappe donc l'adhésif et pas la membrane. Le tout se moule sans tiroir, par portées de fermeture noyau/empreinte.
- **Fixation quart de tour compatible Garmin**, centrée (voir ci-dessous).

### Fixation quart de tour : cotes utilisées, **à valider sur un support réel**

Garmin ne publie pas ces cotes. J'ai repris les relevés communautaires réunis par [Kapy CAD](https://kapycad.com/en/learn/standards/garmin-quarter-turn) (mesures de chadkirby et gazhay) et le modèle OpenSCAD [chadkirby/quarter-turn-mount](https://github.com/chadkirby/quarter-turn-mount) (`outer.scad`).

| Cote | Valeur | Remarque |
|---|---|---|
| Fût | **Ø24,9** | Passe dans l'ouverture Ø26-26,5 du support. Évidé Ø21,5 depuis l'intérieur (paroi 1,7) |
| Pattes | **Ø28,6 pointe à pointe**, bande de **11 mm** de large (≈ 45° d'arc) | Relevés Ø28-28,6 et 11 mm |
| Épaisseur des pattes | **1,6** | Relevés 1,5-1,75 |
| Hauteur sous les pattes (lèvre du support) | **2,0** | Lèvre du support 1,25-2 selon les relevés. **Coupons à 1,8 / 2,0 / 2,2** |
| Saillie totale | 3,6 | Épaisseur totale avec la fixation : 20,8 |
| Rampe | Chanfrein 0,4 sur les arêtes d'attaque, côté coque | Le cran de verrouillage (0,4 de saillie, 0,25 de profondeur) est dans le support |
| Orientation | Pattes sur ±X, **horizontales appareil verrouillé** (comme les Edge), **quart de tour dans le sens horaire vu de l'écran** | Les éclairages Varia ont les pattes verticales, et Wahoo utilise une autre interface |

Corrigé par rapport à la première version (fût Ø20, pattes Ø27, arcs de 70°, saillie 4,4), qui était trop petite pour tenir dans un support Garmin.

**Coupons d'essai** dans `extra/coupon_garmin_jeu18/20/22.step` : plaque de 40 × 40 × 2 portant l'interface, avec 1, 2 ou 3 encoches pour repérer la hauteur sous les pattes. À imprimer (SLA « tough » ou MJF), puis à essayer sur un support Garmin d'origine et sur 2 copies. Vérifier l'insertion, l'effort de rotation, le clic du cran, le jeu axial et la tenue aux vibrations. Reporter ensuite la bonne hauteur dans `GM_SLOT_H`.

## Joint torique périmétrique : dimensionnement

Type « languette et rainure » (joint axial). La languette de la coque avant écrase le cordon au fond de la rainure de la coque arrière.

| Paramètre | Valeur |
|---|---|
| Cordon | **Ø1,0** EPDM ou silicone 50-60 Shore A |
| Rainure (l × p) | 1,3 × 1,5 |
| Languette (l × h) | 0,8 × 0,725 |
| Hauteur écrasée | 0,775 → **écrasement 22,5 %** (cible 20-25 %, recommandation usuelle des fabricants de joints pour un joint statique axial) |
| Remplissage du logement | 78 % (moins de 85 % requis) |
| Tolérances | ±0,05 sur la rainure, la languette et le cordon → 17-28 % |
| Arrêt | Rigide : le bas de la paroi avant porte sur la lèvre extérieure de la rainure. La compression ne dépend donc pas du serrage des vis |
| Ligne | Axe 303,5 mm, flanc intérieur de la rainure 299,4 mm → **joint DI ≈ 93,5 × 1,0** (allongement d'environ 2 % pour qu'il tienne dans la rainure), ou joint moulé à la forme |

Le modèle montre le joint **à l'état écrasé** (stade de 1,18 × 0,775) : il touche la rainure et la languette sans interpénétration.

## Boutons

**Deux pièces silicone** au lieu d'un clavier unique. Les boutons de façade et le bouton latéral sont sur deux faces différentes, à environ 45 mm l'un de l'autre. Une pièce unique demanderait un bras le long de la paroi droite au-dessus du bord du PCB, sans gain d'étanchéité, car chaque bouton garde sa propre lèvre.

- **Clavier de façade** (silicone, bi-matière en option avec des capuchons durs) : 2 capuchons bombés de **12,0 × 4,6**, qui dépassent de 0,4 au bord et de 1,0 au sommet. **Pictogrammes en relief 0,3** : chevron « retour/page » à gauche, ▶‖ « départ/pause » à droite.
  - Les capuchons sont **centrés sur les switchs** TS-1187A en PCB (23 ; 88) et (38 ; 88), soit x_case −4,5 et +10,5. La paire est donc **décalée de 3 mm vers la droite** à cause de la zone d'antenne ESP32 (choix esthétique à valider).
  - Membrane de flexion 0,4 sur un anneau de 0,5, poussoir Ø2,5 à 0,2 du switch. Course totale **≈ 0,45** (0,2 de jeu + 0,25 de switch). Effort à régler par la dureté (≈ 2,5 N avec du 50 Shore A).
  - **Lèvre d'étanchéité** de 0,6 × 0,3 autour de chaque trou, logée dans une rainure de la peau. Le dessin la montre en position finale. En libre, prévoir 0,5 de haut, soit 40 % d'écrasement.
  - Collerette de 0,7, serrée par une **plaque de retenue en inox 0,3**, rivetée à chaud sur 2 picots Ø1,2 en x_case −13,6 et +25,6. Avec ces épaisseurs, la retenue passe 0,11 mm au-dessus du corps de l'USB-C (sommet à z +4,29). Collerette et retenue sont échancrées au-dessus du joint de l'USB-C (x_case ≥ 14,4, y_case ≤ −46,0).
  - Lèvre recentrée à 0,3-0,7 du bord du trou.
- **Membrane latérale** (silicone) : collerette de 12 × 5 × 1, bouton en relief 10 × 4,4 qui dépasse de 1,1. La tige passe dans le trou de 8 × 3,4 de la paroi (la membrane se monte par l'intérieur, le bouton se déforme pour passer). Une poche intérieure reçoit l'actionneur du TS24CA, dont le bout est à 0,5 mm hors du PCB. **Axe mesuré en v1 : z = +0,86** au-dessus de la face avant (actionneur 2,0 × 0,9). Le trou et la membrane sont recentrés dessus. La collerette est **retenue par 2 nervures en L** moulées, qui forment une glissière ouverte vers le bas, donc sans contre-dépouille. Serrage à régler par une interférence de 0,1-0,15 sur la collerette (non modélisée).

## USB-C étanche (v1)

Réceptacle **JUSHUO JS16T-TYPE-C477-DWH4-FSQ**, IPX7, CMS posé sur la face avant (pas de découpe PCB). Géométrie mesurée sur le STEP carte :

- nez 8,94 × 3,16 ;
- **axe en x_pcb 46,5, à z = +2,38** au-dessus de la face avant (plan JS16T « 2.38 (CH) »). Le premier modèle 3D de la carte était 0,2 mm trop bas : corrigé dans le STEP v1.1 ;
- nez de z +0,80 à +3,96, sommet du corps arrière à +4,49 ;
- épaulement derrière le nez de 1,20 en y_pcb 92,19, bout du nez en y_pcb 93,39.

Étanchéité :

- **Joint torique silicone 70 Shore, DI 5,30 ± 0,08 × Ø1,1 ± 0,05** (plan du joint JS16T), enfilé sur le nez avec un étirement d'environ 29 %. Il est absent du STEP, donc modélisé à part, écrasé (`step/joint_usb.step`), avec une largeur écrasée d'environ 1,35.
- Il est **écrasé de 1,1 à 0,55** (fiche technique : 0,5-0,6) entre la face du corps et une **portée intérieure de la paroi basse**, située en y_pcb 92,74.
- La paroi est décalée localement vers l'intérieur et garde son épaisseur : une portée intérieure de 15 de large, plus une **empreinte extérieure de 12,6 × 6,8, R2**, qui reçoit le surmoulage de la fiche (12,35 × 6,5 max en spécification USB-C).
- Le fond de l'empreinte est à 0,31 mm devant le nez, pour que la fiche s'enfonce complètement. Paroi de 1,05 au droit du trou, trou de 9,54 × 3,76 (jeu de 0,3).
- La compression du joint est fixée par la position du PCB, elle-même donnée par les vis. Le PCB se monte dans la coque avant en l'inclinant, USB d'abord.
- Avec le corps à 4,49, la collerette du clavier passe à 0,6 et le clavier est **relevé de 0,2** dans un logement de la peau (peau à 1,5 localement). La retenue inox passe ainsi à 0,21 au-dessus du corps de l'USB-C.
- Fiche technique : force d'insertion 0,5 à 2,0 kgf.
- **Coupon d'essai** `extra/coupon_bas_coque_avant.step` : le bas de la coque avant (y_pcb > 60), avec la paroi USB, la portée du joint, l'empreinte de la fiche, les trous des boutons de façade et les bossages H5/H6. Il se visse sur la vraie carte avec 2 vis M2 posées par l'arrière du PCB. On mesure alors l'écrasement du joint (jeu épaulement-portée), l'enfoncement complet de fiches de plusieurs marques et la course des boutons. À faire **avant** de lancer le moule.

## Procédé et démoulage

| Pièce | Procédé | Tiroirs |
|---|---|---|
| Coque avant | Injection PC (ou PC/ABS), noyau sorti vers le bas (côté plan de joint) | **2 tiroirs** : trou USB (−Y) et trou du bouton latéral (+X). Tout le reste (poche, plateau, nervures, bossages, caches-lumière, glissière membrane) se démoule en Z. La languette est sur le plan de joint |
| Coque arrière | Injection PC, noyau sorti vers le haut | **2 tiroirs** (±X) pour la contre-dépouille sous les pattes Garmin. C'est la seule contre-dépouille de la pièce, comme demandé. Variante sans tiroir : une tête quart de tour rapportée (insert vissé ou soudé par ultrasons), plus chère à l'assemblage et moins rigide |
| Clavier, membrane | LSR (silicone liquide) moulé, ou compression | — |
| Retenue | Inox 301 0,3 découpé | — |
| Joint | Joint torique standard ou moulé | — |

Toutes les parois font 1,7 (hors lèvres de rainure de 0,65 et 0,8, et fond de 1,6). La dépouille de 1° est sur les parois extérieures et intérieures des deux coques. Les petits détails internes (nervures, tubes) sont dessinés sans dépouille : en ajouter 0,5° au plan d'outillage.

## Ordre d'assemblage

1. Coque avant, face vers le haut : poser l'écran dans la fenêtre du plateau, sur ses nervures, et passer sa nappe par l'encoche. Coller la lentille (PSA) en passant la nappe tactile par la fente. Retourner la coque, puis poser le clavier, la plaque de retenue (rivetage des picots) et la membrane latérale (glissière).
2. Brancher les nappes de l'écran et du tactile sur le PCB, puis glisser le PCB, USB d'abord.
3. Coque arrière : joint torique dans la rainure, mousse et batterie. Brancher la batterie sur le MX1.25 et passer le câble dans le couloir de la paroi droite.
4. Fermer, puis poser 6 vis M2 × 12 PT avec joint sous tête. L'arrêt rigide fixe la compression du joint.

## Vérification d'interférences (v1, STEP carte réel)

Contrôle booléen de toutes les paires (`velogps_check.json`, `velogps_case.log`). Les 165 solides de `boards/velogps/velogps.step` (placement v4, interfaces v1.3) sont testés contre chaque pièce du boîtier : **0 interférence** (volume commun < 0,001 mm³).
Pièces du boîtier testées : coques, joint, clavier, retenue, membrane, lentille, adhésif, écran, **nappes écran et tactile**, batterie, mousse, évent, joint USB, vis et joints sous tête.

Jeux carte / boîtier de moins de 0,25 mm (tous voulus) :

| Pièce | Élément carte | Jeu |
|---|---|---|
| Joint USB | Nez de l'USB-C | 0 (enfilé) |
| Joint USB | Face avant du PCB | 0,19 |
| Coque arrière | Dos du PCB | 0 (appui des tubes) |
| Coque avant | Face avant du PCB | 0,09 (bossages, le STEP carte fait 0,91 d'épaisseur) |
| Retenue inox | Corps de l'USB-C (sommet à 4,49) | 0,21 |
| Coque avant | LED (cache-lumière) | 0,18 |
| Coque avant | Nez de l'USB-C (trou) | 0,18 |
| Batterie | Dos du PCB | 0,20 |
| Poussoirs du clavier | TS-1187A | 0,205 |
| Membrane latérale | Actionneur TS24CA | 0,217 |

## Points à valider

1. **Fixation Garmin** : cotes reprises des relevés communautaires (fût 24,9, pattes 28,6 × 11 × 1,6). Essayer les 3 coupons (hauteur 1,8 / 2,0 / 2,2) sur un support d'origine et sur des copies.
2. **USB-C JS16T** : axe 2,38 confirmé par le plan et le STEP v1.1. Reste l'essai sur le coupon du bas avec des pièces réelles : écrasement du joint et insertion de fiches de plusieurs marques.
3. **Nappe de l'écran** : elle sort d'un grand côté d'après le plan Sharp, pas par le haut. Côté gauche retenu, et J401 a été déplacé en conséquence (v1.2). **Reste à repérer la broche 1 sur un échantillon.** Côté tactile, la sortie par le haut est notre choix, à inscrire dans le cahier des charges de la lentille CTP.
4. **Écran et lentille** : l'écran est modélisé d'après le plan Sharp (contour, nappe pliée, zone active excentrée). La lentille est notre pièce sur mesure : ce modèle sert de plan pour le fournisseur CTP (57,0 × 70,4 × 1,5, R3, sérigraphie et fenêtres, nappe tactile en haut). À confirmer : épaisseur de l'empilement verre + capteur GFF chez le fournisseur.
5. Gonflement de la LiPo : seulement 0,2 de jeu, plus la mousse de 0,3. Prévoir une mousse plus épaisse si le fournisseur annonce plus de 7,2 mm en fin de vie.
6. Masse (100 g, cible 95 g) : voir les pistes plus haut.
7. Esthétique : boutons de façade décalés de 3 mm (antenne). Bord bas de la lentille réduit (adhésif de 1,2).
8. Essai IP67 (1 m, 30 min) sur pièces injectées : les prototypes MJF sont poreux.
9. Rendu sonore du buzzer à travers l'évent (le PCB est entre les deux), et RF du patch et de l'antenne ESP32 dans le boîtier fermé.
