# -*- coding: utf-8 -*-
"""
VéloGPS - vue éclatée de l'assemblage (décalage selon Z, axe d'empilement) + repères numérotés.

  env -u DISPLAY -u WAYLAND_DISPLAY QT_QPA_PLATFORM=offscreen timeout 900 /usr/bin/freecad mech/velogps_eclate.py

Reprend la géométrie de velogps_case.py (mêmes paramètres) et le STEP réel de la carte.
Sorties : mech/velogps_eclate.step, mech/velogps_eclate_nomenclature.md (+ .json pour les rendus).
"""
import os, sys, json
import FreeCAD as App
import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.getcwd(), "mech")
if not os.path.isdir(HERE):
    HERE = os.path.join(os.getcwd(), "mech")
_src = open(os.path.join(HERE, "velogps_case.py"), encoding="utf-8").read()
_src = _src[:_src.index("try:\n    main()")]          # fonctions et paramètres seulement
os.environ.setdefault("VELOGPS_DETAIL", "1")
exec(compile(_src, os.path.join(HERE, "velogps_case.py"), "exec"))

FONT = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
LABEL_X = 52.0          # colonne des repères (à droite du boîtier)
LABEL_H = 4.0

# Groupes de l'éclaté : (repère, désignation, matière / référence, qté, décalage Z, pièces)
GROUPS = [
    (1, "Lentille de protection + tactile CTP (sérigraphie, fenêtres ALS/LED) et nappe tactile",
        "Verre trempé 1,5 + GFF, FT6336U, FPC 6P", 1, (0, 122.0), ["lentille", "lentille_serigraphie", "nappe_tactile"]),
    (2, "Adhésif PSA périphérique", "VHB/PSA 0,2", 1, (0, 110.0), ["adhesif_psa"]),
    (3, "Écran mémoire Sharp + nappe pliée", "LS027B7DH01, FPC 10P", 1, (0, 96.0), ["ecran", "nappe_ecran"]),
    (4, "Coque avant (plateau, nervures écran, bossages, caches-lumière)", "PC injecté, paroi 1,7", 1, (0, 76.0), ["coque_avant"]),
    (5, "Clavier façade 2 touches (pictogrammes en relief), posé par l'intérieur", "Silicone LSR 50 Sh", 1, (0, 66.0), ["clavier_facade"]),
    (6, "Retenue clavier (rivetée à chaud)", "Inox 301, 0,3", 1, (0, 60.0), ["retenue_clavier"]),
    (7, "Membrane bouton latéral, posée par l'intérieur", "Silicone LSR 50 Sh", 1, (14.0, 76.0), ["membrane_laterale"]),
    (8, "Carte VéloGPS avec composants (STEP réel)", "PCB 55 × 92 × 1,0, 4 couches", 1, (0, 44.0), ["carte_reelle"]),
    (17, "Carte microSD 8 Go industrielle (sortie du support J501 vers +x)", "microSD 15 × 11 × 0,7-1,0", 1, (16.0, 44.0), ["carte_microsd"]),
    (9, "Joint du réceptacle USB-C", "Silicone 70 Sh, DI 5,3 × Ø1,1", 1, (0, 44.0), ["joint_usb"]),
    (10, "Batterie LiPo 704050 sans PCM (accepte 603450), circuit de soudure, fils AWG28 rouge BAT+ / noir BAT- et fiche MX1.25 2P",
        "1S 1500 mAh, fils ≈ 60 mm avec boucle de service", 1, (0, 28.0),
        ["batterie", "batterie_circuit", "batterie_languettes", "fil_rouge", "fil_noir", "fiche_batterie"]),
    (11, "Mousse sous batterie", "Mousse PU adhésive 0,3", 1, (0, 22.0), ["mousse"]),
    (12, "Joint torique périmétrique", "EPDM/silicone Ø1,0, DI ≈ 93,5", 1, (0, 12.0), ["joint_torique"]),
    (13, "Coque arrière avec fixation quart de tour", "PC injecté", 1, (0, 0.0), ["coque_arriere"]),
    (14, "Évent ePTFE adhésif Ø6", "Membrane ePTFE IP67", 1, (0, 6.0), ["event_eptfe"]),
    (15, "Vis M2 × 12 auto-taraudeuse plastique (type PT)", "Acier zingué", 6, (0, -26.0), ["vis_H"]),
    (16, "Joint torique sous tête", "Ø2 × 0,8, NBR/silicone", 6, (0, -16.0), ["joint_sous_tete_H"]),
]
LABEL_GAP = 7.0

def text_solid(txt, h, x, y, z):
    """Texte extrudé dans le plan XZ (lisible de face et en iso)."""
    try:
        wires = Part.makeWireString(txt, os.path.dirname(FONT) + "/", os.path.basename(FONT), h, 0)
    except TypeError:
        wires = Part.makeWireString(txt, FONT, h, 0)
    faces = []
    for ch in wires:
        ws = sorted(ch, key=lambda w: -abs(Part.Face(w).Area))
        if not ws:
            continue
        f = Part.Face(ws[0])
        for w in ws[1:]:
            try:
                f = f.cut(Part.Face(w))
            except Exception:
                pass
        faces.append(f)
    sol = Part.makeCompound([f.extrude(V(0, 0, 0.6)) for f in faces])
    sol.rotate(V(0, 0, 0), V(1, 0, 0), 90)     # XY -> XZ (face vers -Y)
    sol.translate(V(x, y, z))
    return sol

