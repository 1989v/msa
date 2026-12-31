#!/usr/bin/env bash
# 무엇을 새로 구울지 비교할 시작점을 낸다 — 마지막으로 성공한 images 실행의 커밋.
# 직전 푸시와 비교하면 테스트에 막히거나 대기 중에 취소된 푸시의 변경이 다음 배포에서 빠진다.
# main 푸시에서만 쓴다. GH_TOKEN(actions: read)과 GITHUB_REPOSITORY 가 필요하다.
set -euo pipefail

LAST=$(gh api --method GET "repos/$GITHUB_REPOSITORY/actions/workflows/images.yml/runs" \
  -f branch=main -f event=push -f status=success -F per_page=1 --jq '.workflow_runs[0].head_sha // empty')
if [[ -z "$LAST" ]]; then
  echo "::error::성공한 images 실행을 찾지 못해 변경 범위를 정할 수 없다. services 를 지정해 수동 실행할 것" >&2
  exit 1
fi
if ! git merge-base --is-ancestor "$LAST" HEAD; then
  echo "::error::이 커밋보다 새 커밋(${LAST:0:9})이 이미 배포됐다. 옛 실행을 다시 돌리면 이미지가 되돌아간다 — main 에서 services 를 지정해 수동 실행할 것" >&2
  exit 1
fi
echo "$LAST"
