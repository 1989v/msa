# 충청 갈래
- 끝난 것: 장태산 tour-129438 커밋 `adfa6e7ba`. 사진과 나란히 `q/jt13/photo_vs_model.jpg`. 남은 결함: 연못 남동쪽 구석(-45,-20) 한 곳의 흙과 풀 경계, 그늘진 숲 바닥이 사진보다 어둡다
- lane/all 은 `7dd57ff59` 에서 합쳤다. 내 재질은 목록 맨 끝 350~360: greydeck skysteel ruststeel redwoodspray chipfloor clearpane polishsteel satinsteel wineglass palegranite wineframe
- 끝난 것: 만천하스카이워크 tour-2519536 커밋 `9f0321f13`. 생성기 `python $S/chung.py manch`, 모양 `aerie.py`, 카메라 `mcviews.txt`, 나란히 `q/mc10/photo_vs_model.jpg`
  - 항공 사진 `ref/new/mc1/{23,25,33}.jpg` 는 좌우가 뒤집힌 사본이다
  - 구역 파일은 `zones` 가 비면 통째로 안 읽힌다 · 강은 `floors` 로 바닥을 내리고 `still`, `river`, `river_to`, `bridged` 로 잇는다
- 끝난 것: 한빛탑 tour-125994 커밋 `17a471dc6`. 카메라 `hbviews.txt`, 나란히 `q/hc4/photo_vs_model.jpg`
- 끝난 것: 세종호수공원 tour-1946955 커밋 `4a352b5d9`. 생성기 `python $S/chung.py sejong`, 모양 `lakeside.py`, 카메라 `sjviews.txt`, 나란히 `q/sjf/photo_vs_model.jpg`
  - 수상무대섬 형태는 사진 세 장의 윤곽에 맞춰 푼 값이다: `fitpebble.py` `fit3.py`(형태와 카메라), `cast7.py`(구멍 좌표), `sjfree.txt`(푼 카메라), `sjcams.sh <out>`(그 카메라로 찍고 사진과 나란히)
  - 재질 361~368: pebbleglass pebbledark frostpanel lakedeck azurecloth bookglass innerglass umberboard (361~365 는 앞에 적은 순서)
  - 호수 물가처럼 12 m 바닥 격자보다 정확해야 하는 선은 구역의 `decks`(wall='none') 로 자르고 `lakebank` 로 잇는다
  - 사진과 시점을 맞출 때는 `FOV=화각 shoot-free.sh <out> <site> 이름=!ex,ey,ez,tx,ty,tz:1:10`. 화각은 작업 문자열이 아니라 환경 변수로만 먹는다
- 끝난 것: 국립세종수목원 tour-2675068 커밋 `6e7e14fc2`. 생성기 `python $S/chung.py arboretum`, 모양 `glasshouse.py`, 나란히 `q/na/photo_vs_model.jpg`
  - 사진 여섯 장의 카메라를 풀어 두었다: `fitna2.npz`(a~d) `vc_ce.npy`(e) `vc_h.npy`(h). `nashoot.sh <out> c d e h a:19 b:19` 가 그 자리에서 찍는다. 임의 시점은 `nafree.sh <out> 이름=ex,ey,ez,tx,ty,tz`
  - 재질은 목록 맨 끝에 hothouse hothousefar hotroof hotvent inkmetal tawnymetal parkblock guideblock
  - 메시 이름 `clearglass` 는 빛이 지나는 유리다. 굽기에서 가림막으로 치지 않고 그림자도 만들지 않는다
  - 못은 메시 이름이 `pond` 여야 비친다. 바닥재 무늬는 `vQ` 대신 `vP.xy` 를 쓴다(중심에서 128 m 를 넘으면 `vQ` 가 잘려 줄무늬가 된다)
  - 남은 결함: 밤에 유리벽이 위까지 고르게 밝다(사진은 아래쪽만 밝다), 사방 들판이 민무늬다
