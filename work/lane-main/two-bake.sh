NOV=1
for p in "tour-125586 sr2" "tour-125773 ns"; do set -- ${=p}; echo "== $1"; bash ~/.cache/msa-diorama/lane-main/bake-one.sh $1 $2 2>&1 | grep -v '^+\|FAIL'; done
cd ~/IdeaProjects/msa-diorama/portal-fe/scripts/diorama; echo "== settle"; bash ~/.cache/msa-diorama/tools/rel/settle.sh 2>&1 | grep -E "round|settled|rror|FAIL"
echo "== aside"; bash ~/.cache/msa-diorama/tools/rel/aside.sh
