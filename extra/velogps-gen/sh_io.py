from schlib import Sheet
from parts import R, C, P, AO3400
G = 2.54

def pullbank(S, items, x0, y, step=6):
    """Bank of vertical pull resistors: rail symbol on top, global label at the bottom."""
    for i, (ref, val, net, rail, color) in enumerate(items):
        x = (x0 + step * i) * G
        r = S.place('Device:R_Small_US', ref, val, x, y, ref_at=(x + 0.6 * G, y - 0.4 * G, 'left'),
                    val_at=(x + 0.6 * G, y + 0.8 * G, 'left'), **R(val))
        S.pwr(rail, r.p(1)); S.net(rail, (r, 1))
        S.lab(r, 2, net, 2 * G, color=color)

def build():
    S = Sheet('IO', 'io.kicad_sch', 'VeloGPS - microSD, accéléromètre, buzzer, boutons, ALS, LED')

    # ---------------- microSD
    S.box(6 * G, 8 * G, 56 * G, 47 * G, 'microSD (SDMMC 4 bits) - TF-018 push-pull, carte interne')
    J = S.place('Connector:Micro_SD_Card_Det1', 'J501', 'TF-018', 42 * G, 26 * G, ref_at=(42 * G, 14 * G, None),
                val_at=(42 * G, 15 * G, None), **P('velogps_parts:TF-SMD_TF-018', 'TF-018', 'C961679', 'Hanbo'))
    for pin, net in ((1, 'SD_D2'), (2, 'SD_D3'), (3, 'SD_CMD'), (5, 'SD_CLK'), (7, 'SD_D0'), (8, 'SD_D1')):
        S.lab(J, pin, net, 6 * G, color='sd')
    p = J.p(4)
    S.wire(p, (8 * G, p[1]), color='pwr'); S.pwr('+3V3', (8 * G, p[1])); S.net('+3V3', (J, 4))
    for ref, val, x in (('C501', '10uF', 10), ('C502', '100nF', 13)):
        c = S.place('Device:C_Small', ref, val, x * G, p[1] + 2 * G, ref_at=((x + 0.6) * G, p[1] + 1.6 * G, 'left'),
                    val_at=((x + 0.6) * G, p[1] + 2.8 * G, 'left'), **C(val))
        S.wire(c.p(1), (x * G, p[1])); S.junction((x * G, p[1])); S.pwr('GND', c.p(2))
        S.net('+3V3', (c, 1)); S.net('GND', (c, 2))
    p = J.p(6)
    S.wire(p, (17 * G, p[1]), color='gnd'); S.pwr('GND', (17 * G, p[1])); S.net('GND', (J, 6))
    S.nc(J, 9)
    S.pwr('GND', J.p('SH')); S.net('GND', (J, 'SH'))
    pullbank(S, [('R501', '10k', 'SD_D0', '+3V3', 'sd'), ('R502', '10k', 'SD_D1', '+3V3', 'sd'),
                 ('R503', '10k', 'SD_D2', '+3V3', 'sd'), ('R504', '10k', 'SD_D3', '+3V3', 'sd'),
                 ('R505', '10k', 'SD_CMD', '+3V3', 'sd')], 10, 38 * G, step=8)
    S.text('Pull-ups 10 k sur D0-D3 et CMD (spéc. SD). Carte 8 Go industrielle, non accessible.', (8 * G, 45.5 * G))

    # ---------------- accelerometer
    S.box(6 * G, 49 * G, 56 * G, 76 * G, 'Accéléromètre SC7A20H (I2C 0x19, INT1 = réveil)')
    U = S.place('velogps:SC7A20H', 'U501', 'SC7A20HTR', 36 * G, 62 * G, ref_at=(42 * G, 67.5 * G, 'left'),
                val_at=(42 * G, 68.5 * G, 'left'),
                **P('velogps_parts:LGA-12_L2.0-W2.0-P0.50-TL', 'SC7A20HTR', 'C19274408', 'Silan'))
    S.lab(U, 12, 'I2C_SCL', 2 * G, color='i2c')
    S.lab(U, 2, 'I2C_SDA', 2 * G, color='i2c')
    S.lab(U, 5, 'ACC_INT1', 2 * G, shape='output', color='ctrl')
    S.nc(U, 6); S.expect[('U501', '11')] = None
    a, b = U.p(1), U.p(10)
    S.wire(a, (24 * G, a[1])); S.wire(b, (24 * G, b[1]), (24 * G, a[1]), (24 * G, 55 * G)); S.junction((24 * G, a[1]))
    S.pwr('+3V3', (24 * G, 55 * G)); S.net('+3V3', (U, 1), (U, 10))
    v1, v2 = U.p(7), U.p(3)
    S.wire(v1, (v1[0], 54 * G), color='pwr'); S.wire(v2, (v2[0], 54 * G), color='pwr')
    S.wire((v1[0], 54 * G), (v2[0], 54 * G), (44 * G, 54 * G), (47 * G, 54 * G), color='pwr'); S.junction((v2[0], 54 * G))
    S.pwr('+3V3', (v1[0], 54 * G)); S.net('+3V3', (U, 7), (U, 3))
    for ref, x in (('C503', 44), ('C504', 47)):
        c = S.place('Device:C_Small', ref, '100nF', x * G, 56 * G, ref_at=((x + 0.6) * G, 55.6 * G, 'left'),
                    val_at=((x + 0.6) * G, 56.8 * G, 'left'), **C('100nF'))
        S.wire(c.p(1), (x * G, 54 * G))
        if x == 44: S.junction((x * G, 54 * G))
        S.pwr('GND', c.p(2)); S.net('+3V3', (c, 1)); S.net('GND', (c, 2))
    g = [U.p(9), U.p(8), U.p(4)]
    for q in g: S.wire(q, (q[0], g[0][1] + G))
    S.wire((g[0][0], g[0][1] + G), (g[2][0], g[0][1] + G)); S.junction((g[1][0], g[0][1] + G))
    S.pwr('GND', (g[1][0], g[0][1] + G)); S.net('GND', (U, 9), (U, 8), (U, 4))
    S.text('SDO/SA0 et CS à 3V3 : mode I2C, adresse 0x19.\nBrochage SC7A20H (différent du LIS2DH12). INT2 non câblée.', (8 * G, 73 * G))

    # ---------------- buzzer
    S.box(60 * G, 8 * G, 96 * G, 44 * G, 'Buzzer magnétique MLT-8530 (PWM 2,7 kHz)')
    B = S.place('Device:Buzzer', 'BZ501', 'MLT-8530', 84 * G, 20 * G, ref_at=(86 * G, 18.5 * G, 'left'),
                val_at=(86 * G, 19.5 * G, 'left'),
                **P('velogps_parts:BUZ-SMD_4P-L8.5-W8.5-P8.50-BR', 'MLT-8530', 'C94599', 'Jiangsu Huaneng'))
    D = S.place('Diode:1N4148WS', 'D501', '1N4148WS', 74 * G, 20.5 * G, rot=270, ref_at=(70.5 * G, 20 * G, None),
                val_at=(70.5 * G, 21 * G, None), **P('Diode_SMD:D_SOD-323', '1N4148WS', 'C2128', 'CJ'))
    pp, pm = B.p(1), B.p(2)
    k, an = D.p(1), D.p(2)
    S.wire(pp, (k[0], pp[1]), color='pwr')
    S.wire((k[0], pp[1]), k, color='pwr')
    S.wire((k[0], pp[1]), (k[0], 15 * G), color='pwr'); S.pwr('VSYS', (k[0], 15 * G)); S.junction((k[0], pp[1]))
    Q = S.place('Transistor_FET:AO3400A', 'Q501', 'AO3400A', 77 * G, 30 * G, ref_at=(79 * G, 29.6 * G, 'left'),
                val_at=(79 * G, 30.6 * G, 'left'), **AO3400)
    d = Q.p(3)
    S.wire(pm, (d[0], pm[1]), d, color='pwr')
    S.wire(an, (an[0], 25 * G), (d[0], 25 * G), color='pwr'); S.junction((d[0], 25 * G))
    S.net('VSYS', (B, 1), (D, 1)); S.net('BUZ_N', (B, 2), (D, 2), (Q, 3))
    S.pwr('GND', Q.p(2)); S.net('GND', (Q, 2))
    gq = Q.p(1)
    S.wire(gq, (72 * G, gq[1]), (66 * G, gq[1]), color='ctrl'); S.glabel('BUZZER', (66 * G, gq[1]), 180, 'input')
    r = S.place('Device:R_Small_US', 'R506', '100k', 72 * G, gq[1] + 2 * G, ref_at=(71.4 * G, gq[1] + 1.6 * G, 'right'),
                val_at=(71.4 * G, gq[1] + 2.8 * G, 'right'), **R('100k'))
    S.wire(r.p(1), (72 * G, gq[1])); S.junction((72 * G, gq[1])); S.pwr('GND', r.p(2))
    S.net('BUZZER', (Q, 1), (r, 1)); S.net('GND', (r, 2))
    S.text('Volume réglable par rapport cyclique.\nÉvent ePTFE de la coque en face du buzzer.', (62 * G, 40 * G))

    # ---------------- buttons
    S.box(60 * G, 48 * G, 96 * G, 82 * G, 'Boutons : flanc (TS24CA) + 2 en façade (TS-1187A)')
    sw = [('SW501', 'BTN_SIDE', 'TS24CA', 'velogps_parts:SW-SMD_2P-TS24CA', 'C393942', 'SHOU HAN', 'TS24CA', 'R507', '10k', False, 56),
          ('SW502', 'BTN_PAGE', 'TS-1187A', 'velogps_parts:SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5', 'C318884', 'XKB', 'TS-1187A-B-A-B', 'R508', '100k', True, 64),
          ('SW503', 'BTN_START', 'TS-1187A', 'velogps_parts:SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5', 'C318884', 'XKB', 'TS-1187A-B-A-B', 'R509', '10k', False, 75)]
    for ref, net, val, fp, lcsc, man, mpn, rref, rval, active_high, y in sw:
        s = S.place('Switch:SW_Push', ref, val, 84 * G, y * G, ref_at=(84 * G, (y - 1.6) * G, None),
                    val_at=(84 * G, (y + 1.4) * G, None), **P(fp, mpn, lcsc, man))
        p2 = s.p(2)
        S.wire(p2, (90 * G, p2[1]))
        S.pwr('+3V3' if active_high else 'GND', (90 * G, p2[1]))
        S.net('+3V3' if active_high else 'GND', (s, 2))
        S.wire(s.p(1), (74 * G, y * G), (68 * G, y * G), color='ctrl')
        S.glabel(net, (68 * G, y * G), 180, 'output'); S.junction((74 * G, y * G))
        if active_high:
            r = S.place('Device:R_Small_US', rref, rval, 74 * G, (y + 2) * G, ref_at=(74.6 * G, (y + 1.6) * G, 'left'),
                        val_at=(74.6 * G, (y + 2.8) * G, 'left'), **R(rval))
            S.wire(r.p(1), (74 * G, y * G)); S.pwr('GND', r.p(2)); S.net('GND', (r, 2))
        else:
            r = S.place('Device:R_Small_US', rref, rval, 74 * G, (y - 2) * G, ref_at=(74.6 * G, (y - 2.4) * G, 'left'),
                        val_at=(74.6 * G, (y - 1.2) * G, 'left'), **R(rval))
            S.wire(r.p(2), (74 * G, y * G)); S.pwr('+3V3', r.p(1)); S.net('+3V3', (r, 1))
        S.net(net, (s, 1), (r, 2) if not active_high else (r, 1))
    S.text('SIDE (IO0) : marche/menu, strap téléchargement.\nPAGE (IO46) : actif haut, strap à 0 au boot.\nSTART (IO15) : actif bas, réveil RTC.', (62 * G, 78.5 * G))

    # ---------------- ambient light + LED
    S.box(100 * G, 8 * G, 130 * G, 44 * G, 'Capteur de lumière et LED d\'état (sous la vitre)')
    Qp = S.place('Device:Q_Photo_NPN', 'Q502', 'ALS-PT19', 108 * G, 18 * G, ref_at=(110 * G, 17.6 * G, 'left'),
                 val_at=(110 * G, 18.6 * G, 'left'),
                 **P('velogps_parts:SENSORS-SMD_ALS-PT19', 'ALS-PT19-315C/L177/TR8', 'C146233', 'Everlight'))
    S.pwr('+3V3_DISP', Qp.p(1)); S.net('+3V3_DISP', (Qp, 1))
    e = Qp.p(2)
    r = S.place('Device:R_Small_US', 'R510', '10k', e[0], e[1] + 3 * G, ref_at=(e[0] + 0.6 * G, e[1] + 2.6 * G, 'left'),
                val_at=(e[0] + 0.6 * G, e[1] + 3.8 * G, 'left'), **R('10k'))
    S.wire(e, (e[0], e[1] + G), r.p(1), color='an')
    S.wire((e[0], e[1] + G), (e[0] + 6 * G, e[1] + G), color='an'); S.junction((e[0], e[1] + G))
    S.glabel('ALS_ADC', (e[0] + 6 * G, e[1] + G), 0, 'output')
    S.pwr('GND', r.p(2)); S.net('ALS_ADC', (Qp, 2), (r, 1)); S.net('GND', (r, 2))
    S.text('Alimenté par 3V3_DISP (coupé en veille).\nV(ALS_ADC) ~ I_ph x 10 k (IO4, ADC1_CH3).', (102 * G, 30 * G))
    L = S.place('Device:LED_Small', 'D502', 'LED rouge', 112 * G, 37 * G, rot=180, ref_at=(112 * G, 35.6 * G, None),
                val_at=(112 * G, 38.4 * G, None), **P('LED_SMD:LED_0603_1608Metric', 'KT-0603R', 'C2286', 'KENTO'))
    S.wire(L.p(2), (106 * G, 37 * G), color='ctrl'); S.glabel('STATUS_LED', (106 * G, 37 * G), 180, 'input')
    r = S.place('Device:R_Small_US', 'R511', '1k', 117 * G, 39 * G, ref_at=(117.6 * G, 38.6 * G, 'left'),
                val_at=(117.6 * G, 39.8 * G, 'left'), **R('1k'))
    S.wire(L.p(1), (117 * G, 37 * G), r.p(1)); S.pwr('GND', r.p(2))
    S.net('STATUS_LED', (L, 2)); S.net('LED_K', (L, 1), (r, 1)); S.net('GND', (r, 2))
    S.text('LED vers GND : IO45 tiré à 0 au boot (strap VDD_SPI = 3,3 V).', (102 * G, 42.5 * G))
    return S
