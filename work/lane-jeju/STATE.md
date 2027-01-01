# 제주·자연 갈래
- 끝난 곳: 우도 tour-127336 (4ca9b6b39, 합쳐짐)
- **미달로 접은 곳: 채석강 tour-128982. 다시 시도하지 않는다.** 소스는 커밋했고 배포에서 뺀다. 절벽의 얇은 층과 바다 쪽 굴은 사진과 맞고, 바위 바닥이 길게 늘인 띠로 보여 사진 c, b 와 다르다. 비교 시트 `cs-25/pair.jpg`
  - 배운 것: 비틀린 사각면에 `cross(dFdx,dFdy)` 평면 법선을 그대로 쓰면 삼각형 둘이 번갈아 밝아져 톱니와 벽돌 무늬가 난다. 수평 방향은 보간된 법선, 가파름만 면에서 얻는다.
- 하는 곳: 태화강 tour-128202
  1. `git merge lane/all` (충돌 예상: pack.py 의 METRIC 줄, palette.ts, surface.glsl.ts, landmarks.json)
  2. `scripts/diorama` 에서 `python $S/edit_th.py` 한 번(재질 bambooculm, bamboopole, bambooleaf 를 목록 맨 끝에 더한다)
  3. `landmarks.py` 끝에 `more('bamboogrove')`, `parts.json` 에 부분 이름, README 표 한 줄
  4. `python $S/gen_th.py` → `FORCE=1 $T/cycle.sh tour-128202 $S/th-1 home=home ...`
  - 만드는 함수는 `bamboogrove.py`. 배치 그림 `$S/plan_th.png`, 사진 `ref/th`, 시트 `ref/th-1.jpg` `ref/th-2.jpg`
- 다음: 순천만습지 tour-126730 (사진 `ref/sc`, 시트 `ref/sc-1.jpg`, 지도 `map_sc.png`)
- zsh 는 변수를 쪼개지 않는다. 사진 일감을 변수에 담으면 한 덩어리로 넘어가 실패한다.
