# VéloGPS: PCB ↔ enclosure interfaces

**Status: v1.3 (2026-12-06): J602 and the JDI backlight pads moved; internal parts rearranged for routing (no change to fixed interfaces). Previously v1.2 (2026-12-05), measured on the placed PCB** (`boards/velogps/velogps.kicad_pcb`) and on its STEP export (`boards/velogps/velogps.step`, 20:14). v1.2: display flex on the **left** long side (Sharp LD-28305A fig. 8-1), J401 changed and moved, microSD moved.
Changes from v0.2 are marked **(v1)**. The biggest one: **the USB-C is now a top-mount part with an O-ring (no PCB cutout, nothing under the back face)**.

Coordinates: **PCB origin at the top-left corner**, front face (component side, display side) seen from the front, portrait, **x to the right, y down**, in mm.
z = 0 on the PCB front face. The PCB is 1.0 mm thick and its back face is at z = −1.0.
The PCB is centred in the 61 × 100 case: PCB (0,0) = case (3,4) in the same frame.

**STEP frame (v1):** `velogps.step` uses X = x, **Y = −y**, and Z = 0 on the **back** face (front face at Z = +1.0). So z (this document) = Z − 1.0. Parts not fitted (DNP) are left out of the STEP.

## 1. Outline

| Item | Value |
|---|---|
| Rectangle | 55.0 × 92.0, x 0-55, y 0-92 |
| Corners | R4.0 (×4) |
| USB-C cutout | **(v1) none.** The USB-C is top-mount (§4) |
| Thickness / layers | 1.0 mm, 4 layers (F.Cu signal / In1 GND / In2 power + GND / B.Cu signal) |
| Components | Front face only. Back face bare apart from the items in §8 |

## 2. Fixing holes (6 × M2), unchanged

Ø2.2 unplated. Copper keep-out Ø5.0 on all layers (KiCad rule areas `KEEPOUT_H1..H6`). Courtyard Ø5.0.

| # | x | y |
|---|---|---|
| H1 | 3.0 | 5.0 |
| H2 | 52.0 | 5.0 |
| H3 | 3.0 | 34.0 |
| H4 | 52.0 | 34.0 |
| H5 | 3.0 | 63.0 |
| H6 | 52.0 | 80.0 |

## 3. Zones and heights (front face, measured on the STEP)

| Zone / part | Footprint (x, y) | Height above front face |
|---|---|---|
| GNSS patch (C784395) | body x 18.5-36.5, y 0.5-18.5, centre (27.5, 9.5). Feed pin at **(27.35, 10.65)** | **4.55** (v0.2 said 4.0) |
| GNSS module ATGM336H (U301), turned 180° | body x 38.2-47.9, y 3.8-13.9 (courtyard x 37.2-48.9, y 3.5-14.2) | 2.51 |
| GNSS π network + 10 µF (C301-C305, R302) | strip above the module: x 37.3-46.0, y 1.1-3.1 | 0.5-0.9 |
| Display outline | x 6.1-48.9, y 20.1-82.9 (drawn on `Dwgs.User`) | parts under it ≤ 3.3: **max 3.10** (ESP32), 3.02 (buzzer), 2.0 (display FPC) |
| Display rib bands (§5) | — | nothing taller than 2.6 mm under the ribs (checked) |
| ESP32-S3-WROOM-1 (U201), antenna down | module x 1.0-19.0, y 66.3-91.8; metal shield x 2.0-17.8, y 67.35-84.95 | 3.10 |
| ESP32 antenna keep-out (all copper layers) | **(v1) x 0-19.6, y 85.4-92** (rule area `KEEPOUT_ESP32_ANTENNA`) | — |

## 4. Connectors and user-facing parts (measured)

