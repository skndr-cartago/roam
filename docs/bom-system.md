# VéloGPS : BOM chiffrée système, 1000 unités (estimation)

Prix : stock du fab au 2026-12-04, palier ≥ 1000, USD. Les lignes marquées *(est.)* sont hors stock du fab et estimées.
La BOM détaillée de la carte (références, désignateurs) sera produite par le fil PCB dans `docs/bom-pcba.csv`.

## Électronique de la carte

| Fonction | Référence (MPN) | Code stock fab | Qté | PU $ | Total $ | Alternative moins chère ou seconde source |
|---|---|---|---|---|---|---|
| MCU + BLE + PSRAM | ESP32-S3-WROOM-1-N16R8 | C2913202 | 1 | 3,57 | 3,57 | **N8R8 C2913201 : 3,40 $ (-0,17)** |
| GNSS | ATGM336H-5NR32 | C5117921 | 1 | 1,51 | 1,51 | ATGM336H-6N-74 C5804601 (1,84). LC76G : +3,2 $ mais autonomie ×1,5 |
| Antenne GNSS patch 18×18×4 | BWGNSCNX18-18W4 | C784395 | 1 | 0,60 | 0,60 | 18×18×2 C2826453 |
| Accéléromètre | SC7A20HTR | C19274408 | 1 | 0,16 | 0,16 | LIS2DH12TR C110926 (0,49), MS2DW12TR C50385413 (0,31) |
| LDO 3,3 V | RT9080-33GJ5 | C20617299 | 1 | 0,06 | 0,06 | ME6211C33 C82942 (0,03, Iq plus élevée) |
| Chargeur | TP4054 | C5381776 | 1 | 0,012 | 0,01 | MCP73831 C424093 (0,45), même brochage |
| Protection batterie | DW01A + FS8205A | C351410 / C2830320 | 1+1 | 0,05 | 0,05 | **Non montés si la cellule a un PCM (-0,05)** |
| Boost 5 V écran | ME2188A50M3G | C427466 | 1 | 0,05 | 0,05 | ME2108A50 C14839. Non monté en variante JDI |
| P-MOS (GNSS, écran, power-path) | AO3401A (UMW) | C347476 | 3 | 0,017 | 0,05 | AO3401A AOS C15127 (basique) |
| N-MOS (buzzer, rétroéclairage) | AO3400A (UMW) | C347475 | 2 | 0,017 | 0,03 | 2N7002 C8545 |
| Schottky power-path | B5819W | C2943878 | 1 | 0,011 | 0,01 | — |
| Diode de roue libre buzzer | 1N4148WS | C2128 | 1 | 0,006 | 0,01 | — |
| ESD USB | USBLC6-2SC6 | C2827654 | 1 | 0,027 | 0,03 | ST C7519 (0,10) |
| Buzzer magnétique | MLT-8530 | C94599 | 1 | 0,10 | 0,10 | — |
| Support microSD | TF-018 | C961679 | 1 | 0,09 | 0,09 | — |
| FPC écran 10P 0,5 mm | AFC01-S10FCA-00 | C262659 | 1 | 0,07 | 0,07 | HC-FPC-0.5-10P C19273927 (0,05) |
| FPC tactile 6P 0,5 mm | AFC01-S06FCA-00 (à confirmer) | — | 1 | 0,05 | 0,05 | — |
| Connecteur batterie 1,25 mm 2P | — | — | 1 | 0,03 | 0,03 | Fils soudés (-0,03) |
| Bouton à angle droit | TS24CA | C393942 | 1 | 0,024 | 0,02 | — |
| USB-C 16P étanche IPX7 à joint torique (CMS) | JS16T-TYPE-C477-DWH4-FSQ (JUSHUO) | stock du fab | 1 | 0,24 | 0,24 | 16P standard 0,05 $ + bouchon silicone (-0,19) |
| Passifs (~45 pièces, 0402) | — | basiques | 45 | 0,002 | 0,10 | — |
| **Sous-total composants carte** (BOM détaillée docs/bom-pcba.csv, 83 composants) | | | | | **6,83 $** | |
| PCB 4 couches 55×92×1,0 mm | — | — | 1 | 0,90 | 0,90 | 2 couches ≈ 0,40 (-0,50), mais RF et routage plus délicats |
| Assemblage (~350 joints + frais par pièce étendue amortis) | — | — | 1 | 1,30 | 1,30 | — |
| **Total carte assemblée** | | | | | **≈ 9,0 $** | |

## Éléments du produit

| Élément | Choix | PU $ (est.) | Alternative |
|---|---|---|---|
| Carte microSD 8 Go (industrielle, en vrac) | — | 2,30 | 4 Go ≈ 1,80 (une région) |
| Écran | Sharp LS027B7DH01A mono | 13,00 | **JDI LPM027M128C couleur avec rétroéclairage ≈ 27 (+14)** |
| Lentille de protection avec tactile CTP GFF et FT6336U | Sur mesure | 3,50 | Outillage ≈ 800-1500 $ une fois |
| Batterie LiPo 704050 1500 mAh avec PCM | — | 1,90 | 603450 1100 mAh ≈ 1,50 |
| Coques PC ×2 (injection) | — | 1,40 | Outillage ≈ 10-15 k$ (moule 2 empreintes + tiroir) |
| Joint torique, membrane bouton silicone, vis M2 ×6 | — | 0,25 | — |
| Évent ePTFE adhésif Ø6 | — | 0,20 | — |
| Adhésif PSA de la lentille (découpé) | — | 0,10 | — |
| Câble USB-C fourni | — | 0,50 | Non fourni (-0,50) |
| **Total produit, version mono** | | **≈ 31,8 $ ≈ 29 €** | |
| **Total produit, version couleur JDI** | | **≈ 45,8 $ ≈ 42 €** | |

## Pistes d'économie, par gain décroissant

1. **Écran** : 40 % du coût. La version mono Sharp est la base éco. Négocier directement avec Sharp ou JDI au-delà de 1k.
2. **USB-C standard avec bouchon silicone** au lieu du réceptacle IPX7 : -0,19 $. Pas recommandé : moins pratique, et le bouchon se perd.
3. **Module N8R8** : -0,17 $, si les traces vont sur la SD.
4. **Batterie 1100 mAh** : -0,40 $, au prix de ~10 h d'autonomie en moins.
5. **PCB 2 couches** : -0,50 $, à étudier après un premier prototype 4 couches validé RF.

Hors BOM : outillage (moules, tactile) d'environ 12-18 k$, et certification RED/FCC simplifiée grâce au module pré-certifié (le GNSS est seulement un récepteur).
