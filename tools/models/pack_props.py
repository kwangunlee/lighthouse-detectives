import sys;sys.path.insert(0,'/home/claude/m')
from sdf import *;import pickle
p=Pack();t=0
for f in ['houses','lighthouse','town','nature','trees','cards','office']:
    for m in pickle.load(open(f'/home/claude/out/P_{f}.pkl','rb')).values():p.mesh(m);t+=len(m['i'])
print('tris',t);p.save('/home/claude/v2/props.bin')
