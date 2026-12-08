# -*- coding: utf-8 -*-
"""
VéloGPS - boîtier IP67 (coque avant + coque arrière), assemblage et vérifications.

Lancer (couleurs STEP) :
  env -u DISPLAY -u WAYLAND_DISPLAY QT_QPA_PLATFORM=offscreen timeout 600 /usr/bin/freecad mech/velogps_case.py
Lancer (géométrie seule, rapide) :
  /usr/bin/freecadcmd -c "exec(open('mech/velogps_case.py').read())"

Repère boîtier (mm) : origine au centre du boîtier en XY, Z = 0 sur la face arrière
(hors fixation quart de tour), Z+ vers la vitre, Y+ vers le haut de l'appareil
(zone GNSS), X+ vers le flanc droit (bouton latéral), USB-C au bord bas (Y-).
Repère PCB (docs/pcb-interfaces.md) : origine coin haut-gauche face avant, x à droite,
y vers le bas.  x_case = x_pcb - 27.5 ; y_case = 46 - y_pcb.
"""
import os, sys, math, json

import FreeCAD as App
import Part
from FreeCAD import Vector as V

# =====================================================================
# PARAMÈTRES
# =====================================================================
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.getcwd(), "mech")
if not os.path.isdir(HERE):
    HERE = os.path.join(os.getcwd(), "mech")
DETAIL = int(os.environ.get("VELOGPS_DETAIL", "1"))   # 0 = blocs de base seulement
# STEP réel de la carte (repère : X = x_pcb, Y = -y_pcb, Z = 0 face arrière PCB) ; sinon blocs nominaux
PCB_STEP = os.path.normpath(os.path.join(HERE, "..", "boards", "velogps", "velogps.step"))
USE_PCB_STEP = int(os.environ.get("VELOGPS_PCB_STEP", "1")) and os.path.isfile(PCB_STEP)

# --- Boîtier global
CASE_W, CASE_H, CASE_R = 61.0, 100.0, 6.0   # au plan de joint
T_WALL = 1.7            # épaisseur de paroi nominale (1,6-1,8)
DRAFT = 1.0             # dépouille (°) sur les parois de démoulage
Z_SPLIT = 3.5           # plan de joint coque arrière / coque avant
Z_TOP = 17.2            # face avant (vitre affleurante)
T_FLOOR = 1.6           # fond de coque arrière
FILLET_TOP = 1.0        # congé arête avant
FILLET_BOT = 0.8        # congé arête arrière

# --- PCB (docs/pcb-interfaces.md v0.2)
PCB_W, PCB_H, PCB_R, PCB_T = 55.0, 92.0, 4.0, 1.0
PCB_OX, PCB_OY = -27.5, 46.0          # case = (x_p + PCB_OX, PCB_OY - y_p)
FOAM_T = 0.3                          # mousse batterie
BATT_T, BATT_W, BATT_L = 7.0, 40.0, 50.0   # 704050 (accepte 603450 6x34x50)
BATT_CY = 0.5                          # centre batterie (y_case) : reste dans y_pcb 20-83
BATT_GAP = 0.2                         # batterie -> dos PCB
# Cellule poche 704050 sans PCM : tête scellée côté bas (y-), languettes + petit circuit de soudure
BATT_HEAD_L, BATT_HEAD_T = 4.5, 3.6    # longueur / épaisseur de la tête scellée (dans les 50 mm)
BATT_EDGE_R = 1.2
BATT_PADS_X = {"rouge": 14.0, "noir": 8.0}   # pastilles BAT+ / BAT- sur le circuit de soudure (x_case)
WIRE_D = 0.8                           # AWG28 isolé
# J101 MX1.25 2P (v1.2) : broche 1 BAT+ (rouge) y_pcb 57.22, broche 2 BAT- (noir) y_pcb 55.98, pastilles x_pcb 50.05
J101_PINS_YPCB = {"rouge": 57.22, "noir": 55.98}
J101_BODY_PCB = (49.64, 54.89, 52.85, 60.35); J101_H = 3.61
PLUG_W, PLUG_L, PLUG_H = 5.0, 3.5, 2.8  # fiche MX1.25 2P (y, x, z), enfichée par +x
PLUG_OUT = 1.0                          # dépassement de la fiche hors du corps J101
WIRE_X_GAP = 28.65                      # x_case de la descente entre bord PCB (27.5) et paroi amincie (29.5)
WIRE_Z_RUN = 6.2
# Carte microSD insérée dans J501 TF-018 (interfaces v1.3 §9) : 15 (x) x 11 (y), contacts côté gauche, sort vers +x
SD_PCB = (7.5, 22.5, 33.0, 44.0)       # x0, x1, y0, y1 (PCB), carte engagée
SD_Z = (0.5, 1.3)                       # au-dessus de la face avant PCB (0.7 côté contacts, ~1.0 côté préhension)
J501_BODY_PCB = (6.6, 14.5, 32.6, 44.45)                        # hauteur du cheminement sous le PCB (au-dessus du plan de joint 3.5)
Z_BATT0 = T_FLOOR + FOAM_T
Z_PCB_BOT = Z_BATT0 + BATT_T + BATT_GAP     # 9.1
Z_PCB_TOP = Z_PCB_BOT + PCB_T               # 10.1

# --- Trous de fixation (PCB coords) - H1..H6
HOLES_PCB = [(3.0, 5.0), (52.0, 5.0), (3.0, 34.0), (52.0, 34.0), (3.0, 63.0), (52.0, 80.0)]
PCB_HOLE_D = 2.2
BOSS_F_D = 4.4          # bossage avant (taraudé par la vis)
PILOT_D = 1.7           # avant-trou vis auto-taraudeuse M2 pour PC (type PT/Delta PT)
PILOT_DEPTH = 4.6
TUBE_D = 4.6            # tube arrière (appui PCB)
TUBE_BASE_D = 6.0       # embase tube (lamage tête)
TUBE_BASE_H = 3.0
CLEAR_D = 2.3           # passage vis
CBORE_D, CBORE_DEPTH = 4.4, 2.4     # lamage tête M2 (dk 4.0) + joint sous tête
SCREW_HEAD_D, SCREW_HEAD_K, SCREW_L = 4.0, 1.6, 12.0
HEAD_RECESS = 0.2
UHO_ID, UHO_T = 2.0, 0.6            # joint torique sous tête 2x0.8 écrasé à 0.6

# --- Écran Sharp LS027B7DH01 (bloc)
DISP_W, DISP_H, DISP_T = 42.82, 62.8, 1.64
DISP_PCB_Y0 = 20.1                   # bord haut (y_pcb), x centré 6.1-48.9
DISP_GAP = 3.6                       # au-dessus du PCB
DISP_ACT_W, DISP_ACT_H = 35.3, 58.8  # zone active portrait
Z_DISP0 = Z_PCB_TOP + DISP_GAP       # 13.7

# --- Lentille / vitre tactile 1.5 + adhésif PSA 0.2
LENS_T, ADH_T = 1.5, 0.2
LENS_W = 57.0
LENS_TOP_Y, LENS_BOT_Y = 31.6, -38.8   # y_case
LENS_R = 3.0
LENS_CLR = 0.15                         # jeu poche/lentille
ADH_INSET, ADH_W, ADH_W_BOT = 0.2, 1.6, 1.2
Z_SKIN_BOT = Z_TOP - LENS_T - ADH_T     # 15.5 : fond de poche lentille = dessous peau avant
Z_PLATE_BOT = Z_SKIN_BOT - T_WALL       # 13.8 : plateau sous bord de lentille
KP_SKIN_RECESS = 0.2                    # logement du clavier dans la peau (peau 1.5 localement)
Z_KP = Z_SKIN_BOT + KP_SKIN_RECESS      # dessus de la collerette clavier
PLATE_MARGIN = 0.8                      # débord du plateau sous la peau (haut / côtés)
PLATE_MARGIN_BOT = 0.25                 # bas (clavier)
# Fenêtres non peintes (ALS, LED) : PCB (8.5,17.6) et (46.5,17.6)
WIN_PCB = [(8.5, 17.6, "ALS"), (46.5, 17.6, "LED")]
WIN_D = 1.5
LP_OD, LP_ID, LP_Z_ABOVE_PCB = 3.0, 1.6, 0.8   # caches lumière (tube)

# --- Nervures écran (y_case pour les côtés, x_case pour haut/bas) - cf. C1/C3/C4
RIB_LEN, RIB_IN, RIB_T = 3.0, 1.2, 0.8
RIBS_LEFT_Y = [19.0, 6.0, -16.0]       # y_pcb 27 / 40 / 62 (40 : hors sortie nappe écran, côté gauche)
RIBS_RIGHT_Y = [19.0, -4.3, -30.0]      # y_pcb 27 / 50.3 / 76 (50.3 : dégage J101, v1)
RIBS_TOP_X = [-19.5, 15.5]             # x_pcb 8 et 43, hors FPC (C3)
RIBS_BOT_X = [-2.5, 19.5]              # x_pcb 25 et 47 (C1 x>=20, C4 hors 34-45)
# Passages FPC dans le plateau (hypothèse : nappes sortent par le haut)
FPC_DISP_NOTCH = None   # plus d'encoche en haut : la nappe Sharp sort d'un grand côté (LD-28305A fig. 8-1)
# Nappe écran (LD-28305A) : sort du grand côté, centrée, 13.63 au-delà du verre, ~9.5 de large, pli 180° sous le panneau
DISP_FPC_SIDE = -1          # -1 = gauche (x-), +1 = droite ; gauche car J101 gêne à droite
DISP_FPC_W = 9.5
DISP_FPC_LEN = 13.63
DISP_FPC_T = 0.12
DISP_FPC_BEND_OUT = 1.2     # pli à 1.2 du bord du verre (0.8-6.0 admis), rayon intérieur >= 0.45
DISP_FPC_Z_BOND = 0.7       # collée sur le verre TFT (0.7 sous le verre CF)
DISP_AA_OFFSET = 1.78       # centre zone active décalé à l'opposé de la nappe (23.18 / 19.64)
DISP_FPC_NOTCH = (3.0, 11.6)   # entaille plateau : profondeur depuis la fenêtre, longueur (y)
# Nappe tactile (lentille sur mesure) : sort par le haut, descend par la fente vers J402
TOUCH_FPC_W, TOUCH_FPC_Y = 4.5, 28.3
J401_ENTRY_PCB = (11.2, 51.5)   # J401 HC-FPC-05-09-10RLTAG (v1.2) : centre (13.5, 51.5), h 1.0, entrée côté -x, courtyard x 11.26
J402_ENTRY_YPCB = 21.75
FPC_TOUCH_SLOT = (-16.5, -10.5, 27.0, 29.5)

