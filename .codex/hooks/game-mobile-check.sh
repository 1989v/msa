#!/bin/bash
# PostToolUse hook: 게임 산출물을 건드리면 모바일 배선을 즉시 되돌려 준다.
#
# 왜 훅인가: 게임은 정적 자산이라 빌드가 잡아주는 것이 없고, 규격이 문서에만 있으면
# 지켜지지 않는다 (실측 — 3부 한글 라벨 준수 4/48, rank.js 누락 4종이 몇 주 방치).
# adr-check.sh 와 같은 방식으로 **막지 않고 알린다** — 판단은 에이전트가 한다.

INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // ""')

GAMES_ROOT="portal-fe/public/games"
# 워크트리에서 고쳐도 뜨도록 루트는 고친 파일의 경로에서 얻는다
PROJECT_ROOT="${FILE_PATH%%/$GAMES_ROOT/*}"
REL_PATH="${FILE_PATH#$PROJECT_ROOT/}"

# 게임 폴더 밖이면 조용히 빠진다
case "$REL_PATH" in
  "$GAMES_ROOT"/*) ;;
  *) exit 0 ;;
esac

# lib/ · thumbs/ 는 게임이 아니라 공용 자산이다
SLUG="${REL_PATH#$GAMES_ROOT/}"
SLUG="${SLUG%%/*}"
case "$SLUG" in
  lib|thumbs|"") exit 0 ;;
esac

GAME_DIR="$PROJECT_ROOT/$GAMES_ROOT/$SLUG"
[ -f "$GAME_DIR/index.html" ] || exit 0

LINT=$(python3 "$PROJECT_ROOT/scripts/lint-game-mobile.py" "$SLUG" 2>&1)

# jq 로 문자열을 만들어 이스케이프를 맡긴다 — 린트 출력에 따옴표·개행이 섞인다
jq -n --arg slug "$SLUG" --arg lint "$LINT" '
{
  hookSpecificOutput: {
    hookEventName: "PostToolUse",
    additionalContext: (
      "[게임 모바일 체크] \($slug) 수정 감지.\n\n" +
      "scripts/lint-game-mobile.py \($slug):\n\($lint)\n" +
      "기준은 docs/standards/game-standard.md 2절의 통과 조건 13개다. 휴대폰에서 나쁘면 실패다.\n" +
      "완성이라고 하기 전에 node scripts/check-game.mjs \($slug) 를 돌리고, 실패와 못 잼을 보고에 적는다.\n" +
      "도구가 못 재는 것은 직접 본다: 손가락만으로 한 판 완주, 직접 움직이는 대상 28px, 모든 화면의 모든 입력.\n" +
      "통합 시에는 --strict 로 돌려 경고까지 없앤다."
    )
  }
}'
