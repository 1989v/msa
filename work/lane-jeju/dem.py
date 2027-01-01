# reads the survey data round one place and prints or returns heights: python dem.py is not run alone
import json,os,sys,numpy as np
sys.path.insert(0,os.getcwd()); import land
def place(sid):
    B=os.environ['B'] if 'B' in os.environ else os.path.expanduser('~/.cache/msa-diorama')
    s=[x for x in json.load(open('../../src/pages/place/tour3d/sites.json')) if x['id']==sid][0]
    d=json.load(open(f'../../public/dioramas/tours/{sid}.json')) if os.path.exists(f'../../public/dioramas/tours/{sid}.json') else None
    x=json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{sid}.json')))
    return s,d,x
