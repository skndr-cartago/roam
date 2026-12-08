import pcbnew, math
def seq(x): return [x[i] for i in range(len(x))]
b = pcbnew.LoadBoard(__import__('os').environ.get('VGPS_PCB') or '/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/velogps.kicad_pcb')
fps = {f.GetReference(): f for f in seq(b.Footprints())}
def pads(ref): return seq(fps[ref].Pads())
def gap(a, b):
    ba, bb = a.GetBoundingBox(), b.GetBoundingBox()
    dx = max(0, max(ba.GetLeft(), bb.GetLeft()) - min(ba.GetRight(), bb.GetRight()))
    dy = max(0, max(ba.GetTop(), bb.GetTop()) - min(ba.GetBottom(), bb.GetBottom()))
    return pcbnew.ToMM(int(math.hypot(dx, dy)))
PAIRS = [('C202','U201','2'),('C201','U201','2'),('C203','U201','3'),('C302','U301','8'),('C301','U301','8'),('C303','U301','6'),
         ('C503','U501','7'),('C504','U501','3'),('C101','U101','5'),('C102','U102','4'),('C103','U102','3'),('C104','U103','1'),
         ('C105','U103','5'),('C106','U103','5'),('C401','L401','1'),('C402','U401','3'),('C403','U401','3'),('L401','U401','2'),
         ('C404','J401','6'),('C405','J401','7'),('C406','J402','1'),('C407','J402','6'),('C501','J501','4'),('C502','J501','4'),
         ('R303','U301','5'),('C305','U301','11'),('R202','J201','A5'),('R203','J201','B5'),('U202','J201','A6'),('R103','U102','5')]
for c, u, pin in PAIRS:
    tp = [p for p in pads(u) if p.GetNumber() == pin][0]
    net = tp.GetNetname()
    cp = [p for p in pads(c) if p.GetNetname() == net]
    d = min(gap(p, tp) for p in cp) if cp else float('nan')
    print('%-5s -> %s.%-3s %-12s edge-to-edge %.2f mm %s' % (c, u, pin, net[:12], d, '  <-- far' if d > 3 else ''))
