#!/bin/bash
# aside.sh : moves pack files no place asks for out of the release tree into a dated folder (nothing is deleted), then runs the pack test and the missing-file check
W=~/IdeaProjects/msa-diorama/portal-fe; O=~/.cache/msa-diorama/lane-main/unused-$(date +%m%d); mkdir -p "$O"; cd "$W" || exit 1
L=$(npx vitest run src/pages/place/tour3d/diorama/packs.test.ts 2>&1 | grep -E '^\+ +"[^ ]+",?$' | grep -oE '[A-Za-z0-9_.-]+\.(dio\.bin|avif)' | sort -u)
for f in $L; do [ -f "public/dioramas/packs/$f" ] && mv "public/dioramas/packs/$f" "$O/" && echo "aside $f"; done
npx vitest run src/pages/place/tour3d/diorama/packs.test.ts 2>&1 | grep -E "^ +Tests |^ FAIL" | head -5
node ~/.cache/msa-diorama/tools/rel/missing.mjs | tail -1 | cut -c1-300
