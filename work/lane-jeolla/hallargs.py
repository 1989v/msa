import sys,os,json; sys.path.insert(0,os.environ['S']); import exdat as e; print(repr(dict(blocks=e.BLOCKS,bands=e.BANDS,domes=e.DOMES,shells=e.SHELLS,street=e.STREET)))
