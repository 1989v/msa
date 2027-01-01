import sys,os; sys.path.append(os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from hz_tj import *
a,b=(248,26.6),(278,26.6); k=1920/1659
def r(nm,x0,y0,x1,y1): p=onl('C5',x0*k,y0*k,a,b); q=onl('C5',x1*k,y1*k,a,b); print('C5',nm,p,q)
r('small3 upper',18,932,137,970); r('ribbon',22,1092,345,1130); r('big pane',350,1092,438,1205); r('slot',147,1095,175,1190); r('lower ribbon',152,1290,335,1358); r('door',355,1282,440,1420); r('small3 lower',488,1262,556,1290); r('columns',680,1350,820,1440)
def s(nm,x0,y0,x1,y1): print('e',nm,onl('e',x0,y0,a,b),onl('e',x1,y1,a,b))
s('small3 upper',285,297,347,320); s('ribbon',277,360,530,460); s('big pane',463,402,528,458); s('lower ribbon',331,466,448,500); s('door',457,490,521,558); s('small3 lower',558,505,615,525); s('louvre box',55,150,422,290); s('left end',180,240,140,390)
