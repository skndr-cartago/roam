# -*- coding: utf-8 -*-
"""Plan de la lentille de protection + tactile CTP (pièce sur mesure, fournisseur CTP).
Cotes reprises de velogps_case.py. Origine : centre de la lentille, vue de face, X à droite, Y en haut.
Sortie : mech/lentille_ctp_plan.png et .svg.   python3 mech/lentille_ctp_plan.py
"""
import os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "velogps_case.py"), encoding="utf-8").read()
def num(name):
    m = re.search(r"^%s\s*=\s*([-\d.]+)" % name, src, re.M); return float(m.group(1))
def tup(names):
    m = re.search(r"^%s\s*=\s*([-\d., ]+)" % re.escape(names), src, re.M)
    return [float(v) for v in m.group(1).split(",")]

LENS_W = num("LENS_W"); LENS_R = num("LENS_R")
LENS_TOP_Y, LENS_BOT_Y = tup("LENS_TOP_Y, LENS_BOT_Y")
LENS_T, ADH_T = tup("LENS_T, ADH_T")
ADH_INSET, ADH_W, ADH_W_BOT = tup("ADH_INSET, ADH_W, ADH_W_BOT")
ACT_W, ACT_H = tup("DISP_ACT_W, DISP_ACT_H")
AA_OFF = num("DISP_AA_OFFSET"); FPC_SIDE = num("DISP_FPC_SIDE")
WIN_D = num("WIN_D")
TOUCH_W = tup("TOUCH_FPC_W, TOUCH_FPC_Y")[0]; TOUCH_Y = tup("TOUCH_FPC_W, TOUCH_FPC_Y")[1]
SLOT = [float(v) for v in re.search(r"^FPC_TOUCH_SLOT\s*=\s*\(([^)]*)\)", src, re.M).group(1).split(",")]
DISP_H = 62.8; DISP_PCB_Y0 = 20.1
DISP_CY = 46.0 - (DISP_PCB_Y0 + DISP_H / 2)

H = LENS_TOP_Y - LENS_BOT_Y
cy = (LENS_TOP_Y + LENS_BOT_Y) / 2           # centre lentille en repère boîtier
aa_x, aa_y = -FPC_SIDE * AA_OFF, DISP_CY - cy
vis_w, vis_h = ACT_W + 0.6, ACT_H + 0.6        # fenêtre non peinte
tp_w, tp_h = ACT_W + 2.0, ACT_H + 2.0          # zone tactile mini
wins = [(-19.0, 28.4 - cy, "ALS"), (19.0, 28.4 - cy, "LED")]
fx = (SLOT[0] + SLOT[1]) / 2; fy = TOUCH_Y - cy

fig, ax = plt.subplots(figsize=(11.7, 8.3))
ax.set_aspect("equal"); ax.axis("off")
def rr(x, y, w, h, r, **kw):
    ax.add_patch(FancyBboxPatch((x - w/2 + r, y - h/2 + r), w - 2*r, h - 2*r,
                                boxstyle="round,pad=%g" % r, **kw))
rr(0, 0, LENS_W, H, LENS_R, fc="#111", ec="k", lw=1.2)
# adhésif (vue par transparence, face arrière)
ix0 = LENS_W/2 - ADH_INSET - ADH_W
iy1 = H/2 - ADH_INSET - ADH_W; iy0 = -H/2 + ADH_INSET + ADH_W_BOT
rr(0, 0, LENS_W - 2*ADH_INSET, H - 2*ADH_INSET, LENS_R - ADH_INSET, fc="none", ec="#e0c060", lw=1, ls="--")
ax.add_patch(Rectangle((-ix0, iy0), 2*ix0, iy1 - iy0, fc="none", ec="#e0c060", lw=1, ls="--"))
ax.add_patch(Rectangle((aa_x - tp_w/2, aa_y - tp_h/2), tp_w, tp_h, fc="none", ec="#4aa3ff", lw=1, ls=":"))
ax.add_patch(Rectangle((aa_x - vis_w/2, aa_y - vis_h/2), vis_w, vis_h, fc="#cfe6f5", ec="#4aa3ff", lw=1))
for x, y, n in wins:
    ax.add_patch(Circle((x, y), WIN_D/2, fc="#cfe6f5", ec="#4aa3ff"))
    ax.annotate("%s Ø%.1f\n(%.1f ; %.1f)" % (n, WIN_D, x, y), (x, y), (x + (6 if x > 0 else -6), H/2 + 4),
                color="k", fontsize=7, ha="center", arrowprops=dict(arrowstyle="-", color="k", lw=0.5))
