from schlib import Sheet
from parts import R, C, P
G = 2.54

LEFT = [('EN', None), ('IO0', 'BTN_SIDE'), ('IO1', 'VBAT_ADC'), ('IO2', 'DISP_PWR_EN_N'), ('IO3', 'VBUS_DET'),
        ('IO4', 'ALS_ADC'), ('IO5', 'ACC_INT1'), ('IO6', 'CHRG_N'), ('IO7', 'TP_INT'), ('IO8', 'I2C_SDA'),
        ('IO9', 'LCD_EXTCOMIN'), ('IO10', 'LCD_SCS'), ('IO11', 'LCD_SI'), ('IO12', 'LCD_SCLK'),
        ('IO13', 'GNSS_PWR_EN_N'), ('IO14', 'LCD_DISP'), ('IO15', 'BTN_START'), ('IO16', 'GNSS_TXD')]
RIGHT = [('TXD0', 'U0TXD'), ('RXD0', 'U0RXD'), ('IO17', 'GNSS_RXD'), ('IO18', 'I2C_SCL'), ('IO21', 'SD_D3'),
         ('IO38', 'SD_CMD'), ('IO39', 'SD_CLK'), ('IO40', 'SD_D0'), ('IO41', 'SD_D1'), ('IO42', 'SD_D2'),
         ('IO45', 'STATUS_LED'), ('IO46', 'BTN_PAGE'), ('IO47', 'BL_PWM'), ('IO48', 'BUZZER')]
COLOR = {'I2C': 'i2c', 'LCD': 'spi', 'SD_': 'sd', 'GNSS_TXD': 'uart', 'GNSS_RXD': 'uart', 'U0': 'uart'}
SHAPE_IN = {'VBAT_ADC', 'VBUS_DET', 'ALS_ADC', 'ACC_INT1', 'CHRG_N', 'TP_INT', 'GNSS_TXD', 'BTN_SIDE', 'BTN_START',
            'BTN_PAGE', 'U0RXD'}

def col(n):
    for k, v in COLOR.items():
        if n.startswith(k): return v
    return 'ctrl'

