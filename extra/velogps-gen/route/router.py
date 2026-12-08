#!/usr/bin/env python3
"""Grid router (A*) for the VeloGPS board — adapted from dsp_slop/tools/route/router.py.

Reads geom.json (export_geom.py), writes routes.json (apply_routes.py).
Run with route/.venv/bin/python (numpy + scipy).  PHASE=crit|power|all (cumulative).

Stack: F.Cu signal / In1 GND plane / In2 +3V3 plane (+ a GND strip under the GNSS RF line) / B.Cu signal.
  * GND and +3V3 are not routed: each SMD pad gets a short track + via to its plane.
  * Crucial tracks are explicit geometry (no A*): USB D+/D- pair (90 ohm), GNSS RF line (50 ohm CPWG)
    with a GND via fence.
  * Power nets then signals: MST per net, A* on a 0.05 mm grid, F.Cu preferred, B.Cu dearer
    (and dearer still under the battery), vias cost extra.
"""
import heapq, json, math, os, sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
PHASE = os.environ.get('PHASE', 'all')
RES = 0.05
CLR = 0.15
EDGE = 0.3
VIA_D, VIA_DRILL = 0.45, 0.25
VIA_R = VIA_D / 2
SIG_W, FINE_W, PWR_W = 0.2, 0.15, 0.5
USB_W, USB_GAP = 0.26, 0.165
RF_W, RF_GAP = 0.38, 0.20
VIA_COST = 1.5
VIA_COST_DISP = 4.0      # vias under the display cut the In1 plane: dearer there
CHAMFER = 0.8
MAX_DIAG = 2.0
B_MULT, B_MULT_BATT = 1.5, 4.0
TOL = 1e-6
KEEP = 10 ** 6          # occupancy id of keep-out areas

PLANE = {'GND': 'In1', '+3V3': 'In2'}
POWER = {'VBUS', 'VBAT', 'BAT-', 'VSYS', '+3V3_GNSS', '+3V3_DISP', '+5V', 'VDD_LCD', 'Net-(U401-LX)'}
USBP, USBN = 'Net-(U201-USB_D+)', 'Net-(U201-USB_D-)'
RF_NETS = {'Net-(AE301-A)', 'Net-(U301-RF_IN)'}

# keep-outs (same as place.py)
KEEP_BOTH = [('rect', 0.0, 85.4, 19.6, 92.6)]                       # ESP32 antenna, all copper
KEEP_F = [('rect', 18.3, 0.6, 36.7, 18.7),                          # under the GNSS patch: no F.Cu track
          ('rect', 43.05 - 3.2, 8.85 - 3.9, 43.05 + 3.2, 8.85 + 3.9)]  # LC76G inner pads: F.Cu free
HOLES = [(3, 5), (52, 5), (3, 34), (52, 34), (3, 63), (52, 80)]
HOLE_KEEP_R = 2.5
BATTERY_Y = (20.5, 70.5)


class Grid:
    def __init__(self, geom):
        self.W, self.H, self.R = geom['W'], geom['H'], geom['R']
        self.nx, self.ny = int(round(self.W / RES)) + 1, int(round(self.H / RES)) + 1
        self.occ = np.full((2, self.ny, self.nx), -1, dtype=np.int32)
        xs = np.arange(self.nx) * RES
        ys = np.arange(self.ny) * RES
        self.X, self.Y = np.meshgrid(xs, ys)
        # distance to the rounded-rectangle outline (negative outside)
        R = self.R
        cx = np.clip(self.X, R, self.W - R)
        cy = np.clip(self.Y, R, self.H - R)
        corner = (self.X < R) | (self.X > self.W - R)
        corner &= (self.Y < R) | (self.Y > self.H - R)
        d_rect = np.minimum(np.minimum(self.X, self.W - self.X), np.minimum(self.Y, self.H - self.Y))
        d_corner = R - np.hypot(self.X - cx, self.Y - cy)
        self.edge_d = np.where(corner, d_corner, d_rect)
        self.net_ids = {}
        self.bmult = np.where((self.Y > BATTERY_Y[0]) & (self.Y < BATTERY_Y[1]), B_MULT_BATT, B_MULT).astype(np.float32)

    def nid(self, net, uniq=None):
        key = net if net else '__nc_%s' % uniq
        if key not in self.net_ids:
            self.net_ids[key] = len(self.net_ids)
        return self.net_ids[key]

    def cell(self, x, y):
        return int(round(x / RES)), int(round(y / RES))

    def window(self, x0, y0, x1, y1):
        i0, j0 = max(0, int(math.floor(x0 / RES)) - 1), max(0, int(math.floor(y0 / RES)) - 1)
        i1, j1 = min(self.nx, int(math.ceil(x1 / RES)) + 2), min(self.ny, int(math.ceil(y1 / RES)) + 2)
        return i0, j0, i1, j1

    def paint_rect(self, layer, x0, y0, x1, y1, nid):
        i0, j0, i1, j1 = self.window(x0, y0, x1, y1)
        X, Y = self.X[j0:j1, i0:i1], self.Y[j0:j1, i0:i1]
        e = 1e-4
        m = (X > x0 + e) & (X < x1 - e) & (Y > y0 + e) & (Y < y1 - e)
        self.occ[layer, j0:j1, i0:i1][m] = nid

    def paint_circle(self, layer, cx, cy, r, nid):
        i0, j0, i1, j1 = self.window(cx - r, cy - r, cx + r, cy + r)
        X, Y = self.X[j0:j1, i0:i1], self.Y[j0:j1, i0:i1]
        m = (X - cx) ** 2 + (Y - cy) ** 2 < (r - 1e-4) ** 2
        self.occ[layer, j0:j1, i0:i1][m] = nid

    def paint_seg(self, layer, x0, y0, x1, y1, w, nid):
        r = w / 2
        i0, j0, i1, j1 = self.window(min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r)
        X, Y = self.X[j0:j1, i0:i1], self.Y[j0:j1, i0:i1]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = np.zeros_like(X) if L2 == 0 else np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1)
        d2 = (X - (x0 + t * dx)) ** 2 + (Y - (y0 + t * dy)) ** 2
        self.occ[layer, j0:j1, i0:i1][d2 < (r - 1e-4) ** 2] = nid

    def clearance_maps(self, nid):
        out = []
        for L in (0, 1):
            other = (self.occ[L] != -1) & (self.occ[L] != nid)
            out.append(ndimage.distance_transform_edt(~other) * RES - RES)
        return out


