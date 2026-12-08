from schlib import Sheet
from parts import R, C, P, AO3400
from sh_gnss import hi_side_switch, rail_caps
G = 2.54
TPAD = dict(fp='TestPoint:TestPoint_Pad_1.5x1.5mm', in_bom=False)

def build():
    S = Sheet('Ecran', 'display.kicad_sch', 'VeloGPS - Ecran, tactile, rétroéclairage')

    S.box(6 * G, 8 * G, 36 * G, 34 * G, 'Interrupteur 3V3_DISP (OFF par défaut)')
    hi_side_switch(S, 'Q401', 'R401', 26 * G, 18 * G, '+3V3', '+3V3_DISP', 'DISP_PWR_EN_N')
    S.text('Alimente le boost 5 V, le tactile\net le capteur de lumière.', (8 * G, 30 * G))

    # ---------------- boost + VDD selection
    S.box(6 * G, 38 * G, 68 * G, 62 * G, 'Boost 5 V (ME2188A50) et sélection VDD écran (0 ohm)')
    U = S.place('velogps:ME2188A50M3G', 'U401', 'ME2188A50M3G', 30 * G, 48 * G, ref_at=(30 * G, 43.5 * G, None),
                val_at=(30 * G, 44.5 * G, None), **P('Package_TO_SOT_SMD:SOT-23', 'ME2188A50M3G', 'C427466', 'MICRONE'))
    L = S.place('Device:L_Small', 'L401', '22uH', 22 * G, 48 * G, rot=90, ref_at=(23 * G, 46.6 * G, None),
                val_at=(23 * G, 47.3 * G, None),
                **P('Inductor_SMD:L_Changjiang_FNR3015S', 'FNR3015S220MT', 'C167761', 'cjiang'))
    S.wire(L.p(2), U.p(2), color='pwr'); S.net('BOOST_LX', (L, 2), (U, 2))
    S.wire(L.p(1), (18 * G, 48 * G), (12 * G, 48 * G), color='pwr'); S.pwr('+3V3_DISP', (12 * G, 48 * G))
    c = S.place('Device:C_Small', 'C401', '10uF', 18 * G, 50 * G, ref_at=(18.6 * G, 49.6 * G, 'left'),
                val_at=(18.6 * G, 50.8 * G, 'left'), **C('10uF'))
    S.wire(c.p(1), (18 * G, 48 * G)); S.junction((18 * G, 48 * G)); S.pwr('GND', c.p(2))
    S.net('+3V3_DISP', (L, 1), (c, 1)); S.net('GND', (c, 2))
    S.pwr('GND', U.p(1)); S.net('GND', (U, 1))
    S.wire(U.p(3), (37 * G, 48 * G), (40 * G, 48 * G), (42 * G, 48 * G), color='pwr'); S.pwr('+5V', (42 * G, 48 * G))
    S.net('+5V', (U, 3))
    for ref, val, x in (('C402', '10uF', 37), ('C403', '100nF', 40)):
        c = S.place('Device:C_Small', ref, val, x * G, 50 * G, ref_at=((x + 0.6) * G, 49.6 * G, 'left'),
                    val_at=((x + 0.6) * G, 50.8 * G, 'left'), **C(val))
        S.wire(c.p(1), (x * G, 48 * G)); S.junction((x * G, 48 * G)); S.pwr('GND', c.p(2))
        S.net('+5V', (c, 1)); S.net('GND', (c, 2))
    S.text('L401 et C402 au plus près de U401 (boucle LX-VOUT-GND courte).', (8 * G, 59 * G))
    # VDD_LCD selection
    for ref, src, x, dnp in (('R402', '+5V', 48, False), ('R403', '+3V3_DISP', 54, True)):
        r = S.place('Device:R_Small_US', ref, '0R', x * G, 48 * G, ref_at=((x + 0.6) * G, 47.6 * G, 'left'),
                    val_at=((x + 0.6) * G, 48.8 * G, 'left'), **R('0R', dnp=dnp))
        S.pwr(src, r.p(1)); S.net(src, (r, 1)); S.net('VDD_LCD', (r, 2))
        S.wire(r.p(2), (x * G, 51 * G), color='pwr')
    S.wire((48 * G, 51 * G), (54 * G, 51 * G), color='pwr'); S.junction((54 * G, 51 * G))
    S.wire((54 * G, 51 * G), (56 * G, 51 * G), (58 * G, 51 * G), (61 * G, 51 * G), (64 * G, 51 * G), color='pwr')
    S.pwr('VDD_LCD', (64 * G, 51 * G))
    S.pwr('PWR_FLAG', (56 * G, 51 * G), rot=180); S.junction((56 * G, 51 * G))
    for ref, val, x in (('C404', '1uF', 58), ('C405', '100nF', 61)):
        c = S.place('Device:C_Small', ref, val, x * G, 53 * G, ref_at=((x + 0.6) * G, 52.6 * G, 'left'),
                    val_at=((x + 0.6) * G, 53.8 * G, 'left'), **C(val))
        S.wire(c.p(1), (x * G, 51 * G)); S.junction((x * G, 51 * G)); S.pwr('GND', c.p(2))
        S.net('VDD_LCD', (c, 1)); S.net('GND', (c, 2))
    S.text('Sharp LS027B7DH01 (5 V) : R402 monté, R403 non monté.\nVariante JDI LPM027M128C (3 V) : R403 monté, R402 retiré.', (44 * G, 41 * G))

    # ---------------- display FPC
    S.box(70 * G, 8 * G, 110 * G, 46 * G, 'Écran MIP 2,7" - FPC 10P 0,5 mm (brochage Sharp)')
    J = S.place('Connector_Generic_MountingPin:Conn_01x10_MountingPin', 'J401', 'FPC 10P écran', 100 * G, 24 * G,
                ref_at=(99 * G, 17.5 * G, 'left'), val_at=(99 * G, 18.5 * G, 'left'),
                **P('velogps_parts:FPC-SMD_10P-P0.50_HC-FPC-05-09-10RLTAG', 'HC-FPC-05-09-10RLTAG', 'C5213750', 'HCTL'))
    names = ['SCLK', 'SI', 'SCS', 'EXTCOMIN', 'DISP', 'VDDA', 'VDD', 'EXTMODE', 'VSS', 'VSSA']
    for i, (n, net) in enumerate(zip(names[:5], ['LCD_SCLK', 'LCD_SI', 'LCD_SCS', 'LCD_EXTCOMIN', 'LCD_DISP'])):
        S.lab(J, i + 1, net, 6 * G, shape='input', color='spi')
    for k in (6, 7, 8):
        p = J.p(k)
        S.wire(p, (94 * G, p[1]), color='pwr')
    S.wire((94 * G, J.p(6)[1]), (94 * G, J.p(7)[1]), (94 * G, J.p(8)[1]), (88 * G, J.p(8)[1]), color='pwr')
    S.junction((94 * G, J.p(7)[1])); S.junction((94 * G, J.p(8)[1]))
    S.pwr('VDD_LCD', (88 * G, J.p(8)[1]))
    S.net('VDD_LCD', (J, 6), (J, 7), (J, 8))
    S.wire(J.p(9), (96 * G, J.p(9)[1]), (96 * G, J.p(10)[1] + 2 * G), color='gnd')
    S.wire(J.p(10), (96 * G, J.p(10)[1]), color='gnd'); S.junction((96 * G, J.p(10)[1]))
    S.pwr('GND', (96 * G, J.p(10)[1] + 2 * G))
    S.pwr('GND', J.p('MP')); S.net('GND', (J, 9), (J, 10), (J, 'MP'))
    S.text('1 SCLK, 2 SI, 3 SCS, 4 EXTCOMIN, 5 DISP, 6 VDDA, 7 VDD, 8 EXTMODE, 9 VSS, 10 VSSA.\nEXTMODE = VDD : inversion COM par EXTCOMIN (1 Hz, LEDC).\nNappe Sharp sur un grand côté (plan LD-28305A fig. 8-1) : sort à gauche,\nrepliée sous la dalle. Connecteur double contact (haut et bas), h 1,0 mm.\nA CONFIRMER SUR ECHANTILLON : côté de la broche 1 de la nappe (plan Sharp muet).\nLe pli (axe // y) garde l’ordre en y : la broche la plus haute sur la dalle reste en haut de J401.\nJ401 broche 1 = en haut (y 49,25). Si la broche 1 Sharp est en bas : inverser 1<->10 ici.', (72 * G, 40 * G))

    # ---------------- touch FPC
    S.box(50 * G, 66 * G, 110 * G, 92 * G, 'Dalle tactile CTP (FT6336U) - FPC 6P 0,5 mm')
    J = S.place('Connector_Generic_MountingPin:Conn_01x06_MountingPin', 'J402', 'FPC 6P tactile', 100 * G, 76 * G,
                ref_at=(99 * G, 71.5 * G, 'left'), val_at=(99 * G, 72.5 * G, 'left'),
                **P('velogps_parts:FPC-SMD_6P-P0.50_HC-FPC-05-09-6RLTAG', 'HC-FPC-05-09-6RLTAG', 'C5213748', 'HCTL'))
    # pin1 TP_VDD node
    y1 = J.p(1)[1]
    S.wire(J.p(1), (84 * G, y1), (80 * G, y1), (76 * G, y1), (72 * G, y1), color='pwr')
    for ref, src, x, dnp in (('R404', '+3V3_DISP', 80, False), ('R405', '+3V3', 84, True)):
        r = S.place('Device:R_Small_US', ref, '0R', x * G, y1 - 2 * G, ref_at=((x + 0.6) * G, y1 - 2.4 * G, 'left'),
                    val_at=((x + 0.6) * G, y1 - 1.2 * G, 'left'), **R('0R', dnp=dnp))
        S.pwr(src, r.p(1)); S.wire(r.p(2), (x * G, y1)); S.junction((x * G, y1))
        S.net(src, (r, 1)); S.net('TP_VDD', (r, 2))
    c = S.place('Device:C_Small', 'C406', '100nF', 76 * G, y1 + 2 * G, ref_at=(75.4 * G, y1 + 1.6 * G, 'right'),
                val_at=(75.4 * G, y1 + 2.8 * G, 'right'), **C('100nF'))
    S.wire(c.p(1), (76 * G, y1)); S.junction((76 * G, y1)); S.pwr('GND', c.p(2))
    S.net('TP_VDD', (J, 1), (c, 1)); S.net('GND', (c, 2))
    # pin2 GND
    y2 = J.p(2)[1]
    S.wire(J.p(2), (79 * G, y2), color='gnd'); S.pwr('GND', (79 * G, y2)); S.net('GND', (J, 2))
    S.lab(J, 3, 'I2C_SDA', 2 * G, color='i2c')
    S.lab(J, 4, 'I2C_SCL', 2 * G, color='i2c')
    S.lab(J, 5, 'TP_INT', 2 * G, shape='output', color='ctrl')
    # pin6 RST with RC on TP_VDD
    y6 = J.p(6)[1]
    S.wire(J.p(6), (72 * G, y6), (69 * G, y6), color='ctrl')
    r = S.place('Device:R_Small_US', 'R406', '10k', 72 * G, y1 + 3 * G, ref_at=(71.4 * G, y1 + 2.6 * G, 'right'),
                val_at=(71.4 * G, y1 + 3.8 * G, 'right'), **R('10k'))
    S.wire(r.p(1), (72 * G, y1)); S.wire(r.p(2), (72 * G, y6)); S.junction((72 * G, y6))
    c = S.place('Device:C_Small', 'C407', '1uF', 69 * G, y6 + 2 * G, ref_at=(68.4 * G, y6 + 1.6 * G, 'right'),
                val_at=(68.4 * G, y6 + 2.8 * G, 'right'), **C('1uF'))
    S.wire(c.p(1), (69 * G, y6)); S.pwr('GND', c.p(2))
    S.net('TP_VDD', (r, 1)); S.net('TP_RST', (J, 6), (r, 2), (c, 1)); S.net('GND', (c, 2))
    S.pwr('GND', J.p('MP')); S.net('GND', (J, 'MP'))
    S.text('Brochage CTP supposé : 1 VDD, 2 GND, 3 SDA, 4 SCL, 5 INT, 6 RST (à confirmer avec la dalle).\nRST : RC 10 k / 1 uF -> reset à chaque mise sous tension de 3V3_DISP.\nR405 (option) : tactile sur 3V3 permanent si la fuite I2C rail coupé est gênante.',
           (52 * G, 87 * G))

    # ---------------- backlight (JDI variant, not fitted)
    S.box(6 * G, 66 * G, 46 * G, 92 * G, 'Rétroéclairage (variante JDI, non monté)')
    S.pwr('VSYS', (14 * G, 72 * G))
    r = S.place('Device:R_Small_US', 'R407', '47R', 14 * G, 74 * G, ref_at=(14.6 * G, 73.6 * G, 'left'),
                val_at=(14.6 * G, 74.8 * G, 'left'), **R('47R', dnp=True))
    S.wire((14 * G, 72 * G), r.p(1)); S.net('VSYS', (r, 1))
    S.wire(r.p(2), (14 * G, 77 * G), (18 * G, 77 * G), color='pwr')
    t1 = S.place('Connector:TestPoint', 'TP401', 'BL+', 18 * G, 77 * G, ref_at=(19 * G, 74.5 * G, 'left'),
                 val_at=(19 * G, 75.5 * G, 'left'), **TPAD)
    S.net('BL_A', (r, 2), (t1, 1))
    Q = S.place('Transistor_FET:AO3400A', 'Q402', 'AO3400A', 30 * G, 84 * G, ref_at=(32 * G, 83.6 * G, 'left'),
                val_at=(32 * G, 84.6 * G, 'left'), **dict(AO3400, dnp=True))
    t2 = S.place('Connector:TestPoint', 'TP402', 'BL-', 31 * G, 79 * G, ref_at=(32 * G, 76.5 * G, 'left'),
                 val_at=(32 * G, 77.5 * G, 'left'), **TPAD)
    S.wire(Q.p(3), t2.p(1), color='pwr'); S.net('BL_K', (Q, 3), (t2, 1))
    S.pwr('GND', Q.p(2)); S.net('GND', (Q, 2))
    S.wire(Q.p(1), (24 * G, 84 * G), (20 * G, 84 * G), color='ctrl'); S.glabel('BL_PWM', (20 * G, 84 * G), 180, 'input')
    r = S.place('Device:R_Small_US', 'R408', '100k', 24 * G, 86 * G, ref_at=(24.6 * G, 85.6 * G, 'left'),
                val_at=(24.6 * G, 86.8 * G, 'left'), **R('100k', dnp=True))
    S.wire(r.p(1), (24 * G, 84 * G)); S.junction((24 * G, 84 * G)); S.pwr('GND', r.p(2))
    S.net('BL_PWM', (Q, 1), (r, 1)); S.net('GND', (r, 2))
    S.text('Pads BL+/BL- pour la nappe LED du JDI.\nI_LED ~ (VSYS - Vf) / R407, PWM par IO47.', (8 * G, 90 * G))
    return S
