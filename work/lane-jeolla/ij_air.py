import osmium,math,sys
la0,lo0=37.889898,126.740186
class H(osmium.SimpleHandler):
    def node(s,n):
        if 'aerialway' in n.tags: s.p('n',n,[(n.location.lat,n.location.lon)])
    def way(s,w):
        if 'aerialway' in w.tags: s.p('w',w,[(n.lat,n.lon) for n in w.nodes if n.location.valid()])
    def p(s,k,o,P):
        Q=[(round((lo-lo0)*111320*math.cos(math.radians(la0)),1),round((la-la0)*110990,1)) for la,lo in P]
        if Q and abs(Q[0][0])<2500 and abs(Q[0][1])<2500: print(k,o.id,dict(o.tags),Q)
H().apply_file(sys.argv[1],locations=True)
