"""Words the surface shader prints on menus and cartons. Writes the strokes of every letter they need to lettering.json; lettering.ts draws them into one small texture.
    python lettering.py"""
import json, os
import seomun as Q
from gwangjang import letter
DISHES=['빈대떡','꼬마김밥','육회','순대','떡볶이','잡채','비빔밥','칼국수','손만두','잔치국수','어묵','족발','식혜','막걸리']
GOODS=['김','당면','녹두','밀가루','식용유','국산 콩']
WORDS=DISHES+GOODS+['메뉴']+['3,000','4,000','5,000','8,000','10,000','15,000']   # the shader counts on this order
MORE={',':[[(.62,.20),(.62,.10),(.30,-.02)]],
 '3':[[(.14,.86),(.34,.98),(.64,.98),(.84,.82),(.84,.66),(.64,.53),(.40,.53)],[(.64,.53),(.88,.38),(.88,.18),(.66,.02),(.34,.02),(.12,.16)]],
 '4':[[(.70,.02),(.70,.98),(.10,.30),(.94,.30)]],
 '5':[[(.82,.98),(.24,.98),(.18,.56),(.60,.60),(.86,.44),(.86,.20),(.62,.02),(.34,.02),(.12,.14)]],
 '8':[[(.50,.54),(.22,.66),(.22,.86),(.40,.98),(.60,.98),(.78,.86),(.78,.66),(.50,.54),(.14,.38),(.14,.16),(.36,.02),(.64,.02),(.86,.16),(.86,.38),(.50,.54)]]}
HYE=[[(.28,.98),(.28,.86)],[(.06,.80),(.50,.80)],[(.28,.66),(.44,.56),(.44,.34),(.28,.24),(.12,.34),(.12,.56),(.28,.66)],[(.50,.60),(.68,.60)],[(.50,.38),(.68,.38)],[(.68,1.0),(.68,.0)],[(.90,1.02),(.90,-.02)]]
def strokes(c): S=HYE if c=='혜' else MORE[c] if c in MORE else letter(c); return [[(x,.13+.87*z) for x,z in s] for s in S] if c.isdigit() else S   # figures stand a little higher, so that the comma has room below them
if __name__=='__main__':
    L={c:'|'.join(' '.join(f'{round(100*float(x))},{round(100*float(z))}' for x,z in s) for s in strokes(c)) for c in sorted(set(''.join(WORDS))-{' '})}
    json.dump(dict(words=WORDS,letters=L),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../src/pages/place/tour3d/diorama/lettering.json'),'w'),ensure_ascii=False,indent=0)
