import json,os
def shore(k='mc-shore5'):
    import aerie; r=json.load(open('regions/mancheonha.json')); w=next(x for x in r['works'] if x['id']==k); print(w['at'],w['z']); return aerie.ledgeshore(**w['args'])
