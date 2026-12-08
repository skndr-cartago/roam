# VéloGPS : architecture et choix de composants

Prix : stock du fab au 2026-12-04, palier 1000 pièces, en USD (1 $ ≈ 0,92 €).

## 1. Synoptique

```
             USB-C (IP67, 16P) ──ESD USBLC6──┬── D+/D- ──────────────► ESP32-S3 USB OTG (MSC + JTAG/CDC)
                                             │ VBUS
                                             ├─► TP4054 (chargeur 1S, 400 mA) ──► VBAT ─┐
                                             │                                         │ DW01A + FS8205A (protection)
                                             └─► B5819W ──► VSYS ◄── AO3401 (power-path)◄┘     LiPo 1S 1100-1500 mAh
                                                           │
                                                           ├─► RT9080-33 (LDO 600 mA, Iq 2 µA) ──► 3V3 (toujours actif)
                                                           │        ├─► ESP32-S3-WROOM-1-N16R8 (16 Mo flash, 8 Mo PSRAM, BLE 5)
                                                           │        ├─► SC7A20 accéléromètre (I2C, INT1 → réveil)
                                                           │        ├─► V_BCKP GNSS (RTC/éphémérides)
                                                           │        ├─► microSD (SDMMC 4 bits) : cartes OSM + traces
                                                           │        ├─► AO3401 ─► 3V3_GNSS ─► ATGM336H-5NR32 ─► patch 18×18 céramique
                                                           │        └─► AO3401 ─► 3V3_DISP ─┬─► ME2188A50 (boost 5 V) ─► VDD écran Sharp
                                                           │                                ├─► (option 0 Ω) VDD écran JDI 3 V
                                                           │                                └─► dalle tactile CTP (FT6336U) I2C
                                                           ├─► AO3400 PWM ─► rétroéclairage (variante JDI)
                                                           └─► AO3400 ─► buzzer magnétique MLT-8530
                     VBAT ─► diviseur 1 M/1 M ─► ADC (GPIO1)
```

## 2. Choix justifiés

