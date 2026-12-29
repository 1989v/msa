"""Import an operator-provided normalized Seoul observation JSON file. No network.
Input: [{"areaCode":"POI009","observedAt":"ISO timestamp with timezone","level":"보통"}]
Only fresh matched-area observations survive. No provider client or key is enabled.
"""
import datetime,json,pathlib,sys
root=pathlib.Path(__file__).resolve().parents[1]/'public/place-visit'
codes={a['code'] for a in json.loads((root/'seoul-areas.json').read_text()).values()}
now=datetime.datetime.now(datetime.timezone.utc);valid=[]
for v in json.loads(pathlib.Path(sys.argv[1]).read_text()):
 try:
  t=datetime.datetime.fromisoformat(v['observedAt'].replace('Z','+00:00'))
  if t.tzinfo and 0<=(now-t).total_seconds()<=900 and v['areaCode'] in codes and v['level'] in ['여유','보통','약간 붐빔','붐빔']:valid.append({k:v[k] for k in ['areaCode','observedAt','level']})
 except (KeyError,ValueError,TypeError):pass
(root.parents[1]/'src/pages/place/PlaceVisitExtrasSnapshots.json').write_text(json.dumps(valid,ensure_ascii=False,separators=(',',':')))
print(f'{len(valid)} fresh observations imported')
