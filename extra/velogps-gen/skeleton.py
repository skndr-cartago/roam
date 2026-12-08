import uuid, json, os
D='boards/velogps'
U=lambda: str(uuid.uuid4())
root_uuid=U()
sheets=[('Alimentation','power.kicad_sch','Alim, charge, protection, power-path'),
        ('MCU_USB','mcu.kicad_sch','ESP32-S3 + USB-C'),
        ('GNSS','gnss.kicad_sch','GNSS + antenne patch'),
        ('Ecran','display.kicad_sch','Ecran MIP, tactile, retroeclairage'),
        ('IO','io.kicad_sch','microSD, accelero, buzzer, boutons, ALS, LED'),
        ('Debug','debug.kicad_sch','Debug, points de test, extension')]
def sch(uid, body='', paper='A3', title='VeloGPS'):
    return f'''(kicad_sch
	(version 20250114)
	(generator "eeschema")
	(generator_version "10.0")
	(uuid "{uid}")
	(paper "{paper}")
	(title_block (title "{title}") (rev "A") (company "VeloGPS"))
	(lib_symbols)
{body}	(sheet_instances (path "/" (page "1")))
	(embedded_fonts no)
)
'''
body=''
x=30
for i,(name,fn,desc) in enumerate(sheets):
    su=U()
    sx=25+(i%3)*90; sy=40+(i//3)*60
    body+=f'''	(sheet (at {sx} {sy}) (size 70 40) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
		(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))
		(uuid "{su}")
		(property "Sheetname" "{name}" (at {sx} {sy-0.7} 0) (effects (font (size 2 2)) (justify left bottom)))
		(property "Sheetfile" "{fn}" (at {sx} {sy+40.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))
		(instances (project "velogps" (path "/{root_uuid}" (page "{i+2}"))))
	)
	(text "{desc}" (exclude_from_sim no) (at {sx+3} {sy+20} 0) (effects (font (size 2 2)) (justify left)) (uuid "{U()}"))
'''
    open(f'{D}/{fn}','w').write(sch(U(), title='VeloGPS - '+name))
body+=f'	(text "VeloGPS - carte principale\\nESP32-S3-WROOM-1 / ATGM336H / Sharp LS027B7DH01\\nPCB 55x92 mm, 4 couches 1,0 mm" (exclude_from_sim no) (at 25 25 0) (effects (font (size 3 3) (bold yes)) (justify left)) (uuid "{U()}"))\n'
s=sch(root_uuid, body, paper='A4', title='VeloGPS')
open(f'{D}/velogps.kicad_sch','w').write(s)
open(f'{D}/sym-lib-table','w').write('(sym_lib_table\n\t(version 7)\n\t(lib (name "velogps") (type "KiCad") (uri "${KIPRJMOD}/lib/velogps.kicad_sym") (options "") (descr "VeloGPS project symbols"))\n)\n')
open(f'{D}/fp-lib-table','w').write('(fp_lib_table\n\t(version 7)\n\t(lib (name "velogps_parts") (type "KiCad") (uri "${KIPRJMOD}/lib/velogps_parts.pretty") (options "") (descr "VeloGPS footprints (from the fab catalogue, normalised)"))\n)\n')
pro={"meta":{"filename":"velogps.kicad_pro","version":3},"sheets":[[root_uuid,"Root"]]+[["",n] for n,_,_ in sheets],
     "board":{"design_settings":{}},"boards":[],"libraries":{"pinned_footprint_libs":[],"pinned_symbol_libs":[]},
     "net_settings":{"classes":[{"name":"Default","clearance":0.15,"track_width":0.2,"via_diameter":0.6,"via_drill":0.3,"wire_width":6,"bus_width":12,"schematic_color":"rgba(0, 0, 0, 0.000)","pcb_color":"rgba(0, 0, 0, 0.000)","line_style":0,"priority":2147483647}],"meta":{"version":4}},
     "schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},"text_variables":{}}
json.dump(pro,open(f'{D}/velogps.kicad_pro','w'),indent=2)
open(f'{D}/velogps.kicad_pcb','w').write('(kicad_pcb (version 20241229) (generator "pcbnew") (generator_version "10.0") (general (thickness 1.0) (legacy_teardrops no)) (paper "A4") (layers (0 "F.Cu" signal) (4 "In1.Cu" signal) (6 "In2.Cu" signal) (2 "B.Cu" signal) (9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive") (13 "F.Paste" user) (15 "B.Paste" user) (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen") (1 "F.Mask" user) (3 "B.Mask" user) (17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments") (25 "Edge.Cuts" user) (27 "Margin" user) (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard") (35 "F.Fab" user) (33 "B.Fab" user)) (setup (pad_to_mask_clearance 0)) (net 0 ""))\n')
json.dump({"project":"boards/velogps/velogps.kicad_pro"},open('.backplane.json','w'),indent=2)
print('ok')
