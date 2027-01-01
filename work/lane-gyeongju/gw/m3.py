import sys,os; sys.path.insert(0,os.environ['S']+'/gw'); from fitlib import *
s=json.load(open('../../public/dioramas/tours/tour-2723688.json')); L={p['osm'][-4:]:np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in s['paths']}
def cross(ph,q,line,k=1.,wh=(1200,1598)):
    """where the upright plane through a picture point crosses a line of the map, and the height the picture point has there"""
    o,d=ray(ph,q,k=k,wh=wh); n=np.array([d[1],-d[0]]); out=[]
    for a,b in zip(line[:-1],line[1:]):
        u=(b-a)@n
        if abs(u)<1e-9: continue
        t=((o[:2]-a)@n)/u
        if -1e-6<=t<=1+1e-6:
            p=a+t*(b-a); r=(p-o[:2])@d[:2]/(d[:2]@d[:2])
            if r>0: out.append((round(float(p[0]),1),round(float(p[1]),1),round(float(o[2]+r*d[2]),1),round(float(h.at(*p)),1)))
    return out
if __name__=='__main__':
    m=2400/2355
    P={'088':[('8560',(650,985)),('8560',(700,1035)),('8560',(760,1090)),('8560',(850,1170)),('8560',(925,1262)),('8560',(700,1300)),('8560',(480,1350)),('8560',(330,1385)),('8560',(60,1475)),('6014',(720,930)),('6014',(900,970)),('6014',(1100,1005)),('6014',(150,965)),('6014',(30,955)),('8560',(500,850)),('8560',(530,880)),('8560',(570,930))],
       '086':[('6014',(1900-1177,955)),('6014',(2100-1177,970)),('6014',(2250-1177,985)),('6014',(1300-1177,920)),('6014',(1400-1177,935)),('7579',(2260-1177,930)),('7579',(2225-1177,850)),('7579',(2240-1177,785)),('8560',(1775-1177,945)),('8560',(1900-1177,1000)),('8560',(2010-1177,1045)),('8560',(1880-1177,1105)),('8560',(1650-1177,1150)),('8560',(1400-1177,1195))]}
    for ph,l in P.items():
        for n,q in l: print(ph,n,q,cross(ph,np.array(q)*m,L[n]))