| Ref. | Part | Position | Orientation / note |
|---|---|---|---|
| J201 USB-C | **(v1) JUSHUO JS16T-TYPE-C477-DWH4-FSQ (C49118448)**: 16P, **IPX7 (1 m / 30 min), Ø5.3 × 1.1 silicone O-ring**, top-mount, in the fab's stock ($0.47) | Axis **x = 46.5**. Body x 41.5-51.5. **Nose front face y = 93.39** (1.39 mm outside the bottom edge), nose 1.20 long, so **body shoulder at y = 92.19** | **(v1.1) Plug axis at z = +2.38, confirmed on the datasheet drawing (« 2.38 (CH) » measured from the PCB top face).** Nose z +0.80 to +3.96 (the 3D model was 0.2 mm too low in v1, fixed in the footprint and the STEP of 2026-12-05 20:08). Top of the rear body z = +4.49. Shell legs go through the PCB and stick out **0.2 mm** under the back face (§8). The O-ring (Ø5.3 × 1.1, around the nose) is not in the 3D model: the enclosure models it compressed to 0.55 between the shoulder and an inner wall land. The datasheet asks for O-ring compression from 1.1 to 0.5-0.6 mm. **No cutout** |
| SW501 side button | TS24CA (C393942), turned 270° | Centre **y = 45.0**, x = 53.0 | Actuator tip at **x = 55.5** (0.5 mm outside the edge). Body z −0.41 to +1.77 (the part rests on the board edge) |
| SW502 BTN_PAGE | TS-1187A-B-A-B (C318884) | **(23.0, 88.0)**, turned 90° | Actuator Ø2.0, top at z = +1.55 |
| SW503 BTN_START | TS-1187A-B-A-B | **(38.0, 88.0)**, turned 90° | 15.0 mm from SW502 |
| Q502 ambient light sensor | ALS-PT19 (C146233) | **(8.5, 17.6)** | Sensitive face up, z = +0.59 |
| D502 status LED | red LED 0603 (C2286) | **(46.5, 17.6)** | z ≈ +0.6 |
| BZ501 buzzer | MLT-8530 (C94599) | Centre **(39.5, 78.0)**, body x 35.15-43.85, y 73.65-82.35 | z = +3.02. The rear ePTFE vent faces it |
| J101 battery | MX1.25 2P right angle (C3029359), turned 90° | Body **x 49.64-54.89, y 52.85-60.35**, centre (51.3, 56.6) | z = +3.61, opening toward the right edge. Outside the display (0.74 mm from its edge x = 48.9) and clear of the membrane lips (y > 52.2) |
| J401 display FPC | **(v1.2) HC-FPC-05-09-10RLTAG (C5213750), 10P 0.5 mm, double-sided contacts (top and bottom), flip lock** | Centre **(13.5, 51.5)**, turned 90°. Courtyard **x 11.26-15.49, y 47.66-55.30**. Contact row x = 14.75, **pin 1 at y = 49.25** (top), pin 10 at y = 53.75 | z = **+1.0**. **Flex enters from the left (−x side)**: it leaves the left long side of the panel (centred y ≈ 51.5), folds 180° under the panel (R ≥ 0.45, 0.8-6.0 mm from the glass) and its tip lands at x ≈ 15 ±1. Double-sided contacts: the contact face flipped by the fold does not matter |
| J402 touch FPC | HC-FPC-05-09-6RLTAG (C5213748), 6P 0.5 mm | Courtyard x 11.21-16.84, y 21.75-26.09. **Pin 1 at x = 15.25**, pin 6 at x = 12.75 | z = +1.0. Flex enters from the top |
| J501 microSD | TF-018 (C961679) push-pull | **(v1.2)** Centre (10.5, 38.5), turned 270°: body x 6.61-14.49, y 32.6-44.45, h 1.5. **Card slides out toward +x** (card above the PCB up to x ≈ 22.5, path y 33-44 free) | Internal card, inserted before closing the enclosure |
| J601 debug | Tag-Connect TC2030-NL pads (nothing fitted) | Centre (25.5, 61.0), x 21.95-29.05, y 58.95-63.05 | Under the display: reachable only with the display removed |
| J602 extension | 4 holes, 1.27 mm pitch (not fitted) | **(v1.3)** Centre (45.0, 43.0), x ≈ 43.4-46.6, y ≈ 41.8-48.0 | Not in the STEP (DNP) |
| TP401/TP402 | BL+/BL- pads for the JDI backlight variant | **(v1.3)** (49.6, 28.6) / (52.2, 28.6) | Flat pads |

## 5. Battery and enclosure keep-outs (from the enclosure thread, applied on the PCB)

