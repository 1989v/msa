# 서울 레인 이어받기

작업 위치: `~/IdeaProjects/msa-diorama-seoul/portal-fe/scripts/diorama` (환경은 `. ~/.cache/msa-diorama/lane-seoul.sh`)
재료와 도구: `~/.cache/msa-diorama/lane-seoul/` ($S)

## 끝난 곳
- 국립고궁박물관 tour-129811 — 커밋 `636b61263`, 저장 `edacb1bd2`. 대조 시트 `$S/after/palace-museum/same-view.jpg`
  - 남은 것: 남서·남쪽 사진의 카페 문·현수막·가로등 없음, 북·서 날개와 경사로 안쪽은 윤곽에서 추정

- 서울역사박물관 tour-130361 — 커밋 `825ecd818`, 저장 `b638952b4`. 시트 `$S/after/history-museum/same-view.jpg`, `details.jpg`
  - 다시 굽고 일곱 시점을 찍고 시트를 만드는 명령: `bash $S/hist.sh <사진 폴더 이름>`
  - 새 재료: `oxidesteel`, `umberbrick`, `trampaint` (parts.py MATS 끝)
  - 남은 것: 잔디 둘레의 유리 난간, 수로 안 계단, 단풍 관목, 이름돌 없음. 전차와 조각의 얼굴은 단순

## 하는 중
- 전쟁기념관 tour-130431

## 남은 곳 (순서대로)
- 전쟁기념관 tour-130431 (사진 16장 `$S/ref/wm/`, 출처 src.txt) → 국립중앙박물관 tour-129703 → 남산서울타워 tour-126535 → DDP tour-2470006

## 함정
- `landmarks.py` 는 다른 레인 항목의 lat/lon 도 다시 반올림한다. 커밋할 때 내 줄만 스테이지한다.
- 인스턴스만 있는 먼 모형, 가늘고 높은 모형은 landmarks.json 에 `"r"` 을 적는다.
- 땅 높이 점(`pins`)은 중심에서 6, 18, 30 … (12 m 간격 격자)에 맞춰야 정확하다.
- 사진의 세로선이 보정된 경우 pose.py 의 `level()` 로 시점을 푼다.
- landmarks.json 의 방향은 `face` 로 준다. `turn` 만 고치면 landmarks.py 가 `face` 값으로 덮는다.
- `beds` 는 땅보다 14 cm 떠 있다. 그 위에 놓는 얇은 것은 그만큼 올린다.
- `S.lib` 의 이름은 장소 전체에서 함께 쓴다. 다른 파일과 같은 이름을 쓰면 남의 모형이 나온다.
- 벽돌(KIND 17)은 VARIANT 1 이 밝은 얼룩을 크게 섞는다. 준 색 그대로면 VARIANT 2.
- 대조 사진이 10.8도보다 많이 올려다본 것이면 화면 조작 제한에 걸린다. `$S/pshots.mjs` 는 제한을 풀어 두었다.

## 전쟁기념관 자료
- 사진 `$S/ref/wm`, `wm2`(정면·회랑·연못), `wm3`(야외 전시·6·25탑·형제의 상). 출처는 각 폴더 src.txt
- 정면 치수는 `$S/wm_cam.py`(사진 o, j, i 를 함께 푼 시점), `wm_read.py`(사진의 점을 정면 좌표로). 원점은 현관 앞면 가운데, 높이 0 은 아래 마당