# --- Patch GNSS (zone sans métal)
PATCH_PCB = (18.5, 36.5, 0.5, 18.5); PATCH_H = 4.55   # mesuré v1
GNSS_PCB = (38.0, 48.1, 4.0, 13.7); GNSS_HGT = 2.4
ESP_PCB = (0.5, 18.5, 66.3, 91.8); ESP_HGT = 3.1
BUZ_PCB = (39.5, 78.0); BUZ_S, BUZ_HGT = 8.5, 3.0
BCON_PCB = (51.265, 56.6); BCON_W, BCON_D, BCON_HGT = 5.25, 7.5, 3.61   # J101 MX1.25 2P coudé (v1)

# --- Joint torique périmétrique (presse-étoupe à languette)
OR_D = 1.0              # cordon
OR_SQUEEZE = 0.225      # 22,5 % (cible 20-25 %)
GROOVE_W = 1.3
GROOVE_DEPTH = 1.5
GROOVE_C_OFF = 1.3      # axe rainure depuis le bord extérieur
TONGUE_W = 0.8
OR_H = OR_D * (1 - OR_SQUEEZE)                     # 0.775
TONGUE_H = GROOVE_DEPTH - OR_H                     # 0.725
OR_W_COMP = OR_H + (math.pi * OR_D**2 / 4 - math.pi * OR_H**2 / 4) / OR_H   # largeur écrasée (stade)

# --- Fixation quart de tour compatible Garmin (cotes communautaires, à valider sur support réel)
#     Sources : kapycad.com « The Garmin quarter-turn mount » (relevés chadkirby / gazhay),
#     github.com/chadkirby/quarter-turn-mount (outer.scad : fût Ø24.9, pattes Ø28.6 x 1.5, bande 11).
GM_NECK_D = 24.9        # fût (passe dans l'ouverture Ø26-26.5 du support)
GM_TAB_OD = 28.6        # pattes, pointe à pointe (Ø28-28.6)
GM_TAB_CHORD = 11.0     # largeur des pattes (bande de 11 mm ≈ 45° d'arc)
GM_TAB_T = 1.6          # épaisseur des pattes (1.5-1.75)
GM_SLOT_H = 2.0         # hauteur sous pattes pour la lèvre du support (lèvre 1.25-2) : coupons 1.8/2.0/2.2
GM_TAB_DIR = 0.0        # pattes sur ±X = horizontales appareil verrouillé (comme Edge) ; 1/4 tour horaire vu de l'écran
GM_RAMP = 0.4           # chanfrein d'entrée sur les arêtes d'attaque
GM_CORE_D = 21.5        # évidement intérieur du fût (paroi 1.7)

# --- Évent ePTFE adhésif Ø6 + chicane
VENT_C = (12.0, -32.0)  # en face du buzzer (39.5,78) PCB
VENT_D, VENT_T = 6.0, 0.2
VENT_IN_D = 2.0         # trou Ø2 sous la zone active
VENT_OUT_D = 1.2        # sortie décalée (sous l'anneau adhésif)
VENT_OUT_R = 2.3

# --- USB-C IPX7 top-mount JUSHUO JS16T-TYPE-C477-DWH4-FSQ (v1, mesuré sur le STEP carte)
USB_PCB_X = 46.5
USB_Z_ABOVE_PCB = 2.38           # axe du nez, plan JS16T « 2.38 (CH) » (nez z 0.80..3.96)
USB_NOSE_W, USB_NOSE_H = 8.94, 3.16
USB_FACE_Y_PCB = 92.19           # épaulement derrière le nez de 1.20 (appui du joint)
USB_NOSE_Y_PCB = 93.39           # bout du nez
USB_BODY = (41.5, 51.5, 84.89, 92.19, 0.0, 4.49)   # x0,x1,y0,y1 (PCB), z0,z1 au-dessus face avant
USB_OR_W, USB_OR_T0, USB_OR_T = 1.35, 1.1, 0.55   # joint silicone 70 Sh DI 5.30 x Ø1.1, étiré ~29 % sur le nez, écrasé 1.1->0.55 (DS : 0.5-0.6) ; largeur écrasée ~1.35
USB_HOLE_CLR = 0.3
USB_POCKET_W, USB_POCKET_H, USB_POCKET_R = 12.6, 6.8, 2.0   # empreinte du surmoulage de fiche (spec USB-C 12.35 x 6.5 max)
USB_POCKET_RECESS = 0.31         # retrait du nez sous le fond d'empreinte
USB_PAD_MARGIN = 1.2
USB_CUT_PCB = None               # plus de découpe PCB (v1)

# --- Boutons façade (TS-1187A) + clavier silicone
FBTN_PCB = [(23.0, 88.0, "PAGE"), (38.0, 88.0, "START")]
FSW_S, FSW_H = 5.1, 1.55
FBTN_HOLE_W, FBTN_HOLE_H = 12.6, 5.2
FBTN_CY = -42.55        # centre des capuchons (y_case)
CAP_CLR = 0.3
CAP_PROUD, CAP_CROWN = 0.4, 0.6       # dépassement au bord + bombé
KP_FLANGE_T = 0.6
KP_WEB_T = 0.35
KP_RECESS_GROW = 0.2    # creux de membrane autour du capuchon
KP_BEAD_IN, KP_BEAD_OUT, KP_BEAD_H = 0.3, 0.7, 0.3   # lèvre d'étanchéité (offsets depuis trou)
KP_FLANGE_X = (-15.0, 27.0)
KP_FLANGE_Y = (-46.45, -39.3)
KP_USB_NOTCH = (14.2, -46.0)   # dégagement collerette+retenue au-dessus du joint USB-C (x >=, y <=)
KP_PLUNGER_D = 2.5
KP_PLUNGER_GAP = 0.2
RET_T = 0.3            # retenue inox 0.3 (passe au-dessus du corps USB-C, z 14.39)
STAKE_PINS = [(-13.6, -42.9), (25.6, -42.6)]
STAKE_D, STAKE_HEAD_D, STAKE_HEAD_T = 1.2, 2.4, 0.3

# --- Bouton latéral (TS24CA) + membrane silicone
SB_PCB_Y = 45.0
SB_Z_ABOVE_PCB = 0.86   # axe actionneur TS24CA mesuré (z 0.41..1.31)
SB_TIP_OUT = 0.5
SB_BODY = (3.5, 6.0, 3.5)            # x (profondeur), y, z
SB_ACT = 2.0
SB_HOLE_W, SB_HOLE_H = 8.0, 3.4
SB_FL_W, SB_FL_H, SB_FL_T = 12.0, 5.0, 1.0
SB_STEM_W, SB_STEM_H = 7.6, 3.0
SB_CAP_W, SB_CAP_H, SB_CAP_T = 10.0, 4.4, 1.1
SB_POCKET = (3.2, 2.4, 0.6)

# --- Passage câble batterie (connecteur sur bord droit)
CABLE_Y = (-13.0, -7.0)
CABLE_WALL_LEFT = 1.0

# Couleurs (r,g,b)
COL = {
    "coque_avant": (0.13, 0.13, 0.15), "coque_arriere": (0.20, 0.20, 0.22),
    "joint_torique": (0.80, 0.12, 0.10), "clavier_facade": (0.95, 0.45, 0.10),
    "membrane_laterale": (0.95, 0.45, 0.10), "retenue_clavier": (0.70, 0.70, 0.74),
    "lentille": (0.70, 0.85, 0.95), "lentille_serigraphie": (0.02, 0.02, 0.02),
    "adhesif_psa": (0.92, 0.92, 0.85), "ecran": (0.62, 0.66, 0.60),
    "pcb": (0.08, 0.42, 0.20), "batterie": (0.75, 0.76, 0.80), "mousse": (0.30, 0.30, 0.30),
    "event_eptfe": (0.97, 0.97, 0.97), "usb_c": (0.80, 0.80, 0.82), "joint_usb": (0.85, 0.85, 0.80),
    "vis": (0.55, 0.55, 0.58), "joint_sous_tete": (0.10, 0.10, 0.10),
    "comp": (0.25, 0.25, 0.28), "patch": (0.85, 0.80, 0.68), "nappe": (0.85, 0.55, 0.15),
    "carte_microsd": (0.10, 0.15, 0.35), "fil_rouge": (0.85, 0.08, 0.08), "fil_noir": (0.05, 0.05, 0.05), "fiche_batterie": (0.92, 0.90, 0.80),
    "batterie_circuit": (0.10, 0.45, 0.20), "batterie_languettes": (0.80, 0.80, 0.82),
}
DENS = {  # g/cm3
    "coque_avant": 1.20, "coque_arriere": 1.20, "retenue_clavier": 7.9,
    "joint_torique": 1.15, "joint_usb": 1.15, "clavier_facade": 1.15, "membrane_laterale": 1.15, "joint_sous_tete": 1.15,
    "lentille": 2.50, "nappe": 1.4, "fil_": 2.0, "carte_microsd": 1.6, "fiche_batterie": 1.3, "batterie_circuit": 1.85, "batterie_languettes": 8.9, "lentille_serigraphie": 2.50, "adhesif_psa": 1.0, "ecran": 2.2,
    "pcb": 1.85, "mousse": 0.15, "event_eptfe": 1.0, "usb_c": 3.0, "vis": 7.85,
}
BATT_MASS = 29.0   # 704050 typ.

TAN = math.tan(math.radians(DRAFT))
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s)

