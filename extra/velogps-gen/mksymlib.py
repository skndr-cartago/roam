# Builds the project symbol library boards/velogps/lib/velogps.kicad_sym (library file, not an open KiCad document)
import sys
OUT=sys.argv[1]
def eff(hide=False, justify=None):
    j=f' (justify {justify})' if justify else ''
    return f'(effects (font (size 1.27 1.27)){j}{" (hide yes)" if hide else ""})'
def prop(k,v,x=0,y=0,hide=False,justify=None):
    return f'\t\t(property "{k}" "{v}" (at {x} {y} 0) {eff(hide,justify)})\n'
def pin(typ,num,name,x,y,ang,length=2.54,hidden=False):
    h=' hide' if hidden else ''
    return f'\t\t\t(pin {typ} line{h} (at {x} {y} {ang}) (length {length}) (name "{name}" {eff()}) (number "{num}" {eff()}))\n'
def box(name,ref,val,fp,ds,desc,w,h,pins,extra_props={},ox=0,oy=0):
    # w,h half sizes; pins list of (typ,num,name,side,offset,hidden)
    s=f'\t(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    s+=prop('Reference',ref,0,h+1.27)
    s+=prop('Value',val,0,-h-1.27)
    s+=prop('Footprint',fp,0,0,True)
    s+=prop('Datasheet',ds,0,0,True)
    s+=prop('Description',desc,0,0,True)
    for k,v in extra_props.items(): s+=prop(k,v,0,0,True)
    s+=f'\t\t(symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))\n'
    s+=f'\t\t(symbol "{name}_1_1"\n'
    for typ,num,nm,side,off,hid in pins:
        if side=='L': s+=pin(typ,num,nm,-w-2.54,off,0,hidden=hid)
        elif side=='R': s+=pin(typ,num,nm,w+2.54,off,180,hidden=hid)
        elif side=='T': s+=pin(typ,num,nm,off,h+2.54,270,hidden=hid)
        elif side=='B': s+=pin(typ,num,nm,off,-h-2.54,90,hidden=hid)
    s+='\t\t)\n\t)\n'
    return s
def power(name,desc):
    return f'''\t(symbol "{name}" (power global) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
\t\t(property "Reference" "#PWR" (at 0 -3.81 0) {eff(True)})
\t\t(property "Value" "{name}" (at 0 3.556 0) {eff()})
\t\t(property "Footprint" "" (at 0 0 0) {eff(True)})
\t\t(property "Datasheet" "" (at 0 0 0) {eff(True)})
\t\t(property "Description" "{desc}" (at 0 0 0) {eff(True)})
\t\t(symbol "{name}_0_1" (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none))))
\t\t(symbol "{name}_1_1" (pin power_in line (at 0 0 90) (length 0) (name "" {eff()}) (number "1" {eff()})))
\t)
'''
s='(kicad_symbol_lib (version 20241209) (generator "velogps") (generator_version "1.0")\n'
for n,d in [('VSYS','System rail: VBUS via Schottky or VBAT via P-MOS power path'),('VBAT','Battery positive (B+)'),('+3V3_GNSS','Switched 3.3 V for GNSS'),('+3V3_DISP','Switched 3.3 V for display/touch'),('VDD_LCD','Display VDD/VDDA (5 V Sharp or 3.3 V JDI)')]:
    s+=power(n,d)
s+=f'''\t(symbol "BAT-" (power global) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
\t\t(property "Reference" "#PWR" (at 0 3.81 0) {eff(True)})
\t\t(property "Value" "BAT-" (at 0 -3.81 0) {eff()})
\t\t(property "Footprint" "" (at 0 0 0) {eff(True)})
\t\t(property "Datasheet" "" (at 0 0 0) {eff(True)})
\t\t(property "Description" "Battery negative (B-), before the protection MOSFETs" (at 0 0 0) {eff(True)})
\t\t(symbol "BAT-_0_1" (polyline (pts (xy 0 0) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy -0.762 -1.27) (xy 0.762 -1.27) (xy 0 -2.54) (xy -0.762 -1.27)) (stroke (width 0) (type default)) (fill (type outline))))
\t\t(symbol "BAT-_1_1" (pin power_in line (at 0 0 270) (length 0) (name "" {eff()}) (number "1" {eff()})))
\t)
'''
s+=box('ATGM336H-5NR32','U','ATGM336H-5NR32','velogps_parts:GPS-SMD_18P-L10.1-W9.7-P1.10-TL',
 'https://www.lcsc.com/datasheet/C5117921.pdf','Multi-GNSS module L1, LCC-18 10.1x9.7 (footprint shared with Quectel L76K / LC76G edge pads)',7.62,12.7,[
 ('power_in','8','VCC','T',-2.54,False),('power_in','6','V_BCKP','T',2.54,False),
 ('power_in','1','GND','B',0,False),('passive','10','GND','B',0,True),('passive','12','GND','B',0,True),
 ('input','11','RF_IN','L',7.62,False),('input','3','RXD','L',2.54,False),('input','5','ON/~{OFF}','L',-2.54,False),('input','9','~{RESET}','L',-7.62,False),
 ('output','2','TXD','R',7.62,False),('output','4','1PPS','R',2.54,False),('bidirectional','16','SDA','R',-2.54,False),('output','17','SCL','R',-5.08,False),('power_out','14','VCC_RF','R',-7.62,False),
 ('no_connect','7','NC','L',-5.08,True),('no_connect','13','NC','R',0,True),('no_connect','15','RSV','R',5.08,True),('no_connect','18','RSV','L',5.08,True)],
 {'MPN':'ATGM336H-5NR32','LCSC':'C5117921','Manufacturer':'ZHONGKEWEI'})