- 704050 battery under the PCB, 0.2 mm clearance, **y 20.5-70.5**. Nothing sticks out under the back face in that area (§8).
- Cable path y 53-59 on the right edge (J101 at y 52.85-60.35).
- Display ribs (band 1.2 mm, z 2.8-3.6): left y 27 / **40 (v1.2)** / 62, right y 27 / **50.3** / 76, top x 8 / 43, bottom x 25 / 47. **Checked: no part taller than 2.6 mm under them**: left rib zone x 6.1-7.3 × y 38.5-41.5 = only J501 microSD (1.5 mm). Right rib zone x 48.9-50.1 × y 48.8-51.8 = free.
- **(v1.2)** Display flex: plate notch x 3-6, y 45.7-57.3 (free on the PCB). **Drape zone x 6-16, y 45-58: only J401 (h 1.0)**, nothing over 2.0 mm. The top notch x 19.5-35.5 is no longer needed. Touch FPC slot x 11-17 (J402 x 11.21-16.84, flex from the top) unchanged.
- Membrane lips x 54.5-55.0, y 37.8-40.0 and 50.0-52.2: rule areas `KEEPOUT_MEMBRANE_LIP_1/2` (no footprint). **Free.**

## 6. Still to confirm

1. **Sharp FPC pin 1 side: TO BE CONFIRMED ON A SAMPLE** (or on a known breakout board): the LD-28305A drawing (fig. 8-1) does not mark it. Table 4-1 only gives the order 1 SCLK … 10 VSSA. Flex 9.47 wide at the glass, 6.64 at the stiffener, 5.5 contact zone centred. Rule: the fold (axis parallel to y) keeps the order in y, so the pin highest in y on the glass stays highest on J401 (pin 1 of J401 at y = 49.25). If Sharp pin 1 turns out to be at the bottom, reverse the J401 order 1↔10 in the schematic (Ecran sheet, note next to J401). The PCB does not move, but it must be done before routing, because the pinout is not symmetric (VDD on 6-8, GND on 9-10). CTP pinout assumed (1 VDD, 2 GND, 3 SDA, 4 SCL, 5 INT, 6 RST).
2. USB-C: O-ring compression against the wall (1.1 → 0.5-0.6 mm), opening in the wall for a plug centred at z = +2.38.
3. Exact sound-port side of the MLT-8530 buzzer (not stated on its footprint).

## 7. Conflicts C1-C4

All resolved in v0.2 and checked on the placed PCB.

## 8. Back face: protrusions (measured)

| Item | Position | Under the back face |
|---|---|---|
| GNSS patch feed pin (through-hole) | (27.35, 10.65) | pin cut flush + solder joint ≈ 0.5-1.0 (hand or selective solder). Outside the battery area (y < 19) |
| USB-C shell legs (4) | (41.6, 87.79), (51.4, 87.79), (41.6, 90.79), (51.4, 90.79) | 0.2 (v1.1) |
| USB-C locating pegs (NPTH Ø1.0) | (43.25, 87.89), (49.75, 87.89) | ≈ 0 to 0.2 |
| TS24CA locating pegs (NPTH Ø0.7) | (53.32, 44.15), (53.32, 45.85) | ≈ 0.2 |
| Mid-mount USB-C body of v0.2 | **removed (v1)** | — |
| Solder mask (whole back face) | everywhere | 0.04 (z −1.04 in the v4 STEP). Battery-to-PCB clearance 0.165 (was 0.20), accepted by the enclosure thread (0.3 foam underneath) |

**Rule (v1.3): nothing more may be added on the back face** (no part, label or protrusion), especially in the battery area y 20.5-70.5.

## 9. microSD card volume (v1.3)

The STEP contains the TF-018 holder only, not the card. Card inserted: 15 × 11 × 0.7 mm, sliding out of the holder toward +x (holder at (10.5, 38.5), turned 270°). It occupies about x 14.5-22.5, y 33-44, at z ≈ +0.5 to +1.3. That corridor holds no component. **Checked by the enclosure thread (commit bd29048): card in the assembly and the exploded view (item 17), 0 interferences against the v4 STEP.**
