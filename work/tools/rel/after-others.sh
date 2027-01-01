#!/bin/bash
# waits until no image build runs on main, takes a fresh storage audit and prints what free-tier.sh says for <MiB> [GiB deleted by hand]
export GH_TOKEN=$(gh auth token --user 1989v); R=1989v/msa
run() { gh run list -R $R --workflow "$1" --branch main --limit 1 --json databaseId,status,conclusion --jq '.[0]|"\(.databaseId) \(.status) \(.conclusion)"'; }
for i in $(seq 1 90); do s=$(run images.yml); case "$s" in *completed*) break;; esac; sleep 30; done; echo "images: $s"
before=$(run ocir-audit.yml | cut -d' ' -f1); gh workflow run ocir-audit.yml -R $R --ref main
for i in $(seq 1 60); do sleep 15; a=$(run ocir-audit.yml); [ "${a%% *}" != "$before" ] && case "$a" in *completed*) break;; esac; done; echo "audit: $a"
cd ~/IdeaProjects/msa-diorama/portal-fe && bash scripts/diorama/free-tier.sh "$1" $2; echo "free-tier exit $?"
