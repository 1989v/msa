"""names in quotes inside a maker file that look like materials but are not in the list"""
import re,sys,os; sys.path.insert(0,os.getcwd())
from parts import I,MATS
for f in sys.argv[1:]:
    t=open(f).read(); w=set(re.findall(r"'([a-z]{4,})'",t)); print(f,sorted(x for x in w if x not in I))
