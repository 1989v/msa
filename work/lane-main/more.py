import re
p='landmarks.py'; s=open(p).read(); i=s.index('import hwaseong,rampart,prison'); j=s.index("if __name__=='__main__'",i); tail=s[i:j]; order=re.findall(r'MAKE\.update\((\w+)\.MAKE\)',tail)
rest=re.sub(r'import [\w,]+;?|MAKE\.update\(\w+\.MAKE\);?|\s','',tail); assert rest=='',rest
new='''def more(name,over=()):
    """take in the makers of another module; a name that is already taken stops the run, unless it is meant to be replaced (over)"""
    import importlib; made=importlib.import_module(name).MAKE; twice=(MAKE.keys()&made.keys())-set(over)
    if twice: raise SystemExit(f'two makers share a name, so one would build the other\\'s places: {sorted(twice)} in {name}.py')
    MAKE.update(made)
more('rampart',('rampart',))
'''+''.join(f"more('{m}')\n" for m in order if m!='rampart')
open(p,'w').write(s[:i]+new+s[j:])
