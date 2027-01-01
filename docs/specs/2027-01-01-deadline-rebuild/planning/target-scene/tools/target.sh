#!/bin/bash
# 목표 그림 한 벌을 만든다: target.sh 결과폴더 [추가 설정]
out=$1; q=$2; mkdir -p $out
node tools/still.mjs $out/pc-raw.png "ss=2&out=1&$q" 1920 1080 > $out/pc.log 2>&1; node tools/still.mjs $out/phone-raw.png "ss=4&out=2&$q" 844 390 > $out/phone.log 2>&1
mkdir -p assets-raw/out; cp $out/pc-raw.png $out/phone-raw.png assets-raw/out/
d=$(node -p "JSON.parse(require('fs').readFileSync('$out/pc-raw.json')).spots.door.map(Math.round).join()"); m=$(node -p "JSON.parse(require('fs').readFileSync('$out/phone-raw.json')).spots.door.map((v, i) => Math.round(v + (i ? 24 : -28))).join()")
node tools/page.mjs $out/pc.png "/hud.html?img=/out/pc-raw.png&door=$d&tower=40,96" 1920 1080 1; node tools/page.mjs $out/phone.png "/hud.html?m=phone&img=/out/phone-raw.png&door=$m&tower=14,58" 844 390 2
node -p "for (const f of ['pc','phone']) { const j=JSON.parse(require('fs').readFileSync('$out/'+f+'-raw.json')); console.log(f,'주인공',j.heroPx+'px','1/'+j.ratio,'한 장',j.ms+'ms') } ''"
