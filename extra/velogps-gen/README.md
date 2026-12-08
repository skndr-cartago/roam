# VéloGPS : scripts de génération (copie versionnée)

Copie de `~/WS/TunisianEmbedded/tools/velogps-gen/` (l'original reste hors du projet).

- `build.py` + `sh_*.py` + `schlib.py` : génération du schéma hiérarchique et contrôle de la netlist.
- `mksymlib.py`, `fixfp*.py`, `fixusb.py` : bibliothèque de symboles et normalisation des empreintes.
- `place.py` : placement du PCB (contour, trous, keep-outs, zones).
- `route/` : routeur sur grille adapté de dsp_slop (export_geom → router → apply_routes), `run2.sh` = pipeline avec écriture atomique, `run_test.sh` = même chose sans promotion.

Toujours lancer kicad-cli et pcbnew sous `ulimit -v 3000000`, l'un après l'autre.
