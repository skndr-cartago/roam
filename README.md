# Roam

Compteur GPS de vélo open source : cartes OSM hors ligne, navigation sur trace GPX, écran MIP 2,7" lisible en plein soleil, plus de 20 h d'autonomie, boîtier étanche IP67 et fixation quart de tour compatible Garmin.

![Roam, boîtier assemblé](mech/renders/assemblage_iso.png)

## Pourquoi

Les compteurs GPS avec carte coûtent entre 200 et 600 €. Rien dans le matériel ne justifie ce prix : un ESP32-S3, un récepteur GNSS à 1,5 $, un écran mémoire Sharp et une batterie LiPo suffisent. L'objectif est un appareil complet autour de **30 $ de BOM à 1000 unités**, réparable, et dont tous les fichiers sont publics.

Le cahier des charges est parti du COROS Dura, corrigé avec les critiques qui reviennent le plus dans les tests (un seul bouton, tactile inutilisable sous la pluie, pas de capteur de lumière). Le détail est dans [docs/ux-recommandations.md](docs/ux-recommandations.md).

## Ce qu'il y a dedans

| | |
|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8 (16 Mo flash, 8 Mo PSRAM, BLE 5, USB natif) |
| GNSS | ATGM336H (GPS, Galileo, GLONASS, BeiDou) + patch céramique 18 × 18. Empreinte prévue pour Quectel LC76G / L76K |
| Écran | Sharp LS027B7DH01 400 × 240 mono, ou JDI LPM027M128C couleur rétroéclairé en variante |
| Tactile | Dalle capacitive intégrée à la vitre (FT6336U) |
| Cartes | microSD interne, mise à jour par USB (stockage de masse) |
| Capteurs | Accéléromètre SC7A20 (réveil, détection de chute), capteur de lumière ambiante |
| Commandes | 3 boutons physiques : 2 en façade, 1 sur le flanc |
| Énergie | LiPo 1S jusqu'à 1500 mAh, charge USB-C, protection sur la carte |
| Autonomie estimée | ~38 h (ATGM336H, 1500 mAh), ~60 h avec un LC76G |
| Boîtier | 61 × 100 × 17 mm, ~100 g, deux coques PC, joint torique, IP67 visé |

## État du projet

Ce n'est pas encore un produit fini. Rien n'a été fabriqué à ce jour.

- [x] Architecture, choix des composants et BOM chiffrée
- [x] Schéma hiérarchique : alimentation, MCU, GNSS, écran, E/S, debug (ERC sans erreur)
- [x] Carte 4 couches placée et routée (DRC : 0 erreur, quelques avertissements de sérigraphie)
- [x] Boîtier modélisé, contrôle d'interférences avec la carte réelle
- [ ] Coupons d'essai imprimés (bas de coque, fixation Garmin)
- [ ] Premier lot de cartes
- [ ] Firmware
- [ ] Essais d'étanchéité et de réception GNSS dans le boîtier

## Organisation du dépôt

```
boards/velogps/     projet KiCad de la carte (schéma, PCB, bibliothèque locale, fichiers de production)
mech/               boîtier FreeCAD paramétrique, STEP par pièce, vue éclatée, rendus
extra/              coupons d'essai à imprimer, scripts de génération du schéma et du placement
docs/               architecture, BOM, interfaces carte / boîtier, retours utilisateurs
```

La carte s'appelle encore `velogps` dans les fichiers, c'était le nom de travail.

## La carte

![Carte, face composants](docs/img/carte_iso.png)

PCB 55 × 92 mm, 4 couches, 1,0 mm, composants sur une seule face. Le patch GNSS est en haut, l'antenne du module ESP32 dans le coin bas gauche, l'USB-C au bord bas. Tous les composants viennent du stock courant de l'assembleur de cartes, avec une seconde source notée quand elle existe.

Ouvrir `boards/velogps/velogps.kicad_pro` avec KiCad 10. Les empreintes et modèles 3D spécifiques sont dans `boards/velogps/lib/`, il n'y a pas de bibliothèque externe à installer.

Documents utiles :

- [docs/architecture.md](docs/architecture.md) : synoptique, choix justifiés, brochage de l'ESP32, budget de consommation
- [docs/bom-system.md](docs/bom-system.md) : coût de la carte et du produit complet à 1000 unités
- [docs/bom-pcba.csv](docs/bom-pcba.csv) : BOM détaillée de la carte
- [docs/pcb-interfaces.md](docs/pcb-interfaces.md) : cotes partagées entre la carte et le boîtier (trous, hauteurs, connecteurs)

## Le boîtier

![Vue éclatée](mech/renders/eclate_iso.png)

Modèle FreeCAD piloté par script (`mech/velogps_case.py`) : toutes les cotes sont en tête de fichier, le script relit le STEP de la carte et refait le contrôle d'interférences à chaque génération. Deux coques en polycarbonate, joint torique périmétrique, vitre collée par adhésif, clavier silicone, évent ePTFE.

Les cotes de la fixation quart de tour ne sont pas publiées par Garmin. Elles viennent de relevés communautaires et sont à confirmer avec les coupons de `extra/` (trois hauteurs de pattes : 1,8, 2,0 et 2,2 mm).

Tout le détail (empilement, joint, batterie, nappes) est dans [mech/README.md](mech/README.md).

## Coût

| | USD @1000 |
|---|---|
| Carte assemblée | ~9 |
| Écran Sharp mono | ~13 |
| Vitre tactile | ~3,5 |
| Batterie 1500 mAh, carte microSD 8 Go | ~4,2 |
| Coques, joints, visserie, évent, câble USB-C | ~2,5 |
| **Total, version mono** | **~32** |

La version couleur (écran JDI) monte autour de 46 $. Hors outillage : environ 12 à 18 k$ pour les moules et la vitre tactile.

## Contribuer

Les retours sont bienvenus, en particulier sur :

- le routage RF (patch GNSS et antenne ESP32 sur 55 mm de large) ;
- la fixation quart de tour, si vous avez un support Garmin et une imprimante 3D ;
- le firmware : rendu de tuiles vectorielles Mapsforge sur un écran 1 bit, avec 8 Mo de PSRAM.

Ouvrez une issue avant une grosse modification, pour qu'on en discute.

## Licence

Matériel (schéma, PCB, boîtier) : [CERN-OHL-S v2](LICENSE). Vous pouvez fabriquer, modifier et vendre, à condition de publier vos modifications sous la même licence.

Le routeur de `extra/velogps-gen/route/` est adapté de dsp_slop.
