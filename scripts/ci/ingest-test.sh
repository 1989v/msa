#!/usr/bin/env bash
# 수집기 테스트를 그 수집기의 이미지 안에서 돌린다. ci.yml 과 images.yml 이 같이 부른다.
# 사용: scripts/ci/ingest-test.sh place|ranking
# place 테스트가 k8s/ 매니페스트와 place 도메인 코드도 읽으므로 레포 전체를 읽기 전용으로 붙인다.
set -euo pipefail
cd "$(dirname "$0")/../.."

DIR="${1:?수집기 이름이 필요합니다 (place|ranking)}/ingest"
IMAGE="$1-ingest-test"
docker build -q --load -t "$IMAGE" "$DIR"
docker run --rm -v "$PWD:/repo:ro" -w "/repo/$DIR" -e PYTHONDONTWRITEBYTECODE=1 --entrypoint sh "$IMAGE" \
  -c 'pip install -q --root-user-action=ignore --disable-pip-version-check pytest==8.4.2 &&
      python -m pytest tests -q -p no:cacheprovider'
