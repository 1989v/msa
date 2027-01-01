import sys,re,glob,html
for f in sorted(glob.glob(sys.argv[1]+'/o/*.html')+glob.glob(sys.argv[1]+'/b/*.html')+glob.glob(sys.argv[1]+'/*.html')):
    t=open(f,errors='ignore').read(); t=re.sub(r'<(script|style)[\s\S]*?</\1>',' ',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'\s+',' ',t)
    for m in re.finditer(r'(기울|미터|\d\s?m\b|㎡|\d\s?도\s|degree|metre|meter|tall|leaning|평|層|층)',t): s=t[max(0,m.start()-70):m.end()+60]; print(f.split('/')[-1],'|',s)