def P(xp, yp):
    return (xp + PCB_OX, PCB_OY - yp)

# =====================================================================
# OUTILS GÉOMÉTRIE
# =====================================================================
def rr_wire(cx, cy, w, h, r, z=0.0):
    hw, hh = w / 2.0, h / 2.0
    r = max(0.0, min(r, hw, hh))
    if r < 1e-6:
        pts = [V(cx+hw, cy-hh, z), V(cx+hw, cy+hh, z), V(cx-hw, cy+hh, z), V(cx-hw, cy-hh, z)]
        return Part.makePolygon(pts + [pts[0]])
    e = []; k = math.sqrt(0.5) * r
    def L(a, b):
        if (a - b).Length > 1e-7: e.append(Part.LineSegment(a, b).toShape())
    def A(c, a, m, b): e.append(Part.Arc(a, m, b).toShape())
    x0, x1, y0, y1 = cx-hw, cx+hw, cy-hh, cy+hh
    L(V(x1, y0+r, z), V(x1, y1-r, z))
    A(None, V(x1, y1-r, z), V(x1-r+k, y1-r+k, z), V(x1-r, y1, z))
    L(V(x1-r, y1, z), V(x0+r, y1, z))
    A(None, V(x0+r, y1, z), V(x0+r-k, y1-r+k, z), V(x0, y1-r, z))
    L(V(x0, y1-r, z), V(x0, y0+r, z))
    A(None, V(x0, y0+r, z), V(x0+r-k, y0+r-k, z), V(x0+r, y0, z))
    L(V(x0+r, y0, z), V(x1-r, y0, z))
    A(None, V(x1-r, y0, z), V(x1-r+k, y0+r-k, z), V(x1, y0+r, z))
    return Part.Wire(e)

def rr_prism(cx, cy, w, h, r, z0, z1):
    return Part.Face(rr_wire(cx, cy, w, h, r, z0)).extrude(V(0, 0, z1 - z0))

def rr_draft(cx, cy, w, h, r, zref, zend):
    """Prisme arrondi en dépouille : taille nominale à zref, rétréci vers zend."""
    d = abs(zend - zref) * TAN
    w0 = rr_wire(cx, cy, w, h, r, zref)
    w1 = rr_wire(cx, cy, w - 2*d, h - 2*d, max(r - d, 0.1), zend)
    return Part.makeLoft([w0, w1], True, True)

def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0))

def cyl(x, y, d, z0, z1):
    return Part.makeCylinder(d/2.0, z1-z0, V(x, y, z0))

def ring_rr(cx, cy, w, h, r, off_out, off_in, z0, z1):
    o = rr_prism(cx, cy, w - 2*off_out, h - 2*off_out, max(r - off_out, 0.1), z0, z1)
    i = rr_prism(cx, cy, w - 2*off_in, h - 2*off_in, max(r - off_in, 0.1), z0 - 0.01, z1 + 0.01)
    return o.cut(i)

def along_x(shape_xy, x0, cy, cz):
    """Prisme construit en XY (extrudé en Z) -> axe le long de X : (x,y,z)->(z+x0, x+cy, y+cz)."""
    m = App.Matrix(0, 0, 1, x0, 1, 0, 0, cy, 0, 1, 0, cz, 0, 0, 0, 1)
    s = shape_xy.copy(); s.transformShape(m); return s

def along_y(shape_xy, cx, y0, cz):
    """(x,y,z)->(x+cx, z+y0, y+cz) : extrusion Z devient +Y."""
    m = App.Matrix(1, 0, 0, cx, 0, 0, 1, y0, 0, 1, 0, cz, 0, 0, 0, 1)
    s = shape_xy.copy(); s.transformShape(m); return s

def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    r = shapes[0]
    if len(shapes) > 1:
        r = r.fuse(shapes[1:])
    try:
        r = r.removeSplitter()
    except Exception:
        pass
    return r

def solidify(s):
    if s.ShapeType == "Compound" and len(s.Solids) == 1:
        return s.Solids[0]
    return s

def try_fillet(shape, r, pred, name):
    edges = [e for e in shape.Edges if pred(e)]
    if not edges:
        return shape
    try:
        f = shape.makeFillet(r, edges)
        if f.isValid():
            return f
    except Exception as ex:
        log("  congé %s ignoré : %s" % (name, ex))
    return shape

def zeq(e, z, tol=1e-4):
    bb = e.BoundBox
    return abs(bb.ZMin - z) < tol and abs(bb.ZMax - z) < tol

# =====================================================================
# DÉRIVÉS
# =====================================================================
DISP_CX = 0.0
DISP_CY = PCB_OY - (DISP_PCB_Y0 + DISP_H / 2.0)      # -5.5
LENS_CY = (LENS_TOP_Y + LENS_BOT_Y) / 2.0
LENS_H = LENS_TOP_Y - LENS_BOT_Y
Z_LENS0 = Z_SKIN_BOT + ADH_T
HOLES = [P(x, y) for (x, y) in HOLES_PCB]
d_front = (Z_TOP - Z_SPLIT) * TAN

def inner_x_at(z):   # face intérieure paroi latérale coque avant à la hauteur z
    return CASE_W/2 - T_WALL - (z - Z_SPLIT) * TAN
def inner_y_at(z):
    return CASE_H/2 - T_WALL - (z - Z_SPLIT) * TAN
def outer_x_at(z):
    return CASE_W/2 - (z - Z_SPLIT) * TAN
def outer_y_at(z):
    return CASE_H/2 - (z - Z_SPLIT) * TAN

