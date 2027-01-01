import land,place,sys,numpy as np
old=land.Relief.__init__
def I(s,lat,lon,R,flat=(),court=(),rise=(),hill=False):
    print('rise',rise); print('flat',[f for f in flat if np.hypot(f[0]-122,f[1]-563)<f[2]+25]); old(s,lat,lon,R,flat,court,rise,hill); print([round(float(s.at(x,563.)),2) for x in(100,110,116,122,128,134,150)]); sys.exit()
land.Relief.__init__=I; place.main('tour-125555')
