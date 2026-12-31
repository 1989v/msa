#!/usr/bin/env bash
# 같은 커밋의 ci.yml 화면 검사가 끝나기를 기다려, 통과가 아니면 실패로 끝낸다 — images.yml 이 태그를 올리기 직전에 부른다.
# 검사를 여기서 다시 돌리지 않는다. 10분이 넘고, 같은 커밋의 결과가 이미지 빌드와 나란히 나온다.
# GH_TOKEN(checks: read)과 GITHUB_REPOSITORY 가 필요하다.
set -euo pipefail

CHECK="portal-fe 타입체크 + 테스트"   # ci.yml frontend-gate 의 name
INTERVAL="${GATE_INTERVAL_SEC:-20}"
LIMIT="${GATE_LIMIT_SEC:-1500}"

# 태그를 올리는 봇 커밋에는 검사가 돌지 않는다. 그 커밋은 매니페스트만 바꾸므로 앞 커밋의 결과를 본다.
SHA=$(git rev-parse HEAD)
while [[ "$(git log -1 --format=%B "$SHA")" == *"[skip ci]"* ]]; do SHA=$(git rev-parse "$SHA^"); done

RESULT=""
for ((waited = 0; waited <= LIMIT; waited += INTERVAL)); do
  RESULT=$(gh api --method GET "repos/$GITHUB_REPOSITORY/commits/$SHA/check-runs" -f check_name="$CHECK" \
    --jq '.check_runs | sort_by(.started_at) | last | if . == null then "missing" elif .status != "completed" then .status else .conclusion end') \
    || RESULT="unreachable"
  case "$RESULT" in
    success) echo "✓ ${SHA:0:9} 화면 검사 통과"; exit 0 ;;
    missing | unreachable | queued | in_progress | waiting | pending | requested)
      echo "화면 검사 대기 (${RESULT}, ${waited}s)"; sleep "$INTERVAL" ;;
    *) break ;;
  esac
done
echo "::error::${SHA:0:9} 의 「${CHECK}」 결과가 ${RESULT} 라 배포하지 않는다. 고쳐서 푸시하면 이 커밋의 변경까지 함께 배포된다. 코드 문제가 아니면 ci 를 다시 돌려 통과시킨 뒤 이 실행을 다시 돌린다" >&2
exit 1
