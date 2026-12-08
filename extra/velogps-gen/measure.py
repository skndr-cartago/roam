import pcbnew, json
def seq(x): return [x[i] for i in range(len(x))]
b = pcbnew.LoadBoard(__import__('os').environ.get('VGPS_PCB') or '/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/velogps.kicad_pcb')
out = {}
for f in seq(b.Footprints()):
    r = f.GetReference()
    p = f.GetPosition()
    try:
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        cy = [pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())]
    except Exception:
        cy = None
    pads = {}
    for pd in seq(f.Pads()):
        q = pd.GetPosition(); pads.setdefault(pd.GetNumber(), []).append((round(pcbnew.ToMM(q.x), 3), round(pcbnew.ToMM(q.y), 3)))
    out[r] = dict(x=round(pcbnew.ToMM(p.x), 3), y=round(pcbnew.ToMM(p.y), 3), rot=f.GetOrientationDegrees(),
                  crtyd=[round(v, 2) for v in cy] if cy else None, dnp=f.IsDNP(), pads=pads, fp=str(f.GetFPID().GetLibItemName()))
json.dump(out, open('/tmp/vgps/measure.json', 'w'), indent=1)
for r in ['H1','H2','H3','H4','H5','H6','AE301','U301','U201','J201','SW501','SW502','SW503','BZ501','Q502','D502','J401','J402','J101','J501','J601','J602','TP401','TP402']:
    d = out[r]; print(r, d['x'], d['y'], d['rot'], d['crtyd'])
print('J401 pad1', out['J401']['pads']['1'], 'pad10', out['J401']['pads']['10'])
print('J402 pad1', out['J402']['pads']['1'], 'pad6', out['J402']['pads']['6'])
print('AE301 feed', out['AE301']['pads']['1'])
