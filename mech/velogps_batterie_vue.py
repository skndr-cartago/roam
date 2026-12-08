"""Vues de détail batterie + fils (contexte coques, avec/sans carte).
   env -u DISPLAY -u WAYLAND_DISPLAY QT_QPA_PLATFORM=offscreen /usr/bin/freecad mech/velogps_batterie_vue.py"""
import os, sys
os.environ["VELOGPS_DETAIL"]="1"
HERE="/home/skndr/WS/TunisianEmbedded/projects/gps/mech"
src=open(HERE+"/velogps_case.py",encoding="utf-8").read(); src=src[:src.index("try:\n    main()")]
exec(compile(src,"velogps_case.py","exec"))
HERE="/home/skndr/WS/TunisianEmbedded/projects/gps/mech"; PCB_STEP="/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/velogps.step"
import FreeCADGui, ImportGui
App.ParamGet("User parameter:BaseApp/Preferences/Mod/Import").SetInt("ImportMode", 0)
doc=App.newDocument("bv"); objs=[]
parts={}
parts.update(build_battery())
parts["mousse"]=rr_prism(0, BATT_CY, BATT_W, BATT_L, 1.0, T_FLOOR, Z_BATT0)
parts["coque_arriere"]=build_back(); parts["joint_torique"]=build_oring()
# coque avant coupée au-dessus du PCB pour voir le passage des fils
fa=build_front(); parts["coque_avant"]=fa.common(box(-40,40,-60,60,-1,Z_PCB_TOP+4.2))
for n,s in parts.items():
    o=doc.addObject("Part::Feature",n); o.Shape=s; o.ViewObject.ShapeColor=color_of(n); objs.append(o)
tmp=App.newDocument("t"); ImportGui.insert(PCB_STEP,tmp.Name); tmp.recompute()
mv=App.Placement(V(PCB_OX,PCB_OY,Z_PCB_BOT),App.Rotation())
for k,o in enumerate(tmp.Objects):
    if o.TypeId!="Part::Feature" or o.Shape.isNull() or not o.Shape.Solids: continue
    sh=o.Shape.copy(); sh.Placement=mv.multiply(o.getGlobalPlacement())
    b=sh.BoundBox
    n=doc.addObject("Part::Feature","c%03d"%k); n.Shape=sh
    try: n.ViewObject.ShapeColor=o.ViewObject.ShapeColor; n.ViewObject.DiffuseColor=o.ViewObject.DiffuseColor
    except Exception: pass
    n.Visibility=True; objs.append(n)
doc.recompute()
ImportGui.export(objs, HERE+"/velogps_batterie_fils.step")
# variante sans carte (fils visibles par-dessus)
ImportGui.export([o for o in objs if not (o.Name[0]=="c" and o.Name[1:].isdigit())], HERE+"/velogps_batterie_fils_sans_carte.step")
ImportGui.export([o for o in objs if o.Name in ("batterie","batterie_circuit","batterie_languettes","fil_rouge","fil_noir","fiche_batterie","mousse","joint_torique")],
                 HERE+"/velogps_batterie_fils_seuls.step")
os._exit(0)
