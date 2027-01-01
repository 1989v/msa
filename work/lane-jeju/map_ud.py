import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from cam_ud import *
A={a['osm']:np.array(a['ring']) for a in json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-127336.json')))['areas'] if 'ring' in a}
im=Image.new('RGB',(1000,800),'white'); g=ImageDraw.Draw(im); P=lambda a:[((x+350)*1.35,(-180-y)*1.9) for x,y in a]
g.polygon(P(A['way/1172133453']),fill='#b8e0a0'); [g.polygon(P(A[k]),fill='#d0c0b0') for k in('way/1171727240','way/1172133454')]; g.line(P(f),fill='red',width=2); g.line(P(q),fill='blue'); g.line(P(f+n*30),fill='orange')
for i in range(0,len(f),12): g.text(P([f[i]])[0],str(i),fill='black')
im.save(sys.argv[2])
