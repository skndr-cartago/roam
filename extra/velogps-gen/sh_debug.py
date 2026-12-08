from schlib import Sheet
from parts import P
G = 2.54

def conn(S, lib, ref, val, x, y, pins, fp, **kw):
    J = S.place(lib, ref, val, x, y, ref_at=(x, y - 4.5 * G, None), val_at=(x, y - 3.5 * G, None), fp=fp, **kw)
    for num, (kind, net, color) in pins.items():
        if kind == 'pwr':
            p = J.p(num)
            S.wire(p, (p[0] - 3 * G, p[1]), color='gnd' if net == 'GND' else 'pwr')
            S.pwr(net, (p[0] - 3 * G, p[1])); S.net(net, (J, num))
        else:
            S.lab(J, num, net, 3 * G, color=color)
    return J

def build():
    S = Sheet('Debug', 'debug.kicad_sch', 'VeloGPS - Debug, points de test, extension, fixations')
    S.box(6 * G, 8 * G, 40 * G, 34 * G, 'Debug Tag-Connect TC2030 (pads, sans connecteur)')
    conn(S, 'Connector_Generic:Conn_01x06', 'J601', 'TC2030', 28 * G, 20 * G,
         {1: ('pwr', '+3V3', None), 2: ('lab', 'EN', 'ctrl'), 3: ('lab', 'BTN_SIDE', 'ctrl'),
          4: ('lab', 'U0TXD', 'uart'), 5: ('lab', 'U0RXD', 'uart'), 6: ('pwr', 'GND', None)},
         'Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical', in_bom=False)
    S.text('1 3V3, 2 EN, 3 IO0, 4 TXD0, 5 RXD0, 6 GND.\nFlash : IO0 à 0 + impulsion EN (ou USB natif).', (8 * G, 30 * G))

    S.box(44 * G, 8 * G, 76 * G, 34 * G, 'Extension (variante future, non monté)')
    conn(S, 'Connector_Generic:Conn_01x04', 'J602', 'EXT I2C', 66 * G, 19 * G,
         {1: ('pwr', 'VSYS', None), 2: ('lab', 'I2C_SDA', 'i2c'), 3: ('lab', 'I2C_SCL', 'i2c'), 4: ('pwr', 'GND', None)},
         'Connector_PinHeader_1.27mm:PinHeader_1x04_P1.27mm_Vertical', dnp=True,
         fields={'MPN': '', 'LCSC': '', 'Note': 'pads only'})
    S.text('Pads au pas de 1,27 mm : I2C + VSYS + GND\n(ex. coprocesseur ANT+ en v2).', (46 * G, 30 * G))

    S.box(6 * G, 38 * G, 76 * G, 58 * G, 'Points de test (pads 1 mm, face avant)')
    for i, net in enumerate(('VBAT', 'VSYS', '+3V3', '+5V', 'GND')):
        x = (12 + 12 * i) * G
        ref = 'TP%d' % (601 + i)
        if net == 'GND':
            t = S.place('Connector:TestPoint', ref, 'GND', x, 50 * G, ref_at=(x + 1.6 * G, 47.6 * G, 'left'),
                        val_at=(x + 1.6 * G, 48.6 * G, 'left'), fp='TestPoint:TestPoint_Pad_D1.0mm', in_bom=False)
            S.pwr('GND', t.p(1))
        else:
            t = S.place('Connector:TestPoint', ref, net, x, 48 * G, rot=180, ref_at=(x + 3 * G, 49 * G, None),
                        val_at=(x + 3 * G, 50 * G, None), fp='TestPoint:TestPoint_Pad_D1.0mm', in_bom=False)
            S.pwr(net, t.p(1))
        S.net(net, (t, 1))

    S.box(80 * G, 8 * G, 120 * G, 34 * G, 'Trous de fixation M2 (Ø2,2 non métallisés)')
    for i in range(6):
        x = (86 + 12 * (i % 3)) * G; y = (18 + 9 * (i // 3)) * G
        S.place('Mechanical:MountingHole', 'H%d' % (i + 1), 'M2', x, y, ref_at=(x + 2.6 * G, y - 0.4 * G, 'left'),
                val_at=(x + 2.6 * G, y + 0.6 * G, 'left'), fp='MountingHole:MountingHole_2.2mm_M2', in_bom=False)
    return S
