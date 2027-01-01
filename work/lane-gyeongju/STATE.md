# 경주·경상 갈래
- 끝남: 해운대 126081 (286a22e37, `hb/b5/compare.jpg`) · 송정 126080 (e8f8de07e, `sj/b5/compare.jpg`) · 간월재 2723688 (0620cdc65, `gw/d4/compare.jpg`) · 간절곶 128022 등대 꼭대기 (cc775e338, `gg/d5/compare.jpg`) · 엑스더스카이 2668973 해변 (그다음 커밋, `xs/c3/cmp.jpg`)
- 재질은 목록 맨 끝에만 더한다. breaker · tidestone · bayglass (id 374~376), buffcrag (377), brownrail (378)
- 사이트 설정: `pinetone` 소나무 밝기(숫자 하나 또는 [r,g,b]), `turf` 안 깎은 풀밭 밝기 (1 이 기본)
- 하던 곳: 수성못 1115613. 사진은 `ss/p/`, 목록은 `ss/commons.txt`, 모아 보기 `ss/all.jpg`. 아직 사이트 파일 없음
- 그 뒤 서문시장 132532 (Commons 사진이 2장뿐) · 사유원 2815446 (Commons 에 사진 없음)
- 함정: 지형은 12 m 격자이고 모서리 높이는 region 의 `pins` 가 정한다. 모래 밑은 pins 를 0 으로 둬야 얕은 물 판 위로 파란 삼각형이 올라오지 않는다
- 함정: 파도 띠의 lobes 는 서로 20 m 쯤 겹쳐야 한다. 맞닿기만 하면 그 자리의 거품이 사라져 띠가 끊긴다
- 함정: 간월재 base 는 1,399 KB 로 한도에 붙어 있다. 무엇을 더하려면 `gw/gw.py` 의 brake 간격부터 넓힌다
- 셰이더·색만 바꿀 때는 굽지 않고 `gw/look.sh` 처럼 사진만 다시 찍는다
