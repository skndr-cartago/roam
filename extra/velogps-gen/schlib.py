"""Small KiCad 10 schematic writer used for the VeloGPS board.

Places real library symbols (KiCad libs + project lib), wires passives to pins,
puts power symbols / global labels, boxes blocks, and records the intended
netlist so it can be compared with KiCad's own exported netlist.
"""
import math, uuid, os, re, copy
from sexp import parse, dump, find, findall, Sym

KILIB = '/usr/share/kicad/symbols'
PROJ = '/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps'
NS = uuid.UUID('6f1c2d1e-7a51-4bb5-9c56-0e5a1f0c0de5')
def U(*k):
    return str(uuid.uuid5(NS, '/'.join(str(x) for x in k)))

_libcache = {}
def _load_lib(lib):
    if lib in _libcache: return _libcache[lib]
    path = f'{PROJ}/lib/{lib}.kicad_sym' if lib.startswith('velogps') else f'{KILIB}/{lib}.kicad_sym'
    t = parse(open(path).read())[0]
    d = {s[1]: s for s in findall(t, 'symbol')}
    _libcache[lib] = d
    return d

def get_symbol(lib_id):
    """Return a flattened symbol definition named lib_id, plus pin table."""
    lib, name = lib_id.split(':')
    d = _load_lib(lib)
    s = copy.deepcopy(d[name])
    ext = find(s, 'extends')
    if ext:
        parent = copy.deepcopy(d[ext[1]])
        pname = ext[1]
        # child properties override parent's
        cprops = {p[1]: p for p in findall(s, 'property')}
        out = [Sym('symbol'), name]
        for e in parent[2:]:
            if isinstance(e, list) and e and e[0] == 'property' and e[1] in cprops:
                out.append(cprops.pop(e[1]))
            elif isinstance(e, list) and e and e[0] == 'symbol':
                e[1] = e[1].replace(pname + '_', name + '_', 1)
                out.append(e)
            else:
                out.append(e)
        for p in cprops.values(): out.insert(-1, p)
        s = out
    s[1] = lib_id
    pins = {}
    for u in findall(s, 'symbol'):
        for p in findall(u, 'pin'):
            at = find(p, 'at')
            num = find(p, 'number')[1]
            pins.setdefault(num, []).append((float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0,
                                             str(p[1]), find(p, 'name')[1]))
    return s, pins

def snap(v, g=1.27):
    return round(round(v / g) * g, 4)

COL = {
    'pwr': (200, 0, 0), 'gnd': (60, 60, 60), 'i2c': (0, 140, 0), 'spi': (0, 70, 200), 'usb': (140, 0, 170),
    'uart': (210, 110, 0), 'sd': (0, 140, 140), 'rf': (180, 0, 90), 'ctrl': (120, 80, 0), 'an': (150, 100, 200),
}

class Part:
    def __init__(self, sheet, lib_id, ref, value, x, y, rot, mirror, pins):
        self.sheet, self.lib_id, self.ref, self.value = sheet, lib_id, ref, value
        self.x, self.y, self.rot, self.mirror, self.pins = x, y, rot, mirror, pins
    def _xf(self, px, py):
        if self.mirror == 'x': py = -py
        if self.mirror == 'y': px = -px
        vx, vy = px, -py
        t = math.radians(self.rot)
        c, s = round(math.cos(t)), round(math.sin(t))
        return (vx * c + vy * s, -vx * s + vy * c)
    def p(self, num, i=0):
        px, py, a, _, _ = self.pins[str(num)][i]
        dx, dy = self._xf(px, py)
        return (snap(self.x + dx), snap(self.y + dy))
    def d(self, num, i=0):
        px, py, a, _, _ = self.pins[str(num)][i]
        r = math.radians(a + 180)
        ux, uy = round(math.cos(r)), round(math.sin(r))
        dx, dy = self._xf(ux, uy)
        return (dx, dy)

