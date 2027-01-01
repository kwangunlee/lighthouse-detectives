import sys;sys.path.insert(0,'/home/claude/m')
from sdf import *;import pickle,glob
p=Pack()
for f in ['bori','huhu','kong','peli','mei','toto','mole','dalsu','crab','whale','duck']+['hat_'+h for h in 'rain crown wreath wizard pirate straw capt'.split()]:
    m=pickle.load(open(f'/home/claude/out/{f}.pkl','rb'));p.mesh(m,**m['meta'])
p.save('/home/claude/v2/chars.bin')
