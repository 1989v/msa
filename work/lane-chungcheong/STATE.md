# 충청 갈래
- 끝난 것: 장태산 tour-129438 커밋 `adfa6e7ba`. 사진과 나란히 `q/jt13/photo_vs_model.jpg`. 남은 결함: 연못 남동쪽 구석(-45,-20) 한 곳의 흙과 풀 경계, 그늘진 숲 바닥이 사진보다 어둡다
- lane/all 은 `7dd57ff59` 에서 합쳤다. 내 재질은 목록 맨 끝 350~359: greydeck skysteel ruststeel redwoodspray chipfloor clearpane polishsteel satinsteel wineglass palegranite
- 끝난 것: 만천하스카이워크 tour-2519536 커밋 `9f0321f13`. 생성기 `python $S/chung.py manch`, 모양 `aerie.py`, 카메라 `mcviews.txt`, 나란히 `q/mc10/photo_vs_model.jpg`
  - 항공 사진 `ref/new/mc1/{23,25,33}.jpg` 는 좌우가 뒤집힌 사본이다
  - 구역 파일은 `zones` 가 비면 통째로 안 읽힌다 · 강은 `floors` 로 바닥을 내리고 `still`, `river`, `river_to`, `bridged` 로 잇는다
- 하는 곳: 한빛탑 tour-125994. 재질 polishsteel satinsteel wineglass palegranite 는 목록 끝에 더해 두었다, `expo.py` 에서 바꿔 쓰기만 하면 된다. 고리는 반짝이는 스테인리스, 원뿔은 은회색 금속판, 띠와 창틀은 더 짙은 자줏빛, 화강석 얼룩은 옅게 하고 판마다 색을 조금씩 달리. 사진 `ref/hb/c1.jpg`, `ref/hbw/z1.jpg`. 새 재질은 MATS 맨 끝
- 그 다음: 세종호수공원 1946955, 국립세종수목원 2675068
- 나란한 시트: `python $S/pair.py out.jpg 사진=렌더 ...` (뒤집힌 사진은 `사진|m`)
- 함정: 셰이더 오류가 나도 shoot.sh 는 `ok 0` 이다. 바닥이 사라진 사진이면 셰이더부터 본다
