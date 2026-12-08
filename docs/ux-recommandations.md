# VéloGPS : recommandations boutons et interfaces (synthèse des retours testeurs et utilisateurs)

Compilé le 2026-12-04 à partir des tests de COROS Dura et Dura 2, Wahoo Elemnt Bolt, Garmin Edge 840, Hammerhead Karoo, iGPSport BSC300 et Bryton Rider, et de forums d'utilisateurs. Sources en bas de page.

## Ce que disent les retours

| Sujet | Consensus | Exemple |
|---|---|---|
| **Un seul bouton** | **Critique n° 1 du Dura.** COROS est passé à 2 boutons sur le Dura 2 | GearJunkie, Blister, the5krunner |
| Tactile seul | Gêné par la pluie, la sueur, la boue et les gants d'hiver. Le tactile du Dura est jugé lent pour zoomer sur la carte | Loam Wolf, OutdoorGearLab, BikeRadar |
| Boutons en façade, gros et bombés | **Très appréciés** (Wahoo Bolt) : marchent sous la pluie et avec des gants épais. Les boutons concaves sont moins bons que les convexes | TrainerRoad, OutdoorGearLab, Cycling Weekly |
| Boutons latéraux petits ou enfoncés (Garmin), boutons dessous (Bryton) | Critiqués : il faut viser, et on finit par démonter l'appareil pour appuyer | ProCycling UK, Cyclingnews, OutdoorGearLab |
| Hybride tactile + boutons | Vu comme le meilleur compromis : le tactile pour la carte et les réglages, les boutons sous la pluie | Edge 840, Karoo 3 |
| **Verrouillage tactile en cas de pluie** | Fonction appréciée sur Karoo 3, Edge 840 et Bryton 650 | BikeRadar, OutdoorGearLab |
| Boutons non marqués | Regretté : il faut des pictogrammes gravés | DC Rainmaker (Karoo) |
| Écran MIP | Excellent au soleil, mais plus difficile en faible lumière. Le 2,7" du Dura est jugé petit | Galaxus, BikeRadar, RoadTrailRun |
| Rétroéclairage | Le réglage automatique par capteur de lumière est apprécié | Spécifications Dura |
| Bip d'alerte | Plaintes sur l'absence de réglage de volume : trop fort en forêt, utile en ville. Les bips d'auto-pause à chaque feu agacent | Loam Wolf (Bolt), revue Dura Solar, Cycling UK |
| Hors-trace | Les LED et la ligne de retour à la trace sont appréciées (Wahoo). Le recalcul d'itinéraire est un différenciateur | Loam Wolf, 220 Triathlon |
| Configuration | La configuration des pages depuis l'appli smartphone est appréciée, c'est plus simple que dans les menus de l'appareil | Wahoo, Cyclists Hub |
| Capteurs | **BLE seul = problème** avec les capteurs ANT+ seulement (vieux capteurs de puissance, home-trainers). La plupart des capteurs récents sont BLE + ANT+ | Competitive Cyclist, OutdoorGearLab |

## Recommandations pour notre produit (« le mix »)

### Boutons : passer de 1 à 3 boutons physiques (+≈0,15 $)
1. **Deux gros boutons bombés en façade, sous l'écran**, comme sur le Wahoo, avec pictogrammes moulés en relief dans le clavier silicone :
   - gauche = **page / retour** ;
   - droite = **départ / pause / tour** (appui long = arrêt et sauvegarde).
2. **Un bouton sur le flanc droit, en relief** : marche/arrêt (appui long), menu ou rétroéclairage (appui court), verrouillage du tactile (double appui).
3. **Toutes les fonctions de sortie doivent être faisables aux boutons seuls.** Le tactile sert à la carte (déplacement, pincer pour zoomer) et aux réglages.
4. Côté mécanique : course 0,3-0,5 mm avec un clic franc, effort ~2,5 N, boutons espacés d'au moins 15 mm, un seul clavier silicone bi-matière pour les 3 boutons (une seule pièce, un seul joint).

