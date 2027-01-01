p='../../src/pages/place/tour3d/diorama/parts.json'; raw=open(p).read()
import json
N=dict(
 ecodeck=['호수 나무다리','','Lake footbridge','호수 가운데 섬을 지나 건너편 언덕으로 이어지는 다리입니다. 바닥과 난간 나무를 청록색으로 칠했습니다.','A footbridge that crosses the lake by way of the island. Its deck and railings are painted blue-green.'],
 ecopicket=['난간살','','Railing pickets','바닥 가장자리를 따라 촘촘히 세운 난간 나무입니다.','Closely spaced wooden uprights along the edge of the deck.'],
 rubbleedge=['섬 둘레 돌','','Stone edging','물에 흙이 쓸려 나가지 않도록 섬 가장자리에 쌓은 돌입니다.','Stones laid round the island to keep the soil from washing into the lake.'],
 birdcage=['흰 정자','','White gazebo','둥근 기둥 위에 철살 지붕을 얹은 서양식 정자입니다.','A round Western-style gazebo with an openwork iron dome.'],
 portico=['현관 기둥','','Entrance columns','집 정면의 현관 지붕을 받치는 기둥입니다.','Columns that carry the porch roof at the front of the house.'],
 millsail=['풍차 날개','','Windmill sail','살을 격자로 짠 네 장의 날개입니다.','One of the four lattice sails.'],
 millcap=['풍차 머리','','Windmill cap','날개 축을 받치는 지붕입니다. 실제 풍차는 이 부분을 바람 쪽으로 돌립니다.','The roof that holds the sail shaft. On a working mill it turns to face the wind.'],
 lettertile=['한글 타일','','Hangul tiles','강익중 작가의 한글 작품입니다. 글자를 한 자씩 적은 타일 만여 장이 다리 벽을 덮습니다.','A Hangul work by the artist Ik-Joong Kang. About ten thousand tiles, each with a letter or syllable, cover the walls of the bridge.'],
 container=['컨테이너','','Shipping containers','화물 컨테이너 서른여 개를 두 줄로 이어 만든 다리입니다. 안쪽이 통로입니다.','The bridge is made of some thirty shipping containers set end to end in two rows, with the walkways inside.'],
 topiary=['다듬은 생울타리','','Clipped hedges','잎 색이 다른 나무를 모양대로 심고 깎았습니다. 위에서 보면 흑두루미 모습입니다.','Shrubs of different leaf colours, planted and clipped to a pattern that forms a hooded crane when seen from above.'],
)
d=json.loads(raw); add=[k for k in N if k not in d]
if add:
    i=raw.rstrip().rindex('}'); body=raw[:i].rstrip(); raw=body+',\n'+',\n'.join('  '+json.dumps(k)+': '+json.dumps(N[k],ensure_ascii=False) for k in add)+'\n}\n'
    json.loads(raw); open(p,'w').write(raw)
print(add)