def build():
    S = Sheet('MCU_USB', 'mcu.kicad_sch', 'VeloGPS - ESP32-S3 + USB-C')
    S.box(60 * G, 32 * G, 112 * G, 70 * G, 'ESP32-S3-WROOM-1-N16R8 (antenne PCB en coin, keep-out toutes couches)')
    U = S.place('RF_Module:ESP32-S3-WROOM-1', 'U201', 'ESP32-S3-WROOM-1-N16R8', 90 * G, 55 * G,
                ref_at=(93 * G, 43 * G, 'left'), val_at=(93 * G, 44 * G, 'left'),
                **P('velogps_parts:ESP32-S3-WROOM-1_CornerAntenna', 'ESP32-S3-WROOM-1-N16R8', 'C2913202', 'Espressif'))
    pins = {v[0][4]: k for k, v in U.pins.items()}  # name -> number
    num = lambda n: pins[n]
    for nm, net in LEFT + RIGHT:
        if net: S.lab(U, num(nm), net, 2 * G, shape='input' if net in SHAPE_IN else 'output' if net not in ('I2C_SDA', 'I2C_SCL') else 'bidirectional', color=col(net))
    for nm in ('IO35', 'IO36', 'IO37'):
        S.nc(U, num(nm))
    S.text('IO35-37 : PSRAM octale (interne)', (98 * G, 54 * G), size=1.0)
    # supply + decoupling
    S.wire(U.p(2), (90 * G, 38 * G), (90 * G, 37 * G), color='pwr'); S.pwr('+3V3', (90 * G, 37 * G))
    S.wire((90 * G, 38 * G), (87 * G, 38 * G), (83 * G, 38 * G), color='pwr'); S.junction((90 * G, 38 * G))
    for ref, val, x in (('C201', '10uF', 83), ('C202', '100nF', 87)):
        c = S.place('Device:C_Small', ref, val, x * G, 40 * G, ref_at=((x + 0.6) * G, 39.6 * G, 'left'),
                    val_at=((x + 0.6) * G, 40.8 * G, 'left'), **C(val))
        S.wire(c.p(1), (x * G, 38 * G))
        if x == 87: S.junction((x * G, 38 * G))
        S.pwr('GND', c.p(2)); S.net('+3V3', (c, 1)); S.net('GND', (c, 2))
    S.net('+3V3', (U, 2))
    S.pwr('GND', U.p(1)); S.net('GND', (U, 1), (U, 40), (U, 41))
    # EN reset RC
    en = U.p(num('EN'))
    S.wire(en, (72 * G, 46 * G), (70 * G, 46 * G), (66 * G, 46 * G), color='ctrl')
    S.glabel('EN', (66 * G, 46 * G), 180, 'bidirectional')
    r = S.place('Device:R_Small_US', 'R201', '10k', 72 * G, 44 * G, ref_at=(72.6 * G, 43.6 * G, 'left'),
                val_at=(72.6 * G, 44.8 * G, 'left'), **R('10k'))
    S.wire(r.p(2), (72 * G, 46 * G)); S.junction((72 * G, 46 * G)); S.pwr('+3V3', r.p(1))
    c = S.place('Device:C_Small', 'C203', '1uF', 70 * G, 48 * G, ref_at=(69.4 * G, 47.6 * G, 'right'),
                val_at=(69.4 * G, 48.8 * G, 'right'), **C('1uF'))
    S.wire(c.p(1), (70 * G, 46 * G)); S.junction((70 * G, 46 * G)); S.pwr('GND', c.p(2))
    S.net('EN', (U, num('EN')), (r, 2), (c, 1)); S.net('+3V3', (r, 1)); S.net('GND', (c, 2))
    S.text('Straps : IO0 = BTN_SIDE (pull-up), IO3 = VBUS_DET (JTAG ignoré sans efuse),\nIO45 = LED vers GND (VDD_SPI 3,3 V), IO46 = BTN_PAGE actif haut (pull-down).',
           (62 * G, 67 * G))

    # ---------------- USB-C
    S.box(114 * G, 42 * G, 160 * G, 72 * G, 'USB-C IPX7 (joint torique), ESD USBLC6-2SC6, CC 5,1 k (puissance par défaut)')
    J = S.place('Connector:USB_C_Receptacle_USB2.0_16P', 'J201', 'USB-C IPX7', 150 * G, 57 * G, mirror='y',
                ref_at=(150 * G, 46 * G, None), val_at=(150 * G, 47 * G, None),
                **P('velogps_parts:USB-C-SMD_JS16T-TYPE-C477-DWH4-FSQ', 'JS16T-TYPE-C477-DWH4-FSQ', 'C49118448', 'JUSHUO'))
    E = S.place('velogps:USBLC6-2SC6', 'U202', 'USBLC6-2SC6', 124 * G, 56 * G,
                ref_at=(127 * G, 60 * G, 'left'), val_at=(127 * G, 61 * G, 'left'),
                **P('Package_TO_SOT_SMD:SOT-23-6', 'USBLC6-2SC6', 'C2827654', 'TECH PUBLIC'))
    # D- on IO1 line, D+ on IO2 line
    # D+ on the ESD I/O1 channel (pins 1/6), D- on I/O2 (pins 3/4): keeps the pair order on the PCB
    S.wire(U.p(num('USB_D-')), (107 * G, 50 * G), (107 * G, 57 * G), E.p(3), color='usb')
    S.wire(U.p(num('USB_D+')), (108 * G, 51 * G), (108 * G, 56 * G), E.p(1), color='usb')
    S.wire(E.p(4), J.p('B7'), color='usb')
    S.wire(J.p('A7'), (143 * G, 56 * G), (143 * G, 57 * G), color='usb'); S.junction((143 * G, 57 * G))
    S.wire(E.p(6), (140 * G, 56 * G), (140 * G, 58 * G), J.p('A6'), color='usb')
    S.wire(J.p('B6'), (141 * G, 59 * G), (141 * G, 58 * G), color='usb'); S.junction((141 * G, 58 * G))
    S.net('USB_D-', (U, num('USB_D-')), (E, 3), (E, 4), (J, 'A7'), (J, 'B7'))
    S.net('USB_D+', (U, num('USB_D+')), (E, 1), (E, 6), (J, 'A6'), (J, 'B6'))
    S.text('USB D+/D- : paire différentielle 90 ohms', (109 * G, 63 * G), size=1.0)
    # VBUS
    S.wire(J.p('A4'), (133 * G, 51 * G), (128 * G, 51 * G), (124 * G, 51 * G), color='pwr')
    S.wire(E.p(5), (124 * G, 51 * G), color='pwr')
    S.pwr('PWR_FLAG', (133 * G, 51 * G)); S.junction((133 * G, 51 * G))
    S.pwr('VBUS', (128 * G, 51 * G)); S.junction((128 * G, 51 * G))
    S.net('VBUS', (J, 'A4'), (J, 'A9'), (J, 'B4'), (J, 'B9'), (E, 5))
    # CC
    r = S.place('Device:R_Small_US', 'R203', '5.1k', 141 * G, 54 * G, rot=90, ref_at=(141 * G, 54.8 * G, None),
                val_at=(141 * G, 55.55 * G, None), **R('5.1k'))
    S.wire(r.p(2), J.p('B5')); S.wire(r.p(1), (139 * G, 54 * G)); S.pwr('GND', (139 * G, 54 * G))
    S.net('CC2', (r, 2), (J, 'B5')); S.net('GND', (r, 1))
    r2 = S.place('Device:R_Small_US', 'R202', '5.1k', 136 * G, 53 * G, rot=90, ref_at=(136 * G, 52.2 * G, None),
                 val_at=(136 * G, 53.8 * G, None), **R('5.1k'))
    S.wire(r2.p(2), J.p('A5')); S.wire(r2.p(1), (134 * G, 53 * G)); S.pwr('GND', (134 * G, 53 * G))
    S.net('CC1', (r2, 2), (J, 'A5')); S.net('GND', (r2, 1))
    S.nc(J, 'A8'); S.nc(J, 'B8')
    S.pwr('GND', J.p('A1')); S.net('GND', (J, 'A1'), (J, 'A12'), (J, 'B1'), (J, 'B12'))
    S.pwr('GND', J.p('SH'))
    S.net('GND', (J, 'SH'))
    S.pwr('GND', E.p(2)); S.net('GND', (E, 2))

    # ---------------- Pull-ups
    S.box(60 * G, 74 * G, 100 * G, 96 * G, 'Pull-ups bus I2C et CHRG_N')
    for i, (ref, val, net, dnp) in enumerate((('R204', '4.7k', 'I2C_SDA', False), ('R205', '4.7k', 'I2C_SCL', False),
                                               ('R206', '100k', 'CHRG_N', True))):
        x = (66 + 10 * i) * G
        r = S.place('Device:R_Small_US', ref, val, x, 82 * G, ref_at=(x + 0.6 * G, 81.6 * G, 'left'),
                    val_at=(x + 0.6 * G, 82.8 * G, 'left'), **R(val, dnp=dnp))
        S.pwr('+3V3', r.p(1)); S.net('+3V3', (r, 1))
        S.lab(r, 2, net, 2 * G, shape='bidirectional' if 'I2C' in net else 'input', color=col(net))
    S.text('R206 non monté : pull-up interne de IO6 activée seulement si VBUS_DET = 1\n(évite un courant de fuite vers le TP4054 non alimenté).',
           (62 * G, 92 * G))
    return S
