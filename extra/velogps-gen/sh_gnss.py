from schlib import Sheet
from parts import R, C, P, AO3401
G = 2.54

def rail_caps(S, net, x0, y, caps):
    """Short rail from a power symbol at (x0,y) with caps hanging to GND at the given x."""
    xs = [x for _, _, x in caps]
    S.wire((x0, y), *[(x, y) for x in xs], color='pwr')
    S.pwr(net, (x0, y))
    for ref, val, x in caps:
        c = S.place('Device:C_Small', ref, val, x, y + 2 * G, ref_at=(x + 0.6 * G, y + 1.6 * G, 'left'),
                    val_at=(x + 0.6 * G, y + 2.8 * G, 'left'), **C(val))
        S.wire(c.p(1), (x, y))
        if x != xs[-1]: S.junction((x, y))
        S.pwr('GND', c.p(2)); S.net(net, (c, 1)); S.net('GND', (c, 2))

def hi_side_switch(S, qref, rref, x, y, in_net, out_net, en_label, flag=True):
    """P-MOS high-side load switch, gate pulled up (off by default), driven by a GPIO (active low)."""
    Q = S.place('Transistor_FET:AO3401A', qref, 'AO3401A', x, y, mirror='x', ref_at=(x + 2 * G, y - 0.4 * G, 'left'),
                val_at=(x + 2 * G, y + 0.6 * G, 'left'), **AO3401)
    S.pwr(in_net, Q.p(2)); S.net(in_net, (Q, 2))
    r = S.place('Device:R_Small_US', rref, '100k', x - 4 * G, y - 2 * G, ref_at=(x - 4.6 * G, y - 2.4 * G, 'right'),
                val_at=(x - 4.6 * G, y - 1.2 * G, 'right'), **R('100k'))
    S.pwr(in_net, r.p(1)); S.net(in_net, (r, 1))
    S.wire(r.p(2), (x - 4 * G, y), color='ctrl')
    S.wire(Q.p(1), (x - 4 * G, y), (x - 7 * G, y), color='ctrl'); S.junction((x - 4 * G, y))
    S.glabel(en_label, (x - 7 * G, y), 180, 'input')
    S.net(en_label, (Q, 1), (r, 2))
    d = Q.p(3)
    S.wire(d, (d[0], d[1] + 2 * G), (d[0] + 4 * G, d[1] + 2 * G), color='pwr')
    if flag:
        S.pwr('PWR_FLAG', (d[0], d[1] + 2 * G), rot=180); S.junction((d[0], d[1] + 2 * G))
    S.pwr(out_net, (d[0] + 4 * G, d[1] + 2 * G)); S.net(out_net, (Q, 3))
    return Q

