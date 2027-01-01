#!/bin/bash
# quiet.sh <minutes> <lane>...   ends and names the first lane whose transcript has not grown for that many minutes
D=~/.claude/projects/-Users-gideok-kwon-IdeaProjects-msa/d150ac86-2a31-4f33-becf-7832f1e74eaa/subagents
m=$1; shift
while true; do
  for l in "$@"; do
    f=$(ls -t "$D"/agent-alane-"$l"-*.jsonl | head -1)
    s=$(( $(date +%s) - $(stat -f %m "$f") ))
    if [ "$s" -gt $((m*60)) ]; then echo "$l silent for $((s/60)) min"; exit 0; fi
  done
  sleep 30
done
