#!/bin/bash
# nafree.sh <out folder> name=ex,ey,ez,tx,ty,tz[,hour] … : exact views, 50 degrees
o=$1; shift; for c in "$@"; do n=${c%%=*}; python - "$c" <<'P' > $S/.job
import sys
n,v=sys.argv[1].split('='); v=v.split(','); print(f"{n}=!{','.join(v[:6])}:1:{v[6] if len(v)>6 else 10}")
P
FOV=50 W=1500 H=900 $T/shoot-free.sh $o tour-2675068 "$(cat $S/.job)" 2>&1 | tail -1; done