| Bloc | Choix | Prix @1k | Pourquoi | Seconde source / alternative |
|---|---|---|---|---|
| MCU + BLE | **ESP32-S3-WROOM-1-N16R8** (C2913202) | 3,57 $ | Module pré-certifié CE/FCC, 8 Mo PSRAM octale pour le framebuffer et les tuiles vectorielles, 16 Mo de flash pour le firmware OTA et les traces, USB natif (stockage de masse et debug sans puce USB-UART) | N8R8 (3,40 $, flash 8 Mo, suffit si les traces vont sur la SD) |
| GNSS | **ATGM336H-5NR32** (C5117921) | 1,51 $ | GPS + Galileo + GLONASS + BDS + QZSS, mono-fréquence L1, LNA intégrée (patch passif), V_BCKP, 26 mA | ATGM336H-6N-74 (1,84 $), **Quectel LC76G** (~4,7 $, ~12-15 mA, meilleure autonomie), Quectel L76K. Empreinte LCC-18 10,1×9,7 commune (pinout à confirmer) |
| Antenne GNSS | Patch céramique 18×18×4 mm (C784395) | ~0,60 $ | Gain 3 dBi, posée sur le plan de masse du PCB | 18×18×2 mm (C2826453) |
| Accéléromètre | **SC7A20HTR** (C19274408) | 0,16 $ | Registres compatibles LIS2DH12, mais **brochage différent** (vérifié dans la datasheet SC7A20H) : une seconde source LIS2DH12 demande une autre empreinte ou une variante de carte, 0,5 µA en veille | LIS2DH12TR (0,49 $), MS2DW12TR (0,31 $) : même boîtier LGA-12 2×2 mais brochage à vérifier |
| Stockage cartes | **Support microSD push-pull TF-018** (C961679) + carte 8 Go industrielle | 0,09 $ + ~2,3 $ | 8 Go suffisent pour un pays entier (France Mapsforge ≈ 1,5 Go). La NAND SPI coûte ~5 $ pour seulement 128 Mo. La carte est interne et scellée, donc pas d'impact sur l'étanchéité. Mise à jour par USB MSC | GD5F1GM7 (NAND SPI 1 Gb, 5,1 $) si une version sans carte est voulue |
| Flash traces | Interne au module (16 Mo) | 0 | Pas de NOR externe nécessaire | — |
| Chargeur | **TP4054** (C5381776) | 0,012 $ | Linéaire SOT-23-5, I_charge 400 mA (R_PROG 2,5 k) | MCP73831 (0,45 $), même brochage |
| Protection batterie | DW01A + FS8205A | 0,045 $ | Classique, sur la carte, ce qui permet une cellule sans PCM | Cellule avec PCM intégré et la protection de la carte non montée |
| Régulateur | **RT9080-33GJ5** (C841192 / C20617299) | 0,06 $ | LDO 600 mA, Iq 2 µA, chute 0,3 V. À 3,7 V moyen, un buck ne gagnerait que ~3 % | ME6211C33 (0,03 $, Iq 40 µA) |
| Interrupteurs de charge | AO3401A ×3 (GNSS, écran, power-path) | 0,017 $ | Pilotés directement par GPIO, pull-up de grille = OFF par défaut | Toute P-MOS SOT-23 Vgs(th) < 1,5 V |
| 5 V écran Sharp | **ME2188A50M3G** (C427466) | 0,05 $ | Boost synchrone fixe 5 V, Iq 7 µA, SOT-23 | ME2108A50 (C14839) |
| Buzzer | MLT-8530 (C94599) + AO3400A + 1N4148WS | 0,12 $ | Transducteur magnétique 8,5×8,5 mm, ~85 dB | — |
| ESD USB | USBLC6-2SC6 (TECH PUBLIC C2827654) | 0,025 $ | — | UMW C2687116 |
| USB-C | Réceptacle 16P **étanche IPX7 avec joint** | ~0,45 $ (hors stock fab, à consigner) | Câble standard pour l'utilisateur, moins cher qu'un câble magnétique propriétaire à fournir. Empreinte 16P mid-mount standard | Version non étanche 16P (0,05 $) avec un bouchon silicone |
| Boutons | 1× TS24CA à angle droit (C393942) sur le flanc droit + 2× TS-1187A (C318884, basique) en façade sous l'écran | 0,06 $ | 3 boutons d'après les retours utilisateurs (docs/ux-recommandations.md), un seul clavier silicone | — |
| Capteur de lumière + LED d'état | ALS-PT19 (ou équivalent du stock du fab) + LED 0603, placés sous la vitre dans le bord noir | 0,05 $ | Rétroéclairage auto, alertes de virage et état de charge, sans perçage du boîtier | — |
| Écran | **Sharp LS027B7DH01A** mono 400×240 | ~12-14 $ (19 $ au détail) | Disponible chez le fab, SPI 3 fils, 5 V, FPC 10P 0,5 mm | **JDI LPM027M128C** couleur 8 couleurs avec rétroéclairage, 3 V, ~25-30 $ (prix estimé) |
| Tactile | Lentille de protection avec CTP GFF 2,7" et FT6336U, FPC 6P 0,5 mm | ~3,5 $ + outillage | La vitre sert aussi de dalle tactile : une seule pièce | — |

## 3. Brochage ESP32-S3 (WROOM-1 N16R8)

Indisponibles : GPIO26-32 (flash) et GPIO33-37 (PSRAM octale). Broches de strapping : 0, 3, 45, 46.

