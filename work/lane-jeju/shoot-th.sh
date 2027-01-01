#!/bin/bash
# usage: bash shoot-th.sh <out folder>   photographs Taehwa from every camera listed in th_jobs.txt, one per line
. ~/.cache/msa-diorama/lane-jeju.sh
jobs=()
while IFS= read -r line; do [ -n "$line" ] && jobs+=("$line"); done < "$S/th_jobs.txt"
bash "$T/shoot-free.sh" "$S/$1" tour-128202 home=home "${jobs[@]}" > "$S/$1.log" 2>&1
date +%T >> "$S/$1.log"
