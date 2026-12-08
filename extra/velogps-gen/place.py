"""Build the VeloGPS board: outline, stackup, footprints from the schematic netlist, placement, keep-outs, GND zones.
No tracks (placement milestone). KiCad must not have the board open."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew

def seq(x):
    return [x[i] for i in range(len(x))]
from sexp import parse, find, findall

PROJ = '/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps'
PCB = os.environ.get('VGPS_PCB') or f'{PROJ}/velogps.kicad_pcb'
NET = '/tmp/vgps/velogps.net'
MM = pcbnew.FromMM
W, H, RC = 55.0, 92.0, 4.0

# ref: (x, y, rot_deg)   board origin = top-left corner, y down (same frame as docs/pcb-interfaces.md)
POS = {
    # ---- mounting holes
    'H1': (3, 5, 0), 'H2': (52, 5, 0), 'H3': (3, 34, 0), 'H4': (52, 34, 0), 'H5': (3, 63, 0), 'H6': (52, 80, 0),
    # ---- GNSS zone
    'AE301': (27.35, 10.65, 0),            # feed pin; patch body centred on (27.5, 9.5)
    'U301': (43.05, 8.85, 180),             # RF_IN (11) on the left, facing the patch
    'C305': (37.75, 2.1, 270), 'R302': (39.3, 1.62, 180), 'C304': (40.85, 2.1, 270),
    'C302': (49.4, 7.6, 90), 'C303': (49.4, 9.55, 90), 'C301': (44.5, 2.0, 0),
    'R303': (51.9, 10.4, 90), 'TP301': (49.0, 1.8, 0), 'TP302': (52.0, 14.3, 0),
    'Q301': (42.3, 16.6, 0), 'R301': (39.2, 16.6, 90),
    'D502': (46.5, 17.6, 0), 'R511': (49.3, 17.6, 0),
    'Q502': (8.5, 17.6, 0), 'R510': (11.4, 17.6, 0),
    # ---- top of display zone: FPCs, display power, touch
    'J401': (13.5, 51.5, 90), 'J402': (14.0, 24.0, 0),
    # boost 5 V + VDD selection + 3V3_DISP switch, next to the display FPC J401 (VDD pins 6-8 at x 14.75, y 51.75-52.75)
    'C405': (16.4, 52.2, 90), 'C404': (17.6, 52.2, 90), 'R402': (18.8, 52.2, 90), 'R403': (20.0, 52.2, 90),
    'U401': (22.6, 52.0, 180), 'L401': (26.6, 51.05, 0), 'C401': (29.6, 51.05, 90),
    'C402': (22.0, 55.0, 0), 'C403': (24.5, 55.0, 90), 'Q401': (30.0, 55.6, 0), 'R401': (33.0, 55.6, 90),
    'TP604': (19.6, 57.6, 0),
    'R404': (18.4, 22.6, 0), 'R405': (18.4, 23.8, 0), 'C406': (18.4, 25.0, 0), 'R406': (18.4, 26.2, 0),
    'C407': (18.4, 27.4, 0),
    'TP401': (49.6, 28.6, 0), 'TP402': (52.2, 28.6, 0), 'R407': (47.0, 28.6, 90), 'Q402': (43.2, 28.8, 0),
    'R408': (43.2, 31.6, 0),
    # ---- middle: microSD, accelerometer, extension, debug
    'J501': (10.5, 38.5, 270),             # card slides out toward +x (empty area x 14.5-22.5)
    'R501': (4.4, 37.6, 0), 'R502': (4.4, 38.8, 0), 'R503': (4.4, 40.0, 0), 'R504': (4.4, 41.2, 0),
    'R505': (4.4, 42.4, 0), 'C502': (4.4, 43.6, 0), 'C501': (1.7, 40.0, 90),
    'U501': (27.5, 45.0, 0), 'C503': (30.2, 44.6, 90), 'C504': (25.0, 45.2, 90),
    'J602': (45.0, 43.0, 0), 'J601': (25.5, 61.0, 0),
    # ---- battery, protection, charger, power path (right side)
    'J101': (51.3, 56.6, 90),
    'U101': (45.6, 52.6, 180), 'Q101': (45.6, 56.4, 0), 'R101': (42.0, 51.4, 90), 'C101': (42.0, 53.4, 90),
    'R102': (42.0, 55.6, 90), 'TP601': (42.0, 58.2, 0),
    'U102': (45.6, 61.0, 180), 'C102': (42.0, 61.0, 90), 'C103': (49.8, 63.0, 90), 'R103': (42.0, 63.8, 90),
    'D101': (45.6, 65.4, 0), 'Q102': (45.6, 69.0, 0), 'R104': (42.0, 69.0, 90), 
    'TP602': (49.8, 70.6, 0),
    'R105': (40.3, 51.4, 90), 'R106': (40.3, 53.4, 90), 'C107': (40.3, 55.4, 90),
    'R107': (39.4, 70.2, 90), 'R108': (40.8, 70.2, 90),
    # ---- LDO, ESP32 and its parts
    # LDO next to the power path (VSYS stays local), VIN on the right toward D101/Q102
    'U103': (37.4, 64.4, 180), 'C104': (40.4, 64.6, 90), 'C105': (34.2, 64.6, 90), 'C106': (36.6, 67.0, 0),
    'TP603': (32.2, 66.8, 0),
    'U201': (10.0, 79.05, 180),
    'C202': (21.0, 83.0, 0), 'C201': (23.6, 83.0, 0),
    'R201': (24.2, 78.0, 0), 'C203': (24.2, 79.4, 0),
    'R204': (22.3, 72.6, 0), 'R205': (22.3, 73.8, 0), 'R206': (22.3, 75.0, 0),
    'TP605': (21.6, 77.2, 0),
    # ---- USB-C (front face 1.4 mm outside the bottom edge), ESD, CC
    'J201': (46.5, 88.41, 0), 'U202': (47.0, 82.2, 0), 'R202': (49.6, 84.0, 90), 'R203': (50.6, 84.0, 90),
    # ---- buzzer, buttons
    'BZ501': (39.5, 78.0, 0), 'Q501': (31.6, 76.8, 0), 'D501': (31.6, 80.2, 0), 'R506': (28.8, 76.8, 90),
    'SW501': (53.0, 45.0, 270), 'R507': (48.6, 45.0, 90),
    'SW502': (23.0, 88.0, 90), 'R508': (27.4, 86.6, 90),
    'SW503': (38.0, 88.0, 90), 'R509': (33.6, 86.6, 90),
}

EMPTY = ('(kicad_pcb (version 20241229) (generator "pcbnew") (generator_version "10.0") (general (thickness 1.0) (legacy_teardrops no)) '
         '(paper "A4") (layers (0 "F.Cu" signal) (4 "In1.Cu" signal) (6 "In2.Cu" signal) (2 "B.Cu" signal) (9 "F.Adhes" user "F.Adhesive") '
         '(11 "B.Adhes" user "B.Adhesive") (13 "F.Paste" user) (15 "B.Paste" user) (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen") '
         '(1 "F.Mask" user) (3 "B.Mask" user) (17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments") (25 "Edge.Cuts" user) '
         '(27 "Margin" user) (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard") (35 "F.Fab" user) (33 "B.Fab" user)) '
         '(setup (pad_to_mask_clearance 0)) (net 0 ""))\n')

def load_overrides():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'route', 'pos_override.json')
    return json.load(open(f)) if os.path.exists(f) else {}

def load_netlist():
    t = parse(open(NET).read())[0]
    comps = {}
    for c in findall(find(t, 'components'), 'comp'):
        ref = find(c, 'ref')[1]
        fields = {}
        fl = find(c, 'fields')
        if fl:
            for f in findall(fl, 'field'):
                fields[find(f, 'name')[1]] = f[2] if len(f) > 2 else ''
        sp = find(c, 'sheetpath')
        props = {p[1][1] if isinstance(p[1], list) else '': p for p in findall(c, 'property')}
        comps[ref] = dict(value=find(c, 'value')[1], fp=find(c, 'footprint')[1] if find(c, 'footprint') else '',
                          fields=fields, sheet_names=find(sp, 'names')[1], sheet_ts=find(sp, 'tstamps')[1],
                          ts=find(c, 'tstamps')[1],
                          props={find(p, 'name')[1]: (find(p, 'value')[1] if find(p, 'value') else '')
                                 for p in findall(c, 'property')})
    pin_net = {}
    for n in findall(find(t, 'nets'), 'net'):
        name = find(n, 'name')[1]
        for x in findall(n, 'node'):
            pin_net[(find(x, 'ref')[1], find(x, 'pin')[1])] = name
    return comps, pin_net

def fp_lib_path(lib):
    if lib == 'velogps_parts': return f'{PROJ}/lib/velogps_parts.pretty'
    return f'/usr/share/kicad/footprints/{lib}.pretty'

def outline(board):
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1]))); s.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05)); board.Add(s)
    def arc(c, start, ang):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetCenter(pcbnew.VECTOR2I(MM(c[0]), MM(c[1]))); s.SetStart(pcbnew.VECTOR2I(MM(start[0]), MM(start[1])))
        s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05)); board.Add(s)
    r = RC
    seg((r, 0), (W - r, 0)); seg((W, r), (W, H - r)); seg((W - r, H), (r, H)); seg((0, H - r), (0, r))
    arc((W - r, r), (W - r, 0), 90); arc((W - r, H - r), (W, H - r), 90)
    arc((r, H - r), (r, H), 90); arc((r, r), (0, r), 90)

def poly(pts):
    sp = pcbnew.SHAPE_POLY_SET(); sp.NewOutline()
    for x, y in pts: sp.Append(MM(x), MM(y))
    return sp

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def circle_pts(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def zone(board, layers, pts, net=None, name='', keepout=None, priority=0, clearance=0.25):
    z = pcbnew.ZONE(board)
    ls = pcbnew.LSET()
    for l in layers: ls.AddLayer(l)
    z.SetLayerSet(ls)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts: ol.Append(MM(x), MM(y))
    if name: z.SetZoneName(name)
    if keepout is not None:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(keepout.get('tracks', True)); z.SetDoNotAllowVias(keepout.get('vias', True))
        z.SetDoNotAllowPads(keepout.get('pads', True)); z.SetDoNotAllowZoneFills(keepout.get('fill', True))
        z.SetDoNotAllowFootprints(keepout.get('footprints', False))
    else:
        z.SetNet(net); z.SetAssignedPriority(priority); z.SetLocalClearance(MM(clearance))
        z.SetMinThickness(MM(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3))
    board.Add(z)
    return z

def build():
    comps, pin_net = load_netlist()
    OVR = load_overrides()
    if OVR: print('position overrides:', ' '.join(sorted(OVR)))
    open(PCB, 'w').write(EMPTY)
    board = pcbnew.LoadBoard(PCB)
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(MM(1.0))
    ds.m_MinClearance = MM(0.1); ds.m_TrackMinWidth = MM(0.1); ds.m_ViasMinSize = MM(0.45)
    ds.m_MinThroughDrill = MM(0.2); ds.m_CopperEdgeClearance = MM(0.3); ds.m_HoleClearance = MM(0.2)
    ds.m_HoleToHoleMin = MM(0.25); ds.m_SilkClearance = MM(0.0)
    board.SetLayerName(pcbnew.In1_Cu, 'In1.Cu'); board.SetLayerName(pcbnew.In2_Cu, 'In2.Cu')
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER); board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    outline(board)

    nets = {}
    for name in sorted(set(pin_net.values())):
        ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); nets[name] = ni

    missing = []
    for ref, c in sorted(comps.items()):
        lib, name = c['fp'].split(':')
        fp = pcbnew.FootprintLoad(fp_lib_path(lib), name)
        if fp is None:
            missing.append(ref); continue
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref); fp.SetValue(c['value'])
        for k, v in c['fields'].items():
            if k in ('Footprint', 'Datasheet', 'Description'): continue
            fp.SetField(k, v)
            f = fp.GetField(k)
            if f: f.SetVisible(False); f.SetLayer(pcbnew.F_Fab)
        fp.SetPath(pcbnew.KIID_PATH(c['sheet_ts'] + c['ts']))
        fp.SetSheetname(c['sheet_names']); fp.SetSheetfile(c['props'].get('Sheetfile', ''))
        if 'dnp' in c['props']: fp.SetDNP(True)
        if 'exclude_from_bom' in c['props']: fp.SetExcludedFromBOM(True)
        x, y, rot = OVR.get(ref) or POS.get(ref, (70 + len(missing) * 3, 10, 0))
        if ref not in POS: missing.append(ref)
        board.Add(fp)
        fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        fp.SetOrientationDegrees(rot)
        for p in seq(fp.Pads()):
            n = pin_net.get((ref, p.GetNumber()))
            if n: p.SetNet(nets[n])
        # small, tidy reference text on silk
        rf = fp.Reference(); rf.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); rf.SetTextThickness(MM(0.12))
        rf.SetLayer(pcbnew.F_Fab)  # dense board under the display: designators on the assembly drawing
        if fp.HasField('Description'): fp.GetField('Description').SetText('')
        fp.Value().SetVisible(False)

    # ---- automatic orientation of movable 2-pad parts: keep the axis, flip 180 deg if it shortens
    # the links to the other pads of the same nets (GND/+3V3 go to planes and are ignored)
    FIXED = {'J101', 'J201', 'J401', 'J402', 'J501', 'J601', 'J602', 'SW501', 'SW502', 'SW503', 'BZ501', 'AE301',
             'U201', 'U301', 'D502', 'Q502', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6'}
    def pads_of(fp):
        return [(p.GetNumber(), p.GetNetname(), pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))
                for p in seq(fp.Pads())]
    allfp = {f.GetReference(): f for f in seq(board.Footprints())}
    def netpads(exclude):
        d = {}
        for r_, f in allfp.items():
            if r_ == exclude:
                continue
            for num, net, x, y in pads_of(f):
                if net and net not in ('GND', '+3V3') and not net.startswith('unconnected'):
                    d.setdefault(net, []).append((x, y))
        return d
    flips = []
    for ref, fp in sorted(allfp.items()):
        if ref in FIXED or ref.startswith('TP') or len([p for p in seq(fp.Pads()) if p.GetNumber()]) != 2:
            continue
        others = netpads(ref)
        def cost():
            c = 0.0
            for num, net, x, y in pads_of(fp):
                if net in others:
                    c += min(math.hypot(x - ox, y - oy) for ox, oy in others[net])
            return c
        c0 = cost()
        fp.SetOrientationDegrees(fp.GetOrientationDegrees() + 180)
        if cost() < c0 - 0.3:
            flips.append(ref)
        else:
            fp.SetOrientationDegrees(fp.GetOrientationDegrees() - 180)
    print('auto-flipped (180 deg):', ' '.join(flips))
    gnd = nets['GND']
    F, B, I1, I2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
    # ---- ESP32 antenna keep-out: all copper layers, no footprints (module body excepted by construction)
    zone(board, [F, I1, I2, B], rect(0, 85.4, 19.6, 92.6), name='KEEPOUT_ESP32_ANTENNA',
         keepout=dict(tracks=True, vias=True, pads=True, fill=True, footprints=False))
    # ---- LC76G inner pads (19-28) area under the GNSS module: no F.Cu tracks/vias (footprint compatibility)
    zone(board, [F], rect(43.05 - 3.2, 8.85 - 3.9, 43.05 + 3.2, 8.85 + 3.9), name='KEEPOUT_LC76G_INNER_PADS',
         keepout=dict(tracks=True, vias=True, pads=False, fill=False, footprints=False))
    # ---- solid F.Cu GND under the patch (patch rests on the ground plane), no tracks on F.Cu there
    zone(board, [F], rect(18.0, 0.4, 37.0, 19.0), net=gnd, name='GND_PATCH_F', priority=10, clearance=0.2)
    zone(board, [F], rect(18.3, 0.6, 36.7, 18.7), name='KEEPOUT_PATCH_TRACKS_F',
         keepout=dict(tracks=True, vias=False, pads=False, fill=False, footprints=False))
    # ---- inner ground plane (whole board, minus antenna keep-out which overrides)
    board_pts = rect(0, 0, W, H)
    zone(board, [I1], board_pts, net=gnd, name='GND_In1', priority=0, clearance=0.2)
    # ---- In2 GND under the GNSS zone (reference for the B.Cu RF feed line); rest of In2 left for power planes
    # ---- mounting holes: Ø5 copper keep-out on all layers
    for h in ('H1', 'H2', 'H3', 'H4', 'H5', 'H6'):
        x, y, _ = POS[h]
        zone(board, [F, I1, I2, B], circle_pts(x, y, 2.5), name='KEEPOUT_' + h,
             keepout=dict(tracks=True, vias=True, pads=False, fill=True, footprints=False))
    # ---- side-membrane retaining lips (enclosure): nothing taller than 0.2 mm
    for i, (y0, y1) in enumerate(((37.8, 40.0), (50.0, 52.2))):
        zone(board, [F], rect(54.5, y0, 55.0, y1), name='KEEPOUT_MEMBRANE_LIP_%d' % (i + 1),
             keepout=dict(tracks=False, vias=False, pads=True, fill=False, footprints=True))
    # ---- documentation layers: display outline and zones
    def dwg(pts, layer=pcbnew.Dwgs_User, w=0.1):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1]))); s.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
            s.SetLayer(layer); s.SetWidth(MM(w)); board.Add(s)
    dwg(rect(6.1, 20.1, 48.9, 82.9))                       # display outline (components <= 3.3 mm)
    dwg(rect(18.5, 0.5, 36.5, 18.5), pcbnew.Cmts_User)     # patch body
    def txt(s, x, y, layer=pcbnew.Dwgs_User, size=1.0):
        t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); board.Add(t)
    txt('ECRAN 42.82x62.8 (h <= 3.3 mm dessous)', 27.5, 50.5)
    txt('ANTENNE ESP32 : keep-out toutes couches', 10.0, 93.5)

    board.Save(PCB)
    return missing

if __name__ == '__main__':
    m = build()
    print('placed; refs without explicit position:', m)