def main():
    log("Éclaté : construction des pièces")
    parts = build_all()
    gui = False
    try:
        import FreeCADGui
        gui = FreeCADGui.getMainWindow() is not None
    except Exception:
        pass
    doc = App.newDocument("velogps_eclate")
    objs = []
    bom = []
    placed = []
    for rep, name, mat, qty, dxz, keys in GROUPS:
        dx, dz = dxz
        members = [n for n in parts if any(n == k or (k.endswith("_H") and n.startswith(k)) for k in keys)]
        if not members:
            log("  repère %d : aucune pièce (%s)" % (rep, keys)); continue
        zc = []
        for n in members:
            if n == "carte_reelle":
                continue
            sh = parts[n].copy(); sh.translate(V(dx, 0, dz))
            o = doc.addObject("Part::Feature", "%02d_%s" % (rep, n)); o.Shape = sh
            if gui:
                try:
                    o.ViewObject.ShapeColor = color_of(n)
                    if n == "lentille": o.ViewObject.Transparency = 50
                except Exception:
                    pass
            objs.append(o); zc.append(sh.BoundBox.Center.z)
        if "carte_reelle" in members:
            mv = App.Placement(V(PCB_OX, PCB_OY, Z_PCB_BOT + dz), App.Rotation())
            done = False
            if gui:
                try:
                    App.ParamGet("User parameter:BaseApp/Preferences/Mod/Import").SetInt("ImportMode", 0)
                    import ImportGui
                    tmp = App.newDocument("carte_tmp")
                    ImportGui.insert(PCB_STEP, tmp.Name); tmp.recompute()
                    for k, o in enumerate(tmp.Objects):
                        if o.TypeId != "Part::Feature" or o.Shape.isNull() or not o.Shape.Solids:
                            continue
                        sh = o.Shape.copy()
                        try: sh.Placement = o.getGlobalPlacement()
                        except Exception: pass
                        sh.Placement = mv.multiply(sh.Placement)
                        n_ = doc.addObject("Part::Feature", "%02d_carte_%03d" % (rep, k)); n_.Shape = sh
                        try:
                            n_.ViewObject.ShapeColor = o.ViewObject.ShapeColor
                            n_.ViewObject.DiffuseColor = o.ViewObject.DiffuseColor
                        except Exception:
                            pass
                        objs.append(n_)
                    App.closeDocument(tmp.Name); done = True
                except Exception as ex:
                    log("  carte en couleurs impossible : %s" % ex)
            if not done:
                sh = parts["carte_reelle"].copy(); sh.translate(V(0, 0, dz))
                o = doc.addObject("Part::Feature", "%02d_carte" % rep); o.Shape = sh
                if gui:
                    try: o.ViewObject.ShapeColor = COL["pcb"]
                    except Exception: pass
                objs.append(o)
            zc.append(Z_PCB_BOT + 0.5 + dz)
        bb = None
        for o in objs:
            if o.Name.startswith("%02d_" % rep):
                bb = o.Shape.BoundBox if bb is None else bb.united(o.Shape.BoundBox)
        placed.append((rep, sum(zc) / len(zc), bb))
        bom.append({"rep": rep, "designation": name, "matiere_ref": mat, "qte": qty, "dx_dz_mm": [dx, dz], "pieces": members})
    # repères : colonne à droite, espacés d'au moins LABEL_GAP, traits de rappel obliques
    placed.sort(key=lambda t: t[1])
    zl_prev = -1e9
    yl = -CASE_H/2 - 3
    for rep, zc, bb in placed:
        zl = max(zc, zl_prev + LABEL_GAP); zl_prev = zl
        lab = text_solid(str(rep), LABEL_H, LABEL_X + 0.5, yl, zl - LABEL_H/2)
        x0 = (min(bb.XMax, bb.XMin + 0.8 * bb.XLength) if bb else CASE_W/2) + 0.5
        p0, p1 = V(x0, yl + 0.3, zc), V(LABEL_X - 0.5, yl + 0.3, zl)
        d = p1.sub(p0)
        lead = Part.makeCylinder(0.22, max(d.Length, 0.5), p0, d)
        o = doc.addObject("Part::Feature", "rep_%02d" % rep)
        o.Shape = Part.makeCompound([lab, lead]) if lab.Solids else lead
        if gui:
            try: o.ViewObject.ShapeColor = (0.85, 0.10, 0.10)
            except Exception: pass
        objs.append(o)
    doc.recompute()
    path = os.path.join(HERE, "velogps_eclate.step")
    if gui:
        import ImportGui; ImportGui.export(objs, path)
    else:
        import Import; Import.export(objs, path)
    # nomenclature
    lines = ["# VéloGPS : nomenclature de la vue éclatée", "",
             "Repères visibles dans `velogps_eclate.step` et les rendus `renders/eclate_*.png` : chiffres rouges, à droite, à la hauteur de chaque groupe.",
             "Éclaté selon Z (axe d'empilement), de la face avant vers le dos.", "",
             "| Rep. | Désignation | Matière / référence | Qté |", "|---|---|---|---|"]
    for b in bom:
        lines.append("| %d | %s | %s | %d |" % (b["rep"], b["designation"], b["matiere_ref"], b["qte"]))
    lines += ["", "Généré par `mech/velogps_eclate.py` à partir de `mech/velogps_case.py` et de `boards/velogps/velogps.step`."]
    with open(os.path.join(HERE, "velogps_eclate_nomenclature.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "velogps_eclate_nomenclature.json"), "w") as f:
        json.dump(bom, f, indent=1, ensure_ascii=False)
    log("Éclaté exporté : %s (%d objets)" % (path, len(objs)))

try:
    main()
except Exception:
    import traceback
    log("ERREUR : " + traceback.format_exc())
finally:
    with open(os.path.join(HERE, "velogps_eclate.log"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    if "FreeCADGui" in sys.modules or os.environ.get("VELOGPS_EXIT"):
        os._exit(0)
