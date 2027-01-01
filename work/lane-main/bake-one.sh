. ~/.cache/msa-diorama/lane-main.sh
[ -n "$NOBAKE" ] || FORCE=1 DIORAMA_FORCE=1 python place.py $1 2>&1 | tail -3 | cut -c1-220
bash $T/pack.sh $1 2>&1 | tail -2
bash $T/shoot-free.sh $S/$2 $1 home=home winter=home:3 2>&1 | tail -3
cd ~/IdeaProjects/msa-diorama/portal-fe && npx vitest run src/pages/place/tour3d/diorama/packs.test.ts 2>&1 | grep -E "^ +Tests |^\+ +\"|^ FAIL" | head -12   # names without a label, packs nobody uses, sizes over the limit
