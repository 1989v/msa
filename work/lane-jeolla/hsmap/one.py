import sys,os,re
src=open(sys.argv[1]).read(); sys.argv=sys.argv[1:]
src=src.replace("SITES=[{**t,**t.get('center',{})} for t in SITES]","SITES=[{**t,**t.get('center',{})} for t in SITES if t['id']=='tour-125555']"); __file__=sys.argv[0]; exec(compile(src,sys.argv[0],'exec'))
