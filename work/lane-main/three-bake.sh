for p in "tour-125586 sr" "tour-126020 jw" "tour-128834 jn"; do set -- ${=p}; echo "== $1"; bash ~/.cache/msa-diorama/lane-main/bake-one.sh $1 $2; done
