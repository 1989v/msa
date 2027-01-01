# 관광지 3D 모형 굽기

기준과 절차는 `docs/standards/diorama-guide.md` 에 있다. 여기에는 명령만 적는다.

## 준비 (처음 한 번)

```bash
python3 -m venv venv && . venv/bin/activate
pip install numpy scipy opencv-python-headless trimesh embreex skia-python osmium rasterio tifffile imagecodecs scikit-image fast-simplification mapbox-earcut pillow shapely
mkdir -p sc tex && python sdf.py && python tex.py     # 잡상, 난간 조각, 단청 무늬를 만든다 (약 20초)

export DIORAMA_WORK=<작업 폴더>          # 구운 중간 결과. 1 GB 안팎
export DIORAMA_DEM=<표고 폴더>            # n37e126.tif 같은 이름의 Copernicus GLO-30 타일. 토지 피복은 처음 쓸 때 받아 여기에 둔다
export DIORAMA_OSMX=<지도 추출 폴더>      # 아래 extract.py 의 결과
export DIORAMA_NODE=<node_modules 가 있는 폴더>   # sharp, meshoptimizer
```

- 지도: `https://download.geofabrik.de/asia/south-korea-latest.osm.pbf`
- 준비한 것과 `$DIORAMA_WORK` 는 재부팅 때 지워지지 않는 폴더에 둔다. 임시 폴더에 두면 다음에 전부 다시 받고 다시 굽는다.
- 표고 타일은 장소가 있는 칸을 모두 받는다. 동해안에는 `n37e129` 도 필요하다. 없는 칸은 경고 없이 높이 0 이 된다.
- 표고: `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N37_00_E126_00_DEM/…_DEM.tif`

## 한 곳을 굽고 묶기

```bash
python extract.py south-korea-latest.osm.pbf      # 장소를 더하거나 중심을 옮겼을 때만. 약 80초
node ../generate-place-centers.mjs                # sites.json 의 중심이나 이름 표시점을 고쳤을 때. 거리 계산과 여행 기록이 쓰는 좌표를 다시 만든다
python landmarks.py                               # landmarks.json 의 from 을 좌표로 푼다. 항목을 고쳤을 때만
./bake-all.sh tour-126438                         # 배치와 빛. 장소를 비우면 전체. DIORAMA_JOBS 로 동시에 굽는 수를 정한다
python pack.py tour-126438
node pack.mjs $DIORAMA_WORK ../../public/dioramas/packs ../../src/pages/place/tour3d/diorama/packs.json tour-126438
(cd ../.. && npx vitest run src/pages/place/tour3d)
```

전통 건물과 시설물의 세부 모형은 `$DIORAMA_WORK/near` 에 남겨 다음에 다시 쓴다. 생성기나 칸 수, 시설물의 `args` 를 고쳤으면 `DIORAMA_FORCE=1` 로 다시 굽는다.

세부 모형은 여러 장소가 함께 쓴다. 한 곳을 강제로 다시 구웠으면 그 건물이 보이는 다른 장소도 다시 묶는다. 굽지 않고 묶기만 하면 된다.

```bash
node stale.mjs ../../public/dioramas/packs ../../src/pages/place/tour3d/diorama/packs.json
```

`repack` 에 나온 장소는 `pack.py` 와 `pack.mjs` 를 다시 돌리고, `unused` 에 나온 파일은 지운다. 둘 다 `-` 가 되면 끝이다.

구역을 새로 적기 전에 국가유산청 목록에서 근처 문화유산의 자리와 설명(칸 수, 지붕, 공포)을 읽는다.

```bash
python heritage.py fetch                          # 목록을 받는다. 처음 한 번
python heritage.py tour-126504                    # 장소의 원점에서 잰 (동, 북) 미터와 이름, 설명
```

`~address` 가 붙은 항목은 주소의 좌표라 자리로 쓰지 않는다.

구역을 새로 적을 때는 `python plan.py <장소> <그림.png> <서> <남> <동> <북>` 으로 외곽선과 번호를 그려 보며 적는다.

## 파일