# =====================================================================
# COQUE AVANT
# =====================================================================
def build_front():
    post = []   # ajouts après enlèvements (picots dans le logement clavier)
    outer = rr_draft(0, 0, CASE_W, CASE_H, CASE_R, Z_SPLIT, Z_TOP)
    if DETAIL:
        outer = try_fillet(outer, FILLET_TOP, lambda e: zeq(e, Z_TOP), "avant")
    wi, hi, ri = CASE_W - 2*T_WALL, CASE_H - 2*T_WALL, CASE_R - T_WALL
    cav = rr_draft(0, 0, wi, hi, ri, Z_SPLIT, Z_SKIN_BOT)
    cav = cav.fuse(rr_prism(0, 0, wi, hi, ri, Z_SPLIT - 1.0, Z_SPLIT + 0.001))
    shell = outer.cut(cav)
    # poche lentille
    pw, ph, pr = LENS_W + 2*LENS_CLR, LENS_H + 2*LENS_CLR, LENS_R + LENS_CLR
    pocket = rr_prism(0, LENS_CY, pw, ph, pr, Z_SKIN_BOT, Z_TOP + 1)
    # plateau sous bord de lentille (avec débord sous la peau pour liaison)
    py0 = LENS_BOT_Y - LENS_CLR - PLATE_MARGIN_BOT
    py1 = LENS_TOP_Y + LENS_CLR + PLATE_MARGIN
    pxw = pw + 2*PLATE_MARGIN
    plate = rr_prism(0, (py0+py1)/2, pxw, py1-py0, pr, Z_PLATE_BOT, Z_SKIN_BOT + 0.001)
    plate = plate.common(rr_draft(0, 0, wi + 0.4, hi + 0.4, ri, Z_SPLIT, Z_SKIN_BOT + 0.01))  # rester dans la paroi
    parts = [shell, plate]
    # portée du joint USB-C (paroi décalée vers l'intérieur, épaisseur constante)
    ux, _ = P(USB_PCB_X, 0); uz = Z_PCB_TOP + USB_Z_ABOVE_PCB
    _, y_face = P(0, USB_FACE_Y_PCB)
    pw = USB_POCKET_W + 2*USB_PAD_MARGIN
    parts.append(box(ux - pw/2, ux + pw/2, -inner_y_at(Z_SPLIT) - 0.3, y_face - USB_OR_T,
                     uz - USB_POCKET_H/2 - USB_PAD_MARGIN, Z_SKIN_BOT + 0.01))
    # tongue (languette) sous la paroi
    tongue = ring_rr(0, 0, CASE_W, CASE_H, CASE_R, GROOVE_C_OFF - TONGUE_W/2, GROOVE_C_OFF + TONGUE_W/2,
                     Z_SPLIT - TONGUE_H, Z_SPLIT + 0.01)
    parts.append(tongue)
    # bossages avant
    for (x, y) in HOLES:
        parts.append(cyl(x, y, BOSS_F_D, Z_PCB_TOP, Z_SKIN_BOT + 0.01))
    if DETAIL:
        # nervures écran
        hx, y_top, y_bot = DISP_W/2, DISP_CY + DISP_H/2, DISP_CY - DISP_H/2
        wx = hx + 0.15
        z_r0 = Z_DISP0 - RIB_T
        for sx, ys in ((-1, RIBS_LEFT_Y), (1, RIBS_RIGHT_Y)):
            for y in ys:
                a, b = sorted([sx*(hx - RIB_IN), sx*wx]); c, d = sorted([sx*wx, sx*(wx + 1.0)])
                parts.append(box(a, b, y - RIB_LEN/2, y + RIB_LEN/2, z_r0, Z_DISP0))
                parts.append(box(c, d, y - RIB_LEN/2, y + RIB_LEN/2, z_r0, Z_PLATE_BOT + 0.01))
        for sy, xs, ye in ((1, RIBS_TOP_X, y_top), (-1, RIBS_BOT_X, y_bot)):
            for x in xs:
                a, b = sorted([ye - sy*RIB_IN, ye + sy*0.15]); c, d = sorted([ye + sy*0.15, ye + sy*1.15])
                parts.append(box(x - RIB_LEN/2, x + RIB_LEN/2, a, b, z_r0, Z_DISP0))
                parts.append(box(x - RIB_LEN/2, x + RIB_LEN/2, c, d, z_r0, Z_PLATE_BOT + 0.01))
        # caches lumière ALS / LED
        for (xp, yp, _) in WIN_PCB:
            x, y = P(xp, yp)
            parts.append(cyl(x, y, LP_OD, Z_PCB_TOP + LP_Z_ABOVE_PCB, Z_PLATE_BOT + 0.01))
        # nervures de maintien membrane latérale (L)
        sy0 = PCB_OY - SB_PCB_Y
        z0, z1 = Z_PCB_TOP + 0.2, Z_PCB_TOP + SB_Z_ABOVE_PCB + SB_FL_H/2
        xf_in = CASE_W/2 - T_WALL - SB_FL_T - 0.2 + 0.0      # face intérieure membrane
        xf_in = inner_x_at(z1) - 0.0 - SB_FL_T
        for s in (-1, 1):
            ya, yb = sorted([sy0 + s*(SB_FL_W/2 + 0.2), sy0 + s*(SB_FL_W/2 + 1.2)])
            parts.append(box(xf_in - 0.6, inner_x_at(z0) + 0.3, ya, yb, z0, z1))
            ya, yb = sorted([sy0 + s*(SB_FL_W/2 - 1.0), sy0 + s*(SB_FL_W/2 + 0.2)])
            parts.append(box(xf_in - 0.6, xf_in, ya, yb, z0, z1))
        # picots de rivetage clavier + têtes (état rivé)
        for (x, y) in STAKE_PINS:
            post.append(cyl(x, y, STAKE_D, Z_KP - KP_FLANGE_T - RET_T - 0.01, Z_KP + 0.01))
            post.append(cyl(x, y, STAKE_HEAD_D, Z_KP - KP_FLANGE_T - RET_T - STAKE_HEAD_T,
                             Z_KP - KP_FLANGE_T - RET_T))
    body = fuse(parts)
    cuts = [pocket]
    # fenêtre écran
    cuts.append(rr_prism(DISP_CX, DISP_CY, DISP_W + 0.3, DISP_H + 0.3, 0.5, Z_PLATE_BOT - 1, Z_SKIN_BOT + 0.01))
    # avant-trous vis
    for (x, y) in HOLES:
        cuts.append(cyl(x, y, PILOT_D, Z_PCB_TOP - 1, Z_PCB_TOP + PILOT_DEPTH))
    # trous boutons façade
    for (xp, yp, _) in FBTN_PCB:
        x, _y = P(xp, yp)
        cuts.append(rr_prism(x, FBTN_CY, FBTN_HOLE_W, FBTN_HOLE_H, FBTN_HOLE_H/2 - 0.001, Z_SKIN_BOT - 1, Z_TOP + 2))
    # USB-C
    ux, _ = P(USB_PCB_X, 0)
    uz = Z_PCB_TOP + USB_Z_ABOVE_PCB
    _, y_nose = P(0, USB_NOSE_Y_PCB)
    hw, hh = USB_NOSE_W + 2*USB_HOLE_CLR, USB_NOSE_H + 2*USB_HOLE_CLR
    cuts.append(along_y(rr_prism(0, 0, hw, hh, hh/2 - 0.001, 0, 8), ux, -CASE_H/2 - 2, uz))
    y_floor = y_nose - USB_POCKET_RECESS
    cuts.append(along_y(rr_prism(0, 0, USB_POCKET_W, USB_POCKET_H, USB_POCKET_R, 0, y_floor + CASE_H/2 + 2),
                        ux, -CASE_H/2 - 2, uz))
    # dégagement du plateau au-dessus de l'arrière du corps USB-C
    _, yb0 = P(0, USB_BODY[2])
    cuts.append(box(ux - 5.3, ux + 5.3, yb0 - 0.6, yb0 + 0.4, Z_PLATE_BOT - 0.1, Z_PCB_TOP + USB_BODY[5] + 0.2))
    # trou bouton latéral
    sy0 = PCB_OY - SB_PCB_Y; sz0 = Z_PCB_TOP + SB_Z_ABOVE_PCB
    cuts.append(along_x(rr_prism(0, 0, SB_HOLE_W, SB_HOLE_H, SB_HOLE_H/2 - 0.001, 0, 6), CASE_W/2 - 4, sy0, sz0))
    if DETAIL:
        # trous ALS/LED dans le plateau
        for (xp, yp, _) in WIN_PCB:
            x, y = P(xp, yp)
            cuts.append(cyl(x, y, LP_ID, Z_PCB_TOP, Z_SKIN_BOT + 0.1))
        # dégagement patch GNSS sous le plateau
        x0, y0 = P(PATCH_PCB[0], PATCH_PCB[3]); x1, y1 = P(PATCH_PCB[1], PATCH_PCB[2])
        cuts.append(box(x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, Z_PLATE_BOT - 0.1, Z_PCB_TOP + PATCH_H + 0.3))
        # dégagement du plateau au-dessus du connecteur batterie J101 (h 3.61)
        cx, cy = BCON_PCB
        (xa, ya), (xb, yb) = P(cx - BCON_W/2, cy - BCON_D/2), P(cx + BCON_W/2, cy + BCON_D/2)
        cuts.append(box(xa - 0.3, xb + 0.3, yb - 0.3, ya + 0.3, Z_PLATE_BOT - 0.1, Z_PCB_TOP + BCON_HGT + 0.3))
        # passages FPC
        if FPC_DISP_NOTCH:
            a = FPC_DISP_NOTCH; cuts.append(box(a[0], a[1], a[2], a[3], Z_PLATE_BOT - 0.1, Z_SKIN_BOT + 0.1))
        # entaille de sortie de la nappe écran (grand côté)
        xe = DISP_CX + DISP_FPC_SIDE * (DISP_W/2 + 0.15)
        xa, xb = sorted([xe, xe + DISP_FPC_SIDE * DISP_FPC_NOTCH[0]])
        cuts.append(box(xa - 0.01, xb, DISP_CY - DISP_FPC_NOTCH[1]/2, DISP_CY + DISP_FPC_NOTCH[1]/2, Z_PLATE_BOT - 0.1, Z_SKIN_BOT - 0.0))
        a = FPC_TOUCH_SLOT; cuts.append(box(a[0], a[1], a[2], a[3], Z_PLATE_BOT - 0.1, Z_SKIN_BOT + 0.1))
        # logement de la collerette clavier dans la peau
        x0k, x1k = KP_FLANGE_X; y0k, y1k = KP_FLANGE_Y
        cuts.append(rr_prism((x0k+x1k)/2, (y0k+y1k)/2, x1k-x0k + 0.2, y1k-y0k + 0.2, 1.6, Z_SKIN_BOT - 0.01, Z_KP))
        # rainures de lèvre clavier dans la peau
        for (xp, yp, _) in FBTN_PCB:
            x, _y = P(xp, yp)
            cuts.append(ring_rr(x, FBTN_CY, FBTN_HOLE_W + 2*KP_BEAD_OUT, FBTN_HOLE_H + 2*KP_BEAD_OUT,
                                FBTN_HOLE_H/2 + KP_BEAD_OUT, 0, KP_BEAD_OUT - KP_BEAD_IN,
                                Z_KP - 0.01, Z_KP + KP_BEAD_H))
        # passage câble batterie dans la paroi droite
        cuts.append(box(inner_x_at(Z_SPLIT) - 0.5, CASE_W/2 - CABLE_WALL_LEFT, CABLE_Y[0], CABLE_Y[1],
                        Z_SPLIT + 0.5, Z_PCB_TOP + 3.0))
    body = body.cut(cuts)
    if post:
        body = fuse([body] + post)
    return solidify(body.removeSplitter())

# =====================================================================
# COQUE ARRIÈRE
# =====================================================================
def garmin_tabs(gz1, slot_h=None):
    """Deux pattes : disque Ø GM_TAB_OD ∩ bande de largeur GM_TAB_CHORD, hors du fût, sur ±X."""
    disc = Part.makeCylinder(GM_TAB_OD/2, GM_TAB_T, V(0, 0, gz1))
    band = box(-GM_TAB_OD, GM_TAB_OD, -GM_TAB_CHORD/2, GM_TAB_CHORD/2, gz1 - 1, gz1 + GM_TAB_T + 1)
    tabs = disc.common(band).cut(Part.makeCylinder(GM_NECK_D/2 - 0.05, GM_TAB_T + 2, V(0, 0, gz1 - 1)))
    tabs.rotate(V(0, 0, 0), V(0, 0, 1), GM_TAB_DIR)
    zt = gz1 + GM_TAB_T
    try:   # chanfrein des arêtes d'attaque (bords de bande, face côté coque)
        edges = [e for e in tabs.Edges if zeq(e, zt) and isinstance(e.Curve, Part.Line)]
        if edges:
            tabs = tabs.makeChamfer(GM_RAMP, edges)
    except Exception as ex:
        log("  rampe Garmin ignorée :", ex)
    return tabs

