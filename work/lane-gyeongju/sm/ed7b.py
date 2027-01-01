D='../../src/pages/place/tour3d/diorama/palette.ts'
s=open('parts.py').read(); a="'autopaint']"; assert s.count(a)==1; open('parts.py','w').write(s.replace(a,"'autopaint','nightlamp','boardyellow']").replace("car paint, its colour taken from the shade of the piece","car paint and lanterns, their colours taken from the shade of the piece; yellow of sign boards"))
t=open(D).read()
for a,b in(("autopaint: 24,","autopaint: 24, nightlamp: 24, boardyellow: 24,"),("autopaint: 46,","autopaint: 46, nightlamp: 47, boardyellow: 6,"),("autopaint: [200, 200, 200],","autopaint: [200, 200, 200], nightlamp: [150, 34, 40], boardyellow: [238, 198, 34],")): assert t.count(a)==1,a; t=t.replace(a,b)
open(D,'w').write(t)