| 파일 | 하는 일 |
|---|---|
| `kit.py` `parts.py` `tex.py` `sdf.py` | 면을 만드는 함수, 기와와 서까래 같은 부재, 단청 무늬, 조각 |
| `hanok.py` | 칸 수와 지붕 형식을 받아 전통 건물을 만든다 |
| `geunjeongjeon.py` `gjj_hall.py` `gjj_yard.py` | 근정전과 월대. 하한선이 되는 모형 |
| `rampart.py` | 돌을 한 장씩 쌓은 성문과 성벽. `citygate`(육축, 홍예, 문짝, 용 그림 천장, 계단, 벽돌 여장, 문루, 현판), `rampart`(성벽, 돌 여장, 흙비탈, 계단식 끝), `kerbwall`(낮은 화강석 축대), `barbican`(안팎이 돌이고 위로 걸어 다니는 옹성. 벽돌 여장과 자갈 여장), `stepwall`(위가 계단처럼 낮아지는 돌벽), `palisade`(쇠창살 울타리). `landmarks.json` 의 `make` 에 적는다 |
| `masonry.py` | 1900년대 벽돌 건물. 창 자리를 뚫은 벽, 색을 번갈아 쌓은 아치, 띠 장식, 오르내리창, 목조 현관 |
| `cathedral.py` `playhouse.py` `jeondong.py` | 명동대성당, 명동예술극장, 전동성당과 사제관. 사진에서 잰 치수로 한 채씩 만든다 |
| `prison.py` | 붉은 벽돌 옥사와 부속 건물. `cellblock`(쇠창살 옥사, 천창, 물받이), `guardhub`(옥사가 모이는 감시 건물), `office`(세 아치 현관 청사), `shed`(창과 문 자리를 받는 단층 벽돌집), `maingate`, `brick_lookout`(팔각 망루), `yardwall`(버팀벽이 있는 담장), `fanyard`(부채꼴 운동장), `gallows`(담 안의 목조 건물), `revet`(돌 축대와 계단), `poplar`, `flagpole`, `furnish`(가로등과 의자). 한글 글자판은 `letters` |
| `dongnim.py` | 독립문과 공원 시설: 돌을 한 장씩 쌓은 아치문(`arch1897`), 문기둥 주초, 계단식 못(`pools`), 디딤돌과 발자국 동판, 갓등, 줄 말뚝, 인물 동상과 부조 벽, 목조 안내소, 상자 다리 고가도로(`viaduct`), 벌어진 정원 소나무(`spreadpine`), 경계석(`kerbs`), 비탈길(`ramp`), 넓은 돌계단(`broadsteps`) |
| `memorial.py` | 독립기념관의 겨레의 집, 겨레의 탑, 전시관, 원형극장, 태극기 마당, 야외 전시물 |
| `market.py` | 장터. `goods`(진열대와 간판, 칸막이, 등), `shades`(기둥에 맨 천 그늘막), `hipped_shop`(유리문 가게), `name_stone`(이름을 새긴 바위), `pedlar` `singer`(석상과 금빛 상), `network_arch`(두 색 아치교), `girder_bridge`(교각이 있는 도로 다리) |
| `expo.py` | 엑스포과학공원. 한빛탑(`science_tower`), 원형 마당, 유리 용마루 전시장, 엑스포기념관, 유리 돛, 물결 지붕 전시관, 얇은 물막이 덮인 줄무늬 광장(`stripe_plaza`, 비치는 면은 `wetpave` 와 구역의 `channels`), 천 그늘막, 전시장, 태양광 주차장, 엑스포다리 |
| `namisum.py` `namivillage.py` | 남이섬. 가로수 길을 토막으로 나눠 만드는 `nami_redwoods`(메타세쿼이아 두 줄, 떨어진 잎), `nami_pines`(잣나무), 마을 집(`nami_village`: 집마다 지붕 `x` `hip` `barrel` `flat`, 벽, 창, 문, 처마 밑 툇간), `roundhall`, `shingled`(너와지붕 정자), `generaltomb`(봉분과 석물, 담), `namiferry`, `pontoonstage`, `lotusbridge`(무지개다리와 소주병 유리벽), `pondrail`, `bottletree`, `logbenches` |
| `hwaseong.py` `circuit.py` | 성곽. `circuit.py` 는 구역의 `circuit` 에 적은 성벽 선을 땅 높이를 따라 토막 내고 치, 포루, 각루, 암문을 그 사이에 끼운다. 시설은 `hwaseong.py` 에 있다: 성벽 토막(`curtain`), 치(`chi`), 적대(`jeokdae`), 포루(`poru` `po`), 공심돈, 봉돈, 노대, 암문, 각루(`gakru`), 장대, 옹성(`ongseong` `ongmun`), 성문(`sungmun`), 수문(`hwahong` `namsu`), 돌 층계(`weirs`), 기와를 얹은 담(`fence`) |
| `hanja.json` | 현판 글자의 윤곽. Noto Serif KR(SIL OFL)에서 필요한 글자만 뽑았다. 새 글자는 같은 글꼴에서 같은 형식으로 더한다 |
| `songdo.py` | 송도 센트럴파크: `parktower`(허리가 꺾인 유리 탑), `wavetower`(창마다 튀어나온 정도가 다른 탑), `tritower`(모서리가 비틀린 초고층), `threebowls`(그릇 셋을 이은 공연장), `ribbonwalls`(두루마리처럼 휜 벽), `foldedhall`(접힌 금속 지붕), `tiedarch` `tubebridge`(보행교), `promenade` `parkways` `tiles`(산책로와 벤치·그늘막), `streets`(차선·횡단보도가 있는 큰길), `waveroofs`, `paintedcourt`, `shorestones` |
| `folk.py` | 여러 층 기와 누각과 돌 계단 기단: `highhall`(층마다 폭과 처마를 받는 누각, 청기와), `terraces`(난간을 두른 세 단 기단, 홍예를 사이에 둔 쌍계단), `westwing`(돌벽 현관 채), `wings`(판 벽 사무동과 톱니 지붕), `pinerow`(형태 하나를 나눠 쓰는 정원 소나무). `drape` 는 외곽선을 정확히 따라 자른 잔디와 포장이고 장소 파일의 `beds` 에 `sharp: 1` 을 적으면 쓴다 |
| `oldstreet.py` | 옛 거리와 야외 전시물: `shop`(간판, 차양, 함석과 기와 지붕, 평지붕 가게), `frontage`(한옥 앞에 다는 간판과 차양), `school`(작은 벽돌 학교와 국기 게양대), `slatehouse`(돌너와집), `millshed`(초가 방앗간), `zodiac`(열두 띠 석상), `poles`(전봇대와 전선) |
| `pithouse.py` | 선사 유적: `pithut`(땅까지 내려온 넓은 짚 원뿔, 꼭대기의 덧지붕, 앞으로 나온 짚 치마 아래의 낮은 문. 높이는 지름의 절반쯤), `hutframe`(뼈대만 세운 움집), `rocktunnel`(바위 모양 터널), `loggate`(통나무 울타리와 안내판), `logarch`(통나무 입구 문), `logposts`(밧줄을 맨 말뚝), `bronzes`(가죽옷 입은 청동 인물: `net` `carry` `hearth` `hunter` `sit`), `brook`(돌을 놓은 마른 물길), `lowmuseum`(금속 지붕 전시관), `classroom`, `lodge`, `shade`, `vinyl`(비닐 온실) |
| `garden.py` | 식물원과 온실: `glassdome`(외곽선 위에 삼각 유리망을 씌운 돔, 열린 환기창), `glassrows`(지붕이 여러 줄 이어진 온실), `palms`(종려나무, 깃꼴 야자, 낮은 부채 야자), `waterplants`(수련, 부들, 칸나, 작은 분수), `rubble`(못가에 쌓은 돌), `basin`(돌벽 못), `archbridge`, `slidetower`(원통 미끄럼틀 탑), `starball`(공 모양 천막), `flowerbeds` |
| `cape.py` | 바닷가 곶과 등대 공원: `capelight`(기와지붕을 얹은 팔각 등대), `lighthall`, `lensroom`, `radartower`, `ringmast`, `drumhall`, `postbox`(큰 우체통), `dragonstele`(거북 받침 돌기둥), `capestone`(이름 돌), `stonemound`, `crags`(둥근 바위), `windpines`(해송), `breakwater`(테트라포드 방파제와 등대), `flagpaving`(판석 마당), `deckstairs`, `ringarch`, `ropefence`, `railfence`, `barsfence`, `hoops`, `winglamps`, `bollards`, `flowerbank`, `whitemill` |
| `tilemuseum.py` | 기와지붕을 얹은 돌벽 박물관: `stonepavilion`(높은 층 아래 벽돌 띠와 꽃담 무늬판, 살창, 깊은 콘크리트 처마), `museumentry`(넓은 돌계단과 돌난간, 접이식 나무 차양, 간판, 승강기 탑, 경사로), `museumwings`(뒤쪽 날개채와 가운데 높은 홀. 지붕끼리 만나는 곳은 `Roof.covers` 로 가려진 기와를 뺀다), `museumgarden`(굴뚝과 소나무 잔디 둔덕, 나무 계단, 난간 테라스) |
| `warmemorial.py` | 전쟁기념관: `hall625`(본관, 청록 차양, 둥근 옥탑), `namesgallery`(전사자명비 회랑과 누각), `warplaza`(둥근 광장, 참전국 기념비와 깃발, 부조 벽, 큰 계단) |
| `nationalmuseum.py` | 국립중앙박물관: `museumyard`(긴 벽, 열린마당, 둥근 유리벽), `museumwest`, `museumeast` |
| `museumgrounds.py` | 국립중앙박물관 바깥: `museumstairs`(큰 계단과 경사로), `museumbank`(연못가 언덕, 소나무, 유리 건물, 물가 돌), `museumcourt`(앞 광장), `celadonpavilion`(청자정), `museumbell` |
| `seoultower.py` | 남산서울타워: `seoultower`(몸통, 전망 층, 안테나 철탑, 아래 둥근 건물). 철골 막대, 접시 안테나, 사다리도 여기서 만든다 |
| `namsantop.py` | 남산서울타워 아래 건물: `towerpodium`(남쪽 흰 벽, 동쪽 유리 승강기, 서쪽 높은 데크, 입구, 자물쇠) |
| `ddp.py` | 동대문디자인플라자 외피: `skinhall`(알루미늄 판 곡면, 지붕 잔디, 지붕 산책길, 유리 입구). 밑면의 판 방향이 바뀌는 선은 `parted` 가 삼각형을 잘라 맞춘다 |
| `ddpground.py` | 동대문디자인플라자 앞마당: `ddpplaza`(낮은 광장, 다리 미래로, 경사로, 계단, 옛터). 돌 무더기 `rock`, `lay`, `stones` 와 노출 콘크리트 담 `parapet` 도 여기 있다 |
| `ddppark.py` | 동대문역사문화공원: `ddppark`(잔디 언덕, 성벽, 이간수문, 석축) |
| `ddpgardens.py` | 동대문역사문화공원의 유구전시장, 연못, 콘크리트 전시관 셋, 조명탑 둘: `ddpgardens` |
| `namsanridge.py` | 남산 꼭대기: `towerplaza`(계단 광장, 동쪽 마당), `relaymast`(송신 철탑), `beaconmounds`(봉수대), `namsanpavilion`(팔각정), `namsancablecar`(케이블카 승강장) |
| `warfield.py` | 전쟁기념관 마당: `splitsword`(6·25탑과 호국군상), `brothers`(형제의 상), `boat357`(참수리 357호정), `warpylon`(안내 기둥), 항공기 `commando` `skymaster` `provider` `stratofortress` `tweet` `freedomjet`, `armourpark`(전차와 포를 줄지어 놓고 생울타리를 두름). 군인은 `trooper` 에 관절 위치를 주어 만든다 |
| `steelmuseum.py` | 붉은 철골 사이에 화강석 판을 끼운 박물관: `steelfront`(깊은 현관과 간판, 지붕의 채광창과 사분원 지붕), `steelrows`(뒤쪽 줄과 안마당, 유리 정자). 앞마당: `clockpillar`(검은 돌기둥 시계), `citymap`(바닥에 새긴 옛 지도), `bellstones`(주춧돌), `stonebeast`(돌 양), `clipbed`(돌 경계를 두른 둥근 생울타리), `streetcar`(1930년대 전차), `gamesbus`(올림픽 버스와 지붕), `gateparts`(단청한 콘크리트 부재), `streambridge`(두 홍예 금천교), `wayin`(다듬은 돌 경사로와 거친 박석 마당, 단을 지은 벽, 돌양 잔디), `tallpines`(키 큰 소나무 숲), `cafeblock` `cafebank`(벽돌과 유리 건물, 담쟁이 축대 위의 테라스). 이웃 건물은 `cafeblock`(접힌 유리벽과 벽돌벽, `panes` 가 유리 한 장마다 번호를 준다), `cafebank`(담쟁이 벽, 육각 돌 테라스, 생울타리와 단풍나무, 잎은 `clump` 로 만든 뭉치를 되풀이한다) |
| `square.py` | 도심 광장: `kingstand`(앉은 임금 동상과 받침, 한글 기둥), `admiralstand`(장군 동상, 거북선, 북), `instruments`(혼천의, 측우기, 해시계), `concerthall`(긴 처마와 열주, 넓은 계단의 공연장), `avenuetower`(고층 건물. `kind` 는 세로 기둥 `fins`, 창 격자 `grid`, 층띠 `decks`, 유리막 `veil`, 벽돌 기둥 `piers`), `bladerow`(휘어진 돌기둥 줄), `spouts` `letterjets` `watertunnel`(바닥 분수), `runnel`(물길), `roadmarks`(차선과 횡단보도), `busshelter`, `pitcanopy`(발굴 터 지붕), `planterpots` |
| `mounds.py` | 봉분과 언덕: `grounds` 는 외곽선 안의 땅을 높이 격자로 세우고 길, 마당, 문, 물길을 그 위에 낸다. 길(`ways`)의 `soft` 는 비탈에 녹아드는 폭, `verge` 는 길 옆에 평평하게 두는 폭이다. 고른 비탈에 길만 얇게 낼 때는 `verge` 를 .05 쯤으로 줄인다. 바닥의 `own` 은 긴 포장의 줄눈을 가운데부터 세고, `field` 의 `ribs` 는 언덕을 두르는 낮은 단이다 |
| `lakegarden.py` | 호수와 정원: `wavebridge`(굽이치며 오르내리는 데크 다리), `rubbleshore`(자연석을 쌓은 물가), `standing`(세운 돌), `topiary`(위에서 본 모양대로 깎은 생울타리. 외곽선마다 `gold` `red` `green` 과 높이), `shrubbed`(꽃 관목 화단. `box_` 를 주면 둘레에 낮은 울타리), `postring`, `rosearch`, `redwoodrow`(키 작은 낙우송 줄), `dreambridge`(타일을 붙인 컨테이너 다리. 긴 다리는 토막으로 나누고 `ends` 로 열린 끝을 정한다), `boatdock`, `tulipmill`(네덜란드 풍차), `frenchvilla`, `birdcage`, `gardentents`, `roofshades`, `slabs`(옆면이 보이는 평평한 바닥) |
| `lightisle.py` | 섬 등대와 부두 광장: `octolight`(팔각 등대와 승강기 탑), `hornrow` `snail` `compass`(등대 마당 조형물), `exhibithall`(돌출창이 난 전시관), `patches`(바닥 무늬. 뒤에 적은 고리가 앞의 고리를 잘라 낸다), `namestone`(글자를 새긴 큰 돌. 글자는 `hanja.json` 에 있어야 한다), `strawwraps`(짚으로 싼 관목), `turtlewarship` `panokseon`(뱃머리가 +x), `quaycanopies`, `camellia`, `excursion`(유람선), `causeway`(가드레일과 소파블록이 있는 둑길), `bluebridge`(파란 말뚝 위 보행교) |
| `yeosuexpo.py` | 여수 엑스포장: `bigo`(바다 위 고리와 받침), `onewave` `seacones`(주름진 외피와 콘크리트 탑으로 된 주제관), `intlhall`(기운 흰 날개 지붕의 국제관. 지붕 띠와 유리 봉오리, 거리를 덮은 아치까지 한 번에 만든다), `silotower`(사일로를 고친 전망대), `sailtower`(유리 돛 모양 호텔), `tentrow` `tentarc` `bigsail`(천막), `rockshore` `pilebridge` `roundpier`(물가), `expofloor`(바닥. `at` 을 주면 `ashpaver` 자리에 줄눈과 어두운 띠를 조각 사이로 이어서 낸다), `expolamps`(가로등과 벤치) |
| `moor.py` | 억새 평원과 산마루 쉼터: `alpinerest`(지붕이 땅까지 내려오는 세모꼴 휴게소), `restdeck`, `plaza`(기울기를 따르는 넓은 나무 데크), `decktrail`, `sleepers`(침목 계단길), `round_tables`, `benches`, `stonecairn`(막돌 탑과 이름 돌), `loosestones`(바닥에 흩어진 막돌), `stoneposts`, `noticeboards`, `windarch`, `shelter`. `field` 는 장소 파일의 `moor` 를 받아 억새 포기와 산비탈의 낮은 나무를 심는다 |
| `seabridge.py` | 바다를 건너는 현수교: `bridgetower`(위아래를 아치로 이은 강철 주탑과 기초), `bridgespan`(두 층 찻길을 담은 트러스와 현수 케이블), `bridgeanchor`(앵커리지), `bridgepier`, `bridgeviaduct`(접속교). `car` 는 찻길에 놓는 승용차와 승합차다 |
| `seafront.py` | 도시 해변: `seafrontrow`(사진에서 고른 겉모습을 붙인 바닷가 건물 줄), `holetower`(가운데가 뚫린 유리 건물), `turretblock`, `drumhotel`, `finblock`, `coastroad`(차선, 횡단보도, 연석, 차가 있는 해안도로), `shorepines`, `planters`, `thatchshade`(짚 파라솔), `shoresteps`, `wavecanopy`, `harbourquay`(잔교와 난간), `rockarmour`(호안 막돌), `harbourlights`, `surf`(물가로 밀려오는 포말), `skyline` |
| `supertall.py` | 초고층 단지: `bentslabtower`(꺾인 판을 맞댄 유리 탑, 층마다 흰 띠와 설비층과 비스듬한 관부와 헬기장), `tierpodium`(물결 모양 띠를 층층이 쌓은 저층부), `terrace`(지붕 정원, 수영장, 태양광 판, 포장), `glassblock`(흰 층선이 있는 유리 숙박 건물), `ringwalk`, `coveredwalk`, `ovalroof`, `fishingboats`, `sandstrip`(정사각형 밖으로 이어지는 모래밭) |
| `hotelfront.py` | 바닷가 호텔 거리: `hotelblocks`(층 높이와 벽 무늬를 면마다 고르는 숙박 건물), `bracedblock`(흰 사선 기둥 위 유리 건물), `domecentre`, `leafpavilion`, `pinegrove`(곰솔 숲), `widesand`(물가에서 산책로까지 단면으로 잇는 모래밭), `swash`(물거품), `bathingsand`(여름 낮에만 보이는 파라솔과 감시대), `crosstowers`, `bayblocks`, `hillhouses`(만 건너편 건물) |
| `lakepark.py` | 도심 호수 공원: `lakebank`(물가 단면과 부들 · 난간 · 등), `deckway`(물 위 나무 데크), `boatstage`(막 지붕을 얹은 선착장), `lakefountain`(부채꼴 음악분수: 물줄기와 바람에 날리는 물안개, 그림자를 드리우지 않는다), `airliner`, `townhouses`(주택가), `golfnet`, `monorail`, `wallsign`, `lakecafe`(유리 벽 집과 흰 탑), `terracehall`(윗층을 물린 긴 건물), `groundseam`(자세한 구역 끝의 이음매를 덮는 땅) |
| `bamboogrove.py` | 강가의 대숲과 꽃밭: `bamboolane`(양옆에 줄기를 한 그루씩 세운 대숲길과 낮은 대나무 울타리), `bamboogrove`(밖에서 보는 대숲 전체), `mumfield`(국화 이랑), `poppyfield`, `streamstones`(징검다리), `signarch`, `intaketower`(취수탑을 고친 전망대). `bamboolane` 과 `bamboogrove` 의 `eye` 는 첫 화면의 위치(물건의 가운데에서 잰 동, 북)이고, 가까운 줄기부터 그려 뒤에 가린 잎을 건너뛰게 한다. 대숲길의 자세한 모형은 같은 줄기 종류도 14 m, 32 m 에서 묶음을 나눈다(첫 화면 시간이 약 1/7 줄어든다). 나눈 묶음의 이름은 `종류@번호` 로 적는다. 그래야 좌표의 저장 눈금이 같아 줄기마다의 무늬가 바뀌지 않는다. 멀리서만 보는 꽃밭은 `mumfield` 의 `bars`(2 m 토막), `poppyfield` 의 `wide`(먼 모형의 꽃 크기와 간격을 함께 키우는 배수)로 줄인다 |
| `bamboohill.py` | 언덕의 대숲 공원: `bamboohillpath`(비탈을 깎아 낸 모래 산책로. `net` 은 땅 높이 그물, 가까이에서는 줄기를 한 그루씩 세운다), `bamboohillwood`(밖에서 보는 숲. 뭉치 하나가 192면, 안쪽은 44면), `roadgrove`(돌담 위 비탈에 심은 어린 대), `bambooroadwall`(막돌 담과 대나무 의자), `gardengate`, `planksteps`, `bambooyard`, `phoenixhall`(2층 누각), `ticketoffice`, `artdome` |
| `gardenhouse.py` | 정원에 지은 한옥과 정자: `gardenhouse`(칸 너비와 벽 종류를 목록으로 받는 살림집. 막돌 기단, 흰 벽, 툇마루, 난간 달린 누마루, 마당 쪽 무대), `retreat`(가운데 방이 있는 정자), `deckpavilion`(마루가 기둥 밖으로 나온 새 나무 정자). 지붕은 `hanok.py` 를 그대로 쓴다. 기단이 뜨지 않게 집 밑 땅은 구역 파일의 `pins` 로 높이를 맞춘다 |
| `reedbay.py` | 강어귀의 갯벌과 갈대밭: `estuary`(갯벌, 물골, 굽이치는 강, 갈대밭과 둥근 갈대 군락 전체), `reedwalk`(낮은 난간을 두른 나무 탐방로와 그 옆의 갈대 한 포기씩), `deckplate`(쉼터), `marshbridge`(가운데가 솟은 보행교), `levee`(방조제), `lookout2`(2층 나무 전망대), `timberstairs`, `tourboat`, `paddies`(농로 사이를 나눈 논), `saltpond`(갈대가 두른 얕은 잿빛 못). 갈대밭 안의 물골은 `gullies` 에 `[강가에서 숲 쪽으로 가는 선, [어귀 너비, 조금 들어간 곳의 너비, 끝 너비]]` 로 적는다. 가지는 선을 하나 더 적는다. `eye` 는 주로 보는 자리이고, 그쪽 둑의 갈대가 낮아져 바닥의 갯벌이 보인다 |
| `marshobs.py` | `wetlandtower`(돔을 얹은 둥근 유리 천문대와 옆의 전시관. `body` 는 전시관 바깥선). 둥근 벽은 `kit.py` 의 `lathe` 가 조각 수를 14개로 묶으므로 같은 파일의 `ring` 으로 만든다. 유리 안이 어둡지 않게 구역 파일의 `thin` 에 `clearpane` 을 적는다 |
| `saplings.py` | `regrowth`(비탈을 덮은 어린 소나무. 새순이 촛대처럼 선다). `pines` 는 `[동, 북, 발치 높이, 방향, 키]`. 물건의 가운데를 보는 자리에 두면 18 m, 45 m 에서 차례로 간단한 나무로 바뀐다. 공용 침엽수(`plant` 의 `needleleaved`)는 가까이에서 넓은잎나무처럼 보이므로 눈앞의 비탈에는 이것을 쓰고, 그 자리는 `clear` 로 비운다 |
| `landmarks.py` `landmarks.json` | 탑, 동상, 교회, 다리, 폭포, 바위처럼 전통 건물이 아닌 것 |
| `sights.py` | 출렁다리와 케이블카, 전망대, 등대, 절벽과 바위 봉우리, 고분, 꽃밭, 자작나무 숲 |
| `land.py` | 지형, 길과 물, 도시 건물, 나무, 갈대 |
| `gallery.py` | 회랑과 행각. 조각난 외곽선을 중심선으로 잇고 모서리에서 지붕을 맞춘다 |
| `works.py` | 다리, 굴뚝, 품계석, 해치, 월대, 난간, 연못과 물길 |
| `trees.py` `trees.mjs` | 나무 모델을 여러 방향에서 찍어 그림으로 만든다. 파이썬 `bpy` 와 Poly Haven 모델이 필요하고, 나무를 바꿀 때만 돌린다 |
| `place.py` | 한 장소를 조립하고 첫 화면을 고른다 |
| `steam.py` | 증기기관차. 총탄 자국이 남은 장단역 기관차와 미카3형, 레일과 침목과 자갈. 관과 바퀴를 돌려 만드는 `tube` `turned` `wheel` 은 다른 기계에도 쓴다 |
| `imjin.py` | 임진각의 기관차 보호 지붕, 리본을 단 철조망, 자유의 다리, 끊어진 철교의 교각과 독개다리 |
| `peacepark.py` | 평화의 종각, 망배단, 임진각 본관과 전망 계단 |
| `peaceyard.py` | 임진각의 기념탑, 손잡은 사람들 조형물, 벙커 입구, 관광센터, 곤돌라 승강장과 선(`gondolaline`), 주차장 |
| `wargarden.py` | 미국군 참전기념비와 깃발, 전투기, 표지탑, 노래비, 육각정, 땅을 따라 까는 포장(`apron`)과 노면 표시(`paintlines`), 연못 석축(`quaywall`) |
| `peacefield.py` | 평화누리 공원. 엮어 만든 거인상, 바람개비, 막 지붕 공연장, 연못 위 카페, 글자 조형물 |
| `free-tier.sh` | 배포 전에 이미지 저장소와 버킷이 무료 10 GB 안에 드는지 잰다. 넘으면 실패로 끝난다 |
| `upload-size.mjs` | 배포된 것과 달라진 레이어의 합을 잰다. 여기에 앱 레이어 30 을 더한 값을 `free-tier.sh` 에 넣는다 |
| `heritage.py` | 국가유산청 목록에서 근처 문화유산의 자리와 설명을 읽는다 |
| `plan.py` | 지도에 있는 외곽선, 길, 표시된 지점을 번호와 함께 그린다. 구역을 적을 때 쓴다 |
| `shot.py` | 무엇이 가려지는지 계산한다 |
| `bake.py` `layers.py` | 하늘빛 굽기, 공용 재질 굽기 |
| `pack.py` `pack.mjs` | 정점을 정리하고 압축해서 묶는다 |
| `stale.mjs` | 다시 묶어야 하는 장소와 아무도 쓰지 않는 파일을 찾는다 |
| `container.mjs` | 파일에 담는 순서와 배경을 얼마나 거칠게 담을지 정한다. 읽는 쪽은 `src/pages/place/tour3d/diorama/container.ts` 다 |
| `regions/` | 궁궐, 절, 마을 구역과 건물별 칸 수 |
| `sites/` | 장소별 설정. 필요한 곳만 둔다 |
| `sayuwon.py` | 산자락 사유정원: `forkhouse`(노출 콘크리트 통로가 두 갈래로 갈라지는 전시 공간), `leantower`(기운 콘크리트 전망탑), `steelhouse`(벼랑 밖으로 유리방을 내민 녹슨 강판 집), `steelway`(연못을 따라 굽은 강판 통로), `sunkcourt`(땅속으로 판 마당과 얕은 못), `pondhall`(못가의 검은 강판 건물), `birdtower`(새집 탑), `foldchapel`(접은 흰 지붕의 작은 예배당), `slabcube`(콘크리트 판을 겹친 상자), `glasscafe`(얇은 지붕의 유리 카페), `raft`(못 위 평상), `foldframe`(접은 강판 정자), `gardenwalls`(강판 흙막이), `entrycourt`(들머리 마당) |
| `seomun.py` | 도심의 지붕 덮인 시장: `vaultways`(골목 위 흰 둥근 지붕, 가장자리가 부푼 칸과 환기구), `crossdome`(네거리의 유리 돔), `sidecanopy`(길가의 물결 막 지붕), `shops`(위성 사진의 지붕을 따라 세우는 상가, 업종 간판), `stallrows`(옷 · 이불 · 먹거리 · 청과 좌판과 야시장 수레), `netlot`(가림막을 두른 빈터), `newblock`(유리와 붉은 탑이 있는 다시 지은 상가와 옥상 정원), `oldblock`, `longblock`(띠창 상가), `parkdeck`(주차 건물과 무대), `arcgate` · `boardgate`(시장 문), `beamway` · `overstation`(모노레일과 도로 위 역), `roadbridge`(육교), `roadcars`, `streetfloor`. `word` 는 한글 · 한자 · 로마자를 획으로 쓴다 |
| `gwangjang.py` | 물가의 오래된 시장: `greenarcade`(초록 철골에 둥근 지붕을 얹은 골목. 간판, 진열대, 만국기, 전구), `laneshop`(골목 양쪽 가게: 어두운 방, 뒷벽 선반, 강판 · 메뉴판 · 비닐 시트로 나뉜 조리대), `foodrow`(골목 가운데 먹거리 좌판. `counter` 가 강판 상판과 비닐 차양을 만들고 `setout` 이 `kit` 의 양념통 · 그릇 더미 · 메뉴판 · 선풍기 · 전선 묶음을 놓는다), `marketshops`(`seomun.py` 의 가게 건물을 바랜 간판색 `FADED` 로 바꿔 쓴다), `Shop`(전 · 김밥 · 떡볶이 · 순대 · 반찬, 봉지 · 병 · 통 · 상자, 전구를 하나씩만 만들어 여러 자리에 놓는다), `southgate`(굽은 두 보를 엇갈린 흰 문) · `eastgate`(둥근 간판 문) · `westgate`(줄무늬 석재 정면과 살 간판), `courthall`(벽돌 본관과 반투명 지붕을 덮은 둥근 마당, 계단), `lanesheds`(골목 위 맞배지붕과 옥상 글자), `officeblock`(긴 창이 난 벽돌 사무소 건물), `bikes`(배달 오토바이와 덮개 달린 삼륜차), `streamreach` · `streamplain` · `streamdeck`(`cheonggye.py` 의 물길을 이 구간 가운데 선으로 옮겨 쓴다), `tentbridge`(막 지붕 보행교). 실내 밝기는 도료 변형이 맡는다: 24/40 은 켜진 전구, 24/41 은 불빛을 받는 벽과 간판, 24/41.1 은 포장 상품, 24/40.7 은 지붕 아래의 쇠(하늘이 비치지 않는다), 24/40.85 는 얼룩이 있는 음식, 24/70~78 은 골목 안의 것들(70 불 꺼진 가게 안, 71 강판, 71.5 솥과 그릇, 72 글자와 가격이 찍힌 판, 73 비닐 차양, 74 포장 상품과 74.3 어두운 선반의 상품, 75 골판지와 75.2 선반의 상자, 76 호일, 77 나무 걸상, 78 전. 바닥에서 잰 높이로 아래를 어둡게 한다), 17/1.4 는 지붕 아래 마당의 벽돌. 메뉴판과 상자의 글자는 `lettering.py` 의 낱말 목록에서 나온다. 이 파일을 실행하면 획을 `lettering.json` 에 쓰고, 화면에서 `lettering.ts` 가 작은 텍스처로 그린다. `card` 와 `carton` 이 만든 면에만 글자가 나오고, 좌표의 정수부가 면의 가로세로 비라서 낱말이 면 안에 맞는다. 낱말의 순서는 셰이더의 `printed` 와 `goodsWord` 가 번호로 쓰므로 바꾸면 함께 고친다 |
| `glasshouse.py` | 큰 유리온실과 정원: `iris_petal`(기운 지붕을 얹은 휜 유리벽 온실), `iris_hall`(온실 사이 둥근 홀), `crescent_hall`(금속 지붕 두 장이 만나는 낮은 건물), `palace_garden`(둥근 섬이 있는 네모 못과 마당), `palace_gate`(한 칸 문과 쪽문), `crossed_pavilion`(지붕이 십자로 만나는 정자), `leaning_pine`(한쪽으로 기운 정원 소나무), `bedding`(한 철 꽃을 무리 지어 심은 꽃밭), `mixed_border`, `floating_leaves`(물에 뜬 잎), `stone_wall`(기와를 얹은 자연석 담), `solarpark`(태양광 지붕 주차장) |
| `seastacks.py` | 물 빠진 바닷가의 바위섬: `tideflat`(기운 지층이 줄지어 드러난 갯바위, 자갈, 조개껍데기 길, 물길이 남은 모래. 갯바위 결의 세부 자리는 추정이다), `halmi`(가는 바위와 꼭대기의 해송), `harabi`(해송 머리 스무 개와 덤불이 덮은 큰 바위, 높이가 들쭉날쭉한 벼랑), `rustarch`(붉은 아치 보행교), `bangpomole`(등대가 선 방파제), `farreef`(앞바다 암초와 등표), `seaside`(바닷가 광장과 항구 옹벽), `bangpo`(작은 항구의 창고와 여관) |
| `bangpoquay.py` | 꽃지 다리 건너 방포항: `quayside`(포장한 부두와 난간, 경사지게 쌓은 돌, 다리 끝 돌무더기, 해송 둔덕과 공원), `quayinn`(골판 벽과 옥상 글자의 여관), `fishhall`(파란 처마의 이층 횟집 건물과 간판), `tierhouse`(층마다 물러난 흰 건물과 계단탑) |
| `lakeside.py` | 호수공원: `pebble_stage`(조약돌 모양 유리 공연장), `lake_walk`(물 위 산책로), `water_garden`(물에 띄운 풀밭), `open_book`(펼친 책 모양 도서관), `glass_casket` · `silver_hall` · `facet_hall`(유리와 금속 공공 건물), `turf_seats`(잔디 비탈 객석), `water_steps` · `meadowbank`(물가), `play_yard`, `marquees`, `sunshades`, `flag_mast` |
| `aerie.py` | 벼랑 위 전망대와 철교: `skywalk_tower`(나선길이 도는 달걀 모양 골조), `timberwalk`(벼랑 밑 나무 길), `bowtruss` · `greentruss` · `girderbridge`(강을 건너는 다리), `limestone` · `greycliff`(석회암 벼랑), `ledgeshore`(바위 물가), `railbank` |
| `chinatown.py` `chinastreet.py` `chinahill.py` `chinamuseum.py` | 차이나타운: 채색한 패루 세 가지(`street_gate` `hill_gate` `dragon_gate`), 지도 외곽선을 따라 세우는 가게 줄(`chinahouses`: 1층 가게 모양, 위층 벽, 한자 간판을 건물마다 고른다)과 이름 있는 식당, 등불 가로등, 계단길과 삼국지 그림 벽, 회색 벽돌 박물관, 문화관, 역 건물 |
| `sealift.py` | 바다를 건너는 케이블카: `liftpylon`(강관 철탑), `sealine`(줄 두 가닥과 두 색 캐빈), `shorestation` · `islestation`(승강장), `oceanhall`(콘크리트 벽과 주황 창, 고래 뼈가 있는 수족관), `darkhall`, `straitbridge`(사장교), `archroad`(붉은 아치 도로교), `archwalk`(흰 아치 보행교), `giantwheel`(대관람차), `shipdeck`(배 모양 전망대), `seastage`(바다 위 무대), `armour`(물가 막돌), `rockery`, `yards`(옹벽 위 마당), `castwall`, `slopewalk`(비탈 나무 계단길), `roadpaint`(차선 · 건널목 · 빗금), `artmuseum` · `orangeroof` · `harbourcafe` · `terraceshop` · `glasshouses`, `citysign`(글자 조형물) |
| `cheonggye.py` | 도심 하천: 물길을 따라 이어지는 낮은 벽과 산책로, 꽃 화분, 풀 비탈, 난간을 `bank` 가 만들고 구간마다 `cgformal`(돌로 다듬은 구간) · `cgnatural`(풀과 갯버들이 있는 구간) · `cgfalls`(두 단 폭포와 물가 돌판)로 나눈다. 다리는 `cgarched`(돌 아치) · `cgbeamed`(돌기둥과 널돌) · `cgroadbridge`, 조형물은 `cgspring`. 물길 가운데 선은 `MID(x)` 하나다 |
| `cheongtower.py` | 물길 양쪽 업무용 건물: `outlinetower` 가 지도 외곽선의 면마다 외벽 종류(`ribbon` 띠창, `net` 격자, `louvre` 차양, `strips` 세로 돌기둥, `curtain` 유리, `spots` 흩어진 창, `slots`, `blank`)를 골라 세운다. 모서리 둥글리기 `round_`, 전광판 `screen`, 세로 간판 `sign` |
| `juwang.py` | 주왕산 대전사: `tuffwall`(사진에서 잰 윤곽을 보는 방향으로 늘여 만든 바위 봉우리. 앞뒤 깊이, 모서리 둥글기, 세로 골, 움푹한 곳, 붉은 바위 자리를 적는다. 땅속 면은 지우고 바위턱에 떨기나무를 심는다. 재질은 `weldtuff`. 한 파일에 담기 큰 바위는 `only` 에 봉우리 번호를 적어 나눈다), `templeyard`(전각 현판과 주련, 연꽃 화분, 탁자, 막돌로 두른 꽃밭과 떨기나무, 널울타리, 벽화, 요사채와 수선당의 앞면, 빛바랜 살문, 막돌 축대), `outer`(900 m 사각형 바깥 비탈에 직접 심는 나무. 구역 파일의 `outer` 에 `trees` 와 같은 꼴로 밑동 높이까지 적는다) |
| `bigbuddha.py` `sorakpark.py` | 설악산 소공원: `unibuddha`(앉은 청동 불상. 몸과 옷 주름을 점토처럼 깎아 만든 뒤 면을 고른다), `buddhaplaza`(계단, 등, 향로, 촛대가 있는 앞마당), `sorakarch`(휜 나무 다리), `sorakspan`(흰 난간을 두른 콘크리트 다리), `sorakline` · `sorakstation`(케이블카 줄과 승강장), `sorakbear`(받침 위 곰 동상), `sorakboard`(문 현판) |
| `seorak.py` | 멀리 보이는 바위 능선. 사이트 설정 `peaks` 를 읽는다. `wall` 은 능선 점을 따라 세운 바위 벽, `crags` 는 산비탈의 바위 면과 홀로 선 바위다 |
| `streambed.py` | 흰 바위가 깔린 산골 개울. 사이트 설정 `streambed` 를 읽어 땅을 파고 바닥, 물, 여울, 바위를 놓는다 |

