#!/bin/bash
# lane.sh <name> <number 1-9> [commit] : a separate checkout, bake folder and ports, so that several sessions can build dioramas at once
set -e; B=~/.cache/msa-diorama; n=$1; k=$2; M=~/IdeaProjects/msa-diorama; L=~/IdeaProjects/msa-diorama-$n
[ -d $L ] || git -C $M worktree add -q -b lane/$n $L ${3:-origin/main}
[ -d $L/portal-fe/node_modules ] || cp -cR $M/portal-fe/node_modules $L/portal-fe/node_modules
D=portal-fe/scripts/diorama; [ -d $L/$D/sc ] || cp -cR $M/$D/sc $L/$D/sc
[ -d $B/work-$n ] || cp -cR $B/work $B/work-$n; mkdir -p $B/lane-$n
cat > $B/lane-$n.sh <<X
export B=$B T=$B/tools S=$B/lane-$n LANE_ROOT=$L VPORT=52${k}0 CPORT=95${k}3
export DIORAMA_WORK=$B/work-$n DIORAMA_DEM=$B/dem DIORAMA_OSMX=$B/osmx DIORAMA_NODE=$B/node PYTHONPATH=$B/tools OMP_NUM_THREADS=3; . $B/venv/bin/activate; cd $L/portal-fe/scripts/diorama
X
[ -f $B/lane-$n/base ] || { date +%s > $B/lane-$n/started; git -C $L rev-parse HEAD > $B/lane-$n/base; }; echo "lane $n: . $B/lane-$n.sh"