| GPIO | Signal | Note |
|---|---|---|
| 0 | BTN_SIDE (flanc droit : marche/menu) | Pull-up 10 k, actif bas, réveil ext0. Bouton appuyé au démarrage = mode téléchargement |
| 1 | VBAT_ADC | ADC1_CH0, diviseur 1 M/1 M + 100 nF |
| 2 | DISP_PWR_EN_N | Grille de l'AO3401 du rail 3V3_DISP (pull-up 100 k = OFF) |
| 3 | VBUS_DET | Diviseur 100 k/100 k depuis VBUS (strap JTAG ignoré sans efuse) |
| 4 | ALS_ADC | ADC1_CH3, phototransistor ALS-PT19 + R 10 k vers GND (rétroéclairage auto). INT2 de l'accéléromètre non câblée |
| 5 | ACC_INT1 | RTC GPIO, réveil ext1 (mouvement, chute, antivol) |
| 6 | CHRG_N | Sortie CHRG du TP4054 (drain ouvert, pull-up 100 k) |
| 7 | TP_INT | Interruption tactile |
| 8 | I2C_SDA | Pull-up 4,7 k sur 3V3. Tactile (0x38) et accéléromètre (0x18/0x19) |
| 9 | LCD_EXTCOMIN | LEDC 1 Hz |
| 10 | LCD_SCS | — |
| 11 | LCD_SI | FSPI MOSI |
| 12 | LCD_SCLK | FSPI CLK |
| 13 | GNSS_PWR_EN_N | Grille de l'AO3401 du rail 3V3_GNSS (pull-up 100 k = OFF) |
| 14 | LCD_DISP | — |
| 15 | BTN_START (façade droite) | Pull-up 10 k, actif bas, RTC GPIO (réveil). PPS GNSS non câblé (pad de test seulement) |
| 16 | GNSS_TXD → U1RXD | — |
| 17 | U1TXD → GNSS_RXD | — |
| 18 | I2C_SCL | Pull-up 4,7 k |
| 19 / 20 | USB_D- / USB_D+ | — |
| 21 | SD_D3 | Pull-up 10 k |
| 38 | SD_CMD | Pull-up 10 k |
| 39 | SD_CLK | — |
| 40 / 41 / 42 | SD_D0 / D1 / D2 | Pull-up 10 k |
| 43 / 44 | U0TXD / U0RXD | Pads de debug |
| 45 | STATUS_LED | LED + R 1 k vers GND : la LED tire la broche à 0 au démarrage, ce qui est requis pour VDD_SPI 3,3 V. Actif haut |
| 46 | BTN_PAGE (façade gauche) | **Actif haut** : switch vers 3V3 + pull-down 100 k, pour respecter le strapping à 0 au démarrage |
| 47 | BL_PWM | AO3400, rétroéclairage (variante JDI) |
| 48 | BUZZER | AO3400 + diode de roue libre |
| EN | RESET | RC 10 k / 1 µF, pad de test |

Reset du tactile : réseau RC sur 3V3_DISP. Le tactile repart à chaque remise sous tension du rail écran.

## 4. Mécanique et empilement

- Boîtier extérieur : **61 × 100 × 17 mm**, parois de 1,6-1,8 mm, ~95 g avec la batterie.
- PCB : **55 × 92 mm**, 4 couches, épaisseur 1,0 mm, coins R4, composants sur une seule face (face avant, côté écran).
- Zones du PCB (origine en haut à gauche, face composants vue de face, portrait) :
  - y 0-19 : **zone GNSS**. Patch 18×18 centré en haut, module GNSS juste à côté. Rien sur la face avant autour du patch, plan de masse plein dessous.
  - y 20-83 : **zone écran**. L'écran (42,82 × 62,8) est centré en x (6,1-48,9) et posé sur des nervures du boîtier, à 3,6 mm au-dessus du PCB. Composants de 3,3 mm de haut maximum dessous (module ESP32 : 3,1 mm).
  - y 83-92 : zone basse. **Antenne du module ESP32** dans le coin bas gauche, en bord de carte, keep-out cuivre toutes couches. **USB-C** au centre-droit du bord bas.
  - Bord droit : bouton à angle droit vers y ≈ 45.
  - Zone basse, en façade : 2 boutons TS-1187A espacés d'au moins 15 mm, hors du keep-out de l'antenne ESP32. Capteur de lumière et LED d'état dans le bord sous la vitre (haut ou bas), hors de la zone active de l'écran.
- Empilement de l'avant vers l'arrière : lentille de protection avec tactile 1,5, écran 1,64, jeu 3,6, PCB 1,0, batterie 704050 jusqu'à 7,0, mousse 0,3, coque arrière 1,8, soit ≈ 16,9 mm.
- Étanchéité IP67 :
  - joint torique périmétrique en rainure entre les deux coques, 6 vis M2 ;
  - lentille collée par un adhésif VHB/PSA périphérique ;
  - membrane silicone surmoulée ou rapportée pour le bouton ;
  - USB-C IPX7 avec joint torique contre la paroi ;
  - évent ePTFE adhésif Ø 6 mm sur la coque arrière, en face du buzzer.
- Fixation quart de tour type Garmin moulée sous la coque arrière.

## 5. Budget conso (estimé)

| Poste | mA moy. |
|---|---|
| GNSS ATGM336H en poursuite | 26 |
| ESP32-S3 en light-sleep, réveils 1 Hz, rendu, BLE connecté | 10-12 |
| Écran MIP + accéléromètre + LDO + fuites | < 1 |
| **Total** | **≈ 38-40 mA**, soit ~28 h avec 1100 mAh et ~38 h avec 1500 mAh |

Avec le GNSS LC76G (~13 mA) et 1500 mAh : **~60 h**.
