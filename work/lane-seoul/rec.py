"""rec KEY: writes to patch.py the edit script of my longest earlier command that holds KEY"""
import json,os,sys
f=os.path.expanduser('~/.claude/projects/-Users-gideok-kwon-IdeaProjects-msa/d150ac86-2a31-4f33-becf-7832f1e74eaa/subagents/agent-alane-seoul-af14cc4d4b289fbb.jsonl'); hit=''; K=sys.argv[1]
for l in open(f):
    if K in l and 'tool_use' in l:
        for c in json.loads(l)['message']['content']:
            if isinstance(c,dict) and c.get('type')=='tool_use' and K in c['input'].get('command','') and len(c['input']['command'])>len(hit): hit=c['input']['command']
m="python - <<'E'\n"; a=hit.index(m)+len(m); b=hit.index("\nE\n",a); src=hit[a:b]
for x in range(2,len(sys.argv),2): assert src.count(sys.argv[x])==1; src=src.replace(sys.argv[x],sys.argv[x+1])
open(os.environ['S']+'/patch.py','w').write(src); print(len(src))
