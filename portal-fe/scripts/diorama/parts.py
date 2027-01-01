"""repeated members: tiles, rafters, bracket cluster, door leaves, balusters. Each returns kit.M in local space."""
import numpy as np, json
from kit import *
import tex
MATS=['stone','tile','red','reddk','green','greendk','blue','plaster','iron','paper','chang0','chang1','chang2','chang3','chang4','pyeong','dori0','dori1','dori2','dori3','dori4','raf','raf_end','buy','buy_end','gaepan','pobyeok',
 'arm_s','arm_l','sal0','sal1','sal2','sal3','tongue','pink','gold','signbg','h_scroll','h_phoenix','disc','bronze','soil','slab','grass','dark','wood','cap','bongdu','ancho','terrace','frame','orange','edgewhite','soffit','chak','chunyeo','palm','signfr','dorend','wedge','brick','tilec','plasterd','ornament','tip','rock','armtop','leaf','soro','armund','judu','pyend','chunside','clay','bark']
MATS+=['roofpat','court','door_leaf','door_leafs','door_trans','door_win','ridgetile','pine','pinewall','door_han','brickwall','plank','ashlar','doriS','ikg','eaveband','eavebandp','soffitpat','brband','wingband',
 'tileb','tilecb','roofpatb','thatch','mud','granite','marble','brickred','copper','goldleaf','tower','navy','orangered','blackmetal','panel','reed','facade_apt','facade_office','facade_glass','facade_shop','facade_brick','facade_house','roof_green','roof_grey','roof_tilemod','concrete','metal','glass','white','water','asphalt','lawn','ground','sand','cliff','leaf2','rail','canvas','steel','facade_paint','culm','foam','sagoe','pinkwall','purple','yellow','redroof','birch','bloomr','bloomp','bloomv','bloomy','bloomw','blossom','pane','slabrock','fieldstone','searock','basalt','tuff','scoria','blacksand']
