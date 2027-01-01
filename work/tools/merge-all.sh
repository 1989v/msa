#!/bin/bash
# merge-all.sh <branch> : merge a lane into the current branch. Lists merge entry by entry; the other sources line by line, then word by word inside the lines both sides changed
T=~/.cache/msa-diorama/tools; PY=~/.cache/msa-diorama/venv/bin/python; cd "$(git rev-parse --show-toplevel)"
git -c core.attributesFile=$HOME/.cache/msa-diorama/lane-main/attributes -c merge.byname.name=byname -c "merge.byname.driver=$PY $T/merge3.py name %O %A %B" -c merge.byid.name=byid -c "merge.byid.driver=$PY $T/merge3.py id %O %A %B" merge --no-edit $1 2>&1 | grep -v "^Auto-merging\|^ create\|^ delete" | tail -${2:-8}
for f in $(git diff --name-only --diff-filter=U); do echo "######## $f"; $PY $T/mergepick.py $f && git add $f; done