- 충청 갈래에 맡은 다섯 곳을 모두 마쳤다
- 나란한 시트: `python $S/pair.py out.jpg 사진=렌더 ...` (뒤집힌 사진은 `사진|m`)
- 함정: 셰이더 오류가 나도 shoot.sh 는 `ok 0` 이다. 바닥이 사라진 사진이면 셰이더부터 본다
- 합치는 쪽의 수정 요청(장소마다 한 번만 더, 끝나면 커밋 + save.sh + 시트 경로 보고). 순서대로 한다
  1. [끝 `91794309c`] 수목원 재질 번호를 lane/all 과 안 겹치게: KIND 26 의 11~14(hothouse hothousefar hotroof hotvent), KIND 17 의 10, 11(parkblock guideblock)
  2. [끝 `3ff5bdfeb`, 시트 `q/mc14/photo_vs_model.jpg`] 만천하 2519536: 물가 바위를 물 위 1/3 로 낮추고 누런 회갈색, 가로 층, 둥근 모서리, 나머지 비탈은 덤불. 꼭대기 아래 벼랑은 한 단계 어둡게. 철골은 바깥 흰 파이프만 희게, 안쪽 기둥 · 보 · 바닥 밑면은 중간 회색. 겨울 모습 한 장. README 구역 표 아래에 zones 함정 한 줄
  3. [끝, 시트 `q/hd4/photo_vs_model.jpg`. 붉은 띠 · 둥근 창 · 앞 상자는 남북 두 면에만 있다] 한빛탑 125994: 고리와 기둥 사이 틈, 밑면의 둥근 구멍 · 붉은 창살이 윤곽 밖으로 나오지 않게 · 붉은색을 탁한 자줏빛으로
  4. [끝 `6da0dff1a`, 시트 `q/jt18d/photo_vs_model.jpg`] 장태산 129438 숲 바닥: 깔개는 묻힌 것이 아니라 회색 낙엽층 `litter` 에 가려져 있었다. 낙엽층을 `barkmulch`(37/3)로 바꿈. 첫 화면 1.46배(12.3 대 8.4 ms). 배경 숲은 `even` 으로 고르게, 비탈 바닥은 `underwood`
     점에서 면 높이 재기 `depth.py`(바닥) · `depth2.py`(세부 모형까지), 나무 겹침 면적 `treecost.py <site>`, 물체별 그리는 시간 `cost.sh`
  5. [끝 `68da02654`, 시트 `q/sjk/photo_vs_model.jpg`] 세종호수공원 1946955: 도서관을 네 모서리 높이로 다시 만들고(양 끝은 아래가 밖으로 나온다) 돌 상자 · 유리 상자 · 계단 · 자갈 마당 · 입구 마당을 더함. 놀이터 · 둥근 광장 · H 잔디밭 · 격자 마당 · 흰 물가 길. 공사 현장 사무소(way/1193669953)는 뺌. 객석 앞면은 `brownsteel`
     카메라: `fitlib.py`(가까운 사진, 기둥 줄과 유리 상자가 직각으로 나오는 것은 이 카메라뿐), `fitshape.py`(호수 사진과 함께 곡선만), `fitair.py`(항공). 사진 시점 찍기는 `sjnew.sh`, 시트는 `sjsheet.py`. `fitjoint.py` 는 카메라가 틀어져 쓰지 않는다
     남은 것: 돌판 줄눈이 안 보임, 북서 입구 유리홀이 단순함, 호수 사진의 카메라가 물가에서 30픽셀 어긋남
- 타입 검사는 `npx tsc -b --noEmit` (`npx tsc --noEmit` 은 아무것도 읽지 않는다)
- 재질 새 번호는 먼저 알린다. lane/all 의 빈 번호: KIND 24 는 25, KIND 26 은 15, KIND 17 은 12 부터

