import sys,os; sys.path.insert(0,'.'); import parts,importlib.util as u
s=u.spec_from_file_location('po',sys.argv[1]); m=u.module_from_spec(s); s.loader.exec_module(m)
print('main list is a prefix:',parts.MATS[:len(m.MATS)]==m.MATS,len(m.MATS),len(parts.MATS),'dupes',len(parts.MATS)-len(set(parts.MATS)))
