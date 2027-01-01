#!/bin/bash
# wait-free.sh <YYYY-MM-DD HH:MM> <MiB> [GiB deleted by hand] : wait, take a fresh storage audit and print whether the release may go
export GH_TOKEN=$(gh auth token --user 1989v); R=1989v/msa; t=$(date -j -f "%Y-%m-%d %H:%M" "$1" +%s); while [ $(date +%s) -lt $t ]; do sleep 60; done
gh workflow run ocir-audit.yml -R $R --ref main; sleep 15; r=$(gh run list -R $R --workflow ocir-audit.yml -L 1 --json databaseId --jq '.[0].databaseId')
for i in $(seq 1 90); do [ "$(gh run view $r -R $R --json status --jq .status)" = completed ] && break; sleep 10; done
cd ~/IdeaProjects/msa-diorama/portal-fe; bash scripts/diorama/free-tier.sh $2 $3 2>&1 | tail -3; date
