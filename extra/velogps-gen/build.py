"""Build the VeloGPS hierarchical schematic (root + sub-sheets) and check it against KiCad's netlist."""
import sys, os, subprocess, importlib, re, json, resource

def _lim():
    resource.setrlimit(resource.RLIMIT_AS, (3_000_000_000, 3_000_000_000))
sys.path.insert(0, os.path.dirname(__file__))
from schlib import Sheet, U, PROJ
from sexp import parse, find, findall

ROOT_UUID = U('root')
SHEETS = [('Alimentation', 'power', 'sh_power'), ('MCU_USB', 'mcu', 'sh_mcu'), ('GNSS', 'gnss', 'sh_gnss'),
          ('Ecran', 'display', 'sh_display'), ('IO', 'io', 'sh_io'), ('Debug', 'debug', 'sh_debug')]
DESC = {'power': 'Batterie, protection, chargeur, power-path, LDO 3V3, mesures',
        'mcu': 'ESP32-S3-WROOM-1, USB-C étanche + ESD, reset, pull-ups I2C',
        'gnss': 'ATGM336H (LCC-18, compatible L76K/LC76G), patch 18x18, réseau en pi',
        'display': 'Écran MIP Sharp (5 V) / JDI (3 V), tactile CTP, rétroéclairage (variante)',
        'io': 'microSD, accéléromètre, buzzer, 3 boutons, capteur de lumière, LED',
        'debug': 'TC2030, points de test, extension, trous de fixation'}

def root_file():
    body = ''
    for i, (name, fn, _) in enumerate(SHEETS):
        su = U('sheetsym', fn)
        sx = 20 + (i % 3) * 92; sy = 50 + (i // 3) * 62
        body += f'''	(sheet (at {sx} {sy}) (size 76 40) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
		(stroke (width 0.1524) (type solid)) (fill (color 255 255 225 1.0000))
		(uuid "{su}")
		(property "Sheetname" "{name}" (at {sx} {sy - 0.7} 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)))
		(property "Sheetfile" "{fn}.kicad_sch" (at {sx} {sy + 40.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))
		(instances (project "velogps" (path "/{ROOT_UUID}" (page "{i + 2}"))))
	)
	(text "{DESC[fn]}" (exclude_from_sim no) (at {sx + 3} {sy + 20} 0) (effects (font (size 1.8 1.8)) (justify left)) (uuid "{U('roottext', fn)}"))
'''
    body += f'''	(text "VéloGPS - carte principale (rév. A)\\nESP32-S3-WROOM-1-N16R8 / ATGM336H-5NR32 / Sharp LS027B7DH01\\nPCB 55 x 92 mm, 4 couches (SIG/GND/PWR/SIG), 1,0 mm, composants face avant" (exclude_from_sim no) (at 20 25 0) (effects (font (size 3 3) (bold yes)) (justify left)) (uuid "{U('roottitle')}"))
'''
    return f'''(kicad_sch
	(version 20250114)
	(generator "eeschema")
	(generator_version "10.0")
	(uuid "{ROOT_UUID}")
	(paper "A3")
	(title_block (title "VeloGPS") (date "2026-12-05") (rev "A") (company "VeloGPS"))
	(lib_symbols)
{body}	(sheet_instances (path "/" (page "1")))
	(embedded_fonts no)
)
'''

def build(only=None):
    sheets = []
    for name, fn, mod in SHEETS:
        try:
            m = importlib.import_module(mod)
            S = m.build()
        except ModuleNotFoundError:
            S = Sheet(name, fn + '.kicad_sch', 'VeloGPS - ' + name)
        S.uuid = U('sheetfile', fn)
        txt = S.render('/%s/%s' % (ROOT_UUID, U('sheetsym', fn)), ROOT_UUID)
        open(f'{PROJ}/{fn}.kicad_sch', 'w').write(txt)
        sheets.append(S)
    open(f'{PROJ}/velogps.kicad_sch', 'w').write(root_file())
    return sheets

def kicad_netlist():
    out = '/tmp/vgps/velogps.net'
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', out,
                    f'{PROJ}/velogps.kicad_sch'], check=True, capture_output=True, preexec_fn=_lim)
    t = parse(open(out).read())[0]
    nets = {}
    for n in findall(find(t, 'nets'), 'net'):
        name = find(n, 'name')[1]
        nodes = frozenset((find(x, 'ref')[1], find(x, 'pin')[1]) for x in findall(n, 'node'))
        nets[name] = nodes
    return nets

def check(sheets):
    nets = kicad_netlist()
    pin2net = {}
    for name, nodes in nets.items():
        for nd in nodes: pin2net[nd] = name
    expect = {}
    for S in sheets:
        for k, v in S.expect.items():
            expect[k] = v
    # group expected pins by expected net name
    groups = {}
    for k, v in expect.items():
        if v is None: continue
        groups.setdefault(v, set()).add(k)
    errors = []
    for en, pins in groups.items():
        actual = {pin2net.get(p, '<unconnected>') for p in pins}
        if len(actual) != 1:
            errors.append('net %s split into %s: %s' % (en, actual, sorted(pins)))
    # actual nets must not merge two expected nets
    for name, nodes in nets.items():
        exps = {expect.get(n, '?') for n in nodes}
        exps.discard(None)
        if len(exps - {'?'}) > 1:
            errors.append('KiCad net %s merges expected %s' % (name, exps))
    unexpected = [n for nodes in nets.values() for n in nodes if n not in expect]
    for k, v in expect.items():
        if v is None and k in pin2net and any(expect.get(n, '?') is not None for n in nets[pin2net[k]]):
            errors.append('pin %s expected NC but on %s' % (k, pin2net[k]))
    return errors, unexpected, nets

if __name__ == '__main__':
    sh = build()
    errs, unexp, nets = check(sh)
    print('nets:', len(nets), 'errors:', len(errs))
    for e in errs: print('  ERR', e)
    if unexp: print('  pins not in expectation:', sorted(unexp)[:40])
