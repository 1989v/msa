#!/bin/bash
# bench.sh <out folder> "site|name=ex,ey,ez,tx,ty,tz|home=home" ...   frame time of a scene (median and 95th percentile, three runs)   (lane env loaded)
O=$1; mkdir -p $O; shift; PF=$S/profile
cd $LANE_ROOT/portal-fe; node node_modules/vite/bin/vite.js --port $VPORT --strictPort > $S/vite.log 2>&1 & VP=$!
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --use-angle=metal --ignore-gpu-blocklist --enable-gpu --no-first-run --no-default-browser-check --remote-debugging-port=$CPORT --user-data-dir=$PF --disk-cache-dir=/dev/null --disable-gpu-shader-disk-cache --disable-component-update --disable-background-networking about:blank >/dev/null 2>&1 & CP=$!
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do sleep 1; curl -s http://127.0.0.1:$CPORT/json/version >/dev/null && break; done
for i in $(seq 1 60); do curl -sf http://localhost:$VPORT/dioramas/tours/LICENSE.txt >/dev/null && break; sleep 1; done
while [ $# -gt 0 ]; do IFS="|" read -ra J <<< "$1"; node $S/ratio-list.mjs $CPORT $O "${J[@]}"; shift; done; kill $CP $VP; wait $CP $VP 2>/dev/null; true
