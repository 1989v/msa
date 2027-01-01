import parts; parts.bracket_textures()
import landmarks,json,time,sys
for l in json.load(open('landmarks.json')):
    if l['make'] in('expohall','exposail','expotentarc','tentrow','expotents','rockshore','pilebridge','expobigo','expowave') and (len(sys.argv)<2 or l['make'] in sys.argv[1:]):
        t=time.time()
        try: F,N,P=landmarks.MAKE[l['make']](**l.get('args',{}))
        except Exception as e: import traceback; print(l['id'],''.join(traceback.format_exc()[-500:])); continue
        print(l['id'],round(time.time()-t,1),sorted(F.lib)[:2] if F else '')
