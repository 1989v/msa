"""three-way merge word by word, for sources with very long lines: python mergew.py base ours theirs out
stops and shows the places where both sides changed the same words"""
import re,subprocess,sys,tempfile,os
B,O,TH,out=sys.argv[1:5]; NL='\u2424'
enc=lambda s:'\n'.join(t.replace('\n',NL) for t in re.findall(r'\w+|\n|[^\w]',s))+'\n'
d=tempfile.mkdtemp(); P=[]
for n,p in(('o',O),('b',B),('t',TH)): q=f'{d}/{n}'; open(q,'w').write(enc(open(p).read())); P.append(q)
r=subprocess.run(['git','merge-file','-p','--diff3',*P],capture_output=True,text=True).stdout
if '<<<<<<< ' in r:
    for m in re.finditer(r'<<<<<<< .*?\n(.*?)\|\|\|\|\|\|\| .*?\n(.*?)=======\n(.*?)>>>>>>> ',r,re.S): print('CONFLICT\n ours  ',m[1].replace('\n','')[:300],'\n base  ',m[2].replace('\n','')[:300],'\n theirs',m[3].replace('\n','')[:300])
    sys.exit(1)
open(out,'w').write(''.join(t.replace(NL,'\n') for t in r[:-1].split('\n'))); print('merged',out)
