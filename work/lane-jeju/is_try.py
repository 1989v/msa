import ssamzigil as m,traceback
F,N,P=m.ssamzigil(strips=[((93.27,-122.33),(103.63,-130.85),4.2),((107.36,-133.96),(115.4,-141.2),4.0),((116.05,-141.48),(129.42,-153.29),4.1)])
c=lambda S:sum(sum(len(f)-2 for f in M.f) for M in S.m.values()); print(c(F),c(N),P)