def build_back():
    outer = rr_draft(0, 0, CASE_W, CASE_H, CASE_R, Z_SPLIT, 0.0)
    if DETAIL:
        outer = try_fillet(outer, FILLET_BOT, lambda e: zeq(e, 0.0), "arrière")
    inner_off = GROOVE_C_OFF + GROOVE_W/2 + 0.8          # lèvre intérieure 0.8
    pw, ph, pr = CASE_W - 2*inner_off, CASE_H - 2*inner_off, CASE_R - inner_off
    pocket = rr_draft(0, 0, pw, ph, pr, Z_SPLIT, T_FLOOR).fuse(rr_prism(0, 0, pw, ph, pr, Z_SPLIT - 0.001, Z_SPLIT + 1))
    groove = ring_rr(0, 0, CASE_W, CASE_H, CASE_R, GROOVE_C_OFF - GROOVE_W/2, GROOVE_C_OFF + GROOVE_W/2,
                     Z_SPLIT - GROOVE_DEPTH, Z_SPLIT + 1)
    body = outer.cut([pocket, groove])
    add = []
    # tubes vis
    for (x, y) in HOLES:
        add.append(cyl(x, y, TUBE_BASE_D, 0.0, TUBE_BASE_H))
        add.append(cyl(x, y, TUBE_D, T_FLOOR - 0.01, Z_PCB_BOT))
    # fixation quart de tour
    gz1 = -(GM_SLOT_H + GM_TAB_T)
    add.append(cyl(0, 0, GM_NECK_D, gz1, 0.3))
    if DETAIL:
        add.append(garmin_tabs(gz1))
        # nervures batterie (équerres aux coins)
        bx, by = BATT_W/2 + 0.3, BATT_L/2 + 0.3
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, x1 = sorted([sx*bx, sx*(bx + 1.0)]); y0, y1 = sorted([BATT_CY + sy*(by - 4), BATT_CY + sy*(by + 1.0)])
                add.append(box(x0, x1, y0, y1, T_FLOOR - 0.01, Z_SPLIT))
                x0, x1 = sorted([sx*(bx - 4), sx*(bx + 1.0)]); y0, y1 = sorted([BATT_CY + sy*by, BATT_CY + sy*(by + 1.0)])
                add.append(box(x0, x1, y0, y1, T_FLOOR - 0.01, Z_SPLIT))
    body = fuse([body] + add)
    cuts = []
    for (x, y) in HOLES:
        cuts.append(cyl(x, y, CLEAR_D, -1, Z_PCB_BOT + 1))
        cuts.append(cyl(x, y, CBORE_D, -1, CBORE_DEPTH))
    cuts.append(cyl(0, 0, GM_CORE_D, gz1 + T_FLOOR, T_FLOOR + 1))
    if DETAIL:
        vx, vy = VENT_C
        cuts.append(cyl(vx, vy, VENT_D + 0.4, T_FLOOR - VENT_T, T_FLOOR + 1))           # logement évent
        cuts.append(cyl(vx, vy, VENT_IN_D, 0.9, T_FLOOR))                              # Ø2 sous la zone active
        ox, oy = vx, vy - VENT_OUT_R
        cuts.append(box(vx - 0.4, vx + 0.4, oy, vy, 0.9, T_FLOOR))                    # canal (chicane)
        cuts.append(cyl(ox, oy, 0.8, 0.9, T_FLOOR))
        cuts.append(cyl(ox, oy, VENT_OUT_D, -1, 0.95))                                # sortie décalée
    body = body.cut(cuts)
    return solidify(body.removeSplitter())

# =====================================================================
# AUTRES PIÈCES
# =====================================================================
def build_oring():
    r = ring_rr(0, 0, CASE_W, CASE_H, CASE_R, GROOVE_C_OFF - OR_W_COMP/2, GROOVE_C_OFF + OR_W_COMP/2,
                Z_SPLIT - GROOVE_DEPTH, Z_SPLIT - GROOVE_DEPTH + OR_H)
    zb, zt = Z_SPLIT - GROOVE_DEPTH, Z_SPLIT - GROOVE_DEPTH + OR_H
    r2 = try_fillet(r, OR_H/2 - 0.01, lambda e: zeq(e, zb) or zeq(e, zt), "joint")
    return r2