s+=box('SC7A20H','U','SC7A20HTR','velogps_parts:LGA-12_L2.0-W2.0-P0.50-TL','https://www.lcsc.com/datasheet/C19274408.pdf',
 '3-axis accelerometer I2C/SPI, LGA-12 2x2 (SC7A20H pinout, NOT LIS2DH12 pin-compatible)',12.7,10.16,[
 ('power_in','7','VDD','T',-2.54,False),('power_in','3','VDDIO','T',2.54,False),
 ('power_in','9','GND','B',-2.54,False),('power_in','8','GNDIO','B',0,False),('passive','4','NC/GND','B',2.54,False),
 ('input','12','SCL','L',5.08,False),('bidirectional','2','SDA','L',2.54,False),('input','1','SDO/SA0','L',-2.54,False),('input','10','CS','L',-5.08,False),
 ('output','5','INT1','R',2.54,False),('output','6','INT2','R',0,False),('no_connect','11','NC','R',-5.08,True)],
 {'MPN':'SC7A20HTR','LCSC':'C19274408','Manufacturer':'Silan'})
s+=box('TP4054','U','TP4054','Package_TO_SOT_SMD:SOT-23-5','https://www.lcsc.com/datasheet/C5381776.pdf','Linear Li-ion charger 4.2 V, SOT-23-5',7.62,5.08,[
 ('power_in','4','VCC','L',2.54,False),('passive','5','PROG','L',-2.54,False),('power_out','3','BAT','R',2.54,False),('open_collector','1','~{CHRG}','R',-2.54,False),('power_in','2','GND','B',0,False)],
 {'MPN':'TP4054','LCSC':'C5381776','Manufacturer':'JSMSEMI'})
s+=box('RT9080-33GJ5','U','RT9080-33GJ5','Package_TO_SOT_SMD:TSOT-23-5','https://www.lcsc.com/datasheet/C841192.pdf','600 mA LDO 3.3 V, Iq 2 uA, TSOT-23-5',7.62,5.08,[
 ('power_in','1','VIN','L',2.54,False),('input','3','EN','L',-2.54,False),('power_out','5','VOUT','R',2.54,False),('no_connect','4','NC','R',-2.54,True),('power_in','2','GND','B',0,False)],
 {'MPN':'RT9080-33GJ5','LCSC':'C841192','Manufacturer':'Richtek'})
s+=box('ME2188A50M3G','U','ME2188A50M3G','Package_TO_SOT_SMD:SOT-23','https://www.lcsc.com/datasheet/C427466.pdf','Synchronous boost 5 V fixed, SOT-23 (1 GND, 2 LX, 3 VOUT)',7.62,5.08,[
 ('passive','2','LX','L',0,False),('power_out','3','VOUT','R',0,False),('power_in','1','GND','B',0,False)],
 {'MPN':'ME2188A50M3G','LCSC':'C427466','Manufacturer':'MICRONE'})
s+=box('FS8205A','Q','FS8205A','Package_TO_SOT_SMD:SOT-23-6','https://www.lcsc.com/datasheet/C2830320.pdf','Dual N-MOSFET common drain 20 V, SOT-23-6',5.08,5.08,[
 ('passive','1','S1','L',-2.54,False),('input','6','G1','L',2.54,False),('passive','3','S2','R',-2.54,False),('input','4','G2','R',2.54,False),
 ('passive','2','D','T',0,False),('passive','5','D','T',0,True)],
 {'MPN':'FS8205A','LCSC':'C2830320','Manufacturer':'TECH PUBLIC'})
s+=')\n'
open(OUT,'w').write(s)

# --- USBLC6-2SC6 with its internal I/O links declared as jumper pin groups (1-6, 3-4)
import sys as _s
_s.path.insert(0, '/home/skndr/WS/TunisianEmbedded/tools/velogps-gen')
from schlib import get_symbol
from sexp import dump as _dump, Sym as _Sym
_d, _ = get_symbol('Power_Protection:USBLC6-2SC6')
_d[1] = 'USBLC6-2SC6'
for _e in _d:
    if isinstance(_e, list) and _e and _e[0] == 'symbol':
        _e[1] = _e[1].replace('USBLC6-2SC6_', 'USBLC6-2SC6_')
_d.insert(2, [_Sym('jumper_pin_groups'), ['1', '6'], ['3', '4']])
for _e in _d:
    if isinstance(_e, list) and _e and _e[0] == 'property' and _e[1] == 'Footprint':
        _e[2] = 'Package_TO_SOT_SMD:SOT-23-6'
_txt = open(OUT).read().rstrip()
assert _txt.endswith(')')
open(OUT, 'w').write(_txt[:-1] + '\t' + _dump(_d, 1) + '\n)\n')
