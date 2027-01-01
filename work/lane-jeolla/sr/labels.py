import json; p='~/IdeaProjects/msa-diorama-jeolla/portal-fe/src/pages/place/tour3d/diorama/parts.json'; s=open(p).read(); L=json.loads(s)
N={
 'bighand':['항마촉지인','降魔觸地印','Earth-touching hand','오른손을 무릎 아래로 내려 땅을 가리키는 손 모양입니다. 석가모니가 깨달음을 얻은 순간을 나타냅니다.','The right hand reaches down over the knee towards the ground, the sign of the moment the Buddha reached enlightenment.'],
 'bigface':['백호','白毫','Jewel between the brows','두 눈썹 사이에 난 흰 털을 나타냅니다. 여기서 빛이 나와 세상을 비춘다고 합니다.','The jewel stands for a curl of white hair between the brows, said to send light over the world.'],
 'snailhair':['나발','螺髮','Snail-shell curls','소라 껍데기처럼 말린 부처의 머리카락입니다. 정수리에 솟은 부분은 육계라고 합니다.','The Buddha\'s hair, curled tight like small snail shells. The rise on top of the head is called the ushnisha.'],
 'backlight':['두광','頭光','Halo','부처의 머리에서 나는 빛을 나타냅니다. 불꽃무늬를 뚫어 새겨 뒤쪽 하늘이 비쳐 보입니다.','The light around the Buddha\'s head, pierced with a flame pattern so that the sky shows through.'],
 'robehem':['우견편단','右肩偏袒','Robe off the right shoulder','왼쪽 어깨만 덮고 오른쪽 어깨를 드러낸 옷차림입니다.','The robe covers the left shoulder only and leaves the right one bare.'],
 'lotusseat':['앙련','仰蓮','Upturned lotus','꽃잎이 위로 벌어진 연꽃 받침입니다. 아래쪽에 꽃잎이 밑으로 늘어진 부분은 복련이라고 합니다.','The lotus with its petals open upwards. The one below, with petals hanging down, is called bongnyeon.'],
 'reliefband':['십육나한상','十六羅漢像','Sixteen arhats','받침의 여덟 면에 두 칸씩, 부처의 제자 열여섯 명을 돋을새김했습니다.','Sixteen disciples of the Buddha in relief, two panels to each of the eight sides of the base.'],
 'cranecenser':['향로','香爐','Incense burner','향을 피우는 청동 그릇입니다. 연꽃 모양 몸통 위에 봉황이 앉아 있습니다.','A bronze vessel for burning incense, with a phoenix on top of its lotus body.'],
 'lanternroom':['화사석','火舍石','Light chamber','등불을 켜 두는 칸입니다. 여덟 면에 창을 냈습니다.','The chamber that holds the light, with openings on its eight sides.'],
 'flyingnymph':['비천상','飛天像','Flying apsaras','하늘을 나는 선녀를 새긴 판입니다. 불상을 두른 난간 벽에 이어집니다.','Panels of heavenly maidens in flight, set along the low wall around the statue.'],
}
new={k:v for k,v in N.items() if k not in L}; i=s.rstrip().rindex('}'); body=s[:i].rstrip(); one=s.count('\n')<5; add=(', ' if one else ',\n').join((''if one else '  ' if '\n  "' in s else ' ' if '\n "' in s else '')+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in new.items()); s=body+(', ' if one else ',\n')+add+('' if one else '\n')+s[i:]; json.loads(s); open(p,'w').write(s); print(len(new),'added')