class Sheet:
    def __init__(self, name, filename, title, paper='A3'):
        self.name, self.filename, self.title, self.paper = name, filename, title, paper
        self.items = []
        self.libsyms = {}
        self.parts = {}
        self.expect = {}  # (ref,pin) -> net
        self.pwr_n = 0
        self.path = None  # set by project
        self.uuid = U('sheetfile', filename)

    # ------------------------------------------------------------- symbols
    def place(self, lib_id, ref, value, x, y, rot=0, mirror=None, fp='', fields=None, dnp=False,
              ref_at=None, val_at=None, hide_value=False, in_bom=True, on_board=True, extra_hidden=None):
        sdef, pins = get_symbol(lib_id)
        self.libsyms[lib_id] = sdef
        x, y = snap(x), snap(y)
        part = Part(self, lib_id, ref, value, x, y, rot, mirror, pins)
        is_pwr = ref.startswith('#')
        props = []
        fields = dict(fields or {})
        fang = rot if rot in (90, 270) else 0
        def P(k, v, at, hide=False, justify=None, ang=None):
            ang = fang if ang is None else ang
            j = [Sym('justify'), Sym(justify)] if justify else None
            eff = [Sym('effects'), [Sym('font'), [Sym('size'), 1.27, 1.27]]]
            if j: eff.append(j)
            if hide: eff.append([Sym('hide'), Sym('yes')])
            props.append([Sym('property'), k, v, [Sym('at'), at[0], at[1], ang], eff])
        ra = ref_at or (x + 2.54, y - 1.27, 'left')
        va = val_at or (x + 2.54, y + 1.27, 'left')
        P('Reference', ref, ra[:2], hide=is_pwr, justify=ra[2] if len(ra) > 2 else None)
        P('Value', value, va[:2], hide=hide_value, justify=va[2] if len(va) > 2 else None)
        P('Footprint', fp, (x, y), hide=True)
        P('Datasheet', fields.pop('Datasheet', ''), (x, y), hide=True)
        for k, v in fields.items():
            P(k, v, (x, y), hide=True)
        body = [Sym('symbol'), [Sym('lib_id'), lib_id], [Sym('at'), x, y, rot]]
        if mirror: body.append([Sym('mirror'), Sym(mirror)])
        body += [[Sym('unit'), 1], [Sym('exclude_from_sim'), Sym('no')], [Sym('in_bom'), Sym('yes' if in_bom else 'no')],
                 [Sym('on_board'), Sym('yes' if on_board else 'no')], [Sym('dnp'), Sym('yes' if dnp else 'no')],
                 [Sym('uuid'), U(self.filename, 'sym', ref)]]
        body += props
        for num in pins:
            body.append([Sym('pin'), num, [Sym('uuid'), U(self.filename, 'pin', ref, num)]])
        body.append(('INSTANCES', ref))
        self.items.append(body)
        if not is_pwr:
            self.parts[ref] = part
        return part

    _pwr_lib = {'GND': 'power:GND', '+3V3': 'power:+3V3', '+5V': 'power:+5V', 'VBUS': 'power:VBUS',
                'VSYS': 'velogps:VSYS', 'VBAT': 'velogps:VBAT', '+3V3_GNSS': 'velogps:+3V3_GNSS',
                '+3V3_DISP': 'velogps:+3V3_DISP', 'VDD_LCD': 'velogps:VDD_LCD', 'BAT-': 'velogps:BAT-',
                'PWR_FLAG': 'power:PWR_FLAG'}

    def pwr(self, net, at, rot=0):
        """Power symbol whose pin is at `at`. GND points down; rails point up."""
        self.pwr_n += 1
        ref = '#PWR%s%03d' % (self.filename[:2].upper(), self.pwr_n)
        if net == 'PWR_FLAG': ref = '#FLG%s%03d' % (self.filename[:2].upper(), self.pwr_n)
        lib = self._pwr_lib[net]
        x, y = at
        if net in ('GND', 'BAT-'):
            va = (x, y + 3.81, None)
        elif net == 'PWR_FLAG':
            va = (x, y - 3.81 if rot == 0 else y + 3.81, None)
        else:
            va = (x, y - 3.56, None)
        self.place(lib, ref, net, x, y, rot=rot, ref_at=(x, y + 6), val_at=va)
        return at

    # ------------------------------------------------------------- drawing
    def wire(self, *pts, net=None, color=None):
        pts = [tuple(map(snap, p)) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if a == b: continue
            if a[0] != b[0] and a[1] != b[1]:
                m = (b[0], a[1])
                self._seg(a, m, color); self._seg(m, b, color)
            else:
                self._seg(a, b, color)
        return pts[-1]

    def _seg(self, a, b, color):
        st = [Sym('stroke'), [Sym('width'), 0], [Sym('type'), Sym('default')]]
        if color:
            c = COL.get(color, color)
            st.append([Sym('color'), c[0], c[1], c[2], 1])
        self.items.append([Sym('wire'), [Sym('pts'), [Sym('xy'), a[0], a[1]], [Sym('xy'), b[0], b[1]]], st,
                           [Sym('uuid'), U(self.filename, 'w', a, b)]])

    def junction(self, at):
        self.items.append([Sym('junction'), [Sym('at'), snap(at[0]), snap(at[1])], [Sym('diameter'), 0],
                           [Sym('color'), 0, 0, 0, 0], [Sym('uuid'), U(self.filename, 'j', at)]])

    def nc(self, part, pin, i=0):
        at = part.p(pin, i)
        self.items.append([Sym('no_connect'), [Sym('at'), at[0], at[1]], [Sym('uuid'), U(self.filename, 'nc', part.ref, pin, i)]])
        self.expect[(part.ref, str(pin))] = None

    def glabel(self, name, at, angle, shape='bidirectional'):
        x, y = snap(at[0]), snap(at[1])
        just = {0: 'left', 180: 'right', 90: 'left', 270: 'right'}[angle]
        self.items.append([Sym('global_label'), name, [Sym('shape'), Sym(shape)], [Sym('at'), x, y, angle],
                           [Sym('fields_autoplaced'), Sym('yes')],
                           [Sym('effects'), [Sym('font'), [Sym('size'), 1.27, 1.27]], [Sym('justify'), Sym(just)]],
                           [Sym('uuid'), U(self.filename, 'gl', name, x, y)],
                           [Sym('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [Sym('at'), x, y, 0],
                            [Sym('effects'), [Sym('font'), [Sym('size'), 1.27, 1.27]], [Sym('hide'), Sym('yes')]]]])

    def text(self, s, at, size=1.27, bold=False, color=None, justify='left'):
        f = [Sym('font'), [Sym('size'), size, size]]
        if bold: f.append([Sym('bold'), Sym('yes')])
        if color: f.append([Sym('color'), color[0], color[1], color[2], 1])
        self.items.append([Sym('text'), s, [Sym('exclude_from_sim'), Sym('no')], [Sym('at'), at[0], at[1], 0],
                           [Sym('effects'), f, [Sym('justify'), Sym(justify)]], [Sym('uuid'), U(self.filename, 't', s, at)]])

    def box(self, x0, y0, x1, y1, title, color=(70, 110, 170)):
        self.items.append([Sym('rectangle'), [Sym('start'), x0, y0], [Sym('end'), x1, y1],
                           [Sym('stroke'), [Sym('width'), 0.3], [Sym('type'), Sym('dash')], [Sym('color'), color[0], color[1], color[2], 1]],
                           [Sym('fill'), [Sym('type'), Sym('color')], [Sym('color'), color[0], color[1], color[2], 0.06]],
                           [Sym('uuid'), U(self.filename, 'box', title)]])
        self.text(title, (x0 + 2, y0 + 3.5), size=2.2, bold=True, color=color)

    # ------------------------------------------------------------- helpers
    def stub(self, part, pin, length=2.54, i=0, color=None):
        a = part.p(pin, i); d = part.d(pin, i)
        b = (a[0] + d[0] * length, a[1] + d[1] * length)
        self.wire(a, b, color=color)
        return b

    def lab(self, part, pin, name, length=2.54, shape='bidirectional', i=0, color=None):
        """Global label on a pin (inter-sheet link)."""
        b = self.stub(part, pin, length, i, color)
        d = part.d(pin, i)
        ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(int(d[0]), int(d[1]))]
        self.glabel(name, b, ang, shape)
        self.expect[(part.ref, str(pin))] = name
        return b

    def ppin(self, part, pin, net, length=2.54, i=0):
        """Power symbol on a pin, through a short stub in the pin direction (or straight if the pin faces up/down)."""
        a = part.p(pin, i); d = part.d(pin, i)
        if net == 'GND' and d == (0, 1) or net != 'GND' and d == (0, -1) or length == 0:
            b = (a[0] + d[0] * length, a[1] + d[1] * length)
            if b != a: self.wire(a, b, color='gnd' if net == 'GND' else 'pwr')
            self.pwr(net, b)
        else:
            b = (a[0] + d[0] * length, a[1] + d[1] * length)
            self.wire(a, b, color='gnd' if net == 'GND' else 'pwr')
            self.pwr(net, b)
        self.expect[(part.ref, str(pin))] = net
        return b

    def net(self, name, *pins):
        for part, pin in pins:
            self.expect[(part.ref, str(pin))] = name

    # ------------------------------------------------------------- output
    def render(self, project_uuid_path, root_uuid):
        out = [Sym('kicad_sch'), [Sym('version'), 20250114], [Sym('generator'), 'eeschema'], [Sym('generator_version'), '10.0'],
               [Sym('uuid'), self.uuid], [Sym('paper'), self.paper],
               [Sym('title_block'), [Sym('title'), self.title], [Sym('date'), '2026-12-05'], [Sym('rev'), 'A'], [Sym('company'), 'VeloGPS']]]
        ls = [Sym('lib_symbols')] + list(self.libsyms.values())
        out.append(ls)
        for it in self.items:
            if it and it[-1] and isinstance(it[-1], tuple) and it[-1][0] == 'INSTANCES':
                ref = it[-1][1]
                it = it[:-1] + [[Sym('instances'), [Sym('project'), 'velogps',
                                                    [Sym('path'), project_uuid_path, [Sym('reference'), ref], [Sym('unit'), 1]]]]]
            out.append(it)
        out.append([Sym('embedded_fonts'), Sym('no')])
        return dump(out) + '\n'
