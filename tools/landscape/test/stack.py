import sys
from PIL import Image
p,n=sys.argv[1],int(sys.argv[2])
ims=[Image.open(f'{p}-{i}.png') for i in range(n)]
w,h=ims[0].size
o=Image.new('RGB',(w,(h+8)*n),'red')
for i,im in enumerate(ims): o.paste(im,(0,i*(h+8)))
o.save(p+'-all.png')
