#!/bin/bash
# later-push.sh <lane> <folder> : puts lane-<lane>/<folder>/source on the remote branch diorama/lane-<lane> as work/lane-<lane>/<folder>/source.
# The working tree and its index stay untouched, and nothing reaches main.
l=$1; d=$2; B=$HOME/.cache/msa-diorama; b=diorama/lane-$l; cd $HOME/IdeaProjects/msa || exit 1
git fetch -q origin refs/heads/$b && o=$(git rev-parse FETCH_HEAD) || exit 1
I=$(mktemp -u); export GIT_INDEX_FILE=$I; git read-tree $o
cd $B/lane-$l/$d/source && find . -type f | sed 's|^\./||' | while read -r f; do h=$(git --git-dir=$HOME/IdeaProjects/msa/.git hash-object -w "$f"); git --git-dir=$HOME/IdeaProjects/msa/.git update-index --add --cacheinfo 100644,$h,work/lane-$l/$d/source/$f; done
cd $HOME/IdeaProjects/msa; t=$(git write-tree); unset GIT_INDEX_FILE
[ "$t" = "$(git rev-parse $o^{tree})" ] && { echo "$l/$d already there"; exit 0; }
c=$(printf 'save(place): %s 갈래에서 멈춘 장소의 모형 코드와 배치를 보관한다\n\n폴더: %s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\n' $l $d | GIT_AUTHOR_NAME=kgd GIT_AUTHOR_EMAIL=1989v@naver.com GIT_COMMITTER_NAME=kgd GIT_COMMITTER_EMAIL=1989v@naver.com git commit-tree $t -p $o)
git push -q origin $c:refs/heads/$b 2>&1 | grep -v '^$' | tail -4
r=$(git ls-remote origin refs/heads/$b | cut -f1); [ "$r" = "$c" ] && echo "$l/$d saved ${c:0:9} in $b" || { echo "$l/$d NOT saved"; exit 1; }