## 합치는 쪽의 새 순서와 보고 규칙
- 순서: 세종수목원 2675068(아래 고칠 것) → 꽃지 126695(할미바위와 할아비바위, 꽃다리) → 광장시장 132183(먼저 lane/gyeongju 의 서문시장 모듈을 읽고 다시 쓴다) → 성수동 2930901 → 대천 127866. 그 뒤에 한밭수목원 741658, 예당호 2606199, 베어트리파크 730441
- 수목원 고칠 것: 앞 꽃밭은 낮은 초록에 붉은 꽃 띠(지금은 잎이 크고 노랑이 많다) · 방문자센터 벽은 회색 콘크리트 · 궁궐정원 못은 어두운 올리브색(장소 파일 `pondtone`) · 탁해진 `wineframe` 으로 궁궐정원을 다시 찍어 어색하면 재질을 나눈다
- 한빛탑의 엑스포다리는 `expo_bridge` 로 이미 있다(붉은 아치와 파란 아치, `q/he/br2.jpg`)
- 보고에 첫 화면 시간을 적는다: `bash $T/bench.sh $S/q/bench1 "gyeongbokgung|home=home" "<장소>|home=home" "gyeongbokgung|home=home"`. 경복궁의 1.5배를 넘으면 줄인다. 합친 뒤에는 구운 파일이 옛 것이므로 다시 굽고 잰다(`1 nodes` 로 나오면 옛 파일이다)
- 새 부분 이름은 `parts.json` 에 네 칸(한국어, 영어, 설명 둘)을 모두 적는다. 새 제작 함수와 재질 이름은 다른 갈래에 있는지 먼저 찾는다
- 물 좌표(uv)를 쓰는 재질은 `pack.py` 의 `METRIC` 에 이름이 있어야 한다. 없으면 통째로 안 그려진다
- 세종호수공원 · 수목원의 첫 화면 시간은 아직 못 쟀다
  6. [끝 `fa88113a6`, 시트 `q/nf/photo_vs_model.jpg`] 세종수목원 2675068: 궁궐정원(문, 쪽문, 정자, 기운 소나무, 올리브색 못), 여름 꽃밭, 방문자센터 벽. 첫 화면 10 ms 대 경복궁 8.5 ms
     궁궐정원 사진 카메라 `W=1800 H=1012 FOV=28.18 shoot-free.sh <out> tour-2675068 "pal=!-176.83,-255.46,7.24,-137.49,-251.40,1.26:0:11"`, 꽃밭 배치는 `bedplan.py`, 문 치수는 `gatefit.py`
     느릴 때는 `lodcount.py <site> <region>` 으로 먼 모형의 삼각형 수를 본다. 담(`works.mudwall`)과 주차장은 먼 모형이 따로 없어 그대로 그려졌다
     구역 정사각형을 넘는 작업물은 `beyond` 가 없으면 말없이 빠진다
     `olivewater` 는 `siltwater` 와 같은 번호(25/2)를 일부러 쓴다. variants.py 에 CLASH 한 줄이 나온다
     남은 것: 궁궐정원 방향이 사진과 2.5도쯤 어긋남, 꽃밭의 키 큰 활엽수 모양, 밤 유리벽이 위까지 밝음
  7. [끝 `d9d7ddc4f`, 합침 `42e3a2ea2`, 시트 `q/kj18/photo_vs_model.jpg`] 꽃지 126695: 할미바위(작은 바위) · 할아비바위(바다 쪽 큰 바위) · 갯바위 지층 · 조개껍데기 길 · 꽃다리 · 광장 · 방포항. 모양 `seastacks.py`, 배치 `python $S/chung.py kkotji`
     한 번에 다시 굽고 사진까지: `bash $S/kjgo.sh <폴더> && bash $S/kjside.sh <폴더>`. 첫 화면 시간은 `bash $S/alt.sh <장소> [횟수]` 가 경복궁과 번갈아 재고 방해받지 않은 것만 따로 낸다
     기계가 붐비면 화면을 채우는 계산이 무거운 곳부터 느려져 배수가 부풀었다(1.85배로 보였다가 조용할 때 1.02배). 화면을 300x180 으로 줄여 재면 삼각형 탓인지 표면 계산 탓인지 갈린다. 재질별 비용은 `cost2.sh`
     `facet` 은 `agg=7` 이어야 목표 삼각형 수까지 줄어든다(3 이면 두 배로 남는다)
     바다 장소에서 다시 쓸 것: 장소 설정 `ebb`(적은 윤곽만 바다), `silt`(흙빛 바다). `lay` 의 섞는 폭은 0 이면 안 된다
     남은 것: 바위가 사진보다 밝음, 땅 위에서 본 지층이 사진보다 성김, 뒤편 언덕 비탈의 푸르스름한 자국, 광장 밑 모래 쐐기 몇 곳, 오른쪽 옹벽 뒤 흙 비탈
  8. [완료, 확인 대기] 광장시장 132183: 커밋 `e35449066`. 모듈 `gwangjang.py`, 배치 `chung.py` 의 `gwangjang()`, 비교 사진 12장 `bash $S/gm.sh <폴더>`, 나란히 놓은 시트 `q/gm9/photo_vs_model.jpg` · `photo_vs_model2.jpg`. 첫 화면 3.9 ms(경복궁 8.3). 파일 바탕 460 + 땅 175 + 세부 1,314 KB. 추정: 새벽다리 모양(위성만), 안쪽 건물의 높이와 벽 색, 남1문 폭. 남은 것: 사람 없음, 진열 상품 모양이 단순함. 사진은 `ref/gm/c`, `ref/gm/m`, 위성 `ref/gm/sat18.jpg`
     꼭 있어야 할 것: 서문(창경궁로 모퉁이, 살구색과 붉은색 줄무늬 벽, 검은 살 간판, 약 -135,8) · 동문(검은 둥근 아치, 약 188,36) · 남1문(흰 아치 둘이 엇갈림, 청계천로, 약 155,-38, 사진 m/77 m/78) · 초록 철골 아케이드(비스듬한 길 62,70 → 157,-40, 동쪽 길 105,35 → 188,38) · 먹거리 좌판 · 만국기 · 둥근 유리 지붕 마당(59,10) · 벽돌 본관