MATS+=['timber','stucco','oldbark','frond','fern','duff','paint','door','aggregate','slate','maroon','willow','petal','lotuspad']
MATS+=['housepaint','sheetroof','limestone','karst','shale','claytile','ocherbrick','blockpaver','crag','turfcrag','gravel','sprig','bogwood','redcrag','redturf','darktile','brownbrick','greybrick','slatepaint','limewash','slateblue','roofbrown','sheetgrey','redpaver','rosebrick','ashbrick','patina','seamgrey','faience','paletile','mosaic','curtainglass','tilej','tilecj','roofpatj','zincsteel','ledline','stepgrate','greypaver','strata','strataturf','rustbed','oldcopper','churchbrick','lilacwood','leadroof','tilet','tilect','roofpatt','oldgranite','ledger','glazetile','cleanwall','flagstone','halltile','poolwater','redwoodtwig','decking','zincwhite','boomyellow','redwoodbark','pineblade','azaleasprig','boxsprig','needlefloor','pinetuft','oldstraw','slateflag','gatestone']
MATS+=['domeglass','whiteglass','palmblade','redblade','limepaint','skypaint','rosepaint']
MATS+=['postgreen','postred','bluestone','redasphalt','cleanwhite','greygravel','falls','spray','colonnade','mossrock','shingle','tidekarst','turftuff','lavastone','tuffbed','whitesett','tansett','resingravel','redpave','charbrick','jadeleaf','jadetrans','turfsett','ochrepanel','studplaster','pineneedle','cobaltglass','tealglass','crimsonglass','tanstone','wetpave','jadepaint','litter','flakebark','bottleglass','palewood','seongdol','jeondol','yeojang']
MATS+=['warmbronze','plazastone','darkgranite','darkbronze']
MATS+=['moor','moorbed','umber','honeypanel','honeyroof','deckwood','agedwood','agedgrey','brake','brakebed','farwood']
MATS+=['floodwhite','floodblue','floodstone','tideconcrete','aquaglass','greenglass','smokeglass','mintpaint','winepaint','beigepaint','wallwhite','wallpale','surffroth','reefrock','blackpine','tarmac','stonepanel']
MATS+=['rustiron','milkroof','camopaint','ribbons','brownsteel','postdark','netting','railstone','corten','whitenet','trestle','bridgeboard','pierstone','postgrey','walkwood','slatepanel','plumpanel','tubegrey','rawgranite','blackstone','palestone','pavewash','pavecast','pavesand','jetgrey','jetbelly','paveblock','creamstone','creampaint','ivorypaint','sunsetpaint','duskpaint','whitewalk','tealdeck','tubeblue','ironbrown','slatestone','rosestone','millblue','solarblue','millgreen','hedgesprig','tilebrick','tileorange','tilegold','tilelime','tilegreen','tileaqua','tileblue','tilemauve','tilesky','hedgegold','hedgered','hedgegreen','goldsprig','redsprig','bloomm']
MATS+=['deepglass','crownglass','resortpool','frostglass','farsand']
MATS+=['burntbrick','iceglass','paleaqua','leafred','discream','slateviolet','rosecloth','indigocloth','ringorange','facade_blue','facade_tan','facade_white','azureglass','precast','goldsand','wetsand','skycloth','stormglass']
MATS+=['blushpaint']
MATS+=['breaker','tidestone','bayglass']
MATS+=['buffcrag']
MATS+=['brownrail']
MATS+=['greydeck','skysteel','ruststeel','redwoodspray','chipfloor','clearpane','polishsteel','satinsteel','wineglass','palegranite','wineframe','pebbleglass','pebbledark','frostpanel','lakedeck','azurecloth','bookglass','innerglass','umberboard','hothouse','hothousefar','hotroof','hotvent','inkmetal','tawnymetal','parkblock','guideblock','rubberblue','rubbernavy','tanpave','barkmulch','underwood','limetuft','marigold','olivewater','pinkbloom','honeypine','peachsand','bedleaf']
MATS+=['oxidesteel','umberbrick','trampaint','coatedglass']
MATS+=['bambooculm','bamboopole','bambooleaf','bamboolitter','grovepath','mumbloom','poppybloom']
MATS+=['shipred']
MATS+=['tealpaint','goldpaint','verdigris','ochrebronze','brownbronze','unitpurple','unitrose','olivedrab']
MATS+=['boardcast','weathersteel','millsteel','wetashlar']
MATS+=['shadenet','mintglass','terracotta','rosepanel','roofpaint','tarpblue','newpine','maplesprig','sunpine','fairface']
MATS+=['reedcard','reedleaf','reedtop','reededge','tidemud','siltwater','glasswort','paddy']
MATS+=['longgranite','duskglass','tilev','tilecv','courtpave','shadegranite']
MATS+=['ringbronze','shellwhite','shellcream','hallpanel','drumgrey','netmembrane','roofmoss','ashpaver','ashstone','ashrock','conestone','hullskin','darkpaver']   # expo ground: dull bronze lattice, lilac white roof skin, cream skylight skin
MATS+=['bamboosun','bambooshade','gatepaint','freshpine','hilllitter','hillpath']
MATS+=['parkglass','parkdeep','parkdark','parktall','waveglass','waveband','parksoffit','panelivory','bowlconcrete','seamslate','ribwall','paperwall','bronzeglass','goldband','panelwhite','brownpier','taxiyellow','vaultglass','palefacet','midnight','bluepaint','orangepaint','beigepaver','granitewall','plumdeck','redwood','pebblegrey','sandpaver']
MATS+=['zelkleaf','zelkbark','ferrysail','hillwood','agedpad']
MATS+=['moonpaint','moonink','mooninkpale','chinared','chinapost','awninggreen','gatered','slatetile','glazegold','redtile','orangetile','amberwood','greenroof','redrender','orangerender','pinkrender','ochrerender','creamrender','greyrender']
MATS+=['streamgrass','streampaver','streamband','pinkpath','peachpanel','brownpanel','streamwall','steelglass']
MATS+=['scarp','wildwood','rainbronze','streamstone','streamblock','streamrust']
MATS+=['weldtuff']
MATS+=['hanokwood','stepgrey']
MATS+=['alupanel','slabmosaic','paleslab','panelcast','gatehewn','ochrehewn','boulderhewn']
MATS+=['pearlglass','finslot','stonewhite','silverpanel','slatealu','silverskin','quiltpanel','slitlamp','milkglass','lampglass','goldglass','towerwhite','tanboard','mallglass']
MATS+=['tealfront','azurefront','bluefront','greenfront','mintfront','inkfront','tealglaze','clearfront']
MATS+=['stackrock','reefbed']   # broken rock of a sea stack, tidal flat of bent beds, stones, shells and sand
MATS+=['bandstone','agedpanel','tealboard','creamslab','slabjoint','marketroof','hotbulb','tubelight','litwall','litpanel','marketfloor','clothsheet','gateframe','agedroof','louvre','litbrick','oldbrick','beamgreen','signred','signwhite','signnavy','signgreen','signyellow','signorange','signblack']   # rose stone in bands on a front, ribbed panel under a market roof, dark green ground of a picture board, cream stone and its joints, milky sheets gone cream with age, bulbs and tubes that burn by day, what they light: back walls, panels, floor and sheets; dark red stone of a gate
MATS+=['seapine','pineshade','coastleaf','quaypave','woodfloor']   # pines over the sea, the dark inside of their crowns, leaves of the scrub below them, worn paving of a fishing quay, ground in the shade of a dense wood
MATS+=['arcfloor','arcroad','arcwall','arcwhite','arcsteel','awnnavy','arcsail','nightsail','autopaint','nightlamp','boardyellow','carglass']   # a covered market by day: floor, road, walls, posts and steel in the light of white sails, the sails themselves, navy cloth; car paint and lanterns, their colours taken from the shade of the piece; yellow of sign boards, dark glass of cars
MATS+=['museumslab','museumstrip','bankgranite']
MATS+=['friedgold','sauceglow','ricecake','laverblack','ricewhite','herbgreen','bloodsausage','liverbrown','soupcream','packred','packblue','packgreen','packcream','packyellow','kraftboard','gatebrown','gatecream','friedbrown','stallsteel','courtglass']   # food and packets on the stalls of a market, the brown of its east gate and the cream of the letters on it
MATS+=['duskpond','youngpine','pineshoot','shoottip','pinestem']
MATS+=['cityasphalt','towerglass','hotelglass','hotelfin','bronzeband','bronzegrid','slabpave','brickpave','whiteladder']   # Lotte World Tower and what stands round it: dark road, blue glass of the tower, black glass and grey fins of the hotel, banded and plain walls of bronze glass of the twin towers, grey slabs and red brick of the pavements, white frames before dark glass
MATS+=['laneshade','lanesteel','lanepot','laneprint','lanetarp','lanepack','lanecard','lanefoil','lanewood','lanejeon','lanestock','lanecrate','muteyellow','mutered','mutenavy','mutegreen','muteblue','mutewhite']   # food street of an old market: unlit room, sheet steel, pots, printed vinyl, patched plastic cloth, wrapped goods, cartons, foil, benches; faded paint of name boards
MATS+=['castlelime','pinkashlar','motleybrick','fleckshingle','fleckhip','patchshingle','taupetimber']   # a storybook castle: lime-washed render, sawn pinkish stone, a chimney of many-coloured bricks, pale blue shingles with white flecks, shingles of mixed blues, taupe timber
MATS+=['theatrestone','arenagreen','arenared','arenacoral','terraceblue','netteal','arenaglass','walkglass','walkpaver']   # the indoor park beside the island: tan stone of the theatre, green roof, red frames and their coral wings, blue terrace, green netting, dark glass of the barrel roof drawn in panes, clearer glass of the covered bridge, its tan paving
MATS+=['gateasphalt','tarpatch','stainwhite','stainpanel','sootframe','oldawning','tanawning','sootbrick','paintbrick','rustblind','oldshutter','dullvinyl','letterdark','mouthshade','limebanner','walkbrick']   # south mouth of that market: cracked tar and darker mended places, white paint run with rust, stained walls, grimy window frames, tired awnings, dark brick and brick painted red, dull blinds, a shutter, plastic of a hood, raised letters, the dark under the roof
I={n:i for i,n in enumerate(MATS)}
RT=.092; PITCH=.36
def tile_convex(L=.36,end=False):
    m=M(); a=np.linspace(0,np.pi,6); r0=RT; r1=RT*.955; sec=lambda r:np.c_[r*np.cos(a),r*np.sin(a)]
    P=np.concatenate([np.c_[np.cos(a)*r,np.full(6,y),np.sin(a)*r+z] for r,y,z in((r0*.93,-.002,.0),(r0,.006,.0),(r0,L-.02,.0),(r1,L+.01,-.006))]).reshape(4,6,3); grid(m,P.transpose(1,0,2)[::-1],I['tile'])
    I2=np.stack([np.c_[np.cos(a)*(r0-.02),np.full(6,-.002),np.sin(a)*(r0-.02)],np.c_[np.cos(a)*r0*.93,np.full(6,-.002),np.sin(a)*r0*.93]]); grid(m,I2.transpose(1,0,2)[::-1],I['tile'],smooth=False)
    if end:   # round end disc, slightly larger, tilted
        b=np.arange(12)/12*2*np.pi; R=RT*1.06
        V=np.concatenate([[[0,-.030,0]],np.c_[R*.95*np.cos(b),np.full(12,-.030),R*.95*np.sin(b)],np.c_[R*np.cos(b),np.full(12,-.022),R*np.sin(b)],np.c_[R*np.cos(b),np.full(12,.02),R*np.sin(b)]]); F=[];U=[];MT=[]
        for j in range(12):
            k=(j+1)%12; F.append([0,1+j,1+k]); U.append([(V[q][0]/(2*R)+.5,V[q][2]/(2*R)+.5) for q in F[-1]]); MT.append(I['disc'])
            for o in(1,13): F.append([o+j,o+12+j,o+12+k,o+k]); U.append([(j*.02,0),(j*.02,.04),(k*.02,.04),(k*.02,0)]); MT.append(I['tile'])
        m.add(V,F,U,MT,.5,False)
    return m
