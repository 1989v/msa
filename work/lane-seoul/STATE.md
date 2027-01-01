# 서울 레인 이어받기

작업 위치: `~/IdeaProjects/msa-diorama-seoul/portal-fe/scripts/diorama` (환경은 `. ~/.cache/msa-diorama/lane-seoul.sh`)
재료와 도구: `~/.cache/msa-diorama/lane-seoul/` ($S)

## 끝난 곳
- 국립고궁박물관 tour-129811 — 커밋 `636b61263`, 저장 `edacb1bd2`. 대조 시트 `$S/after/palace-museum/same-view.jpg`
  - 남은 것: 남서·남쪽 사진의 카페 문·현수막·가로등 없음, 북·서 날개와 경사로 안쪽은 윤곽에서 추정

## 하는 중
- 서울역사박물관 tour-130361 — 아직 커밋 전. 파일: steelmuseum.py, landmarks.json(history-museum-*, tram-*, geumcheongyo, games-bus, gwanghwamun-concrete 줄), landmarks.py, parts.py(MATS 끝 3종), palette.ts, sites/tour-130361.json, regions/geumcheongyo.json, README.md
  - 다시 만들기 전 사본: `$S/steelmuseum.v2.py`, `$S/landmarks.v2.json`, `$S/site130361.v2.json`
  - 사진 시점: `$S/sh_jobs2.txt` (HH 를 시각으로 바꿔 쓴다). plaza=ref/sh/n2.jpg, lawn=g2.jpg(1500×844), air=j2.jpg. ANCHOR=-20,62
  - 사진 픽셀을 땅 좌표로: `$S/sh_lay.py`
  - 새 재료: `oxidesteel`, `umberbrick`, `trampaint`

## 남은 곳 (순서대로)
- 전쟁기념관 tour-130431 (사진 16장 `$S/ref/wm/`, 출처 src.txt) → 국립중앙박물관 tour-129703 → 남산서울타워 tour-126535 → DDP tour-2470006

## 함정
- `landmarks.py` 는 다른 레인 항목의 lat/lon 도 다시 반올림한다. 커밋할 때 내 줄만 스테이지한다.
- 인스턴스만 있는 먼 모형, 가늘고 높은 모형은 landmarks.json 에 `"r"` 을 적는다.
- 땅 높이 점(`pins`)은 중심에서 6, 18, 30 … (12 m 간격 격자)에 맞춰야 정확하다.
- 사진의 세로선이 보정된 경우 pose.py 의 `level()` 로 시점을 푼다.
