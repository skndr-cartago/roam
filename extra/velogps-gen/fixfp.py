# Normalise imported footprints in the project library (rename mechanical pads, courtyards, 3D paths)
import pcbnew, os, glob
LIB='/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/lib/velogps_parts.pretty'
REN={
 'FPC-SMD_P0.5-10P_FGS-XJ-H2.0':{'11':'MP','12':'MP'},
 'FPC-SMD_6P-P0.50_HC-FPC-05-09-6RLTAG':{'7':'MP','8':'MP'},
 'CONN-SMD_2P-P1.25_XUNPU_WAFER-MX1.25-2PWB':{'3':'MP','4':'MP'},
 'SW-SMD_2P-TS24CA':{'3':'','4':''},
 'BUZ-SMD_4P-L8.5-W8.5-P8.50-BR':{'4':'2','2':'','3':''},
 'SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5':{'1':'1','2':'1','3':'2','4':'2'},
 'TF-SMD_TF-018':{'10':'SH'},
}
for path in glob.glob(LIB+'/*.kicad_mod'):
    name=os.path.basename(path)[:-10]
    fp=pcbnew.FootprintLoad(LIB,name)
    for p in [fp.Pads()[i] for i in range(len(fp.Pads()))]:
        n=p.GetNumber()
        if name in REN and n in REN[name]:
            p.SetNumber(REN[name][n])
            if REN[name][n]=='' : p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    # remove old courtyard, rebuild from bbox of pads + body graphics
    bb=None
    for it in [fp.GraphicalItems()[i] for i in range(len(fp.GraphicalItems()))]:
        ly=it.GetLayer()
        if ly in (pcbnew.F_CrtYd,pcbnew.B_CrtYd): fp.Remove(it); continue
    for p in [fp.Pads()[i] for i in range(len(fp.Pads()))]:
        b=p.GetBoundingBox()
        bb=b if bb is None else (bb.Merge(b) or bb)
    for it in [fp.GraphicalItems()[i] for i in range(len(fp.GraphicalItems()))]:
        if it.GetLayer() in (pcbnew.F_SilkS,pcbnew.F_Fab) and it.GetClass()!='PCB_TEXT':
            bb.Merge(it.GetBoundingBox())
    m=pcbnew.FromMM(0.25)
    bb.Inflate(m)
    r=pcbnew.PCB_SHAPE(fp); r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(bb.GetOrigin()); r.SetEnd(bb.GetEnd()); r.SetLayer(pcbnew.F_CrtYd); r.SetWidth(pcbnew.FromMM(0.05))
    fp.Add(r)
    for mdl in fp.Models():
        mdl.m_Filename='${KIPRJMOD}/lib/velogps_parts.3dshapes/'+os.path.basename(mdl.m_Filename).replace('.wrl','.step')
    fp.SetFPID(pcbnew.LIB_ID('velogps_parts',name))
    pcbnew.FootprintSave(LIB,fp)
    print(name, sorted(set(p.GetNumber() for p in [fp.Pads()[i] for i in range(len(fp.Pads()))])), '%.2fx%.2f'%(pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight())))
