#!/bin/bash
# free-tier.sh [MiB this release adds] [GiB deleted by hand in the last 48 h] : what the free 10 GB holds now and after the release. Exit 1 = do not release
# images: the newest figure of the image job or the storage audit, deletions not yet released included (their stop is 8.8). Deletions made outside
# scripts/ocir-prune.py are missing from it: tagged storage falls while 'pending' stays the same, and the difference is the second argument. buckets: asked now
export SUPPRESS_LABEL_WARNING=True; add=${1:-130}; hand=${2:-0}; R=1989v/msa
for r in $(for w in images.yml ocir-audit.yml; do gh run list -R $R --workflow $w -L 12 --json databaseId,conclusion,updatedAt --jq '.[]|select(.conclusion=="success")|[.updatedAt,.databaseId]|@tsv'; done | sort -r | cut -f2); do
  log=$(gh run view $r -R $R --log 2>/dev/null); l=$(echo "$log" | grep -oE "Stored including unreleased deletions: [0-9.]+ GiB.*pending [0-9.]+" | tail -1); [ -n "$l" ] && break; done
echo "$log" | grep -oE "(Current tagged reachability|Stored including unreleased deletions): [0-9.]+ GiB.*" | tail -2 | cut -c1-150
img=$(echo "$l" | grep -oE "deletions: [0-9.]+" | grep -oE "[0-9.]+"); [ -z "$img" ] && { echo "no measured image size: stop"; exit 1; }
b=0; for n in msa-db-backup msa-market-basemap; do s=$(oci os bucket get --name $n --fields approximateSize --query 'data."approximate-size"' --raw-output 2>/dev/null); [ -z "$s" ] && { echo "cannot read bucket $n: stop"; exit 1; }; b=$((b+s)); done
busy=$(gh run list -R $R --workflow images.yml -L 5 --json status --jq '[.[]|select(.status!="completed")]|length')
python3 -I - "$img" "$b" "$add" "$busy" "$r" "$hand" <<'P'
import sys; i,b,a,busy=float(sys.argv[1])+float(sys.argv[6]),int(sys.argv[2])/2**30,float(sys.argv[3])/1024,sys.argv[4]; t=i+b
print(f'images {i:.2f} (run {sys.argv[5]}) + buckets {b:.2f} = {t:.2f} GiB; after this release {t+a:.2f} of 10, images {i+a:.2f} of 8.8; other releases running: {busy}')
ok=t+a<=9.7 and i+a<=8.7; print('free tier: OK' if ok else 'free tier: WAIT for deletions to be released'); sys.exit(not ok)
P