### Tactile
- **Verrouillage pluie** : manuel (bouton) et automatique (mode de rejet d'eau du contrôleur, plus détection de touches fantômes multiples).
- **Fluidité de la carte** : objectif ≥ 10 images/s en déplacement et zoom (PSRAM + rendu incrémental). C'est le reproche fait au Dura 1.

### Écran et lumière
- Écran MIP conservé, avec un **bord le plus fin possible** pour maximiser la taille perçue.
- **Ajouter un capteur de lumière ambiante** (phototransistor type ALS-PT19, ~0,03 $, vers l'ADC) pour le rétroéclairage automatique.
- **Ajouter une LED d'état** sous la vitre, dans le bord noir, sans perçage, donc sans impact sur l'étanchéité (~0,02 $). Elle sert pour la charge, les virages imminents et le hors-trace.

### Alertes sonores
- **Volume réglable** (3 niveaux par PWM sur le buzzer) et **sons distincts** : virage, hors-trace, alarme antivol, chute.
- Bip d'auto-pause **désactivé par défaut**.
- Alertes de virage en 2 temps (à 200 m puis à 50 m), avec flèche plein écran et LED.

### Navigation
- v1 : flèche de virage pré-calculée par l'appli, **alerte hors-trace et ligne de retour vers la trace**, profil des montées.
- v2 : recalcul d'itinéraire sur l'appareil.

### Fixation et connectique
- Fixation quart de tour type Garmin, centrée pour être compatible avec les supports déportés à l'avant du guidon.
- **USB-C sur la tranche basse**, accessible quand l'appareil est sur un support déporté, pour pouvoir le charger sur le vélo pendant les longues sorties.

### Capteurs
- v1 BLE seul : à annoncer clairement.
- Option v2 : coprocesseur ANT+ (nRF52 ~1,5 $ plus licence ANT) sur le port d'extension déjà prévu.

### Appli
- Configuration des pages de données, des alertes et des cartes depuis l'appli smartphone.

## Impact sur le design

| Changement | Carte | Boîtier | Surcoût @1k |
|---|---|---|---|
| +2 boutons en façade (TS-1187A, basique) | Zone basse : 2 switchs. L'antenne de l'ESP32 reste dans le coin | Bord bas un peu plus haut, clavier silicone 3 touches | ~0,10 $ |
| Capteur de lumière ALS-PT19 | 1 composant + 1 résistance vers un ADC | Dans le bord noir, sous la vitre (zone non peinte) | ~0,03 $ |
| LED d'état | 1 LED + 1 résistance | Sous la vitre | ~0,02 $ |
| **Total** | | | **≈ 0,15 $** |

## Sources
- [the5krunner : Coros Dura review](https://the5krunner.com/2024/06/17/coros-dura-review-opinion/)
- [GearJunkie : Coros Dura first look](https://gearjunkie.com/biking/first-look-review-coros-dura-bike-computer)
- [Blister : COROS Dura](https://blisterreview.com/gear-reviews/coros-dura-cycling-computer)
- [OutdoorGearLab : Coros Dura Solar](https://www.outdoorgearlab.com/reviews/biking/bike-computer/coros-dura-solar)
- [BikeRadar : Coros Dura review](https://www.bikeradar.com/reviews/training/gps-computers/coros-dura-review)
- [Loam Wolf : Coros Dura Solar](https://theloamwolf.com/?p=66769)
- [Bikepacking : Dura 2 Solar](https://bikepacking.com/gear/coros-dura-2-solar-review/)
- [RoadTrailRun : Dura 2 Solar](https://www.roadtrailrun.com/2026/11/coros-dura-2-solar-review-giant-battery.html?m=1)
- [Galaxus : test Dura](https://www.galaxus.ch/en/page/with-the-dura-bike-computer-coross-ecosystem-is-almost-complete-35586)
- [TrainerRoad forum : Edge 530 vs Bolt](https://www.trainerroad.com/forum/t/garmin-edge-530-or-wahoo-element-bolt-for-outdoor-workouts/39572/11)
- [OutdoorGearLab : Wahoo Elemnt Bolt](https://www.outdoorgearlab.com/reviews/biking/bike-computer/wahoo-fitness-elemnt-bolt)
- [Cyclingnews : Wahoo vs Garmin](https://www.cyclingnews.com/features/wahoo-vs-garmin-which-cycling-computer-is-best)
- [ProCycling UK : Edge 550 vs Bolt 3](https://procyclinguk.com/garmin-edge-550-vs-wahoo-elemnt-bolt-3/)
- [Cycling Weekly : Edge 840](https://cyclingweekly.com/reviews/garmin-edge-840-review-touchscreen-feature-packed-phenomenal-battery-life)
- [OutdoorGearLab : Edge 840](https://www.outdoorgearlab.com/reviews/biking/bike-computer/garmin-edge-840)
- [BikeRadar : Karoo 3](https://www.bikeradar.com/reviews/training/gps-computers/cycle-computers/hammerhead-karoo-3-review)
- [road.cc : Karoo](https://road.cc/content/review/252049-hammerhead-karoo)
- [DC Rainmaker : Karoo 3](https://dcrainmaker.com/2024/05/hammerhead-new-karoo-3-review-upgrade.html)
- [Cyclists Hub : iGPSport BSC300](https://www.cyclistshub.com/igpsport-bsc300-review/)
- [Cyclingnews : Bryton Rider 420](https://www.cyclingnews.com/reviews/bryton-rider-420-review)
- [Loam Wolf : Wahoo Bolt](https://theloamwolf.com/reviews/components/review-wahoo-elemnt-bolt-gps-computer/)
- [Cycling UK : Edge Explore 2](https://www.cyclinguk.org/article/review-garmin-edge-explore-2-bike-computer)
- [220 Triathlon : best bike computers](https://220triathlon.com/gear/bike/accessories/bike-computers/best-bike-computers-reviewed)
- [Competitive Cyclist : sensors and ecosystems](https://www.competitivecyclist.com/bulletin/bike-computers-hub-mapping-sensors-battery-ecosystems)
- [OutdoorGearLab : buying advice](https://www.outdoorgearlab.com/Bike-Computer-Reviews/Buying-Advice)
