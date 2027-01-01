# sand that climbs from the water to the walk, a level strip for walk and road, then the town as it lies; the headland is a work of its own and stands on lowered ground
AX=np.linspace(-R_,R_,int(2*R_/12)+1); ISLE=Polygon([(355,204),(357,170),(365,146),(349,139),(353,117),(360,104),(372,112),(388,100),(399,98),(408,103),(421,99),(430,89),(424,74),(432,65),(444,73),(450,70),(440,61),(437,49),(441,38),(453,45),(464,75),(474,64),(487,64),(499,74),(492,97),(480,106),(478,121),(484,163),(474,192),(450,218),(430,232),(405,240),(385,238),(368,231)])
PARK=AR['way/1549014110'] if 'way/1549014110' in AR else Polygon([(-92,228),(-71,252),(-50,265),(-24,279),(-20,274),(-8,280),(1,275),(-25,258),(0,222),(-14,213),(-23,223),(-38,212),(-68,200)])
LOT=Polygon([(-91,225),(-104,213),(-111,205.5),(-107,200),(-115,195.5),(-112,189.5),(-104,189),(-90,197),(-79,191),(-62,190),(-56,203),(-68,203)])
def sand(w): return min(.08+3.4*(1-np.exp(-w/26.)),3.35)
for x in AX:
    for y in AX:
        p=Point(x,y); dem=float(hz.at(x,y))+Z0; w=SEA.distance(p)
        if ISLE.contains(p): d=ISLE.exterior.distance(p); z=.3 if d>7 else 0. if w<9 else 1.9
        elif SEA.contains(p): z=0.
        elif BEACH.contains(p): z=0. if w<12.5 else sand(w)-.32
        else:
            d=min(PL.distance(p)-16,RW.distance(p)-9); t=np.clip(d/40,0,1); t=t*t*(3-2*t); z=(DECK+.05)*(1-t)+max(dem,DECK+.25)*t
            if x>345 and y<345: z=max(min(dem,DECK),2.7) if y<300 else max(dem,3.)
            kp=np.clip(1-min(PARK.distance(p),LOT.distance(p))/16,0,1); z=z*(1-kp)+4.75*kp
            if w<20: z=min(z,.12*w+1.6)
        PINS.append([round(float(x),1),round(float(y),1),E(z)])
hz.settle(pins=PINS); G=lambda x,y:float(hz.at(float(x),float(y)))+Z0; low=lambda q:min(G(*p) if max(abs(p[0]),abs(p[1]))<R_ else 5. for p in q)
