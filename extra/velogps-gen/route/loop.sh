#!/bin/bash
# Route, then nudge the parts that block failures and route again (max N rounds). Work board only.
R=/home/skndr/WS/TunisianEmbedded/tools/velogps-gen/route
N=${1:-3}
for k in $(seq 1 $N); do
  echo "===== round $k"
  PASSES=1 $R/run_test.sh all 2>&1 | grep -E "auto-flipped|overrides|segments,|placed"
  F=$(grep -c FAILED /tmp/vgps/router_all.log)
  cp /tmp/vgps/router_all.log /tmp/vgps/router_round$k.log
  echo "round $k: $F failed"
  [ "$F" -eq 0 ] && break
  $R/.venv/bin/python $R/nudge.py /tmp/vgps/router_all.log
done
