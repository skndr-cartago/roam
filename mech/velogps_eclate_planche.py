# -*- coding: utf-8 -*-
"""Planche : vue éclatée de face + nomenclature (mech/renders/eclate_nomenclature.png)."""
import os, json, textwrap
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.image as mpimg
HERE = os.path.dirname(os.path.abspath(__file__))
bom = json.load(open(os.path.join(HERE, "velogps_eclate_nomenclature.json"), encoding="utf-8"))
fig = plt.figure(figsize=(16.5, 11.7))
ax = fig.add_axes([0.0, 0.0, 0.50, 0.95]); ax.axis("off")
img = mpimg.imread(os.path.join(HERE, "renders", "eclate_face.png"))
h, w = img.shape[:2]; ax.imshow(img[int(h*0.13):int(h*0.86), int(w*0.33):int(w*0.68)])
ax2 = fig.add_axes([0.50, 0.04, 0.48, 0.88]); ax2.axis("off")
rows = [[str(b["rep"]), "\n".join(textwrap.wrap(b["designation"], 46)), "\n".join(textwrap.wrap(b["matiere_ref"], 26)), str(b["qte"])] for b in bom]
t = ax2.table(cellText=rows, colLabels=["Rep.", "Désignation", "Matière / réf.", "Qté"], colWidths=[0.07, 0.58, 0.29, 0.06],
              loc="upper center", cellLoc="left")
t.auto_set_font_size(False); t.set_fontsize(8.5)
for (r, c), cell in t.get_celld().items():
    n = rows[r-1][1].count("\n") + 1 if r > 0 else 1
    cell.set_height(0.028 * max(n, rows[r-1][2].count("\n") + 1 if r > 0 else 1) + 0.012)
    if r == 0: cell.set_facecolor("#ddd"); cell.set_text_props(weight="bold")
fig.suptitle("VéloGPS : vue éclatée (axe d'empilement Z) et nomenclature", fontsize=15, weight="bold", x=0.5, y=0.985)
fig.text(0.51, 0.015, "Généré par mech/velogps_eclate.py et velogps_eclate_planche.py. Carte : boards/velogps/velogps.step (interfaces v1.2).", fontsize=8)
fig.savefig(os.path.join(HERE, "renders", "eclate_nomenclature.png"), dpi=130)
print("ok")
