# sand that climbs from the water to the walk, the walk and its gardens nearly level, then the town as it is
FLOORS=[]; AX=np.linspace(-R_,R_,int(2*R_/12)+1); HOLD=(-216,40)
def sand(w): return min(.08+3.4*(1-np.exp(-w/26.)),3.35)
for x in AX:
    for y in AX:
        p=Point(x,y); dem=float(hz.at(x,y))+Z0; w=SEA.distance(p)
        if SEA.contains(p): z=0.
        elif BEACH.contains(p): z=sand(w)-.32
        else:
            d=min(PL.distance(p)-14,AQ.distance(p)-9); t=np.clip(d/(46 if AQ.distance(p)>30 else 24),0,1); t=t*t*(3-2*t); z=(DECK-.07)*(1-t)+max(dem,DECK+.2)*t
            if w<25: z=min(z,.12*w+1.2)
        PINS.append([round(float(x),1),round(float(y),1),E(z)])
hz.settle(pins=PINS); G=lambda x,y:float(hz.at(float(x),float(y)))+Z0; low=lambda q:min(G(*p) if max(abs(p[0]),abs(p[1]))<R_ else 5. for p in q)
