#!/usr/bin/env python3
"""Write route/routes.json into velogps.kicad_pcb (tracks, vias) and add the copper pours.

Adapted from dsp_slop/tools/route/apply_routes.py. Run with the system Python (pcbnew) under
`ulimit -v 3000000`. Removes the tracks/vias and the router-made zones (name R_*) first; keeps the
placement's rule areas and zones (keep-outs, GND_PATCH_F, GND_In1).
"""
import json, os, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.environ.get('VGPS_PCB') or '/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/velogps.kicad_pcb'
MM = pcbnew.FromMM
W, H = 55.0, 92.0


def seq(x):
    return [x[i] for i in range(len(x))]


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def main():
    routes = json.load(open(os.path.join(HERE, 'routes.json')))
    pours = routes.get('phase') != 'crit'
    board = pcbnew.LoadBoard(PCB)
    for t in seq(board.Tracks()):
        board.Remove(t)
    for z in seq(board.Zones()):
        if z.GetZoneName().startswith('R_'):
            board.Remove(z)
    nets = board.GetNetsByName()
    net = lambda n: nets[n] if nets.has_key(n) else None
    vd, vdr = routes['via']
    for t in routes['tracks']:
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(V(t['x0'], t['y0'])); tr.SetEnd(V(t['x1'], t['y1']))
        tr.SetWidth(MM(t['w']))
        tr.SetLayer(pcbnew.F_Cu if t['layer'] == 'F' else pcbnew.B_Cu)
        tr.SetNet(net(t['net']))
        board.Add(tr)
    for v in routes['vias']:
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(V(v['x'], v['y']))
        via.SetWidth(MM(vd)); via.SetDrill(MM(vdr))
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        via.SetNet(net(v['net']))
        board.Add(via)

    def zone(layer, pts, netname, prio, name, clearance=0.2):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(net(netname))
        z.SetAssignedPriority(prio)
        z.SetZoneName(name)
        z.SetLocalClearance(MM(clearance))
        z.SetMinThickness(MM(0.2))
        z.SetThermalReliefGap(MM(0.25))
        z.SetThermalReliefSpokeWidth(MM(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in pts:
            ol.Append(MM(x), MM(y))
        board.Add(z)

    full = [(0, 0), (W, 0), (W, H), (0, H)]
    if pours:
        zone(pcbnew.F_Cu, full, 'GND', 0, 'R_GND_F')
        zone(pcbnew.B_Cu, full, 'GND', 0, 'R_GND_B')
        zone(pcbnew.In2_Cu, full, '+3V3', 0, 'R_3V3_In2')
        if routes.get('in2_gnd_poly'):
            zone(pcbnew.In2_Cu, routes['in2_gnd_poly'], 'GND', 1, 'R_GND_In2_RF')
    for z in seq(board.Zones()):
        if not z.GetIsRuleArea():
            z.SetLocalClearance(MM(0.2))
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print('applied %d segments, %d vias, pours=%s -> %s' % (len(routes['tracks']), len(routes['vias']), pours, PCB))


if __name__ == '__main__':
    main()
