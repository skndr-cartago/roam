#!/usr/bin/env python3
"""Export pad geometry + nets of velogps.kicad_pcb to geom.json for the grid router.

Adapted from dsp_slop/tools/route/export_geom.py. Run with the system Python (pcbnew),
under `ulimit -v 3000000`. Board origin is the top-left corner of the outline (0,0).
"""
import json, os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.environ.get('VGPS_PCB') or '/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/velogps.kicad_pcb'
OUT = os.path.join(HERE, 'geom.json')

def seq(x):
    return [x[i] for i in range(len(x))]

def mm(v):
    return pcbnew.ToMM(v)

def main():
    board = pcbnew.LoadBoard(PCB)
    data = {'origin': [0.0, 0.0], 'W': 55.0, 'H': 92.0, 'R': 4.0, 'pads': [], 'fps': {}}
    for fp in seq(board.Footprints()):
        fx, fy = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
        try:
            cb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
            cy = [mm(cb.GetLeft()), mm(cb.GetTop()), mm(cb.GetRight()), mm(cb.GetBottom())]
        except Exception:
            cy = None
        data['fps'][fp.GetReference()] = {'x': fx, 'y': fy, 'rot': fp.GetOrientationDegrees(), 'crtyd': cy,
                                          'npads': len([p for p in seq(fp.Pads()) if p.GetNumber()])}
        for pad in seq(fp.Pads()):
            on_f, on_b = pad.IsOnLayer(pcbnew.F_Cu), pad.IsOnLayer(pcbnew.B_Cu)
            if not (on_f or on_b):
                continue
            bb = pad.GetBoundingBox()
            shape = pad.GetShape(pcbnew.F_Cu if on_f else pcbnew.B_Cu)
            drill = pad.GetDrillSize()
            data['pads'].append({
                'ref': fp.GetReference(), 'num': pad.GetNumber(), 'net': pad.GetNetname(),
                'x': mm(pad.GetPosition().x), 'y': mm(pad.GetPosition().y),
                'x0': mm(bb.GetX()), 'y0': mm(bb.GetY()), 'x1': mm(bb.GetRight()), 'y1': mm(bb.GetBottom()),
                'circle': shape == pcbnew.PAD_SHAPE_CIRCLE or shape == pcbnew.PAD_SHAPE_OVAL and abs(bb.GetWidth() - bb.GetHeight()) < 10,
                'layers': (['F'] if on_f else []) + (['B'] if on_b else []),
                'tht': drill.x > 0, 'npth': pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH,
                'fp': [fx, fy],
            })
    json.dump(data, open(OUT, 'w'), indent=0)
    print('exported %d pads, %d footprints -> %s' % (len(data['pads']), len(data['fps']), OUT))

if __name__ == '__main__':
    main()