def build_keypad():
    parts = []
    x0, x1 = KP_FLANGE_X; y0, y1 = KP_FLANGE_Y
    fl = rr_prism((x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0, 1.5, Z_KP - KP_FLANGE_T, Z_KP)
    cuts = []
    z_top_edge = Z_TOP + CAP_PROUD
    crown = z_top_edge + CAP_CROWN
    for (xp, yp, name) in FBTN_PCB:
        x, ysw = P(xp, yp)
        cw, ch = FBTN_HOLE_W - 2*CAP_CLR, FBTN_HOLE_H - 2*CAP_CLR
        # creux de membrane (dessous)
        rw, rh = FBTN_HOLE_W + 2*KP_RECESS_GROW, FBTN_HOLE_H + 2*KP_RECESS_GROW
        cuts.append(rr_prism(x, FBTN_CY, rw, rh, rh/2 - 0.001, Z_KP - KP_FLANGE_T - 0.1, Z_KP - KP_WEB_T))
        # lèvre
        parts.append(ring_rr(x, FBTN_CY, FBTN_HOLE_W + 2*KP_BEAD_OUT, FBTN_HOLE_H + 2*KP_BEAD_OUT,
                             FBTN_HOLE_H/2 + KP_BEAD_OUT, 0, KP_BEAD_OUT - KP_BEAD_IN,
                             Z_KP - 0.01, Z_KP + KP_BEAD_H))
        # capuchon bombé
        s = cw/2.0
        R = (s*s + CAP_CROWN**2) / (2*CAP_CROWN)
        cap = rr_prism(x, FBTN_CY, cw, ch, ch/2 - 0.001, Z_KP - 0.01, crown + 0.5)
        sph = Part.makeSphere(R, V(x, FBTN_CY, crown - R))
        cap = cap.common(sph)
        if DETAIL:
            # pictogrammes en relief 0.3
            if name == "PAGE":
                pts = [(1.0, 1.4), (-1.2, 0), (1.0, -1.4), (1.0, -0.8), (-0.2, 0), (1.0, 0.8)]
                pics = [Part.Face(Part.makePolygon([V(x+a, FBTN_CY+b, crown - 1.5) for a, b in pts] +
                                                   [V(x+pts[0][0], FBTN_CY+pts[0][1], crown - 1.5)]))]
            else:
                tri = [(-2.6, 1.3), (-2.6, -1.3), (-0.4, 0)]
                pics = [Part.Face(Part.makePolygon([V(x+a, FBTN_CY+b, crown - 1.5) for a, b in tri] +
                                                   [V(x+tri[0][0], FBTN_CY+tri[0][1], crown - 1.5)]))]
                for bx in (0.6, 1.8):
                    pics.append(Part.Face(rr_wire(x + bx + 0.3, FBTN_CY, 0.6, 2.6, 0, crown - 1.5)))
            for f in pics:
                pr = f.extrude(V(0, 0, 3)).common(Part.makeSphere(R + 0.3, V(x, FBTN_CY, crown - R)))
                cap = cap.fuse(pr)
        parts.append(cap)
        # poussoir
        parts.append(cyl(x, ysw, KP_PLUNGER_D, Z_PCB_TOP + FSW_H + KP_PLUNGER_GAP, Z_KP - KP_WEB_T + 0.01))
    for (x, y) in STAKE_PINS:
        cuts.append(cyl(x, y, STAKE_D, Z_KP - 2, Z_KP + 0.1))
    cuts.append(box(KP_USB_NOTCH[0], 40, -60, KP_USB_NOTCH[1], 0, 30))
    fl = fl.cut(cuts)
    return solidify(fuse([fl] + parts))

def build_retainer():
    x0, x1 = KP_FLANGE_X; y0, y1 = KP_FLANGE_Y
    zt = Z_KP - KP_FLANGE_T
    r = rr_prism((x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0, 1.5, zt - RET_T, zt)
    cuts = []
    for (xp, yp, _) in FBTN_PCB:
        x, _y = P(xp, yp)
        w, h = FBTN_HOLE_W + 2*KP_RECESS_GROW + 0.4, FBTN_HOLE_H + 2*KP_RECESS_GROW + 0.4
        cuts.append(rr_prism(x, FBTN_CY, w, h, h/2 - 0.001, zt - 2, zt + 1))
    for (x, y) in STAKE_PINS:
        cuts.append(cyl(x, y, STAKE_D, zt - 2, zt + 1))
    cuts.append(box(KP_USB_NOTCH[0], 40, -60, KP_USB_NOTCH[1], 0, 30))
    return solidify(r.cut(cuts))

def build_side_membrane():
    sy0 = PCB_OY - SB_PCB_Y; sz0 = Z_PCB_TOP + SB_Z_ABOVE_PCB
    z_hi = sz0 + SB_FL_H/2
    x_out_fl = inner_x_at(z_hi) - 0.0            # face extérieure de la collerette contre la paroi
    x_in_fl = x_out_fl - SB_FL_T
    fl = along_x(rr_prism(0, 0, SB_FL_W, SB_FL_H, 1.0, 0, SB_FL_T), x_in_fl, sy0, sz0)
    pk = along_x(rr_prism(0, 0, SB_POCKET[0], SB_POCKET[1], 0.4, 0, SB_POCKET[2]), x_in_fl - 0.01, sy0, sz0)
    fl = fl.cut(pk)
    x_wall_out = outer_x_at(sz0 - SB_CAP_H/2) + 0.03
    stem = along_x(rr_prism(0, 0, SB_STEM_W, SB_STEM_H, SB_STEM_H/2 - 0.001, 0, x_wall_out - x_out_fl + 0.01),
                   x_out_fl - 0.005, sy0, sz0)
    cap = along_x(rr_prism(0, 0, SB_CAP_W, SB_CAP_H, SB_CAP_H/2 - 0.001, 0, SB_CAP_T), x_wall_out, sy0, sz0)
    if DETAIL:
        xe = x_wall_out + SB_CAP_T
        cap = try_fillet(cap, 0.6, lambda e: abs(e.BoundBox.XMin - xe) < 1e-4 and abs(e.BoundBox.XMax - xe) < 1e-4, "bouton latéral")
    return solidify(fuse([fl, stem, cap]))

def build_disp_fpc():
    """Nappe écran pliée à 180° sous le panneau, jusqu'à l'entrée de J401 (approximation par segments)."""
    s = DISP_FPC_SIDE; t = DISP_FPC_T
    xe = DISP_CX + s * DISP_W/2
    y0, y1 = DISP_CY - DISP_FPC_W/2, DISP_CY + DISP_FPC_W/2
    zb = Z_DISP0 + DISP_FPC_Z_BOND
    xo = xe + s * DISP_FPC_BEND_OUT          # extérieur du pli
    z_under = Z_DISP0 - 0.25 - t             # retour sous le panneau
    segs = []
    a, b = sorted([xe + s * 0.001, xo]); segs.append(box(a, b, y0, y1, zb, zb + t))         # sortie (collage sur le gradin TFT, non modélisé dans le bloc écran)
    a, b = sorted([xo, xo + s * t]); segs.append(box(a, b, y0, y1, z_under, zb + t))        # pli (rayon ~0.45-1)
    xr = xe - s * 2.0
    a, b = sorted([xo, xr]); segs.append(box(a, b, y0, y1, z_under, z_under + t))           # retour sous le verre
    # descente vers le connecteur
    xc, _y = P(*J401_ENTRY_PCB)
    zc = Z_PCB_TOP + 0.45          # fente du connecteur (h 1.0)
    L = abs(xc - xr); dz = z_under - zc
    ang = math.degrees(math.atan2(dz, L))
    seg = box(0, math.hypot(L, dz), y0 + 1.5, y1 - 1.5, 0, t)
    seg.rotate(V(0, 0, 0), V(0, 1, 0), ang if s < 0 else -ang)
    seg.translate(V(xr, 0, z_under) if s < 0 else V(xr, 0, z_under))
    if s > 0:
        seg = seg.mirror(V(xr, 0, 0), V(1, 0, 0))
    segs.append(seg)
    return solidify(fuse(segs))

def build_touch_fpc():
    """Queue de la nappe tactile : sous la lentille, par la fente du plateau, jusqu'à l'entrée de J402."""
    a = FPC_TOUCH_SLOT
    x0, x1 = (a[0] + a[1])/2 - TOUCH_FPC_W/2, (a[0] + a[1])/2 + TOUCH_FPC_W/2
    y = TOUCH_FPC_Y; t = DISP_FPC_T
    _, ye = P(0, J402_ENTRY_YPCB)
    zc = Z_PCB_TOP + 1.3
    v = box(x0, x1, y, y + t, zc, Z_LENS0)
    h = box(x0, x1, ye + 0.2, y + t, zc, zc + t)
    return solidify(fuse([v, h]))

def build_lens():
    lens = rr_prism(0, LENS_CY, LENS_W, LENS_H, LENS_R, Z_LENS0, Z_TOP)
    clear = [rr_prism(DISP_CX - DISP_FPC_SIDE * DISP_AA_OFFSET, DISP_CY, DISP_ACT_W + 0.6, DISP_ACT_H + 0.6, 0.3, Z_LENS0 - 0.1, Z_TOP + 0.1)]
    for (xp, yp, _) in WIN_PCB:
        x, y = P(xp, yp); clear.append(cyl(x, y, WIN_D, Z_LENS0 - 0.1, Z_TOP + 0.1))
    clr = fuse(clear)
    return solidify(lens.common(clr)), solidify(lens.cut(clr))

def build_adhesive():
    o = rr_prism(0, LENS_CY, LENS_W - 2*ADH_INSET, LENS_H - 2*ADH_INSET, LENS_R - ADH_INSET, Z_SKIN_BOT, Z_LENS0)
    ix0 = -(LENS_W/2 - ADH_INSET - ADH_W); iy1 = LENS_TOP_Y - ADH_INSET - ADH_W; iy0 = LENS_BOT_Y + ADH_INSET + ADH_W_BOT
    i = rr_prism(0, (iy0+iy1)/2, -2*ix0, iy1-iy0, max(LENS_R - ADH_INSET - ADH_W, 0.5), Z_SKIN_BOT - 0.1, Z_LENS0 + 0.1)
    return solidify(o.cut(i))

def build_pcb():
    cx, cy = PCB_OX + PCB_W/2, PCB_OY - PCB_H/2
    b = rr_prism(cx, cy, PCB_W, PCB_H, PCB_R, Z_PCB_BOT, Z_PCB_TOP)
    cuts = [cyl(x, y, PCB_HOLE_D, Z_PCB_BOT - 1, Z_PCB_TOP + 1) for (x, y) in HOLES]
    if USB_CUT_PCB:
        x0, y1 = P(USB_CUT_PCB[0], USB_CUT_PCB[2]); x1, y0 = P(USB_CUT_PCB[1], USB_CUT_PCB[3])
        cuts.append(box(x0, x1, y0 - 1, y1, Z_PCB_BOT - 1, Z_PCB_TOP + 1))
    return solidify(b.cut(cuts))

def blk_pcb(x0p, x1p, y0p, y1p, h, z0=None):
    (a, d), (b, c) = P(x0p, y0p), P(x1p, y1p)
    z0 = Z_PCB_TOP if z0 is None else z0
    return box(min(a, b), max(a, b), min(c, d), max(c, d), z0, z0 + h)

def build_components():
    comps = {}
    comps["patch_gnss"] = blk_pcb(*PATCH_PCB, PATCH_H)
    comps["module_gnss"] = blk_pcb(*GNSS_PCB, GNSS_HGT)
    comps["module_esp32"] = blk_pcb(*ESP_PCB, ESP_HGT)
    bx, by = BUZ_PCB
    comps["buzzer"] = blk_pcb(bx - BUZ_S/2, bx + BUZ_S/2, by - BUZ_S/2, by + BUZ_S/2, BUZ_HGT)
    cx, cy = BCON_PCB
    comps["conn_batterie"] = blk_pcb(cx - BCON_W/2, cx + BCON_W/2, cy - BCON_D/2, cy + BCON_D/2, BCON_HGT)
    for (xp, yp, n) in FBTN_PCB:
        comps["sw_" + n.lower()] = blk_pcb(xp - FSW_S/2, xp + FSW_S/2, yp - FSW_S/2, yp + FSW_S/2, FSW_H)
    for (xp, yp, n) in WIN_PCB:
        comps[n.lower()] = blk_pcb(xp - 0.8, xp + 0.8, yp - 0.4, yp + 0.4, 0.6)
    # TS24CA : corps + actionneur
    sy0 = PCB_OY - SB_PCB_Y; sz0 = Z_PCB_TOP + SB_Z_ABOVE_PCB
    xe = PCB_OX + PCB_W
    body = box(xe - SB_BODY[0], xe, sy0 - SB_BODY[1]/2, sy0 + SB_BODY[1]/2, Z_PCB_TOP, Z_PCB_TOP + SB_BODY[2])
    act = box(xe - 0.1, xe + SB_TIP_OUT, sy0 - SB_ACT/2, sy0 + SB_ACT/2, sz0 - SB_ACT/2, sz0 + SB_ACT/2)
    comps["sw_lateral"] = body.fuse(act).removeSplitter()
    return comps

def build_usb():
    """Bloc nominal du réceptacle (utilisé seulement sans STEP carte)."""
    ux, _ = P(USB_PCB_X, 0); uz = Z_PCB_TOP + USB_Z_ABOVE_PCB
    _, y_face = P(0, USB_FACE_Y_PCB); _, y_nose = P(0, USB_NOSE_Y_PCB)
    nose = along_y(rr_prism(0, 0, USB_NOSE_W, USB_NOSE_H, USB_NOSE_H/2 - 0.001, 0, y_face - y_nose + 0.01), ux, y_nose, uz)
    body = blk_pcb(USB_BODY[0], USB_BODY[1], USB_BODY[2], USB_BODY[3] - 0.001, USB_BODY[5] - USB_BODY[4], Z_PCB_TOP + USB_BODY[4])
    return solidify(fuse([nose, body]))

def build_usb_oring():
    ux, _ = P(USB_PCB_X, 0); uz = Z_PCB_TOP + USB_Z_ABOVE_PCB
    _, y_face = P(0, USB_FACE_Y_PCB)
    ow, oh = USB_NOSE_W + 2*USB_OR_W, USB_NOSE_H + 2*USB_OR_W
    o = rr_prism(0, 0, ow, oh, oh/2 - 0.001, 0, USB_OR_T)
    i = rr_prism(0, 0, USB_NOSE_W, USB_NOSE_H, USB_NOSE_H/2 - 0.001, -0.1, USB_OR_T + 0.1)
    return along_y(o.cut(i), ux, y_face - USB_OR_T, uz)

def tube(points, d):
    """Fil : segments cylindriques + rotules sphériques aux sommets."""
    segs = []
    for a, b in zip(points[:-1], points[1:]):
        a, b = V(*a), V(*b); dv = b.sub(a)
        if dv.Length < 1e-6:
            continue
        segs.append(Part.makeCylinder(d/2, dv.Length, a, dv))
    for p_ in points[1:-1]:
        segs.append(Part.makeSphere(d/2, V(*p_)))
    return solidify(fuse(segs))

def build_battery():
    """Cellule 704050 détaillée + circuit de soudure + languettes + fils + fiche MX1.25."""
    out = {}
    y_top = BATT_CY + BATT_L/2; y_bot = BATT_CY - BATT_L/2
    y_head = y_bot + BATT_HEAD_L
    zc = Z_BATT0 + BATT_T/2
    body = rr_prism(0, (y_top + y_head)/2, BATT_W, y_top - y_head, 2.0, Z_BATT0, Z_BATT0 + BATT_T)
    if DETAIL:
        body = try_fillet(body, BATT_EDGE_R, lambda e: zeq(e, Z_BATT0) or zeq(e, Z_BATT0 + BATT_T), "batterie")
    head = rr_prism(0, (y_head + y_bot)/2, BATT_W - 1.0, BATT_HEAD_L + 0.02, 0.8, zc - BATT_HEAD_T/2, zc + BATT_HEAD_T/2)
    out["batterie"] = solidify(fuse([body, head]))
    if not DETAIL:
        return out
    z_s = zc + BATT_HEAD_T/2                                   # dessus de la tête
    strip = box(-15.0, 17.0, y_bot + 0.3, y_head - 0.3, z_s, z_s + 0.6)
    out["batterie_circuit"] = strip
    tabs = []
    for x in BATT_PADS_X.values():
        tabs.append(box(x - 1.5, x + 1.5, y_bot - 0.12, y_bot - 0.02, zc - 0.05, z_s + 0.7))     # sortie du scellé, repliée
        tabs.append(box(x - 1.5, x + 1.5, y_bot - 0.12, y_bot + 2.2, z_s + 0.6, z_s + 0.7))      # soudée sur le circuit
    out["batterie_languettes"] = solidify(fuse(tabs))
    # fiche MX1.25 enfichée dans J101 (ouverture vers +x)
    xb0, yb1 = P(J101_BODY_PCB[1], J101_BODY_PCB[2]); _, yb0 = P(0, J101_BODY_PCB[3])
    yc_plug = (yb0 + yb1) / 2
    zp = Z_PCB_TOP + J101_H/2
    x_rear = xb0 + PLUG_OUT
    out["fiche_batterie"] = box(x_rear - PLUG_L, x_rear, yc_plug - PLUG_W/2, yc_plug + PLUG_W/2, zp - PLUG_H/2, zp + PLUG_H/2)
    # fils : fiche -> descente entre PCB et paroi -> boucle de service sous le PCB -> flanc droit -> pastilles
    r = WIRE_D/2
    zr = WIRE_Z_RUN
    for col, dxf in (("noir", 0.0), ("rouge", 0.9)):
        y0 = P(0, J101_PINS_YPCB[col])[1]
        xpad = BATT_PADS_X[col]
        yfl = BATT_W/2 + 0.75 + dxf                     # x du cheminement le long du flanc
        pts = [(x_rear, y0, zp), (WIRE_X_GAP, y0, zp), (WIRE_X_GAP, y0, zr),
               (25.6, y0 + 2.6 - dxf, zr), (23.2, y0 + 0.4 - dxf, zr),          # boucle de service
               (yfl, y0 - 1.5, zr), (yfl, y_head - 0.9 - dxf/0.9, zr),
               (yfl, y_head - 0.9 - dxf/0.9, z_s + 0.6 + r), (xpad, y_head - 0.9 - dxf/0.9, z_s + 0.6 + r)]
        out["fil_" + col] = tube(pts, WIRE_D)
    return out

def build_microsd():
    """Carte microSD 15 x 11 : partie contacts 0.7, préhension ~1.0 avec rebord, encoche latérale."""
    (xa, ya), (xb, yb) = P(SD_PCB[0], SD_PCB[3]), P(SD_PCB[1], SD_PCB[2])
    z0 = Z_PCB_TOP + SD_Z[0]; z1 = Z_PCB_TOP + SD_Z[1]
    thin = box(xa, xb, ya, yb, z0, z0 + 0.7)
    grip = box(xb - 4.0, xb, ya, yb, z0, z1)                     # zone de préhension plus épaisse
    sd = thin.fuse(grip).removeSplitter()
    # encoche latérale (côté y+ ... forme standard approchée) et chanfrein d'angle côté contacts
    sd = sd.cut(box(xa + 6.4, xa + 7.4, yb - 0.6, yb + 1, z0 - 1, z1 + 1))
    ch = Part.makePolygon([V(xa - 0.1, yb - 1.2, z0 - 1), V(xa + 1.2, yb + 0.1, z0 - 1), V(xa - 0.1, yb + 0.1, z0 - 1), V(xa - 0.1, yb - 1.2, z0 - 1)])
    sd = sd.cut(Part.Face(ch).extrude(V(0, 0, 3)))
    return solidify(sd)

def build_screws():
    out = []
    for (x, y) in HOLES:
        z_h0 = HEAD_RECESS
        head = cyl(x, y, SCREW_HEAD_D, z_h0, z_h0 + SCREW_HEAD_K)
        shank = cyl(x, y, PILOT_D - 0.02, z_h0 + SCREW_HEAD_K, z_h0 + SCREW_HEAD_K + SCREW_L)
        out.append(head.fuse(shank).removeSplitter())
    return out

def build_uh_orings():
    out = []
    z0 = HEAD_RECESS + SCREW_HEAD_K
    for (x, y) in HOLES:
        r = cyl(x, y, UHO_ID + 1.7, z0, CBORE_DEPTH).cut(cyl(x, y, UHO_ID, z0 - 1, CBORE_DEPTH + 1))
        out.append(r)
    return out

# =====================================================================
# CONSTRUCTION
# =====================================================================
def build_all():
    P_ = {}
    log("Construction (DETAIL=%d)" % DETAIL)
    P_["coque_avant"] = build_front(); log(" coque avant ok")
    P_["coque_arriere"] = build_back(); log(" coque arrière ok")
    if USE_PCB_STEP:
        board = Part.read(PCB_STEP)
        board.translate(V(PCB_OX, PCB_OY, Z_PCB_BOT))
        P_["carte_reelle"] = board
        log(" carte réelle : %s (%d solides)" % (PCB_STEP, len(board.Solids)))
    else:
        P_["pcb"] = build_pcb()
    P_["ecran"] = rr_prism(DISP_CX, DISP_CY, DISP_W, DISP_H, 0.3, Z_DISP0, Z_DISP0 + DISP_T)
    for k_, v_ in build_battery().items():
        P_[k_] = v_
    P_["mousse"] = rr_prism(0, BATT_CY, BATT_W, BATT_L, 1.0, T_FLOOR, Z_BATT0)
    lc, li = build_lens()
    P_["lentille"] = lc; P_["lentille_serigraphie"] = li
    P_["adhesif_psa"] = build_adhesive()
    if DETAIL:
        P_["nappe_ecran"] = build_disp_fpc()
        P_["nappe_tactile"] = build_touch_fpc()
    if DETAIL:
        P_["joint_torique"] = build_oring(); log(" joint ok")
        P_["clavier_facade"] = build_keypad(); log(" clavier ok")
        P_["retenue_clavier"] = build_retainer()
        P_["membrane_laterale"] = build_side_membrane(); log(" membrane ok")
        P_["event_eptfe"] = cyl(VENT_C[0], VENT_C[1], VENT_D, T_FLOOR - VENT_T, T_FLOOR)
        j = build_usb_oring()
        if USE_PCB_STEP:   # le joint épouse le nez réel du réceptacle
            j = j.cut([so for so in P_["carte_reelle"].Solids if so.BoundBox.intersect(j.BoundBox)])
        P_["joint_usb"] = solidify(j)
        P_["carte_microsd"] = build_microsd()
        if not USE_PCB_STEP:
            P_["usb_c"] = build_usb()
        for i, s in enumerate(build_screws()):
            P_["vis_H%d" % (i+1)] = s
        for i, s in enumerate(build_uh_orings()):
            P_["joint_sous_tete_H%d" % (i+1)] = s
        if not USE_PCB_STEP:
            for k, s in build_components().items():
                P_["comp_" + k] = s
    return P_

def color_of(name):
    for k in sorted(COL, key=len, reverse=True):
        if name.startswith(k):
            return COL[k]
    if name.startswith("comp_patch"):
        return COL["patch"]
    return COL["comp"]

def pcb_bbox_str(sh):
    b = sh.BoundBox
    return "x_pcb %.2f..%.2f y_pcb %.2f..%.2f z %.2f..%.2f" % (
        b.XMin - PCB_OX, b.XMax - PCB_OX, PCB_OY - b.YMax, PCB_OY - b.YMin, b.ZMin - Z_PCB_TOP, b.ZMax - Z_PCB_TOP)

def expected_contact(a, b, flat):
    """Contacts voulus non comptés : fiche enfichée dans J101, fils soudés sur les pastilles/fiche."""
    pair = {a, b}
    if "fiche_batterie" in pair:
        other = (pair - {"fiche_batterie"}).pop()
        if other.startswith("carte_reelle#"):
            bb = flat[other].BoundBox
            x0, y1 = P(J101_BODY_PCB[0], J101_BODY_PCB[2]); x1, y0 = P(J101_BODY_PCB[1], J101_BODY_PCB[3])
            return bb.XMin > x0 - 1.5 and bb.XMax < x1 + 1.5 and bb.YMin > y0 - 1.5 and bb.YMax < y1 + 1.5
        if other.startswith("fil_"):
            return True
    if "carte_microsd" in pair:          # carte engagée dans le support J501
        other = (pair - {"carte_microsd"}).pop()
        if other.startswith("carte_reelle#"):
            bb = flat[other].BoundBox
            x0, y1 = P(J501_BODY_PCB[0], J501_BODY_PCB[2]); x1, y0 = P(J501_BODY_PCB[1], J501_BODY_PCB[3])
            return bb.XMin > x0 - 1.0 and bb.XMax < x1 + 1.0 and bb.YMin > y0 - 1.0 and bb.YMax < y1 + 1.0
    if any(n.startswith("fil_") for n in pair) and pair & {"batterie_circuit", "batterie_languettes"}:
        return True
    return False

def check_interferences(parts):
    flat = {}
    for n, sh in parts.items():
        if n == "carte_reelle":
            for k, so in enumerate(sh.Solids):
                flat["carte_reelle#%d" % k] = so
        else:
            flat[n] = sh
    names = list(flat)
    res = []
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            if names[i].startswith("carte_reelle#") and names[j].startswith("carte_reelle#"):
                continue
            if expected_contact(names[i], names[j], flat):
                continue
            a, b = flat[names[i]], flat[names[j]]
            if not a.BoundBox.intersect(b.BoundBox):
                continue
            try:
                v = a.common(b).Volume
            except Exception as ex:
                v = -1
            if v > 1e-3 or v < 0:
                res.append((names[i], names[j], v))
    return res

def main():
    parts = build_all()
    for n, s in parts.items():
        if not s.isValid():
            log("ATTENTION forme invalide :", n)
            try:
                s.fix(1e-4, 1e-4, 1e-4)
            except Exception:
                pass
    # vérifications
    inter = check_interferences(parts)
    log("Interférences (volume > 0.001 mm3) : %d" % len(inter))
    for a, b, v in inter:
        extra = ""
        for nm in (a, b):
            if nm.startswith("carte_reelle#"):
                extra += " [%s : %s]" % (nm, pcb_bbox_str(parts["carte_reelle"].Solids[int(nm.split("#")[1])]))
        log("  %s x %s : %.4f mm3%s" % (a, b, v, extra))
    # jeux minimaux carte réelle / pièces du boîtier
    near = []
    if "carte_reelle" in parts:
        encl = [n for n in parts if n != "carte_reelle" and not n.startswith("vis_") and not n.startswith("joint_sous_tete")]
        for k, so in enumerate(parts["carte_reelle"].Solids):
            bb = so.BoundBox; bb.enlarge(0.25)
            for n in encl:
                if not bb.intersect(parts[n].BoundBox):
                    continue
                try:
                    d = so.distToShape(parts[n])[0]
                except Exception:
                    continue
                if d < 0.25:
                    near.append((n, k, d))
        log("Jeux carte réelle / boîtier < 0.25 mm (contacts prévus inclus) : %d" % len(near))
        for n, k, d in sorted(near, key=lambda t: t[2]):
            log("  %-22s carte#%-3d %.3f mm  [%s]" % (n, k, d, pcb_bbox_str(parts["carte_reelle"].Solids[k])))
    # masses
    mass = 0.0; rows = []
    for n, s in parts.items():
        key = next((k for k in sorted(DENS, key=len, reverse=True) if n.startswith(k)), None)
        if n == "batterie":
            m = BATT_MASS
        elif n == "carte_reelle":
            vols = sorted([so.Volume for so in s.Solids], reverse=True)
            m = (vols[0] * 1.85 + sum(vols[1:]) * 2.0) / 1000
        elif n.startswith("comp_"):
            m = s.Volume / 1000 * 2.0
        else:
            m = s.Volume / 1000 * DENS.get(key, 1.2)
        mass += m; rows.append((n, s.Volume / 1000, m))
    for n, v, m in rows:
        log("  masse %-28s %7.2f cm3  %6.2f g" % (n, v, m))
    log("Masse totale estimée : %.1f g" % mass)
    bb = parts["coque_avant"].optimalBoundingBox().united(parts["coque_arriere"].optimalBoundingBox())
    log("Encombrement : %.2f x %.2f x %.2f mm (Z %.2f..%.2f)" % (bb.XLength, bb.YLength, bb.ZLength, bb.ZMin, bb.ZMax))
    log("Joint : cordon %.2f, rainure %.2f x %.2f, écrasement %.1f %%, hauteur écrasée %.3f, largeur %.3f, remplissage %.0f %%" % (
        OR_D, GROOVE_W, GROOVE_DEPTH, OR_SQUEEZE*100, OR_H, OR_W_COMP,
        100 * (math.pi*OR_D**2/4) / (GROOVE_W*OR_H)))
    # périmètre axe joint
    r_c = CASE_R - GROOVE_C_OFF
    per = 2*(CASE_W - 2*GROOVE_C_OFF - 2*r_c) + 2*(CASE_H - 2*GROOVE_C_OFF - 2*r_c) + 2*math.pi*r_c
    r_i = CASE_R - (GROOVE_C_OFF + GROOVE_W/2)
    per_in = 2*(CASE_W - 2*(GROOVE_C_OFF+GROOVE_W/2) - 2*r_i) + 2*(CASE_H - 2*(GROOVE_C_OFF+GROOVE_W/2) - 2*r_i) + 2*math.pi*r_i
    log("Joint : périmètre axe %.1f mm, flanc intérieur rainure %.1f mm (DI équivalent %.1f mm)" % (per, per_in, per_in/math.pi))

    # --- sorties
    out_step = os.path.join(HERE, "step"); os.makedirs(out_step, exist_ok=True)
    gui = False
    try:
        import FreeCADGui
        gui = FreeCADGui.getMainWindow() is not None
    except Exception:
        gui = False
    doc = App.newDocument("velogps_case")
    objs = {}
    for n, s in parts.items():
        if n == "carte_reelle":
            continue
        o = doc.addObject("Part::Feature", n); o.Shape = s; objs[n] = o
    doc.recompute()
    def paint(o, n):
        if not gui: return
        try:
            o.ViewObject.ShapeColor = color_of(n)
            if n == "lentille":
                o.ViewObject.Transparency = 60
        except Exception:
            pass
    for n, o in objs.items():
        paint(o, n)
    def export(objlist, path):
        if gui:
            import ImportGui; ImportGui.export(objlist, path)
        else:
            import Import; Import.export(objlist, path)
    suffix = "" if DETAIL else "_prelim"
    # FCStd : boîtier et pièces internes (la carte réelle reste dans boards/velogps/velogps.step)
    doc.saveAs(os.path.join(HERE, "velogps_case%s.FCStd" % suffix))
    if DETAIL:
        for n in ["coque_avant", "coque_arriere", "joint_torique", "clavier_facade", "membrane_laterale",
                  "retenue_clavier", "lentille", "lentille_serigraphie", "adhesif_psa", "joint_usb"]:
            export([objs[n]], os.path.join(out_step, n + ".step"))
        export([objs["coque_avant"], objs["coque_arriere"]], os.path.join(HERE, "velogps_case.step"))
        # --- coupons d'essai (extra/) : à imprimer pour valider sur pièces réelles
        xdir = os.path.normpath(os.path.join(HERE, "..", "extra")); os.makedirs(xdir, exist_ok=True)
        coupons = {}
        y_cut = P(0, 60.0)[1]
        coupons["coupon_bas_coque_avant"] = parts["coque_avant"].common(box(-40, 40, -60, y_cut, -10, 30))
        for sh_ in (1.8, 2.0, 2.2):
            gz = -(sh_ + GM_TAB_T)
            plate = box(-20, 20, -20, 20, 0, 2.0)
            for k in range(int(round((sh_ - 1.6) / 0.2))):      # 1, 2 ou 3 encoches = 1.8 / 2.0 / 2.2
                plate = plate.cut(box(-19 + 3*k, -17.5 + 3*k, 18.5, 21, -1, 3))
            neck = cyl(0, 0, GM_NECK_D, gz, 0.3)
            c = fuse([plate, neck, garmin_tabs(gz)]).cut(cyl(0, 0, GM_CORE_D, gz + 1.6, 3))
            coupons["coupon_garmin_jeu%02d" % int(round(sh_ * 10))] = solidify(c)
        cinfo = {}
        for n, c in coupons.items():
            o = doc.addObject("Part::Feature", n); o.Shape = c; paint(o, "coque_avant")
            doc.recompute()
            export([o], os.path.join(xdir, n + ".step"))
            b_ = c.optimalBoundingBox(); d_ = sorted([b_.XLength, b_.YLength, b_.ZLength], reverse=True)
            cinfo[n] = {"volume_cm3": round(c.Volume/1000, 3), "area_cm2": round(c.Area/100, 2), "size_mm": [round(x, 2) for x in d_]}
            doc.removeObject(o.Name)
        with open(os.path.join(xdir, "coupons_metrics.json"), "w") as f:
            json.dump(cinfo, f, indent=1)
        log("Coupons : " + ", ".join(cinfo))
    asm = list(objs.values())
    if "carte_reelle" in parts:
        inserted = False
        if gui:
            try:
                App.ParamGet("User parameter:BaseApp/Preferences/Mod/Import").SetInt("ImportMode", 0)
                import ImportGui
                tmp = App.newDocument("carte_tmp")
                ImportGui.insert(PCB_STEP, tmp.Name)
                tmp.recompute()
                mv = App.Placement(V(PCB_OX, PCB_OY, Z_PCB_BOT), App.Rotation())
                roots = []
                for k, o in enumerate(tmp.Objects):
                    if o.TypeId != "Part::Feature" or o.Shape.isNull() or not o.Shape.Solids:
                        continue
                    sh = o.Shape.copy()
                    try:
                        sh.Placement = o.getGlobalPlacement()
                    except Exception:
                        pass
                    sh.Placement = mv.multiply(sh.Placement)
                    n = doc.addObject("Part::Feature", "carte_%03d" % k); n.Shape = sh
                    try:
                        n.ViewObject.ShapeColor = o.ViewObject.ShapeColor
                        n.ViewObject.DiffuseColor = o.ViewObject.DiffuseColor
                    except Exception:
                        pass
                    roots.append(n)
                App.closeDocument(tmp.Name)
                doc.recompute()
                asm += roots; inserted = True
                log(" carte insérée en couleurs (%d pièces)" % len(roots))
            except Exception as ex:
                log(" insertion couleurs carte impossible : %s" % ex)
        if not inserted:
            o = doc.addObject("Part::Feature", "carte_reelle"); o.Shape = parts["carte_reelle"]; paint(o, "pcb"); asm.append(o)
    export(asm, os.path.join(HERE, "velogps_assembly%s.step" % suffix))
    # coupes
    for tag, cutbox in (("coupe_Y", box(-40, 40, PCB_OY - SB_PCB_Y, 60, -10, 30)),
                        ("coupe_X", box(P(USB_PCB_X, 0)[0], 40, -60, 60, -10, 30))):
        sec = []
        for n, s in parts.items():
            c = s.common(cutbox)
            if c.Volume > 1e-6:
                o = doc.addObject("Part::Feature", tag + "_" + n); o.Shape = c
                paint(o, "pcb" if n == "carte_reelle" else n)
                sec.append(o)
        doc.recompute()
        export(sec, os.path.join(HERE, "velogps_%s%s.step" % (tag.lower(), suffix)))
    # rapport json
    rep = {"pcb_step": PCB_STEP if USE_PCB_STEP else None,
           "interferences": [[a, b, round(v, 4)] for a, b, v in inter], "mass_g": round(mass, 1),
           "near_pcb_lt_0p25mm": [[n, k, round(d, 3)] for n, k, d in near],
           "bbox_mm": [round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)],
           "zmin_zmax": [round(bb.ZMin, 2), round(bb.ZMax, 2)],
           "parts": {n: {"volume_cm3": round(v, 3), "mass_g": round(m, 2)} for n, v, m in rows},
           "shells": {}}
    for n in ("coque_avant", "coque_arriere"):
        s = parts[n]; b = s.optimalBoundingBox()
        dims = sorted([b.XLength, b.YLength, b.ZLength], reverse=True)
        rep["shells"][n] = {"volume_cm3": round(s.Volume/1000, 3), "area_cm2": round(s.Area/100, 2),
                            "size_mm": [round(d, 2) for d in dims], "valid": s.isValid()}
    with open(os.path.join(HERE, "velogps_check%s.json" % suffix), "w") as f:
        json.dump(rep, f, indent=1, ensure_ascii=False)
    log("Terminé.")

try:
    main()
except Exception as ex:
    import traceback
    log("ERREUR : " + traceback.format_exc())
finally:
    with open(os.path.join(HERE, "velogps_case.log"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    if "FreeCADGui" in sys.modules or os.environ.get("VELOGPS_EXIT"):
        os._exit(0)