def build():
    S = Sheet('GNSS', 'gnss.kicad_sch', 'VeloGPS - GNSS')
    S.box(6 * G, 8 * G, 36 * G, 34 * G, 'Interrupteur 3V3_GNSS (OFF par défaut)')
    hi_side_switch(S, 'Q301', 'R301', 26 * G, 18 * G, '+3V3', '+3V3_GNSS', 'GNSS_PWR_EN_N')
    S.text('GNSS_PWR_EN_N = 0 : GNSS alimenté.\nLes lignes UART doivent être mises\nà 0 / en entrée quand le GNSS est coupé.', (8 * G, 29 * G))

    S.box(38 * G, 8 * G, 104 * G, 46 * G, 'Module GNSS ATGM336H-5NR32 + antenne patch 18x18 (C784395)')
    U = S.place('velogps:ATGM336H-5NR32', 'U301', 'ATGM336H-5NR32', 60 * G, 30 * G, ref_at=(64 * G, 23 * G, 'left'),
                val_at=(64 * G, 24 * G, 'left'), **P('velogps_parts:GPS-SMD_18P-L10.1-W9.7-P1.10-TL', 'ATGM336H-5NR32', 'C5117921', 'ZHONGKEWEI'))
    # supplies
    S.wire(U.p(8), (59 * G, 22 * G), color='pwr'); S.pwr('+3V3_GNSS', (59 * G, 22 * G)); S.net('+3V3_GNSS', (U, 8))
    S.wire(U.p(6), (61 * G, 23 * G), color='pwr'); S.pwr('+3V3', (61 * G, 23 * G)); S.net('+3V3', (U, 6))
    S.pwr('GND', U.p(1)); S.net('GND', (U, 1), (U, 10), (U, 12))
    for n in ('7', '13', '15', '18'): S.expect[('U301', n)] = None
    # RF chain: patch -> C304 (DNP) -> R302 0R -> C305 (DNP) -> RF_IN
    A = S.place('Device:Antenna', 'AE301', 'Patch 18x18 GNSS', 44 * G, 20 * G, ref_at=(46 * G, 18 * G, 'left'),
                val_at=(46 * G, 19 * G, 'left'),
                **P('velogps_parts:ANT-TH_L18.0-W18.0_C9900026472', 'BWGNSCNX18-18W4', 'C784395', 'BAT WIRELESS'))
    r = S.place('Device:R_Small_US', 'R302', '0R', 50 * G, 22 * G, rot=90, ref_at=(50 * G, 20.6 * G, None),
                val_at=(50 * G, 21.3 * G, None), **R('0R'))
    S.wire(A.p(1), (47 * G, 22 * G), r.p(1), color='rf')
    S.wire(r.p(2), (53 * G, 22 * G), (55 * G, 22 * G), (55 * G, 27 * G), U.p(11), color='rf')
    for ref, x in (('C304', 47), ('C305', 53)):
        c = S.place('Device:C_Small', ref, 'DNP', x * G, 24 * G, ref_at=((x + 0.6) * G, 23.6 * G, 'left'),
                    val_at=((x + 0.6) * G, 24.8 * G, 'left'), **C('DNP'))
        S.wire(c.p(1), (x * G, 22 * G)); S.junction((x * G, 22 * G)); S.pwr('GND', c.p(2)); S.net('GND', (c, 2))
        S.net('ANT_FEED' if x == 47 else 'GNSS_RF', (c, 1))
    S.net('ANT_FEED', (A, 1), (r, 1)); S.net('GNSS_RF', (r, 2), (U, 11))
    S.text('Ligne 50 ohms (CPWG) la plus courte possible.\nRéseau en pi : R302 0 ohm monté, C304/C305 non montés\n(adaptation sur prototype).', (39 * G, 41 * G))
    # UART + control
    S.lab(U, 3, 'GNSS_RXD', 2 * G, shape='input', color='uart')
    S.lab(U, 2, 'GNSS_TXD', 2 * G, shape='output', color='uart')
    S.wire(U.p(5), (42 * G, 31 * G), color='ctrl')
    r = S.place('Device:R_Small_US', 'R303', '10k', 42 * G, 29 * G, ref_at=(42.6 * G, 28.6 * G, 'left'),
                val_at=(42.6 * G, 29.8 * G, 'left'), **R('10k'))
    S.wire(r.p(2), (42 * G, 31 * G)); S.pwr('+3V3_GNSS', r.p(1)); S.net('+3V3_GNSS', (r, 1))
    S.net('GNSS_ON', (U, 5), (r, 2))
    tp = S.place('Connector:TestPoint', 'TP301', 'GNSS_RST', 52 * G, 33 * G, rot=180, ref_at=(51 * G, 35 * G, 'right'),
                 val_at=(51 * G, 36 * G, 'right'), fp='TestPoint:TestPoint_Pad_D1.0mm', in_bom=False)
    S.wire(U.p(9), tp.p(1), color='ctrl'); S.net('GNSS_RST', (U, 9), (tp, 1))
    tp = S.place('Connector:TestPoint', 'TP302', 'GNSS_PPS', 68 * G, 29 * G, rot=180, ref_at=(69 * G, 31 * G, 'left'),
                 val_at=(69 * G, 32 * G, 'left'), fp='TestPoint:TestPoint_Pad_D1.0mm', in_bom=False)
    S.wire(U.p(4), tp.p(1), color='ctrl'); S.net('GNSS_PPS', (U, 4), (tp, 1))
    S.nc(U, 16); S.nc(U, 17); S.nc(U, 14)
    # decoupling bank
    rail_caps(S, '+3V3_GNSS', 72 * G, 14 * G, [('C301', '10uF', 75 * G), ('C302', '100nF', 79 * G)])
    rail_caps(S, '+3V3', 83 * G, 14 * G, [('C303', '100nF', 86 * G)])
    S.text('C301/C302 contre VCC (8), C303 contre V_BCKP (6).\nV_BCKP sur 3V3 permanent : RTC + éphémérides (démarrage à chaud).', (72 * G, 20 * G))
    S.text('Empreinte LCC-18 commune ATGM336H / Quectel L76K / LC76G (pads de bord identiques).\nLC76G : 10 pads internes (19-28) -> aucun cuivre F.Cu ni via sous le module.\nON/OFF (5) : réservé sur LC76G, R303 sans effet.',
           (66 * G, 40 * G))
    return S