ax.add_patch(Rectangle((fx - TOUCH_W/2, fy - 0.6), TOUCH_W, 1.2, fc="#d98c26", ec="k", lw=0.6))
ax.annotate("Queue FPC tactile 6P pas 0,5, larg. %.1f\nsort sous la lentille en (%.1f ; %.1f),\npliée à 90° vers le PCB, long. libre ≈ 12" % (TOUCH_W, fx, fy),
            (fx, fy), (-66, H/2 + 13), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.plot([0, 0], [-H/2 - 3, H/2 + 3], color="#888", lw=0.4, ls="-.")
ax.plot([-LENS_W/2 - 3, LENS_W/2 + 3], [0, 0], color="#888", lw=0.4, ls="-.")
def dim(x0, y0, x1, y1, txt, off=(0, 0)):
    ax.annotate("", (x0, y0), (x1, y1), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text((x0 + x1)/2 + off[0], (y0 + y1)/2 + off[1], txt, fontsize=7, ha="center", va="center",
            bbox=dict(fc="w", ec="none", pad=0.5))
dim(-LENS_W/2, -H/2 - 4, LENS_W/2, -H/2 - 4, "%.1f ±0,1" % LENS_W)
dim(LENS_W/2 + 4, -H/2, LENS_W/2 + 4, H/2, "%.1f ±0,1" % H, off=(3, 0))
dim(aa_x - vis_w/2, aa_y + vis_h/2 + 1.5, aa_x + vis_w/2, aa_y + vis_h/2 + 1.5, "fenêtre %.1f" % vis_w)
dim(aa_x - vis_w/2 - 2, aa_y - vis_h/2, aa_x - vis_w/2 - 2, aa_y + vis_h/2, "%.1f" % vis_h, off=(-2.5, 0))
ax.text(aa_x, aa_y, "Zone visible non peinte\ncentre (%.2f ; %.2f)\nzone active Sharp %.2f × %.2f\n+ 0,3 par côté\nZone tactile ≥ %.1f × %.1f" %
        (aa_x, aa_y, ACT_W, ACT_H, tp_w, tp_h), fontsize=7, ha="center", va="center", bbox=dict(fc="w", ec="none", alpha=0.8))
ax.text(LENS_W/2 + 12, H/2, "\n".join([
    "LENTILLE + TACTILE CTP — VéloGPS (plan de principe)",
    "Origine : centre lentille, vue de face. Cotes en mm.",
    "",
    "Matière : verre chimiquement trempé %.1f (ou PMMA/PC durci)" % LENS_T,
    "Capteur : GFF, contrôleur FT6336U (I2C 0x38), FPC 6P",
    "Contour : %.1f × %.1f, R%.1f, arêtes C0,2" % (LENS_W, H, LENS_R),
    "Sérigraphie : noir mat face arrière, NON métallisée",
    "   (zone GNSS au-dessus : encre non conductrice)",
    "Fenêtres non peintes : zone visible + ALS + LED",
    "   (ALS : encre IR-transparente acceptée)",
    "Adhésif PSA %.1f périphérique (pointillés jaunes) :" % ADH_T,
    "   %.1f haut/côtés, %.1f bas, retrait %.1f du bord" % (ADH_W, ADH_W_BOT, ADH_INSET),
    "   type VHB/3M 5925-like, posé par le boîtier",
    "Planéité ≤ 0,1 ; dureté ≥ 6H ; anti-traces",
    "Empilement : verre + OCA + film GFF ≤ %.1f total" % LENS_T,
    "Tactile : fonctionnement sous pluie (rejet d'eau),",
    "   gants fins souhaités",
    "",
    "À confirmer avec le fournisseur :",
    " - épaisseur réelle de l'empilement",
    " - largeur de bord nécessaire au routage ITO",
    "   (hors zone GNSS en haut, x -9..+9)",
    " - position exacte et longueur de la queue FPC",
]), fontsize=7.5, va="top", family="monospace")
ax.set_xlim(-LENS_W/2 - 26, LENS_W/2 + 75); ax.set_ylim(-H/2 - 9, H/2 + 19)
for ext in ("png", "svg"):
    fig.savefig(os.path.join(HERE, "lentille_ctp_plan." + ext), dpi=160, bbox_inches="tight")
print("ok", aa_x, aa_y, fx, fy)
