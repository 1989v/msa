#!/bin/bash
W=~/.cache/msa-diorama/tools/rel; python place.py $1 > $W/log/$1.log 2>&1 && echo "ok $1 $(grep -v 'near way' $W/log/$1.log | tail -1 | cut -c1-160)" || echo "FAILED $1: $(tail -1 $W/log/$1.log | cut -c1-240)"
