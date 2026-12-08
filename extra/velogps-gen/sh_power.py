from schlib import Sheet
from parts import R, C, P, AO3401
G = 2.54

def vcap(S, ref, val, x, ytap, bottom='GND', jn=True, net=None):
    """Vertical cap hanging from a horizontal rail at y=ytap, bottom pin to a power symbol."""
    c = S.place('Device:C_Small', ref, val, x, ytap + 2 * G, **C(val))
    S.wire(c.p(1), (x, ytap), color='pwr')
    if jn: S.junction((x, ytap))
    if net: S.net(net, (c, 1))
    S.pwr(bottom, c.p(2))
    S.net(bottom, (c, 2))
    return c

def build():
    S = Sheet('Alimentation', 'power.kicad_sch', 'VeloGPS - Alimentation, charge, protection')

    # ---------------- A. Battery + protection
    S.box(6 * G, 6 * G, 56 * G, 40 * G, 'Batterie LiPo 1S + protection (DW01A + FS8205A)')
    J = S.place('Connector_Generic_MountingPin:Conn_01x02_MountingPin', 'J101', 'BATT 1S', 10 * G, 18 * G, mirror='y',
                ref_at=(8 * G, 15 * G, 'left'), val_at=(8 * G, 16 * G, 'left'),
                **P('velogps_parts:CONN-SMD_2P-P1.25_XUNPU_WAFER-MX1.25-2PWB', 'WAFER-MX1.25-2PWB', 'C3029359', 'XUNPU'))
    S.wire(J.p(1), (17 * G, 18 * G), color='pwr')
    S.pwr('VBAT', (17 * G, 18 * G))
    S.wire(J.p(2), (14 * G, 19 * G), (17 * G, 19 * G), color='gnd')
    S.pwr('PWR_FLAG', (14 * G, 19 * G), rot=180); S.junction((14 * G, 19 * G))
    S.pwr('BAT-', (17 * G, 19 * G))
    S.nc(J, 'MP')
    S.net('VBAT', (J, 1)); S.net('BAT-', (J, 2))

    U = S.place('Battery_Management:DW01A', 'U101', 'DW01A', 36 * G, 20 * G, ref_at=(36 * G, 16 * G, None),
                val_at=(36 * G, 17 * G, None), **P('Package_TO_SOT_SMD:SOT-23-6', 'DW01A', 'C351410', 'PUOLOP'))
    r = S.place('Device:R_Small_US', 'R101', '100R', 26 * G, 19 * G, rot=90, ref_at=(26 * G, 16.8 * G, None),
                val_at=(26 * G, 17.8 * G, None), **R('100R'))
    S.wire(r.p(1), (23 * G, 19 * G), color='pwr'); S.pwr('VBAT', (23 * G, 19 * G)); S.net('VBAT', (r, 1))
    S.wire(r.p(2), (29 * G, 19 * G), (30 * G, 19 * G), U.p(5), color='pwr'); S.net('DW_VCC', (r, 2), (U, 5))
    S.pwr('PWR_FLAG', (30 * G, 19 * G)); S.junction((30 * G, 19 * G))
    c = S.place('Device:C_Small', 'C101', '100nF', 29 * G, 21 * G, ref_at=(28.4 * G, 20.6 * G, 'right'),
                val_at=(28.4 * G, 21.8 * G, 'right'), **C('100nF'))
    S.wire(c.p(1), (29 * G, 19 * G)); S.junction((29 * G, 19 * G)); S.net('DW_VCC', (c, 1))
    S.pwr('BAT-', c.p(2)); S.net('BAT-', (c, 2))
    S.wire(U.p(6), (31 * G, 21 * G), (31 * G, 22 * G)); S.pwr('BAT-', (31 * G, 22 * G)); S.net('BAT-', (U, 6))
    S.nc(U, 4)
    r = S.place('Device:R_Small_US', 'R102', '2k', 43 * G, 21 * G, rot=90, ref_at=(43 * G, 19.5 * G, None),
                val_at=(43 * G, 22.5 * G, None), **R('2k'))
    S.wire(U.p(2), r.p(1)); S.net('DW_CS', (U, 2), (r, 1))
    S.wire(r.p(2), (46 * G, 21 * G)); S.pwr('GND', (46 * G, 21 * G)); S.net('GND', (r, 2))

    Q = S.place('velogps:FS8205A', 'Q101', 'FS8205A', 36 * G, 30 * G, ref_at=(36 * G, 34 * G, None),
                val_at=(36 * G, 35 * G, None), **P('Package_TO_SOT_SMD:SOT-23-6', 'FS8205A', 'C2830320', 'TECH PUBLIC'))
    S.wire(U.p(1), (35 * G, 25 * G), (31 * G, 25 * G), (31 * G, 29 * G), Q.p(6)); S.net('DW_OD', (U, 1), (Q, 6))
    S.wire(U.p(3), (37 * G, 25 * G), (41 * G, 25 * G), (41 * G, 29 * G), Q.p(4)); S.net('DW_OC', (U, 3), (Q, 4))
    S.nc(Q, 2); S.expect[('Q101', '5')] = None
    S.wire(Q.p(1), (30 * G, 31 * G)); S.pwr('BAT-', (30 * G, 31 * G)); S.net('BAT-', (Q, 1))
    S.wire(Q.p(3), (41 * G, 31 * G), (44 * G, 31 * G), color='gnd')
    S.pwr('PWR_FLAG', (41 * G, 31 * G), rot=180); S.junction((41 * G, 31 * G))
    S.pwr('GND', (44 * G, 31 * G)); S.net('GND', (Q, 3))
    S.text('BAT- = pôle - de la cellule (B-). GND carte = P- (après les MOSFET).\nSurcharge 4,3 V / décharge 2,4 V / surintensité ~3 A (DW01A).',
           (8 * G, 37 * G), size=1.27)

    # ---------------- B. Charger
    S.box(60 * G, 6 * G, 100 * G, 28 * G, 'Chargeur Li-ion 4,2 V, ~400 mA (TP4054)')
    U = S.place('velogps:TP4054', 'U102', 'TP4054', 80 * G, 16 * G, ref_at=(80 * G, 12 * G, None),
                val_at=(80 * G, 13 * G, None), **P('Package_TO_SOT_SMD:SOT-23-5', 'TP4054', 'C5381776', 'JSMSEMI'))
    S.wire(U.p(4), (70 * G, 15 * G), (66 * G, 15 * G), color='pwr'); S.pwr('VBUS', (66 * G, 15 * G)); S.net('VBUS', (U, 4))
    vcap(S, 'C102', '10uF', 70 * G, 15 * G, net='VBUS')
    r = S.place('Device:R_Small_US', 'R103', '2.4k', 75 * G, 19 * G, ref_at=(75.6 * G, 18.6 * G, 'left'),
                val_at=(75.6 * G, 19.8 * G, 'left'), **R('2.4k'))
    S.wire(U.p(5), (75 * G, 17 * G), r.p(1)); S.net('CHG_PROG', (U, 5), (r, 1))
    S.pwr('GND', r.p(2)); S.net('GND', (r, 2))
    S.pwr('GND', U.p(2)); S.net('GND', (U, 2))
    S.wire(U.p(3), (91 * G, 15 * G), (94 * G, 15 * G), color='pwr'); S.pwr('VBAT', (94 * G, 15 * G)); S.net('VBAT', (U, 3))
    vcap(S, 'C103', '10uF', 91 * G, 15 * G, net='VBAT')
    S.lab(U, 1, 'CHRG_N', G, shape='output', color='ctrl')
    S.text('I_charge = 1000 V / R_PROG = 417 mA', (62 * G, 25 * G))

    # ---------------- C. Power path
    S.box(60 * G, 30 * G, 100 * G, 52 * G, 'Power-path VBUS / VBAT -> VSYS')
    D = S.place('Device:D_Schottky_Small', 'D101', 'B5819W', 80 * G, 36 * G, rot=180, ref_at=(80 * G, 34.5 * G, None),
                val_at=(80 * G, 37.5 * G, None), **P('Diode_SMD:D_SOD-123', 'B5819W', 'C64885', 'MDD'))
    S.wire(D.p(2), (70 * G, 36 * G), color='pwr'); S.pwr('VBUS', (70 * G, 36 * G)); S.net('VBUS', (D, 2))
    Q = S.place('Transistor_FET:AO3401A', 'Q102', 'AO3401A', 80 * G, 42 * G, rot=90, ref_at=(83 * G, 43.5 * G, 'left'),
                val_at=(83 * G, 44.5 * G, 'left'), **AO3401)
    S.wire(Q.p(3), (72 * G, 41 * G), color='pwr'); S.pwr('VBAT', (72 * G, 41 * G)); S.net('VBAT', (Q, 3))
    S.wire(Q.p(1), (80 * G, 45 * G), (80 * G, 46 * G))
    S.wire((80 * G, 45 * G), (74 * G, 45 * G)); S.junction((80 * G, 45 * G)); S.pwr('VBUS', (74 * G, 45 * G))
    r = S.place('Device:R_Small_US', 'R104', '100k', 80 * G, 47 * G, ref_at=(81 * G, 46.6 * G, 'left'),
                val_at=(81 * G, 47.8 * G, 'left'), **R('100k'))
    S.pwr('GND', r.p(2)); S.net('GND', (r, 2)); S.net('VBUS', (Q, 1), (r, 1))
    # VSYS rail
    S.wire(D.p(1), (86 * G, 36 * G), (88 * G, 36 * G), (92 * G, 36 * G), (104 * G, 36 * G), (108 * G, 36 * G),
           (110 * G, 36 * G), color='pwr')
    S.pwr('PWR_FLAG', (86 * G, 36 * G)); S.junction((86 * G, 36 * G))
    S.wire(Q.p(2), (88 * G, 41 * G), (88 * G, 36 * G), color='pwr'); S.junction((88 * G, 36 * G))
    S.pwr('VSYS', (92 * G, 36 * G)); S.junction((92 * G, 36 * G))
    S.net('VSYS', (D, 1), (Q, 2))
    S.text('VBUS présent : Q102 bloqué, VSYS = VBUS - 0,4 V.\nSans VBUS : Q102 passant, VSYS = VBAT.', (62 * G, 49 * G))

    # ---------------- D. LDO
    S.box(102 * G, 30 * G, 134 * G, 52 * G, 'LDO 3,3 V permanent (RT9080, Iq 2 uA)')
    vcap(S, 'C104', '10uF', 104 * G, 36 * G, net='VSYS')
    U = S.place('velogps:RT9080-33GJ5', 'U103', 'RT9080-33GJ5', 114 * G, 37 * G, ref_at=(114 * G, 33 * G, None),
                val_at=(114 * G, 34 * G, None), **P('Package_TO_SOT_SMD:TSOT-23-5', 'RT9080-33GJ5', 'C841192', 'Richtek'))
    S.net('VSYS', (U, 1), (U, 3))
    S.wire(U.p(3), (108 * G, 38 * G), (108 * G, 36 * G)); S.junction((108 * G, 36 * G))
    S.nc(U, 4)
    S.pwr('GND', U.p(2)); S.net('GND', (U, 2))
    S.wire(U.p(5), (121 * G, 36 * G), (124 * G, 36 * G), (128 * G, 36 * G), color='pwr')
    S.pwr('+3V3', (128 * G, 36 * G)); S.net('+3V3', (U, 5))
    vcap(S, 'C105', '22uF', 121 * G, 36 * G, net='+3V3')
    vcap(S, 'C106', '100nF', 124 * G, 36 * G, net='+3V3')

    # ---------------- E. Measurements
    S.box(60 * G, 54 * G, 100 * G, 72 * G, 'Mesures VBAT et VBUS (ADC / détection)')
    for (x, top, rt, rb, lab, ref0, cref) in [(66, 'VBAT', '1M', '1M', 'VBAT_ADC', 105, 'C107'),
                                              (84, 'VBUS', '100k', '100k', 'VBUS_DET', 107, None)]:
        r1 = S.place('Device:R_Small_US', 'R%d' % ref0, rt, x * G, 59 * G, ref_at=((x - 1.4) * G, 58.6 * G, 'right'),
                     val_at=((x - 1.4) * G, 59.8 * G, 'right'), **R(rt))
        S.pwr(top, r1.p(1)); S.net(top, (r1, 1))
        r2 = S.place('Device:R_Small_US', 'R%d' % (ref0 + 1), rb, x * G, 63 * G, ref_at=((x - 1.4) * G, 62.6 * G, 'right'),
                     val_at=((x - 1.4) * G, 63.8 * G, 'right'), **R(rb))
        S.pwr('GND', r2.p(2)); S.net('GND', (r2, 2))
        S.wire(r1.p(2), (x * G, 61 * G), r2.p(1)); S.junction((x * G, 61 * G))
        S.wire((x * G, 61 * G), ((x + 3) * G, 61 * G), ((x + 6) * G, 61 * G), color='an')
        S.glabel(lab, ((x + 6) * G, 61 * G), 0, 'output')
        S.net(lab, (r1, 2), (r2, 1))
        if cref:
            c = S.place('Device:C_Small', cref, '100nF', (x + 3) * G, 63 * G, ref_at=((x + 3.6) * G, 62.6 * G, 'left'),
                        val_at=((x + 3.6) * G, 63.8 * G, 'left'), **C('100nF'))
            S.wire(c.p(1), ((x + 3) * G, 61 * G)); S.junction(((x + 3) * G, 61 * G))
            S.pwr('GND', c.p(2)); S.net(lab, (c, 1)); S.net('GND', (c, 2))
    S.text('VBAT_ADC = VBAT / 2 (GPIO1, ADC1_CH0). VBUS_DET = VBUS / 2 (GPIO3).', (62 * G, 69 * G))
    return S
