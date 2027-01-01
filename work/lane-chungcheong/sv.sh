# sv.sh <out dir under q> name=u,v,z,u,v,z ... : pictures of Seongsu-dong from places given in the street grid (lane env loaded)
o=$1; shift; a=$(python - "$@" <<'P'
import sys,math
c,s=math.cos(math.radians(18.4)),math.sin(math.radians(18.4))
for q in sys.argv[1:]:
    n,w=q.split('=',1); rest=w.split(':')[1:]; x=[float(t) for t in w.split(':')[0].split(',')]; P=lambda u,v:(round(10+c*u-s*v,1),round(-170-s*u-c*v,1)); print(f"{n}=!{','.join(map(str,[*P(*x[:2]),x[2],*P(*x[3:5]),x[5]]))}"+''.join(':'+r for r in rest))
P
); W=${W-1500} H=${H-844} FOV=${FOV-55} $T/shoot-free.sh $S/q/$o tour-2930901 $a
