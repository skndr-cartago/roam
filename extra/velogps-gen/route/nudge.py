#!/usr/bin/env python3
"""Nudge movable parts that block failed connections (move 0.25-1.5 mm or rotate), for the next routing pass.

Reads geom.json (positions, courtyards, pads) and the router log (FAILED lines); updates pos_override.json,
which place.py applies. Fixed parts (connectors, buttons, buzzer, antenna, modules, holes, LED/ALS, test pads
placed for the enclosure) never move.
"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = sys.argv[1] if len(sys.argv) > 1 else '/tmp/vgps/router_all.log'
FIXED = {'J101', 'J201', 'J401', 'J402', 'J501', 'J601', 'J602', 'SW501', 'SW502', 'SW503', 'BZ501', 'AE301',
         'U201', 'U301', 'U202', 'D502', 'Q502', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'R302', 'C304', 'C305'}
W, H = 55.0, 92.0
KEEP = [(0.0, 85.4, 19.6, 92.6), (18.3, 0.6, 36.7, 18.7), (39.85, 4.95, 46.25, 12.75)]
HOLES = [(3, 5), (52, 5), (3, 34), (52, 34), (3, 63), (52, 80)]

geom = json.load(open(os.path.join(HERE, 'geom.json')))
fps = geom['fps']
ovr_f = os.path.join(HERE, 'pos_override.json')
ovr = json.load(open(ovr_f)) if os.path.exists(ovr_f) else {}
pads = {(p['ref'], p['num']): p for p in geom['pads']}

def boxes_overlap(a, b, gap=0.05):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])

def seg_box_dist(p, q, box):
    # sample the segment, distance to the box
    best = 1e9
    for t in range(21):
        x, y = p[0] + (q[0] - p[0]) * t / 20, p[1] + (q[1] - p[1]) * t / 20
        dx = max(box[0] - x, 0, x - box[2]); dy = max(box[1] - y, 0, y - box[3])
        best = min(best, math.hypot(dx, dy))
    return best

def box_ok(ref, box):
    if box[0] < 0.3 or box[1] < 0.3 or box[2] > W - 0.3 or box[3] > H - 0.3:
        return False
    for k in KEEP:
        if boxes_overlap(box, k, 0):
            return False
    for hx, hy in HOLES:
        cx, cy = min(max(hx, box[0]), box[2]), min(max(hy, box[1]), box[3])
        if math.hypot(cx - hx, cy - hy) < 2.55:
            return False
    for r, f in fps.items():
        if r != ref and f.get('crtyd') and boxes_overlap(box, f['crtyd']):
            return False
    return True

fails = []
for line in open(LOG):
    m = re.match(r'\s*FAILED (.+?): (\S+)\.(\S+) -> (\S+)\.(\S+)', line)
    if m:
        fails.append((m.group(1), (m.group(2), m.group(3)), (m.group(4), m.group(5))))
moved = []
for net, a, b in fails:
    pa, pb = pads.get(a), pads.get(b)
    if not pa or not pb:
        continue
    P, Q = (pa['x'], pa['y']), (pb['x'], pb['y'])
    L = math.hypot(Q[0] - P[0], Q[1] - P[1]) or 1.0
    nx, ny = -(Q[1] - P[1]) / L, (Q[0] - P[0]) / L
    blockers = [r for r, f in fps.items()
                if r not in FIXED and r not in (a[0], b[0]) and not r.startswith('TP') and f.get('crtyd')
                and f.get('npads', 9) <= 4 and r not in moved and seg_box_dist(P, Q, f['crtyd']) < 0.6]
    blockers.sort(key=lambda r: seg_box_dist(P, Q, fps[r]['crtyd']))
    for r in blockers[:3]:
        f = fps[r]
        lim = 1.0 if r.startswith('C') else 1.5
        done = False
        for d in (0.5, -0.5, 1.0, -1.0, 1.5, -1.5):
            if abs(d) > lim:
                continue
            dx, dy = round(nx * d * 4) / 4, round(ny * d * 4) / 4
            box = [f['crtyd'][0] + dx, f['crtyd'][1] + dy, f['crtyd'][2] + dx, f['crtyd'][3] + dy]
            if box_ok(r, box):
                ovr[r] = [round(f['x'] + dx, 3), round(f['y'] + dy, 3), f['rot']]
                f['crtyd'] = box; f['x'] += dx; f['y'] += dy
                moved.append(r); done = True
                print('move %-6s by (%.2f, %.2f) to clear %s' % (r, dx, dy, net))
                break
        if not done and f.get('npads') == 2:
            # rotate 90 degrees about its centre
            cx, cy = (f['crtyd'][0] + f['crtyd'][2]) / 2, (f['crtyd'][1] + f['crtyd'][3]) / 2
            hw, hh = (f['crtyd'][2] - f['crtyd'][0]) / 2, (f['crtyd'][3] - f['crtyd'][1]) / 2
            box = [cx - hh, cy - hw, cx + hh, cy + hw]
            if box_ok(r, box):
                ovr[r] = [f['x'], f['y'], (f['rot'] + 90) % 360]
                f['crtyd'] = box; f['rot'] = (f['rot'] + 90) % 360
                moved.append(r)
                print('rotate %-6s 90 deg to clear %s' % (r, net))
json.dump(ovr, open(ovr_f, 'w'), indent=1)
print('%d failures, %d parts nudged, %d overrides in total' % (len(fails), len(moved), len(ovr)))
