#!/bin/bash
# sources only: restore tracked packs and indexes, move untracked packs aside, stage the files of Lotte World Tower
. ~/.cache/msa-diorama/lane-seoul.sh; cd ~/IdeaProjects/msa-diorama-seoul; P=portal-fe/public/dioramas/packs; mkdir -p $S/old-packs
git ls-files --others --exclude-standard $P | while read f; do mv "$f" $S/old-packs/; done
git checkout -q -- $P portal-fe/src/pages/place/tour3d/diorama/packs.json portal-fe/src/pages/place/tour3d/diorama/hours.json 2>/dev/null
git add portal-fe/scripts/diorama portal-fe/src/pages/place/tour3d/diorama; git status --short
