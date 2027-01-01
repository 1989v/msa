import json,os,sys
D=os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama'
x=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-125555.json')); W={l['osm'][4:]:l['line'] for l in x['lines'] if l['kind']=='city_wall'}
A,B,C,Dd,E_='477630800','477619509','477619512','477729484','477630804'
T=[]
def tw(name,way,i,j,make,deep,id_=None,**k):
    args=k.pop('args',{}); T.append({'name':name,'id':id_ or 'hs-'+make,'make':make,'from':W[way][i],'to':W[way][j],'deep':deep,**({'args':args} if args else {}),**k})
import importlib.util; spec=importlib.util.spec_from_file_location('towers',os.path.dirname(os.path.abspath(__file__))+'/hs_towers.py'); m=importlib.util.module_from_spec(spec); way=lambda w,a,b,**k:{'way':'way/'+w,'span':[a,b],**k}; m.__dict__.update(way=way,tw=tw,A=A,B=B,C=C,Dd=Dd,E_=E_,W=W,T=T); spec.loader.exec_module(m)
R={'name':'수원화성','origin':{'lat':37.28242,'lon':127.016723},'around':[[37.28242,127.016723,880]],'only':['-'],
 'circuit':{'h':4.7,'walk':3.2,'bank':6.5,'lines':m.lines,'towers':T,'flags':m.FLAGS,**m.EXTRA},**m.REGION}
json.dump(R,open(D+'/regions/suwon-hwaseong.json','w'),ensure_ascii=False,indent=1); print(len(T),'towers')
s=m.SITE; json.dump(s,open(D+'/sites/tour-125555.json','w'),ensure_ascii=False)