def tile_concave(L=.20,W=.31,end=False):
    m=M(); x=np.linspace(-1,1,4); sag=.055; z=sag*x**2; t=.02
    def row(y,dz): return np.c_[x*W/2,np.full(4,y),z+dz]
    P=np.stack([row(0,-t),row(-.003,-t*.3),row(.004,0),row(L,-.004)]); grid(m,P,I['tilec'],smooth=False,flip=True)
    if end:   # drooping crescent end tile
        n=7; u=np.linspace(-1,1,n); top=np.c_[u*W/2*1.03,sag*u**2+.002]; bot=np.c_[u*W/2*1.03,sag*u**2-.095*np.cos(u*np.pi/2)**.7-.012]; extrude(m,np.r_[top,bot[::-1]],.022,I['tilec'],T=T((0,-.012,0),rx=.18),bev=.004)
    return m
def rafter(L=3.3,r=.106):
    m=M(); n=8; a=np.arange(n+1)/n*2*np.pi; ys=[0,L]; P=np.stack([np.c_[np.cos(a)*r*k,np.full(n+1,y),np.sin(a)*r*k] for y,k in zip(ys,(1,1.04))]); uv=np.stack([np.stack([np.full(n+1,y),a*r],1) for y in ys]); grid(m,P,I['raf'],uv=uv,flip=False)
    V=np.r_[[[0,0,0]],P[0][:-1]]; F=[[0,1+j,1+(j+1)%n] for j in range(n)]; m.add(V,F,[[(V[q][0]/(2*r)+.5,V[q][2]/(2*r)+.5) for q in f] for f in F],I['raf_end'],.5); return m
