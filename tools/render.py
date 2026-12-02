import pickle
from PIL import Image,ImageDraw
A=pickle.load(open('assets.pkl','rb'))
seen={};
for a in A:
    if a[4] not in seen: seen[a[4]]=a
U=sorted(seen.values(),key=lambda a:a[4])
print(len(U),'assets unicos')
def tiles4(d,w=16):
    n=len(d)//32;h=(n+w-1)//w
    im=Image.new('P',(w*8,h*8));pal=[]
    for i in range(16):pal+=[i*17]*3
    im.putpalette(pal)
    px=im.load()
    for t in range(n):
        b=d[t*32:(t+1)*32]
        for y in range(8):
            p0,p1=b[y*2],b[y*2+1];p2,p3=b[16+y*2],b[16+y*2+1]
            for x in range(8):
                s=7-x
                v=((p0>>s)&1)|(((p1>>s)&1)<<1)|(((p2>>s)&1)<<2)|(((p3>>s)&1)<<3)
                px[(t%w)*8+x,(t//w)*8+y]=v
    return im.convert('RGB')
import os
os.makedirs('ext',exist_ok=True)
for a in U: open('ext/%06X.bin'%a[4],'wb').write(a[6])
cols=6;cw=140
rows=(len(U)+cols-1)//cols
S=Image.new('RGB',(cols*cw,rows*130),'#202030');d=ImageDraw.Draw(S)
for i,a in enumerate(U):
    im=tiles4(a[6]);im.thumbnail((cw-6,112))
    x=(i%cols)*cw;y=(i//cols)*130
    S.paste(im,(x+3,y+14));d.text((x+3,y+1),'%06X %dB'%(a[4],len(a[6])),fill='yellow')
S.save('sheet_assets.png');print(S.size)
