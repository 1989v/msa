#!/bin/bash
# stale.sh : files no site names, and sites to repack
P=~/IdeaProjects/msa-diorama/portal-fe; node $P/scripts/diorama/stale.mjs $P/public/dioramas/packs $P/src/pages/place/tour3d/diorama/packs.json; du -sk $P/public/dioramas/packs | awk '{printf "total %.1f MiB\n",$1/1024}'
