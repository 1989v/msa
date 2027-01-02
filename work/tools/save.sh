#!/bin/bash
# save.sh <lane|main|all> [minutes] : keep what a lane has made on GitHub, committed or not. The working tree and its index stay untouched.
# Every save is one commit on top of the last one in diorama/lane-<lane> (diorama/next for main, baked files included) and holds only the
# folders a lane writes. Nothing here reaches the main branch, so nothing is deployed. Restore: git checkout origin/<branch> -- <folder>
# The scripts that write the regions and sites lie outside the repository; they go along in the folder work/ of the same branch, home folder written as ~.
# minutes: do nothing when the last save is younger than that
export GH_TOKEN=$(gh auth token --user 1989v) GIT_TERMINAL_PROMPT=0; R=1989v/msa; B=$HOME/.cache/msa-diorama; l=$1
if [ "$l" = all ]; then r=0; for d in $B/lane-*.sh; do n=$(basename $d .sh); [ "$n" = lane-main ] || [ -d "$HOME/IdeaProjects/msa-diorama-${n#lane-}" ] || continue; "$0" ${n#lane-} $2 || r=1; done; exit $r; fi
D=$HOME/IdeaProjects/msa-diorama-$l; b=diorama/lane-$l; G=portal-fe/src/pages/place/tour3d/diorama
P=(portal-fe/scripts/diorama portal-fe/src/pages/place docs/standards docs/plans ":(exclude)$G/packs.json" ":(exclude)$G/hours.json")
[ "$l" = main ] && { D=$HOME/IdeaProjects/msa-diorama; b=diorama/next; P=(portal-fe/scripts/diorama portal-fe/src/pages/place docs/standards docs/plans portal-fe/public/dioramas/packs portal-fe/public/dioramas/tours); }
K=$B/lane-$l/save.stamp; cd $D || exit 1; [ -n "$2" ] && [ -f $K ] && [ $(( $(date +%s) - $(stat -f %m $K) )) -lt $(( $2 * 60 )) ] && exit 0
far() { gh api repos/$R/git/ref/heads/$b --jq .object.sha 2>/dev/null | grep -E '^[0-9a-f]{40}$'; }
o=$(far); if [ -z "$o" ]; then o=$(git merge-base HEAD origin/main); gh api repos/$R/git/refs -f ref=refs/heads/$b -f sha=$o >/dev/null || { echo "$l NOT saved: no branch"; exit 1; }; fi
git cat-file -e $o 2>/dev/null || git fetch -q origin $o
I=$(mktemp -u); export GIT_INDEX_FILE=$I; git read-tree $o && git add -A -- "${P[@]}"; python3 -I $B/tools/keep.py $B $l && git --work-tree=$B/lane-$l/keep add -A work; t=$(git write-tree); unset GIT_INDEX_FILE
if [ "$t" != "$(git rev-parse $o^{tree})" ]; then
  n=$(git diff --name-only $o $t | wc -l | tr -d ' ')
  c=$(printf 'save(place): %s 갈래의 디오라마 작업을 보관한다\n\n갈래의 마지막 커밋: %s\n커밋 전 파일: %s개\n' $l "$(git log -1 --format='%h %s')" "$(git status --porcelain -- "${P[@]}" | wc -l | tr -d ' ')" | git -c user.name=kgd -c user.email=1989v@naver.com commit-tree $t -p $o)
  e=$(git push -q origin $c:refs/heads/$b 2>&1); [ "$(far)" = "$c" ] || { echo "$l NOT saved: $(echo "$e" | grep -v '^$' | head -4)"; exit 1; }
  echo "$l saved ${c:0:9} in $b, $n files changed"; else echo "$l already saved ${o:0:9} in $b"; fi
touch $K