공용 재질(`src/pages/place/tour3d/diorama/kit/`)과 `pack.py` 가 읽는 `$DIORAMA_WORK/tex.json` 은 `python layers.py` 가 만든다. 작업 폴더를 새로 만들었으면 한 번 돌린다. 근정전 원본 모형 폴더가 필요하다(`DIORAMA_HIGH`).

새 재질은 `parts.py` 의 `MATS` 맨 뒤에만 덧붙인다. 건물 파일은 재질을 이 목록의 순번으로만 적고 여러 장소가 같은 건물 파일을 함께 쓴다. 중간에 끼워 넣으면 이미 포장한 건물이 다른 재질로 보인다. 구운 모형에는 그때의 목록이 함께 저장되고 `pack.py` 가 이름으로 순번을 맞추므로, 순서가 바뀌었으면 모든 장소를 다시 포장한다. 장소마다 순서가 다르면 `packs.test.ts` 가 실패한다.

## 장소별 설정 `sites/<장소>.json`

| 키 | 뜻 |
|---|---|
| `main` | 주인공. 건물 이름, 지도 번호(`way/…`), `landmarks.json` 의 id, 또는 `{at:[동,북], r, h, front}` |
| `dist` `sides` `rises` `front` `round` | 첫 화면의 거리, 보는 쪽(도), 올려다보는 각, 정면, 사방이 정면인지 |
| `view` | 첫 화면을 직접 정한다. 자동으로 안 될 때만 쓴다 |
| `low` | `[동, 북, 반지름, 최대 높이]` 안의 높이 없는 건물을 낮게 둔다. `true` 면 전체 |
| `thin` | 빛을 들이는 재질 이름. 얇은 막 지붕이나 그물이 빛 굽기에서 아래를 어둡게 가리지 않는다 |
| `streambed` | 바위가 많은 개울. `line` 은 `[동, 북, 너비, 높이]` 의 줄이고 `thread` 는 물이 흐르는 자리다(안 적으면 구불구불하게 정한다). `water` 물 너비, `stones` 바위 밀도, `largest` 가장 큰 바위, `heap` 둔치의 높이. 적으면 지도에 있는 개울 선은 그리지 않는다 |
| `peaks` `far_grid` `ridges` | 표고 자료에 없는 먼 바위 봉우리, 먼 땅의 칸 수, 먼 산의 나무 표면(`farwood` · `hillwood` · `wildwood`) |
| `skip` `extra` | 빼는 건물과 길과 담장, 지도에 없는 건물 |
| `hillside` | 비탈 마을. `{z, near, parapet, as, not, max, walls, sheets, flat}`. `z`(원이나 다각형) 안의 외곽선마다 문, 창, 지붕, 옥상이 있는 집을 세우고, `near` 안에서는 창틀, 난간, 계단, 전봇대까지 만든다. `parapet` 은 노란 난간벽을 세울 길의 OSM 번호, `as` 는 층수와 모양을 정해 둔 건물(`{번호: [층수, 지붕 + 지붕 색*8 + 벽 색*128]}`)이다. 지도에 집이 없는 마을은 `lots`(원)를 적는다. 길 양옆과 그 뒤에 집터를 어림해 채우고, `near` 안의 집 크기는 `small` 배로 줄이고, `open`(원)은 비우고, `cap`(`[동, 북, 반지름, 층수]`)은 층수를 막는다. `murals` 는 `{ways, h}` 로 적은 길의 높은 쪽에 색면을 칠한 낮은 옹벽을 세우고, `gallery` 가 `true` 면 집 벽 그림도 늘린다 땅은 풀과 흙이 없는 곳을 콘크리트로 칠한다. 기록은 `village.hillhouse`, 그리기는 `hillside.ts` 가 맡는다. `gable`(원) 안의 집은 흰 벽에 기와 박공을 얹은 집이 된다. 외곽선을 사각형으로 나누어 큰 것을 본채, 나머지를 날개채로 짓고, `timber` 는 목조 뼈대를 드러낼 건물의 OSM 번호, `tower` 는 원뿔 지붕 탑이 붙은 건물(`{번호: [동, 북, 반지름, 층수]}`), `look` 은 색을 아는 건물(`{번호: [벽, 기와]}`)이다. 이때 땅은 집 둘레가 풀밭, 그 밖이 숲이 되고 길가에 막돌 담과 흰 나무 울타리가 선다(`village.gablehouse`, `village.fronts`, `gable.ts`). `open`(원 `[x,y,r]` 이나 다각형) 안에는 집을 세우지 않는다. 직접 만든 건물의 터와 앞마당을 적는다 |
| `hill` | `true` 면 지형 자료의 비탈을 다듬지 않고 그대로 쓴다 |
| `low_suburbs` | `true` 면 상세 구역 밖의 집을 색 지붕을 얹은 낮은 집으로 세운다. 농어촌 마을에 쓴다 |
| `ebb` | `true` 면 구역의 `coast` 로 적은 윤곽만 바다로 본다. 썰물 때 드러나는 갯벌과 모래가 물에 잠기지 않는다 |
| `silt` | 흙이 섞인 서해 바다 색을 섞는 정도, 0 부터 1 |
| `infill` | `false` 면 외곽선이 없는 땅을 건물로 채우지 않고 풀밭으로 둔다 |
| `clear` `trees` `pine` `evergreen` `forest` `rim` | 나무를 비울 곳, 심는 수, 소나무 비율, 넓은잎나무 가운데 겨울에도 잎이 남는 나무(동백·후박)의 비율, 숲 자료를 쓸지, 자세한 구역 바깥 산자락에 심는 수(안 적으면 `trees` 의 35%) |
| `thick` | 나무가 `trees` 보다 많아 솎을 때 마지막까지 남길 숲 `[동, 북, 반지름]` |
| `grass` `dirt` `paved` `flat` | 풀밭, 흙바닥, 포장, 평평하게 할 곳. `dirt` 가 `true` 면 폭 5.5 m 이하 찻길이, `"paths"` 면 걷는 길까지 흙길이 된다 |
| `reeds` `reed` `bamboo` `paint` `crag` | 갈대밭과 크기, 대숲, 색칠한 마을, 울퉁불퉁한 바위 능선 |
| `rock` | 지도에 그려진 바위 면의 외곽선. 산비탈에 드러난 바위를 만든다 |
| `plant` | 직접 심는 나무. `[동, 북, 잎 종류, 크기]` 또는 가로수 `{line, off, step, leaf, scale}` |
| `radius` `more` | 자세히 만드는 반지름을 관광지 자료보다 넓히고, 그 바깥 띠의 건물 · 길 · 땅(`buildings` `paths` `areas`, 관광지 자료와 같은 꼴)을 더한다 |
| `scrub` | 빈 땅에 심는 관목과 작은 나무. `[고리 또는 [동, 북, 반지름], 수, 크기, 잎 종류, 심을 수 있는 가장 가파른 기울기]` |
| `coast` `reef` `shoreline` | 바다의 범위(지도의 해안선이 없으면 고리로 적는다), 갯바위 고리, 해안선 지도를 물가로 그대로 쓸지 |
| `lines` | 지도의 길에 더해 땅에 그릴 선. 관광지 자료의 선과 같은 꼴로 적는다 |
| `dry` `wild` | 지도나 피복 자료가 물로 잘못 표시한 땅의 고리, 물 표시를 모두 지우고 풀밭으로 둘지 |
| `fresh` | 바다와 높이가 같은 강이나 호수를 바다 색으로 칠하지 않는다 |
| `level` | `true` 면 정사각형 테두리에 걸친 띠를 따로 만든다. 밖으로 이어지는 호수의 반사가 테두리에서 꺾이지 않는다 |
| `tuck` | 바깥 땅이 정사각형 테두리 밑으로 들어가는 띠를 안쪽 땅 높이에 맞춘다. 테두리에서 안쪽으로 땅이 낮아져 검은 띠가 비칠 때 켠다 |
| `still` `floors` | 천천히 흐르는 강을 굽이마다 한 높이로 맞출지, 표고 자료가 메운 골짜기 바닥이나 물가를 적은 높이로 되돌릴 고리 `[고리, 높이, 바깥으로 더 가는 거리, 낮은 땅도 올릴지]` |
| `lay` | 정사각형 밖 땅을 낮추는 고리 `[고리, 바다에서 잰 높이, 바깥으로 이어지는 거리]`. 고리 안에는 자동으로 채우는 먼 집을 놓지 않는다. 땅은 두고 먼 집만 빼려면 높이에 99 를 적는다 |
| `openwater` | 정사각형 밖에서 물로 칠할 고리. 가는 방파제는 10 m 토지 분류에서 풀밭으로 잡혀 바다에 연두색 얼룩이 생긴다 |
| `town` `empty` `suburbs` `towers` | 빈 시가지를 채우는 집의 크기, 채우지 않을 고리, 상세 구역 밖 건물의 수(`[수, 간격 비율]` 로 적으면 더 빽빽하게 세운다. 산 위처럼 시가지를 내려다보는 곳에 쓴다), `towers` 가 `false` 면 그 건물에 고층을 넣지 않고 숫자면 구역 가장자리에서 그 거리(m) 안에만 넣지 않는다 |
| `trails` `dykes` `stones` | 난간이 있는 산책로 데크, 길가의 낮은 돌담, 물가에 흩어진 바위 |
| `turf` | 건물 없는 빈 땅을 모래흙 대신 풀밭으로 둔다 |
| `pondtone` | 연못과 강, 파낸 물길의 물 색. 기본 올리브색에 곱하는 빨강, 초록, 파랑 배율 `[r, g, b]` |
| `autumn` | 가을 잎의 진하기. 안 적으면 1 이고 노랑과 빨강이 그대로 나온다. 낮출수록 탁한 갈색이 되고 초록으로 남는 나무가 는다 |
| `beds` `elders` `grove` `ferns` | 모래톱처럼 다른 재질로 까는 바닥, 줄기가 굵은 늙은 나무, 줄기가 밝은 나무, 숲 바닥의 고사리 |
| `moor` `ridges` | 억새밭 `near` `far` 와 낮은 숲 `brake`: 각각 `[외곽선 목록, 한 포기가 차지하는 넓이 m²]`. `under` 는 포기 사이의 땅: `[외곽선, 칸 크기, 땅에서 띄우는 높이, 재질(안 적으면 억새밭 흙)]`. 칸 크기는 12 를 나누는 수로 잡아야 땅의 마루가 칸 가운데로 솟지 않는다. `eye` 는 첫 화면의 위치 `[x, y]` 로, 가까운 줄부터 그려 뒤에 가린 포기를 건너뛰게 한다. `ridges` 는 둘레 산에 쓸 재질 이름(안 적으면 소나무 숲) |

