#!/bin/bash
# Full pipeline: placement -> export -> route (PHASE) -> apply -> DRC. Sequential, memory-capped (see project memory).
set -e
T=/home/skndr/WS/TunisianEmbedded/tools/velogps-gen
B=/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps
PHASE=${1:-all}
mkdir -p /tmp/vgps
(ulimit -v 3000000; kicad-cli sch export netlist --format kicadsexpr -o /tmp/vgps/velogps.net $B/velogps.kicad_sch >/dev/null 2>&1)
(cd $T && ulimit -v 3000000 && python3 place.py 2>&1 | grep -v -E "assert|swig/python")
(cd $T/route && ulimit -v 3000000 && python3 export_geom.py 2>&1 | grep -v -E "assert|swig/python")
(cd $T/route && PHASE=$PHASE .venv/bin/python router.py > /tmp/vgps/router_$PHASE.log 2>&1); tail -12 /tmp/vgps/router_$PHASE.log
(cd $T/route && ulimit -v 3000000 && python3 apply_routes.py 2>&1 | grep -v -E "assert|swig/python")
(cd $B && ulimit -v 3500000 && kicad-cli pcb drc --schematic-parity --severity-error --severity-warning -o /tmp/vgps/drc.rpt velogps.kicad_pcb 2>&1 | tail -3)
grep -E "^\[" /tmp/vgps/drc.rpt | sed 's/:.*//' | sort | uniq -c
