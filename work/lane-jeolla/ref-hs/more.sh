#!/bin/bash
# waits for the first list, then reads the deeper categories
. ~/.cache/msa-diorama/lane-jeolla.sh; cd $S/ref-hs
until [ -s list.json ] || ! pgrep -f "ref-hs/list.json" >/dev/null; do sleep 5; done
python -I $S/commons.py $S/ref-hs/deep.json "Janganmun" "Paldalmun" "Hwaseomun" "Changnyongmun" "Dongbuk gongsimdon" "Seobuk gongsimdon" "Dongbuk gangnu (Hwaseong Fortress)" "East Command Post (Hwaseong Fortress)" "West Command Post (Hwaseong Fortress)" "Seonodae (Hwaseong Fortress)" "Dongbuknodae (Hwaseong Fortress)" "Hwahongmun" "Bukdong Gun Tower (Hwaseong Fortress)" "Bukseo Gun Tower (Hwaseong Fortress)" "Dong Gun Tower (Hwaseong Fortress)" "East-1 Sentry Post (Hwaseong Fortress)" "East-North Sentry Post (Hwaseong Fortress)" "Seo Gun Tower (Hwaseong Fortress)" "Seobuk gangnu" "Seonam gangnu (Hwaseong Fortress)" > deep.log 2>&1
