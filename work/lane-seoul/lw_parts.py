import json
f='~/IdeaProjects/msa-diorama-seoul/portal-fe/src/pages/place/tour3d/diorama/parts.json'; t=open(f).read(); d=json.loads(t)
N=dict(
 lottefin=['타워 외벽','','Tower Facade','은빛 유리 사이에 흰 금속 띠를 세로로 촘촘히 세웠습니다.','Pale silver glass between closely set upright bands of white metal.'],
 lotteseam=['세로 홈','','Vertical Seam','건물 아래에서 꼭대기까지 길게 갈라진 홈입니다. 서울 옛 도심 쪽을 향합니다.','A seam that runs the full height of the tower and points towards the old centre of Seoul.'],
 lottesky=['서울스카이','','Seoul Sky','117층부터 123층까지 이어지는 전망대입니다.','The observation deck, on floors 117 to 123.'],
 lottebridge=['스카이브릿지','','Sky Bridge','둘로 나뉜 꼭대기를 잇는 다리입니다. 높이 541m에 있습니다.','The bridge between the two halves of the top, 541 m up.'],
 lottecrown=['타워 꼭대기','','Tower Crown','둘로 갈라진 철골 구조가 높이 555m까지 솟아 있습니다.','The steel frame, parted in two, that rises to 555 m.'],
 lottequilt=['에비뉴엘 외벽','','Avenuel Facade','접힌 판을 엮은 듯이 이어 붙였습니다. 밤에는 판 사이의 틈에서 빛이 납니다.','Folded panels set as if woven. At night light shows through the gaps.'],
 lotteshingle=['에비뉴엘 지붕 벽','','Avenuel Upper Wall','건물 위쪽을 비스듬히 감싼 밝은 금속 벽입니다.','The pale metal wall that leans in round the top of the building.'],
 lottebarrel=['롯데월드몰 둥근 지붕','','Mall Vault','반원 모양으로 휜 금속 지붕입니다. 옆면에 반달 모양 창이 나 있습니다.','A metal roof bent into a half circle, with a half-moon window in its side.'],
 lottecourt=['타워 쪽 유리벽','','Glass Wall towards the Tower','타워를 마주 보는 면 전체가 둥글게 휜 유리벽입니다.','The whole side that faces the tower is a curved wall of glass.'],
 lotteboards=['석촌호수 쪽 외벽','','Wall towards Seokchon Lake','나무색 벽 위에 회색 돌판을 네모나게 덧붙였습니다.','Square fields of grey stone set on a wood-coloured wall.'],
 lottedrum=['롯데월드몰 동쪽 건물','','East Building of the Mall','모서리를 둥글린 건물입니다. 밝기가 다른 금속판을 엇갈려 붙였습니다.','A building with rounded corners, clad in metal panels of alternating shades.'],
 lottecanopy=['타워 입구 지붕','','Entrance Canopy','타워 밑동을 따라 둥글게 내민 흰 지붕입니다.','The white canopy that curves round the foot of the tower.'],
 lottelawn=['잔디밭','','Lawn','롯데월드몰과 석촌호수 사이에 있는 잔디밭입니다.','The lawn between the mall and Seokchon Lake.'],
 lakebridge=['석촌호수 다리','','Road Bridge over Seokchon Lake','호수의 동쪽과 서쪽이 이어지는 물길 위로 찻길이 지나갑니다.','The road crosses the channel that joins the east and west halves of the lake.'])
body=t.rstrip()[:-1].rstrip(); add=[k for k in N if k not in d]
if add:
    last=t.strip().split('\n')[-2]; ind=last[:len(last)-len(last.lstrip())]
    t=body+',\n'+',\n'.join(ind+json.dumps(k)+': '+json.dumps(N[k],ensure_ascii=False) for k in add)+'\n}\n'; assert len(json.loads(t))==len(d)+len(add); open(f,'w').write(t)
print(len(add))
