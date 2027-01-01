import json,sys,subprocess,os
D=json.load(open('regions/muryeong.json')); w=next(w for w in D['works'] if w['id']==sys.argv[1]); a=w['args']; out=sys.argv[2]
subprocess.run([sys.executable,os.environ['S']+'/peek.py',out,w['make']+' '+json.dumps(a),sys.argv[3],*sys.argv[4:]],env={**os.environ,'PYTHONPATH':'.'})
