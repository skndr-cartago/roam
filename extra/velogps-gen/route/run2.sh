#!/bin/bash
# Pipeline with atomic board update: everything is built in /tmp/vgps/work, then copied next to the
# canonical board and renamed over it (rename is atomic within one directory). Sequential, memory-capped.
set -e
T=/home/skndr/WS/TunisianEmbedded/tools/velogps-gen
B=/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps
W=/tmp/vgps/work
PHASE=${1:-all}
mkdir -p $W
cp $B/velogps.kicad_pro $B/velogps.kicad_dru $B/fp-lib-table $B/sym-lib-table $W/
ln -sfn $B/lib $W/lib
export VGPS_PCB=$W/velogps.kicad_pcb
(ulimit -v 3000000; kicad-cli sch export netlist --format kicadsexpr -o /tmp/vgps/velogps.net $B/velogps.kicad_sch >/dev/null 2>&1)
(cd $T && ulimit -v 3000000 && python3 place.py 2>&1 | grep -v -E "assert|swig/python")
(cd $T/route && ulimit -v 3000000 && python3 export_geom.py 2>&1 | grep -v -E "assert|swig/python")
(cd $T/route && ulimit -v 4500000 && PHASE=$PHASE .venv/bin/python router.py > /tmp/vgps/router_$PHASE.log 2>&1) || { tail -20 /tmp/vgps/router_$PHASE.log; exit 1; }
tail -14 /tmp/vgps/router_$PHASE.log
(cd $T/route && ulimit -v 3000000 && python3 apply_routes.py 2>&1 | grep -v -E "assert|swig/python")
# sanity: the work board must load and hold all footprints before it replaces the canonical one
N=$(grep -c '^\s*(footprint "' $W/velogps.kicad_pcb || true)
[ "$N" -ge 100 ] || { echo "work board has only $N footprints, not promoted"; exit 1; }
cp $W/velogps.kicad_pcb $B/.velogps.kicad_pcb.tmp
mv -f $B/.velogps.kicad_pcb.tmp $B/velogps.kicad_pcb
echo "promoted ($N footprints)"
(cd $B && ulimit -v 3500000 && kicad-cli pcb drc --schematic-parity --severity-error --severity-warning -o /tmp/vgps/drc.rpt velogps.kicad_pcb 2>&1 | tail -3)
grep -E "^\[" /tmp/vgps/drc.rpt | sed 's/:.*//' | sort | uniq -c
