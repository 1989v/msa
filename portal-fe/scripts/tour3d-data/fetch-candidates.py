#!/usr/bin/env python3
"""Read only public attraction catalogues. No location or analytics requests."""
import json, subprocess, concurrent.futures
from pathlib import Path
regions={'11':'서울','26':'부산','27':'대구','28':'인천','29':'광주','30':'대전','31':'울산','36':'세종','41':'경기','51':'강원','43':'충북','44':'충남','52':'전북','46':'전남','47':'경북','48':'경남','50':'제주'}
def fetch(entry):
    code,name=entry;query=f'areaCode={dict(광주=5,전남=38)[name]}' if name in ('광주','전남') else f'sidoCode={code}'
    url=f'https://place.1989v.com/api/search/attractions?lang=ko&{query}&size=100'
    data=json.loads(subprocess.check_output(['curl','-fsS','--max-time','45',url]))['data']
    return {'sidoCode':code,'region':name,'url':url,'fetched':'2026-12-28','totalElements':data['totalElements'],'currentPage':data['currentPage'],'candidates':[{k:a.get(k) for k in ['contentId','title','latitude','longitude','category','sidoCode','overview']} for a in data['attractions']]}
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: rows=list(pool.map(fetch,regions.items()))
    Path('/tmp/kr-travel-1228/tour3d/candidates.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    print([(r['region'],len(r['candidates']),r['totalElements']) for r in rows])
