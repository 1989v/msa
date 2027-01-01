# 경주·경상 갈래
- 끝남: 해운대 tour-126081 (286a22e37, 대조판 `hb/b5/compare.jpg`) · 송정 tour-126080 (e8f8de07e, 대조판 `sj/b5/compare.jpg`)
- 재질은 목록 맨 끝에만 더한다. breaker · tidestone · bayglass (id 374~376), buffcrag (377). 그다음 brownrail (378) 은 간월재용
- 사이트 설정: `pinetone` 소나무 밝기, `turf` 안 깎은 풀밭 밝기 (1 이 기본)
- 하던 곳: 간월재 2723688 (`gw/gw.py` 에 나무 크기 섞기·pinetone .62 를 넣음, 데크 색은 palette.ts, 난간은 brownrail) · 간절곶 128022 등대 꼭대기(`cape.py` 는 고침, `gg/run.sh`) · 엑스더스카이 2668973 (`xs/around.py` 에 해운대 방식 모래·파도·소나무·팔레드시즈를 넣음) — 셋 다 굽기 전
- 그 뒤 서문시장 132532 · 수성못 1115613 · 사유원 2815446 (사진이 충분한 곳부터)
- 함정: 지형은 12 m 격자이고 모서리 높이는 region 의 `pins` 가 정한다. 물가에서 `lay`/`floors` 로 낮춰도 pins 가 덮는다. 모래 밑은 pins 를 0 으로 둬야 얕은 물 판 위로 파란 삼각형이 올라오지 않는다
- 함정: 다른 갈래와 동시에 찍으면 굽기+사진이 10분을 넘는다. 백그라운드로 돌린다
- 계획도: `REG=songjeong PRE=sj python $S/hb/top.py` (굽기 전에 띠와 바위 위치 확인)
