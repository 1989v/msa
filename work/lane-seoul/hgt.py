"""hgt.py site x,y ... : natural ground heights"""
import sys,json; sys.path.insert(0,'.'); import land
o=json.load(open(f'../../public/dioramas/tours/{sys.argv[1]}.json'))['origin']; z=land.Relief(o['lat'],o['lon'],450,[])
print(' '.join(f"{p}:{float(z.at(*map(float,p.split(',')))):.1f}" for p in sys.argv[2:]))
