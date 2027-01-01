import sys
from PIL import Image
out,w,h,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);f=sys.argv[5:]
W=Image.new('RGB',(w*cols,h*((len(f)+cols-1)//cols)))
for i,x in enumerate(f):
    W.paste(Image.open(f'/home/claude/shots/{x}.png').convert('RGB').resize((w,h)),(i%cols*w,i//cols*h))
W.save(f'/home/claude/shots/{out}.png')
