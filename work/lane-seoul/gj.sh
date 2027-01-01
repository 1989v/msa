# run with: gj.sh  -> prints the two globally framed jobs (st, pav)
cd ~/.cache/msa-diorama/lane-seoul; python - <<'P' 2>/dev/null | tail -2
from nmk_more import glob
e=glob((-46.5,-90.));t=glob((-14.,-55.)); print(f'st={e[0]:.1f},{e[1]:.1f},2.6,{t[0]:.1f},{t[1]:.1f},6.2:1:10.6:51')
e=glob((-27.,-129.));t=glob((31.,-131.)); print(f'pav={e[0]:.1f},{e[1]:.1f},5.0,{t[0]:.1f},{t[1]:.1f},4.9:1:10.6:18')
P