좌표는 지도 중심에서 잰 미터다. 동쪽과 북쪽이 양수다.

## 구역 설정 `regions/*.json`

궁궐, 절, 마을처럼 담장이나 경내로 묶이는 곳이다. 겹치는 장소가 모두 함께 쓴다.

| 키 | 뜻 |
|---|---|
| `precinct` `zones` `around` | 구역의 범위. 지도에 있는 경계, 직접 그린 고리, `[위도, 경도, 반지름]` |
| `origin` | 이 파일의 좌표가 시작하는 위도와 경도. 없으면 여는 장소의 중심이다. 시설물을 적을 때는 꼭 적는다. `plan.py` 가 출력하는 값을 그대로 쓴다. `sites.json` 의 좌표와 다를 수 있다 |
| `style` `face` `soil` `modern` `skip` | 궁궐·절·사당·민가, 건물이 보는 쪽(도, 남쪽이 -90), 흙마당인지, 현대 건물, 뺄 것. `skip` 에는 건물 이름이나 지도 번호를 적는다. 길과 땅의 번호를 적으면 지도에서 그 길과 땅도 지운다 |
| `outlying` | 건물 설정에 `true` 로 적으면 가까운 모형을 만들지 않고 먼 모형만 세운다. 주제 건물 둘레의 가게와 사무 건물에 쓴다 |
| `halls` | 건물 이름이나 지도 번호마다 `bays`(정면, 측면 칸 수), `roof`(`woo` 우진각, `pal` 팔작, `mat` 맞배, `moim` 모임), `steps`(공포 단수), `two`(중층), `orn`(잡상 수), `between`(기둥 사이에도 공포를 놓는다. 숫자를 적으면 그 간격(m)), `front` `back` `side`(칸마다 D 문, N 창, W 벽, G 대문, O 열림, R 난간, S 화방벽, A 회색 띠를 두른 사고석 골목 벽, K 돌 밑단과 붉은 띠를 두른 사고석 골목 벽, B 칠하지 않은 널문, Q 디딤돌을 둔 골목 대문, J 돌벽 가운데 낸 청동 살창, T 흰 소용돌이를 그린 붉은 널창, U 네모 칸마다 삼색 소용돌이를 그린 널벽, L 돌 밑단 위에 누런 판을 세 단으로 끼운 사당 문 옆벽), `side` 를 `'LL\|OO'` 처럼 나누면 오른쪽과 왼쪽이 다르다, `jade`(`true` 면 창방과 보머리를 청록 한 색으로 칠하고 익공을 달지 않는다. 작은 사당의 문), `pung`(`false` 면 맞배지붕 옆에 풍판을 달지 않아 도리 끝과 박공널이 드러난다), `along` `across`(칸마다 잰 너비), `drop`(처마를 공포보다 낮게 내리는 깊이), `squat`(공포 높이 비율), `dae`(월대), `turn`(보는 쪽을 따로 정할 때), `wings`(ㄱ자·ㄷ자 건물을 날개마다), `also`(지붕이 겹치는 몸채), `stone_col`(돌기둥 높이), `bare`(공포 없는 민가), `wood`(`old` 면 묵은 나무색과 흰 회벽, `aged` 는 벽까지 묵은 나무색. `new` 는 대문 널까지 새 나무색, `fresh` 는 갓 지은 집의 밝은 소나무색과 흰 벽), `head`(`beam` 이면 익공 없이 보머리만 있는 민도리집), `paint`(`dan` 단청, `plain` 무단청, `red` 석간주, `stone` 기둥과 공포까지 돌로 마감한 근현대 건물), `gable`(`stone` 일 때 합각에 쓸 재질), `cr`(기둥 반지름), `foot`(그때 아랫벽 재질, 예 `fieldstone`), `wall`(`mud` 면 흙벽), `gap`(누마루 난간에서 계단 자리를 비운다. 앞에서부터 센 면과 너비), `lite`(`1` 이면 멀리서 보는 모형을 가볍게. 작은 집이 수십 채일 때), `arms`(`false` 면 익공 없이 보 머리만, 살림집), `floor` `below`(누마루와 그 아래. `P` 는 기둥만 있고 트인 아래층), `ridge`(`none` 이면 용마루 없음), `dapdo`(계단 가운데 돌). `w` `d` `nx` `ny` 를 적으면 추정하지 않고 그대로 쓴다 |
| `inner` `outer` `ranges` | 행각의 마당 쪽과 바깥쪽 모양(칸마다 D 문, P 외짝문과 벽, S 돌벽 위 흙벽, G 대문, O 열림, W 벽, V 살창). `ranges` 는 `{in: 고리, inner, outer, paint, tall}` 로 그 고리 안만 다르게 한다 |
| `corridor` | `true` 면 좁은 외곽선을 짧아도 회랑으로 그린다. `ranges` 의 `to` 는 안쪽이 바라볼 점이다 |
| `decks` | 높이가 다른 마당. `{ring, z, wall, edges, ledge}` 로 고리와 높이, 축대 모양(`ashlar` 다듬은 돌, `field` 막돌, `framed` 기둥돌 사이 막돌, `none`)을 적는다. 고리는 반시계 방향이고 `edges` 로 변마다 다르게 한다 |
| `datum` | `true` 면 `level` `pins` `works` 의 높이를 구역 원점의 땅에서 잰 값으로 읽는다. 중심이 다른 두 장소가 한 구역을 함께 쓸 때 적는다. 장소가 `hill: true` 로 실제 경사를 쓰면 `"hill"` 로 적는다. `true` 로 두면 고르게 편 땅에서 재어 모형이 떠오른다 |
| `level` `rise` | 땅을 평평하게 할 곳 `[동, 북, 반지름, 높이]`, 언덕을 더할 곳 |
| `walls` | 지도에 없는 담장. `{line, h, t, style}` 로 선, 높이, 두께, 종류. 종류는 `land.py` 의 `WALLS` 에 있다(`brick` 은 돌을 얹은 붉은 벽돌담) |
| `gutters` | 골목 가의 화강석 측구. `{line, w}` 로 적고 경계석은 선의 왼쪽에 선다. 땅의 기울기를 따라간다 |
| `rampart` `merlons` | 성벽 높이와 두께, 모양. `merlons` 를 적으면 바깥쪽 끝에 총안이 뚫린 여장을 얹는다. 이때 `rampart` 의 `parapet` 은 0 으로 둔다. `gaps`(`[x, y, 반지름]`)는 성문처럼 비울 곳 |
| `yard` | 숲이나 잔디로 잡힌 흙마당. 물가 바위 모형 뒤처럼 땅이 잔디로 덮인 곳은 `sites` 파일에 `relay` 를 `true` 로 적어야 흙마당과 어도가 다시 깔린다 |
| `works` | 다리, 굴뚝, 품계석, 월대, 계단, 석등, 탑 같은 시설물. 만드는 함수는 `works.py` 의 `MAKE` 표에 있다. 높이는 `z` 로 직접 적거나 `on`(건물 이름)과 `up` 으로 그 건물 위에 올린다. `clear` 가 `false` 면 둘레의 나무를 비우지 않는다. 산비탈을 덮는 바위처럼 넓은 것은 나무를 비울 반지름을 `keep` 으로 줄인다. `landmarks.json` 의 시설물에도 같은 값을 쓴다 |
| `edge` `isles` `lotus` `willows` | 연못. `edge` 가 `earth` 면 물가를 돌벽 대신 풀 비탈로 만든다. `pond` 는 얕은 못에만 적용하고 깊은 물길은 돌벽으로 둔다. `isles` 는 지도에 없는 섬 `{물 번호: [고리]}`, `lotus` 는 연잎(`lotus`), 수련(`lily`), 잎이 작은 수련(`nymph`)을 띄울 연못 안의 한 점(한 점이 연못 전체를 덮는다. 중심에서 멀어도 잎을 제 크기로 만들려면 `tall`, 다리 밑처럼 비울 곳은 `[x, y, "off", 반지름]`, 한 무리만 띄우려면 네 번째 값으로 반지름을 적는다), `willows` 는 늘어진 버드나무의 자리와 크기 |
| `channels` `bank` `rails` | 물길(`ring` 고리, `osm` 지도의 개울, `line` 직접 그린 개울과 너비 `w`. `ring` 에 `floor` 로 산책로 높이를 적으면 둘러볼 때 그 안으로 내려갈 수 있다. `top` 은 물 표면의 높이이고, 둘레 땅은 여기에 `depth` 를 더한 높이에 맞춘다), 연못 벽 높이, 난간 |
| `lawn` `paved` `slab` `trees` | 잔디, 박석, 어도, 직접 심는 나무(`[x, y, 종류, 크기, 밑동 높이]`. 종류는 `needleleaved` `broadleaved` `bamboo`, 밑동 높이는 모형 비탈 위에 심을 때만 적는다) |
| `woods` `rubble` | 숲으로 덮을 고리와 물길 벽을 막돌로 쌓을 고리. `woods` 가 `true` 면 구역 전체가 숲이고 마당과 길, 건물 둘레는 비운다 |
| `village` `homes` | 마을 집. `village` 는 `{max, share, thatch}` 로 집으로 볼 가장 큰 넓이, 한옥으로 바꿀 비율, 초가 비율이다. `homes` 가 `true` 면 집마다 부재까지 만든 모델을 쓴다. 칸 크기가 같은 집끼리 모델 하나를 나눠 쓰고, 길을 따라 담장과 대문, 마당 나무를 넣는다(`village.py`). `tie` 가 `true` 면 지도에 있는 담장 옆에는 겹쳐 넣지 않고, 새 담장 끝을 가까운 집이나 담장까지 잇는다(숫자를 적으면 이을 거리, 기본 11 m) `village` 의 `lite` 를 `1` 로 주면 멀리서 보는 집을 가볍게 하고, 주인공에서 멀리 떨어진 집은 더 줄인다. `walls` 로 적은 담장 둘레에는 마을 담장을 겹쳐 세우지 않는다 |
| `shut` | `true` 면 마을 담장을 끝까지 정리한다. 허공에서 끝나는 담은 같은 쪽의 집, 대문, 다른 담까지 잇고, 마주 보는 두 끝 사이에는 대문을 세우고, 닿을 곳이 없으면 마지막으로 닿은 자리까지 지운다. `tie` 와 함께 적는다 |
| `circuit` | 성벽을 한 줄로 잇는다. `lines`(지도 선 번호, `head` `tail` 로 더하는 점, `pts` 로 직접 적은 선, `walk` 성벽 위 길 너비, `bank` 안쪽 비탈 너비), `towers`(시설 모델과 성벽에 닿는 두 점), `slim` `wide`(비탈이나 길을 좁히고 넓힐 곳) |
| `swept` | 풀밭 위에 앉은 마을. 집 둘레를 적은 미터만큼 흙마당으로 두고, 나머지 풀밭은 군데군데 닳은 흙이 보이게 한다. 마을 전체를 `lawn` 에 적고 밭은 `yard` 와 `hedges` 로 넣는다 |
| `walks` | 길 번호마다 양옆 보도의 너비(미터). 담장은 보도 밖으로 물러난다 |
| `lanes` | 지도에 없는 골목 길 선 |
| `walling` | 마을 담장의 종류. `field` 막돌을 쌓은 담, `straw` 짚을 얹은 흙돌담, `rubble` 막돌을 박고 기와를 얹은 담 |
| `pins` `bench` | 땅의 높이를 정하는 점 `[동, 북, 높이]`, 물가 위로 솟은 단 `[동, 북, 반지름, 높이]` |
| `land` | 지도가 물로 표시했지만 실제로는 땅인 고리 |
| `rocks` `reef` | 연못 가장자리에 막돌을 놓을 고리, 바다 쪽 갯바위 고리 |
| `ribs` | 비탈의 흙을 잡는 콘크리트 띠. `line` 으로 선을 적는다 |
| `facade` | 지도 번호마다 현대 건물의 겉모습 `[종류, 색]`. 종류는 `apt` `office` `glass` `shop` `brick` `house` `paint`, 색은 0에서 1 사이 값이고 벽돌은 0.13, 0.27, 0.41, 0.55, 0.69 이 붉은색이다 |
| `height` | 지도 번호마다 현대 건물의 높이(미터) |

구역 파일은 `zones` 가 비어 있으면 경고 없이 통째로 무시된다. 담을 범위를 고리 하나로라도 적는다.