def simplify(pts):
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = out[-1], pts[k], pts[k + 1]
        if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) > 1e-9:
            out.append(pts[k])
    out.append(pts[-1])
    return out


def offset_polyline(pts, d):
    """Mitred offset of a polyline by d (left of travel direction = positive)."""
    segs = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        segs.append(((x0 + nx * d, y0 + ny * d), (x1 + nx * d, y1 + ny * d)))
    out = [segs[0][0]]
    for (a0, a1), (b0, b1) in zip(segs, segs[1:]):
        # intersection of the two offset lines
        x1, y1 = a0; x2, y2 = a1; x3, y3 = b0; x4, y4 = b1
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12:
            out.append(a1)
        else:
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            out.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    out.append(segs[-1][1])
    return [(round(x, 4), round(y, 4)) for x, y in out]


def plen(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


class Router:
    def __init__(self, geom):
        self.geom = geom
        self.g = Grid(geom)
        self.pads = geom['pads']
        self.tracks, self.vias, self.failed, self.notes = [], [], [], []
        self.plane_orphans = []
        self.fence = []
        for k, p in enumerate(self.pads):
            p['nid'] = self.g.nid(p['net'], k)
            p['fine'] = min(p['x1'] - p['x0'], p['y1'] - p['y0']) < 0.35
            p['ax'], p['ay'] = p['x'], p['y']
        self.keep_nid = KEEP
        g = self.g
        for (_, x0, y0, x1, y1) in KEEP_BOTH:
            for L in (0, 1):
                g.paint_rect(L, x0, y0, x1, y1, KEEP)
        for (_, x0, y0, x1, y1) in KEEP_F:
            g.paint_rect(0, x0, y0, x1, y1, KEEP)
        for (hx, hy) in HOLES:
            for L in (0, 1):
                g.paint_circle(L, hx, hy, HOLE_KEEP_R, KEEP)
        for p in self.pads:
            infl = RES + (0.06 if p.get('npth') else 0.0)
            for L in self.layers(p):
                if p['circle']:
                    g.paint_circle(L, p['x'], p['y'], (p['x1'] - p['x0']) / 2 + infl, p['nid'])
                else:
                    g.paint_rect(L, p['x0'] - infl, p['y0'] - infl, p['x1'] + infl, p['y1'] + infl, p['nid'])
        # drilled holes (vias, THT pads): hole-to-hole spacing
        self.holemap = np.zeros((g.ny, g.nx), bool)
        for p in self.pads:
            if p['tht']:
                i, j = g.cell(p['x'], p['y']); self.holemap[j, i] = True
        self._hole_dist = None
        # mask of all pad copper (any net), for via-in-pad avoidance
        padmask = np.zeros((g.ny, g.nx), bool)
        for p in self.pads:
            i0, j0, i1, j1 = g.window(p['x0'], p['y0'], p['x1'], p['y1'])
            X, Y = g.X[j0:j1, i0:i1], g.Y[j0:j1, i0:i1]
            padmask[j0:j1, i0:i1] |= (X > p['x0'] - 1e-4) & (X < p['x1'] + 1e-4) & (Y > p['y0'] - 1e-4) & (Y < p['y1'] + 1e-4)
        self.pad_dist = ndimage.distance_transform_edt(~padmask) * RES
        self.in2_gnd_poly = None

    @staticmethod
    def layers(p):
        return [0] if p['layers'] == ['F'] else [1] if p['layers'] == ['B'] else [0, 1]

    def pad(self, ref, num):
        for p in self.pads:
            if p['ref'] == ref and p['num'] == str(num):
                return p
        raise KeyError((ref, num))

    def add_track(self, layer, pts, w, net, nid=None):
        nid = self.g.net_ids[net] if nid is None else nid
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if (abs(x0 - x1) < 1e-9 and abs(y0 - y1) < 1e-9):
                continue
            self.tracks.append({'layer': 'F' if layer == 0 else 'B', 'x0': round(x0, 4), 'y0': round(y0, 4),
                                'x1': round(x1, 4), 'y1': round(y1, 4), 'w': w, 'net': net})
            self.g.paint_seg(layer, x0, y0, x1, y1, w, nid)

    def add_via(self, x, y, net, nid=None):
        nid = self.g.net_ids[net] if nid is None else nid
        self.vias.append({'x': round(x, 4), 'y': round(y, 4), 'net': net})
        for L in (0, 1):
            self.g.paint_circle(L, x, y, VIA_R, nid)
        i, j = self.g.cell(x, y)
        self.holemap[j, i] = True
        self._hole_dist = None

    def hole_ok(self):
        if self._hole_dist is None:
            self._hole_dist = ndimage.distance_transform_edt(~self.holemap) * RES
        return self._hole_dist >= 0.62      # two 0.25 drills with 0.25 web, plus grid margin

    # ------------------------------------------------------------------ crucial tracks (explicit geometry)
    def route_usb(self):
        P, N = USBP, USBN
        w0 = 0.2   # neck-down at the 0.5 mm pitch connector pads
        ye1, ye3 = 81.25, 83.15        # ESD U202 at (47.0, 82.2): pins 1/6 (D+) y 81.25, pins 3/4 (D-) y 83.15
        xl, xr = 45.862, 48.138
        # connector D- (B7 45.75, A7 46.75): straight up between the D+ vias, joined into ESD pin 4, through to pin 3
        self.add_track(0, [(45.75, 86.03), (45.75, ye3)], w0, N)
        self.add_track(0, [(46.75, 86.03), (46.75, ye3)], w0, N)
        self.add_track(0, [(45.75, ye3), (46.75, ye3), (xr, ye3)], w0, N)
        self.add_track(0, [(xl, ye3), (xr, ye3)], USB_W, N)                       # under the ESD (I/O2 3<->4)
        # connector D+ (A6 46.25, B6 47.25): stubs to vias, B.Cu jumper, up east of the ESD into pin 6, through to pin 1
        yv = 84.7
        jP = [(46.25, yv), (48.8, yv), (49.2, 84.3), (49.2, ye1)]
        for x in (46.25, 47.25):
            self.add_track(0, [(x, 86.03), (x, yv)], w0, P)
            self.add_via(x, yv, P)
        self.add_track(1, jP, USB_W, P)
        self.add_via(49.2, ye1, P)
        self.add_track(0, [(49.2, ye1), (xr, ye1), (xl, ye1)], USB_W, P)         # under the ESD (I/O1 6<->1)
        vP, vN = (44.75, ye1), (44.75, ye3)
        self.add_track(0, [(xl, ye1), vP], USB_W, P); self.add_via(*vP, P)
        self.add_track(0, [(xl, ye3), vN], USB_W, N); self.add_via(*vN, N)
        # B.Cu coupled pair: heading west (D+ north), turning north (D+ east), into ESP32 pins 14 (D+) / 13 (D-)
        s = (USB_W + USB_GAP) / 2
        yc = (ye1 + ye3) / 2
        x_turn = 22.0
        centre = [(vP[0] - (ye3 - ye1) / 2 + s, yc), (x_turn + 1.5, yc), (x_turn, yc - 1.5), (x_turn, 70.5)]
        lineP = offset_polyline(centre, +s)
        lineN = offset_polyline(centre, -s)
        espP, espN = (20.45, 67.8), (20.45, 69.07)
        pathP = [vP, (vP[0] - (lineP[0][1] - vP[1]), lineP[0][1])] + lineP[1:]
        pathN = [vN, (vN[0] - (vN[1] - lineN[0][1]), lineN[0][1])] + lineN[1:]
        xN, xP = pathN[-1][0], pathP[-1][0]
        pathN = pathN[:-1] + [(xN, espN[1] + (xN - espN[0])), espN]
        pathP = pathP[:-1] + [(xP, espP[1] + (xP - espP[0])), espP]
        # electrical lengths connector pin -> ESP32 pin (A-row pins, the B row is the same within 1 mm)
        lP = (86.03 - yv) + plen(jP) + (49.2 - xl) + plen(pathP) + (20.45 - 18.75)
        lN = (86.03 - ye3) + (xr - 46.75) + (xr - xl) + (xl - vN[0]) + plen(pathN) + (20.45 - 18.75)
        # skew compensation: a chamfered bump on the shorter line, along the westward run
        extra = lP - lN
        if extra > 0.2:
            bumpline, short = (pathN, 'N') if extra > 0 else (pathP, 'P')
            yb = bumpline[1][1]
            a = 33.0
            c = 0.4
            h = c + (abs(extra) - 2 * c * (math.sqrt(2) - 1)) / 2
            bump = [(a, yb), (a - c, yb + c), (a - c, yb + h), (a - c - 0.8, yb + h), (a - c - 0.8, yb + c), (a - 2 * c - 0.8, yb)]
            pathN = pathN[:2] + bump + pathN[2:]
            lN += plen([pathN[1]] + bump + [pathN[2 + len(bump)]]) - plen([pathN[1], pathN[2 + len(bump)]])
        self.add_track(1, pathP, USB_W, P)
        self.add_track(1, pathN, USB_W, N)
        for (x, y), net in ((espP, P), (espN, N)):
            self.add_via(x, y, net)
        self.add_track(0, [espP, (18.75, 67.8)], USB_W, P)
        self.add_track(0, [espN, (18.75, 69.07)], USB_W, N)
        self.notes.append('USB D+ %.2f mm, D- %.2f mm (mismatch %.2f mm, limit 3.8); vias: D+ 5, D- 3' % (lP, lN, abs(lP - lN)))

    def route_rf(self):
        A, R = 'Net-(AE301-A)', 'Net-(U301-RF_IN)'
        feed = (27.35, 10.65)
        vx, vy = 41.9, 1.62
        bpath = [feed, (feed[0] + (feed[1] - vy), vy), (vx, vy)]
        self.add_track(1, bpath, RF_W, A)
        self.add_via(vx, vy, A)
        self.add_track(0, [(vx, vy), (40.85, vy), (39.81, vy)], RF_W, A)
        self.add_track(0, [(38.79, vy), (37.75, vy), (37.3, vy), (37.05, vy + 0.25), (37.05, 5.55), (38.39, 5.55)], RF_W, R)
        self.rf_path_B = bpath
        self.notes.append('RF: B.Cu CPWG %.1f mm (feed -> via), F.Cu %.1f mm (pi network -> RF_IN)' %
                          (plen(bpath), 1.04 + plen([(38.79, vy), (37.3, vy), (37.05, vy + 0.25), (37.05, 5.55), (38.39, 5.55)])))
        # In2 GND strip under the B.Cu line (the rest of In2 is +3V3)
        left = offset_polyline(bpath, 1.6)
        right = offset_polyline(bpath, -1.6)
        self.in2_gnd_poly = left + right[::-1]
        # via fence (GND) along both sides of the B.Cu line, then along the F.Cu part
        self.fence_lines = [(bpath, 1), ([(39.6, vy), (vx + 0.6, vy)], 0), ([(37.05, 2.6), (37.05, 5.0)], 0)]

    def place_fence(self):
        gnid = self.g.net_ids['GND']
        d = RF_W / 2 + RF_GAP + VIA_R + 0.1
        n = 0
        for pts, layer in self.fence_lines:
            for side in (+1, -1):
                line = offset_polyline(pts, side * d)
                for (x0, y0), (x1, y1) in zip(line, line[1:]):
                    L = math.hypot(x1 - x0, y1 - y0)
                    k = max(1, int(L / 1.0))
                    for t in range(k + 1):
                        x, y = x0 + (x1 - x0) * t / k, y0 + (y1 - y0) * t / k
                        if self.via_ok(x, y, gnid, clr=0.22) and all(math.hypot(x - v['x'], y - v['y']) > 0.75 for v in self.vias):
                            self.add_via(x, y, 'GND', gnid); n += 1
        self.notes.append('RF fence: %d GND vias' % n)

    def via_ok(self, x, y, nid, clr=CLR):
        g = self.g
        i, j = g.cell(x, y)
        if not (0 <= i < g.nx and 0 <= j < g.ny):
            return False
        r = int(math.ceil((VIA_R + clr + 0.1) / RES)) + 1
        in_patch = 18.3 <= x <= 36.7 and 0.6 <= y <= 18.7     # patch rule area forbids tracks only, not vias
        for L in (0, 1):
            sub = g.occ[L, max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]
            bad = (sub != -1) & (sub != nid)
            if in_patch and L == 0:
                bad &= sub != KEEP
            ys, xs = np.nonzero(bad)
            if len(xs):
                dd = np.hypot((xs + max(0, i - r) - i) * RES, (ys + max(0, j - r) - j) * RES).min()
                if dd < VIA_R + clr + RES:
                    return False
        if g.edge_d[j, i] < EDGE + VIA_R:
            return False
        if self.pad_dist[j, i] < VIA_R + 0.05:
            return False
        if not self.hole_ok()[j, i]:
            return False
        return True

    # ------------------------------------------------------------------ plane stitching (GND, +3V3)
    def in_poly(self, x, y, poly):
        if not poly:
            return False
        c = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                c = not c
        return c

    def stitch_plane(self, net, pads):
        nid = self.g.net_ids[net]
        g = self.g
        for p in pads:
            big = p['x1'] - p['x0'] > 1.6 and p['y1'] - p['y0'] > 1.6
            if p['tht'] or big:
                continue
            d = g.clearance_maps(nid)
            okv = (d[0] >= CLR + VIA_R - TOL) & (d[1] >= CLR + VIA_R - TOL) & (g.edge_d >= EDGE + VIA_R)
            okv &= self.pad_dist >= VIA_R + 0.1
            okv &= self.hole_ok()
            okt = d[0] >= CLR + 0.15 - TOL
            ci, cj = g.cell(p['ax'], p['ay'])
            seen, q, prev, hit = {(ci, cj)}, [(ci, cj)], {}, None
            maxr = int(3.0 / RES)
            while q and not hit:
                nq = []
                for (i, j) in q:
                    if okv[j, i] and not (net != 'GND' and self.in_poly(i * RES, j * RES, self.in2_gnd_poly)):
                        hit = (i, j)
                        break
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                        ni, nj = i + di, j + dj
                        if (ni, nj) in seen or abs(ni - ci) > maxr or abs(nj - cj) > maxr:
                            continue
                        if not (0 <= ni < g.nx and 0 <= nj < g.ny):
                            continue
                        if not (okt[nj, ni] or g.occ[0, nj, ni] == nid):
                            continue
                        seen.add((ni, nj)); prev[(ni, nj)] = (i, j); nq.append((ni, nj))
                q = nq
            if not hit:
                self.plane_orphans.append(p)
                continue
            p['plane_via'] = True
            pts, c = [], hit
            while c in prev:
                pts.append((c[0] * RES, c[1] * RES)); c = prev[c]
            pts = [(p['ax'], p['ay'])] + pts[::-1]
            if len(pts) > 1:
                self.add_track(0, simplify(pts), FINE_W if p['fine'] else 0.3, net, nid)
            self.add_via(hit[0] * RES, hit[1] * RES, net, nid)

    # ------------------------------------------------------------------ ESP32 fan-out
    def fanout_esp(self):
        """Explicit escape of every ESP32 signal pad: vias under the module for the edge-side column and
        the pins under the H5 hole guard, straight stubs elsewhere."""
        n = 0
        for p in self.pads:
            if p['ref'] != 'U201' or not p['net'] or p['net'] in PLANE or p['net'] in (USBP, USBN) \
                    or p['net'].startswith('unconnected') or p['num'] == '41':
                continue
            x, y = p['x'], p['y']
            if x < 2.0:                                   # left column, against the board edge
                end, via = (3.0, y), True
            elif y < 67.0 and x < 6.0:                    # top row under the H5 hole guard
                end, via = (x, 68.3), True
            elif y < 67.0:                                # top row: stub north
                end, via = (x, 64.9), False
            else:                                         # right column: stub east
                end, via = (20.25, y), False
            self.add_track(0, [(x, y), end], FINE_W if not via else SIG_W, p['net'], p['nid'])
            if via:
                self.add_via(end[0], end[1], p['net'], p['nid'])
                p['fan_via'] = True
            else:
                p['stub'] = True
                p['stub_dir'] = (0, -1) if y < 67.0 else (1, 0)
            p['ax'], p['ay'] = end
            n += 1
        self.notes.append('ESP32 fan-out: %d pads' % n)

    # ------------------------------------------------------------------ fine-pitch escapes
    def escape_dir(self, p):
        dx, dy = p['x'] - p['fp'][0], p['y'] - p['fp'][1]
        if abs(dx) >= abs(dy):
            return (1 if dx > 0 else -1, 0)
        return (0, 1 if dy > 0 else -1)

    def make_stub(self, p):
        ex, ey = self.escape_dir(p)
        half = (p['x1'] - p['x0']) / 2 if ex else (p['y1'] - p['y0']) / 2
        d = self.g.clearance_maps(p['nid'])[0]
        best = None
        for k in range(int(round((half + 0.5) / RES)), int(round(half / RES)) - 1, -1):
            ax = round((p['x'] + ex * k * RES) / RES) * RES if ex else p['x']
            ay = round((p['y'] + ey * k * RES) / RES) * RES if ey else p['y']
            ok = True
            steps = int(round(math.hypot(ax - p['x'], ay - p['y']) / RES))
            for s_ in range(steps + 1):
                cx, cy = p['x'] + ex * s_ * RES, p['y'] + ey * s_ * RES
                if abs(cx - p['x']) + abs(cy - p['y']) < half - 1e-6:
                    continue
                i, j = self.g.cell(cx, cy)
                if d[j, i] < CLR + FINE_W / 2 - TOL:
                    ok = False; break
            if ok:
                best = (ax, ay); break
        if best and best != (p['x'], p['y']):
            self.add_track(0, [(p['x'], p['y']), best], FINE_W, p['net'], p['nid'])
            p['ax'], p['ay'] = best
            p['stub'] = True

    def corridor(self, p):
        if not p.get('stub'):
            return []
        ex, ey = p.get('stub_dir') or self.escape_dir(p)
        ci, cj = self.g.cell(p['ax'], p['ay'])
        return [(ci + ex * k, cj + ey * k) for k in range(0, 3)]

    # ------------------------------------------------------------------ A*
    def astar(self, nid, w, starts, goals, margin=6.0, full=False):
        g = self.g
        dmap = g.clearance_maps(nid)
        need = CLR + w / 2 - TOL
        ok = [(dmap[L] >= need) & (g.edge_d >= EDGE + w / 2 - TOL) for L in (0, 1)]
        okd = [(dmap[L] >= need + 0.025) & (g.edge_d >= EDGE + w / 2) for L in (0, 1)]
        okv = (dmap[0] >= CLR + VIA_R - TOL) & (dmap[1] >= CLR + VIA_R - TOL) & (g.edge_d >= EDGE + VIA_R) & (self.pad_dist >= VIA_R + 0.1) & self.hole_ok()
        foreign = [(g.occ[L] != -1) & (g.occ[L] != nid) for L in (0, 1)]
        for (L, i, j) in starts + goals:
            ok[L][j, i] = True
        for cells, Ls in self._corr:
            for (i, j) in cells:
                if 0 <= i < g.nx and 0 <= j < g.ny:
                    for L in Ls:
                        if not foreign[L][j, i]:
                            ok[L][j, i] = True
        xs = [i for (_, i, _) in starts + goals]
        ys = [j for (_, _, j) in starts + goals]
        if full:
            margin = 100.0
        if True:
            m = int(margin / RES)
            i0, j0 = max(0, min(xs) - m), max(0, min(ys) - m)
            i1, j1 = min(g.nx, max(xs) + m + 1), min(g.ny, max(ys) + m + 1)
        self._ok = ok
        gx = np.mean([i for (_, i, _) in goals]); gy = np.mean([j for (_, _, j) in goals])
        DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
        TURN = (0.0, 0.3, 1.0)                     # mm-equivalent for 0, 45, 90 degrees of turn
        wi, wj = i1 - i0, j1 - j0
        # bounded state arrays over the window: [layer, dir(0..7, 8 = none), j, i]
        best = np.full((2, 9, wj, wi), np.inf, dtype=np.float32)
        came = np.full((2, 9, wj, wi), -1, dtype=np.int32)
        def key(L, d, i, j):
            return ((L * 9 + d) * wj + (j - j0)) * wi + (i - i0)
        def unkey(k):
            i = k % wi; k //= wi
            j = k % wj; k //= wj
            d = k % 9; L = k // 9
            return L, d, i + i0, j + j0
        goalset = set(goals)

        def h(i, j):
            dx, dy = abs(i - gx), abs(j - gy)
            return (max(dx, dy) + 0.4142 * min(dx, dy)) * RES

        heap = []
        for (L, i, j) in starts:
            if not (i0 <= i < i1 and j0 <= j < j1):
                continue
            best[L, 8, j - j0, i - i0] = 0.0
            heapq.heappush(heap, (h(i, j), 0.0, key(L, 8, i, j)))
        bm = g.bmult
        found = None
        pops = 0
        while heap:
            f, gc, k = heapq.heappop(heap)
            pops += 1
            if pops > (1_500_000 if full else 600_000):
                break
            L, d, i, j = unkey(k)
            if gc > best[L, d, j - j0, i - i0] + 1e-6:
                continue
            if (L, i, j) in goalset:
                found = k; break
            mult = bm[j, i] if L == 1 else 1.0
            okL, okdL = ok[L], okd[L]
            for nd in range(8):
                if d != 8:
                    t = abs(nd - d) % 8
                    t = min(t, 8 - t)
                    if t >= 3:
                        continue
                    turn = TURN[t]
                else:
                    turn = 0.0
                di, dj = DIRS[nd]
                ni, nj = i + di, j + dj
                if ni < i0 or nj < j0 or ni >= i1 or nj >= j1 or not okL[nj, ni]:
                    continue
                diag = di != 0 and dj != 0
                if diag and not (okdL[nj, ni] and okdL[j, i] and okL[j, ni] and okL[nj, i]):
                    continue
                ng = gc + (2.0 if diag else 1.0) * RES * mult + turn
                if ng < best[L, nd, nj - j0, ni - i0] - 1e-6:
                    best[L, nd, nj - j0, ni - i0] = ng
                    came[L, nd, nj - j0, ni - i0] = k
                    heapq.heappush(heap, (ng + h(ni, nj), ng, key(L, nd, ni, nj)))
            if okv[j, i] and ok[1 - L][j, i]:
                ng = gc + (VIA_COST_DISP if (122 <= i <= 978 and 402 <= j <= 1658) else VIA_COST)
                if ng < best[1 - L, 8, j - j0, i - i0] - 1e-6:
                    best[1 - L, 8, j - j0, i - i0] = ng
                    came[1 - L, 8, j - j0, i - i0] = k
                    heapq.heappush(heap, (ng + h(i, j), ng, key(1 - L, 8, i, j)))
        if found is None:
            return None
        path, k = [], found
        while k != -1:
            L, d, i, j = unkey(k)
            path.append((L, i, j))
            k = int(came[L, d, j - j0, i - i0])
        return path[::-1]

    # ------------------------------------------------------------------ octilinear string pulling
    def seg_free(self, L, p, q):
        ok = self._ok[L]
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / (RES / 2)))
        for t in range(n + 1):
            x = p[0] + (q[0] - p[0]) * t / n
            y = p[1] + (q[1] - p[1]) * t / n
            i, j = int(round(x / RES)), int(round(y / RES))
            if not (0 <= i < self.g.nx and 0 <= j < self.g.ny) or not ok[j, i]:
                return False
        return True

    @staticmethod
    def octi(p, q):
        dx, dy = abs(q[0] - p[0]), abs(q[1] - p[1])
        return dx < 1e-6 or dy < 1e-6 or abs(dx - dy) < 1e-6

    def candidates(self, a, b):
        """Ways to join a->b in expert style: one axis-aligned segment, a short 45-degree segment,
        an L with a 45-degree chamfer, or a short dogleg."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        adx, ady = abs(dx), abs(dy)
        sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        out = []
        if adx < 1e-6 or ady < 1e-6:
            out.append([b])
            return out
        if abs(adx - ady) < 1e-6 and adx * 1.4142 <= MAX_DIAG:
            out.append([b])
        c = min(CHAMFER, adx, ady)
        # horizontal then vertical, vertical then horizontal (chamfered corner)
        out.append([(b[0] - sx * c, a[1]), (b[0], a[1] + sy * c), b])
        out.append([(a[0], b[1] - sy * c), (a[0] + sx * c, b[1]), b])
        m = min(adx, ady)
        if m * 1.4142 <= MAX_DIAG:
            out.append([(a[0] + sx * m, a[1] + sy * m), b])
            out.append([(b[0] - sx * m, b[1] - sy * m), b])
        return out

    def chain_free(self, L, a, pts):
        p = a
        for q in pts:
            if abs(q[0] - p[0]) > 1e-9 or abs(q[1] - p[1]) > 1e-9:
                if not self.seg_free(L, p, q):
                    return False
            p = q
        return True

    def pull(self, L, pts):
        pts = simplify(pts)
        if len(pts) <= 2 and (len(pts) < 2 or self.octi(pts[0], pts[-1])):
            return pts
        out, i, n = [pts[0]], 0, len(pts)
        while i < n - 1:
            step = None
            for k in range(n - 1, i, -1):
                for cand in self.candidates(pts[i], pts[k]):
                    if self.chain_free(L, pts[i], cand):
                        step = (k, cand); break
                if step:
                    break
            if not step:
                step = (i + 1, [pts[i + 1]])
            out += step[1]
            i = step[0]
        return simplify(out)

    def emit(self, path, w, net, nid, a, b):
        segs, cur, layer = [], [], path[0][0]
        for (L, i, j) in path:
            if L != layer:
                segs.append((layer, cur))
                self.add_via(i * RES, j * RES, net, nid)
                cur, layer = [], L
            cur.append((i * RES, j * RES))
        segs.append((layer, cur))
        segs[0][1].insert(0, (a['ax'], a['ay']))
        segs[-1][1].append((b['ax'], b['ay']))
        for L, pts in segs:
            self.add_track(L, self.pull(L, pts), w, net, nid)

    def pad_cells(self, p):
        i, j = self.g.cell(p['ax'], p['ay'])
        if p.get('fan_via'):
            return [(0, i, j), (1, i, j)]
        return [(L, i, j) for L in (self.layers(p) if not p.get('stub') else [0])]

    def connect(self, net, nid, a, b, w):
        self._corr = [(self.corridor(p), self.layers(p)) for p in (a, b)]
        for full in (False, True):
            path = self.astar(nid, w, self.pad_cells(a), self.pad_cells(b), full=full)
            if path:
                self.emit(path, w, net, nid, a, b)
                return True
        return False


def mst(pads):
    n = len(pads)
    edges = []
    dist = {i: (math.hypot(pads[i]['x'] - pads[0]['x'], pads[i]['y'] - pads[0]['y']), 0) for i in range(1, n)}
    while dist:
        k = min(dist, key=lambda i: dist[i][0])
        d, par = dist.pop(k)
        edges.append((d, pads[par], pads[k]))
        for i in dist:
            dd = math.hypot(pads[i]['x'] - pads[k]['x'], pads[i]['y'] - pads[k]['y'])
            if dd < dist[i][0]:
                dist[i] = (dd, k)
    return edges


def run(first=frozenset()):
    geom = json.load(open(os.path.join(HERE, 'geom.json')))
    r = Router(geom)
    by_net = {}
    for p in r.pads:
        if p['net']:
            by_net.setdefault(p['net'], []).append(p)
    # 1. crucial explicit geometry
    r.route_usb()
    r.route_rf()
    r.place_fence()
    if PHASE == 'crit':
        return r, set()
    # 2. ESP32 fan-out, fine-pitch escapes, plane vias
    r.fanout_esp()
    for p in r.pads:
        if p['fine'] and p['net'] and p['net'] not in (USBP, USBN) and not p['net'].startswith('unconnected'):
            r.make_stub(p)
    r.stitch_plane('GND', by_net.get('GND', []))
    r.stitch_plane('+3V3', by_net.get('+3V3', []))
    jobs = []
    for p in r.plane_orphans:
        mates = [q for q in by_net[p['net']] if q.get('plane_via')]
        if mates:
            q = min(mates, key=lambda q: math.hypot(q['x'] - p['x'], q['y'] - p['y']))
            jobs.append((0, math.hypot(q['x'] - p['x'], q['y'] - p['y']), p['net'], p, q, 0.3))
        else:
            r.failed.append('%s via for %s.%s' % (p['net'], p['ref'], p['num']))
    for net, pads in by_net.items():
        if net in PLANE or net in (USBP, USBN) or net in RF_NETS or len(pads) < 2:
            continue
        if PHASE == 'power' and net not in POWER:
            continue
        for d, a, b in mst(pads):
            fine = a['fine'] or b['fine']
            w = PWR_W if net in POWER else (FINE_W if fine else SIG_W)
            key = (net, a['ref'], a['num'], b['ref'], b['num'])
            prio = 0 if net in POWER else (1 if key in first else 2)
            jobs.append((prio, d, net, a, b, w))
    jobs.sort(key=lambda t: (t[0], t[1] if t[0] == 0 else -t[1]))   # power short-first, then signals long-first
    retry = []
    for k, (prio, d, net, a, b, w) in enumerate(jobs):
        nid = r.g.net_ids[net]
        ok = r.connect(net, nid, a, b, w)
        for w2 in ((0.3, SIG_W) if w > 0.3 else (FINE_W,) if w > FINE_W else ()):
            if ok:
                break
            ok = r.connect(net, nid, a, b, w2)
        if not ok:
            retry.append((net, a, b))
        print('[%d/%d] %-26s %s.%s->%s.%s %s' % (k + 1, len(jobs), net[:26], a['ref'], a['num'], b['ref'], b['num'],
                                                 'ok' if ok else 'retry'), flush=True)
    global B_MULT, B_MULT_BATT
    failed_keys = set()
    for net, a, b in retry:
        r.g.bmult[:] = 1.5
        ok = r.connect(net, r.g.net_ids[net], a, b, FINE_W)
        print('[retry] %-26s %s.%s->%s.%s %s' % (net[:26], a['ref'], a['num'], b['ref'], b['num'], 'ok' if ok else 'FAIL'), flush=True)
        if not ok:
            r.failed.append('%s: %s.%s -> %s.%s' % (net, a['ref'], a['num'], b['ref'], b['num']))
            failed_keys.add((net, a['ref'], a['num'], b['ref'], b['num']))
    return r, failed_keys


def main():
    best, first = None, set()
    for it in range(int(os.environ.get('PASSES', '3'))):
        r, fk = run(frozenset(first))
        print('=== pass %d: %d failed' % (it + 1, len(r.failed)), flush=True)
        if best is None or len(r.failed) < len(best.failed):
            best = r
        if not r.failed or PHASE == 'crit':
            break
        first |= fk
    r = best
    json.dump({'tracks': r.tracks, 'vias': r.vias, 'failed': r.failed, 'notes': r.notes,
               'in2_gnd_poly': r.in2_gnd_poly, 'via': [VIA_D, VIA_DRILL], 'phase': PHASE},
              open(os.path.join(HERE, 'routes.json'), 'w'), indent=0)
    print('\n%d segments, %d vias, %d failed' % (len(r.tracks), len(r.vias), len(r.failed)))
    for n in r.notes:
        print('  NOTE', n)
    for f in r.failed:
        print('  FAILED', f)


if __name__ == '__main__':
    main()