def buyeon(L=.84,w=.115,h=.145):
    m=M(); P=np.array([(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]); V=np.concatenate([np.c_[P[:,0],np.full(4,0),P[:,1]],np.c_[P[:,0],np.full(4,.35),P[:,1]-[.0,.0,0,0]],np.c_[P[:,0]*1.05,np.full(4,L),P[:,1]]]); V[0:2,2]+=.018; F=[[0,1,2,3]]; U=[[(0,0),(1,0),(1,1),(0,1)]]; MT=[I['buy_end']]; s=[0,w,w+h,2*w+h,2*w+2*h]
    for l,(y0,y1) in enumerate(((0,.35),(.35,L))):
        for j in range(4): k=(j+1)%4; F.append([l*4+j,l*4+4+j,l*4+4+k,l*4+k][::1]); U.append([(y0,s[j]),(y1,s[j]),(y1,s[j+1]),(y0,s[j+1])]); MT.append(I['buy'])
    return m.add(V,F,U,MT)
# ---------- bracket cluster -------------
CH=.39   # step outwards
TH=.235  # tier height
def arm_profile(hl,h=.165):
    """transverse arm: curled-up ends"""
    r=cat([(0,.0),(hl-.19,0)],bez((hl-.19,0),(hl-.05,0),(hl+.005,.05),(hl+.02,h+.02)),[(hl-.05,h+.02)],bez((hl-.05,h+.02),(hl-.06,h*.72),(hl-.10,h*.66),(hl-.15,h*.68)),[(hl-.17,h),(0,h)]); return cat(r,(r*[-1,1])[::-1])
def sal_profile(k):
    """outward arm of tier k; x = distance outward (from -0.6 inside)."""
    o=(k+1)*CH+.05; h=.165
    if k<3: # up-curved tongue
        return cat([(-.6,0),(o-.12,0)],bez((o-.12,0),(o+.05,-.080),(o+.20,-.085),(o+.30,-.012)),[(o+.345,.045),(o+.385,.115),(o+.355,.150)],bez((o+.355,.150),(o+.26,.085),(o+.18,.080),(o+.12,.115)),bez((o+.12,.115),(o+.09,.17),(o+.02,.19),(o-.03,h)),[(-.6,h)])
    o=3*CH; return cat([(-.6,0),(o-.02,0)],bez((o-.02,0),(o+.13,.0),(o+.16,.06),(o+.12,.13)),bez((o+.12,.13),(o+.24,.10),(o+.31,.17),(o+.24,.27)),bez((o+.24,.27),(o+.16,.25),(o+.10,.24),(o+.05,h+.02)),[(-.6,h+.02)])
def bongdu_profile():
    """broad scroll board above the tongues with a wave-shaped front and a curled head"""
    o=3*CH; return cat([(o-.42,0),(o+.04,0)],bez((o+.04,0),(o+.20,-.01),(o+.24,.08),(o+.17,.15)),bez((o+.17,.15),(o+.15,.22),(o+.22,.26),(o+.32,.30)),bez((o+.32,.30),(o+.46,.36),(o+.46,.52),(o+.36,.52)),bez((o+.36,.52),(o+.29,.52),(o+.32,.42),(o+.24,.42)),bez((o+.24,.42),(o+.16,.42),(o+.18,.58),(o+.04,.60)),bez((o+.04,.60),(o-.12,.62),(o-.20,.48),(o-.30,.40)),[(o-.42,.36)])
def ancho_profile(): # carved piece dropping in front of the column head
    return cat([(0,.44)],bez((0,.44),(.24,.42),(.34,.34),(.27,.22)),bez((.27,.22),(.24,.10),(.40,.06),(.35,-.12)),bez((.35,-.12),(.31,-.22),(.37,-.30),(.33,-.40)),bez((.33,-.40),(.29,-.50),(.21,-.48),(.20,-.38)),bez((.20,-.38),(.19,-.20),(.12,-.16),(0,-.20)))
UVM={}
def bracket_textures():
    p=tex.prof_tex
    UVM['arm_s']=p('arm_s',arm_profile(.40),'gun',style='band'); UVM['arm_l']=p('arm_l',arm_profile(.55),'gun',style='band')
    for k in range(4): UVM[f'sal{k}']=p(f'sal{k}',sal_profile(k),'noe',seed=k)
    UVM['bongdu']=p('bongdu',bongdu_profile(),'noe',seed=7); UVM['ancho']=p('ancho',ancho_profile(),'noe',seed=8); json.dump(UVM,open('uvm.json','w'))
def fituv(m,name,i0,t=None):
    """rescale face UVs (profile metres) into the painted texture's 0..1 space"""
    q=UVM[name]; lo=np.array(q['lo']); s=np.array(q['size'])
    for i in range(i0,len(m.f)):
        if m.mat[i]==I[name]: m.uv[i]=(np.asarray(m.uv[i])-lo)/s
        elif t and m.mat[i] in (I['tongue'],I['tip']): m.uv[i]=np.asarray(m.uv[i])*[1/(.5 if m.mat[i]==I['tongue'] else .4),1/t]
def yt(mat): return frame(mat[:3],mat[3:6],mat[6:9],mat[9:])
def out_T(z,x=0): return frame((x,0,z),(0,-1,0),(1,0,0),(0,0,1))    # profile x -> -Y, thickness along X
def cluster(col=False):
    m=M(); lw=.24 if col else .19
    def capital(c,w,h,mat): 
        x,y,z=c; a,b=w/2*.62,w/2; V=np.array([[sx*r,sy*r,zz] for r,zz in((a,0),(a*1.05,h*.12),(b,h*.55),(b,h)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])+[x,y,z]; F=[[0,3,2,1],[12,13,14,15]]+[[l*4+j,l*4+(j+1)%4,l*4+4+(j+1)%4,l*4+4+j] for l in range(3) for j in range(4)]; sd=I['soro'] if mat==I['green'] else I['judu'] if mat==I['blue'] else mat; zf=(0,.12,.55,1.); m.add(V,F,[[(0,0),(1,0),(1,1),(0,1)]]*2+[[(0,zf[l]),(1,zf[l]),(1,zf[l+1]),(0,zf[l+1])] for l in range(3) for j in range(4)],[mat]*2+[sd]*12)
    capital((0,0,0),.46 if not col else .52,.20,I['blue'])
    for k in range(4):
        z=.13+k*TH
        for j in range(0,min(k,3)+1):
            short=(k-j)%2==0; nm='arm_s' if short else 'arm_l'; hl=.40 if short else .55
            if k-j>1: continue
            i0=len(m.f); extrude(m,arm_profile(hl),.125,I[nm],edge=I['blue'],edgef=lambda mid,n:I['tongue'] if n[1]<-.97 else I['armund'] if n[1]<.3 else I['armtop'],T=T((0,-j*CH,z)),bev=.008); fituv(m,nm,i0,.125)
            for sx in(-1,0,1):
                if sx==0 and j<k: continue
                capital((sx*(hl-.10),-j*CH,z+.158),.19,.085,I['green'])
        i0=len(m.f); nm=f'sal{k}'; o=(k+1)*CH if k<3 else 3*CH
        extrude(m,sal_profile(k),.135 if not col else .17,I[nm],edgef=lambda mid,n,o=o,k=k:(I['tip'] if k<3 and mid[0]>o+.33 else I['tongue']) if n[1]<.35 or mid[0]>o+.36 else I['armtop'],T=out_T(z),bev=.01); fituv(m,nm,i0,.135 if not col else .17)
        if k<3:   # lotus bud riding on the tongue
            c=np.array([0,-(o+.13),z+.125]); lathe(m,[(.02,-.045),(.055,-.02),(.062,.025),(.045,.07),(.012,.10)],10,I['armtop'],1.0,1.3,c); capital((0,-(k+1)*CH,z+.158),.19,.085,I['green'])
    i0=len(m.f); extrude(m,bongdu_profile(),.10,I['bongdu'],edgef=lambda mid,n:I['tongue'] if n[0]>.05 and mid[0]>3*CH+.02 and (mid[1]<.50 and n[1]<.6) else I['armtop'],T=out_T(.13+4*TH-.02),bev=.01); fituv(m,'bongdu',i0,.10)
    if col:
        i0=len(m.f); extrude(m,ancho_profile(),.17,I['ancho'],edgef=lambda mid,n:I['tongue'] if n[0]>-.2 else I['armtop'],T=out_T(-.36),bev=.012); fituv(m,'ancho',i0,.17)
        z=.13+4*TH; w=.46; a=np.linspace(-1,1,9); y=-(3*CH+.30)-.07*(1-a**2); sec=np.r_[np.c_[a*w/2,-y],[(w/2,3*CH-.1),(-w/2,3*CH-.1)]]   # beam head
        V=np.concatenate([np.c_[sec[:,0]*s,-sec[:,1],np.full(len(sec),z+dz)] for s,dz in((.84,.02),(1,.08),(1,.40),(.80,.52))]); n=len(sec); F=[];MT=[]
        for l in range(3):
            for j in range(n): q=(j+1)%n; F.append([l*n+j,l*n+q,(l+1)*n+q,(l+1)*n+j]); MT.append(I[['red','orange','orange','orange','orange','orange','orange','red'][j]] if j<8 else I['green'])
        F+=[list(range(n))[::-1],[3*n+j for j in range(n)]]; MT+=[I['greendk'],I['greendk']]; i0=len(m.f); m.add(V,F,None,MT)
        for i in range(i0,len(m.f)):
            if m.mat[i] in(I['red'],I['orange'],I['pink']): m.mat[i]=I['tongue']; f=np.array(m.f[i])-(m.n-len(V)); m.uv[i]=np.c_[(V[f][:,2]-z)*.5,(V[f][:,0]/w+.5)]
    return m
# ---------- joinery -------------
def lattice_leaf(W,H,flower=True,panel=.42,p=.165,back='paper'):
    """leaf in XZ plane, origin bottom centre, outside face toward -Y."""
    m=M(); f=.075; g=I['frame']
    for sx in(-1,1): box(m,(sx*(W/2-f/2),0,H/2),(f,.07,H),.008,g)
    zs=[f/2,H-f/2]+([panel+f/2] if panel else [])
    for z in zs: box(m,(0,0,z),(W-2*f,.062,f),.007,g)
    if panel:
        box(m,(0,.012,(panel+f)/2),(W-2*f,.022,panel-f),.004,I['green']); 
        for z in(f+.05,panel-.05,(panel+f)/2): box(m,(0,-.006,z),(W-2*f-.02,.022,.028),.005,g)
    z0=(panel+f) if panel else f; z1=H-f; x1=W/2-f; box(m,(0,.026,(z0+z1)/2),(2*x1,.004,z1-z0),.001,I[back])
    def bar(P,Q,w,y,dp,mat): 
        d=np.array([Q[0]-P[0],0,Q[1]-P[1]]); L=np.linalg.norm(d); d/=L; box(m,(0,0,0),(L,dp,w),.003,mat,T=frame(((P[0]+Q[0])/2,y,(P[1]+Q[1])/2),d,(0,1,0),np.cross(d,(0,1,0))))
    def clip(c,d):
        lo,hi=-99,99
        for a,(l,h) in enumerate(((-x1,x1),(z0,z1))):
            if abs(d[a])<1e-6:
                if not l<c[a]<h: return None
                continue
            t=sorted(((l-c[a])/d[a],(h-c[a])/d[a])); lo,hi=max(lo,t[0]),min(hi,t[1])
        return (np.array(c)+np.array(d)*lo,np.array(c)+np.array(d)*hi) if hi-lo>.03 else None
    angs=(np.pi/2,np.pi/6,-np.pi/6) if flower else (np.pi/4,-np.pi/4); cz=(z0+z1)/2
    for a in angs:
        d=(np.cos(a),np.sin(a)); n=(-d[1],d[0])
        for k in range(-40,41):
            s=k*(p*np.sqrt(3)/2 if flower else p*.55); q=clip((n[0]*s,cz+n[1]*s),d)
            if q: bar(q[0],q[1],.025 if flower else .015,.002 if a!=angs[0] else -.001,.040 if flower else .026,I['green'])
    if flower:
        e1=np.array([np.cos(np.pi/6),np.sin(np.pi/6)])*p; e2=np.array([0,1])*p
        for i in range(-20,21):
            for j in range(-40,41):
                c=np.array([0,cz])+i*e1+j*e2
                if abs(c[0])<x1-.012 and z0+.012<c[1]<z1-.012:
                    a=np.arange(12)/12*2*np.pi+np.pi/12; r=np.where(np.arange(12)%2==0,.058,.036); V=np.r_[[[c[0],-.038,c[1]]],np.c_[c[0]+r*np.cos(a),np.full(12,-.030),c[1]+r*np.sin(a)],np.c_[c[0]+r*.9*np.cos(a),np.full(12,-.012),c[1]+r*.9*np.sin(a)]]
                    m.add(V,[[0,1+k,1+(k+1)%12] for k in range(12)]+[[1+k,13+k,13+(k+1)%12,1+(k+1)%12] for k in range(12)],None,g)
    for sx in(-1,1):     # iron corner straps
        for z in(((.10,panel-.06,H-.09,panel+.55,panel+1.05,(panel+H)/2+.45) if panel else (.09,.62,1.15,1.7,H-.09)) if H>1 else (.04,H-.04)): box(m,(sx*(W/2-.05),-.037,z),(.13,.012,.15 if H>1 else .06),.003,I['iron'])
    return m
def sculpt(name,mat='stone',T_=None):
    d=np.load(f'sc/{name}.npz'); return d['v'],d['f']
if __name__=='__main__':
    bracket_textures()
    for n,x in(('convex',tile_convex()),('cluster',cluster()),('cluster_col',cluster(True)),('leaf',lattice_leaf(.95,2.9)),('rafter',rafter())): print(n,x.n,len(x.f))
