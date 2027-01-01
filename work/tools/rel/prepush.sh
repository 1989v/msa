#!/bin/bash
# every check for the commit about to go out; prints each command's own result lines
L=~/.cache/msa-diorama/lane-main/prepush.log; cd ~/IdeaProjects/msa-diorama/portal-fe
{ echo "HEAD $(git rev-parse --short HEAD)"
npx tsc -b --noEmit; echo "tsc exit $?"
npx vitest run > $L.vitest 2>&1; echo "vitest exit $?"; grep -E "^ +(Test Files|Tests) |^ FAIL" $L.vitest
git checkout -- ../docs/specs/2026-10-12-draw-pinball/verifications/
node --test scripts/split-static-layers.test.mjs > $L.split 2>&1; echo "split-static-layers exit $?"; grep -E "^(#|ℹ) (pass|fail)" $L.split
node scripts/lint-ui-copy.mjs > $L.copy 2>&1; echo "lint-ui-copy exit $?"; tail -1 $L.copy
python3 scripts/tour3d-data/license-data.py --check > $L.lic 2>&1; echo "license-data exit $?"; tail -1 $L.lic
npm run build > $L.build 2>&1; echo "build exit $?"; tail -1 $L.build | cut -c1-160
echo "changed files: $(git status --short | wc -l | tr -d ' ')"; echo DONE; } > $L 2>&1; cat $L