- 첫 화면 시간(조용할 때): 세종호수공원 4.8 ms, 한빛탑 5.9 ms, 경복궁 8.5 ms. 다른 갈래와 겹치면 두세 배로 나오니 번갈아 세 번 잰다
- 다음: 성수동 2930901 → 대천 127866(`silt`/`ebb` 재사용) → 한밭수목원 741658, 예당호 2606199, 베어트리파크 730441. 도료 24/38(전구), 24/39(불빛 받는 면), 17/1.4(지붕 아래 벽돌)는 광장시장이 쓴다
     광장시장 치수(사진, 위성으로 정함): 비스듬한 아케이드 축 (70.5,61.5)→(150,-40.5), 폭 8 m, 처마 6.3 m · 동쪽 아케이드 (104,20)→(182,26), 폭 7.4 m, 처마 5 m · 남1문 중심 (150.5,-44), 기둥 사이 18 m, 아치 꼭대기 7.2 m, 이름판 꼭대기 9.1 m · 서문 앞면 (-135,16.6) (-139.6,13.2) (-145.6,3.9) (-146.9,-3.2), 높이 13.2 m · 본관 벽돌 3층 11.8 m · 둥근 마당 (60,-6), 안쪽 반지름 8.9 m · 옥상 글자판 (56,14)
     모듈 `gwangjang.py`, 배치는 `chung.py` 의 `gwangjang()`. 가게 이름은 실제 상호를 쓰지 않고 파는 물건 이름만 쓴다
