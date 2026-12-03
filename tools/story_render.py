import sys,os;sys.path.insert(0,os.path.dirname(__file__))
import story,lzp,json
from PIL import Image,ImageDraw,ImageFont
rom=open('/tmp/y93/yy93/yy93.sfc','rb').read()
FONT=lzp.dec(rom[story.KANA_FONT_OFF:])
PAGE={8:0x4f00,9:0x6900,0xa:0x8300,0xb:0x9d00}
def kana_img(b):
    g=FONT[(b-0x10)*16:(b-0x10)*16+16]
    im=Image.new('1',(8,16),1);p=im.load()
    for y in range(16):
        for x in range(8):
            if (g[y]>>(7-x))&1:p[x,y]=0
    return im
def kanji_img(wram,mode,b):
    off=PAGE[mode]+(b-0x30)*32
    g=wram[off:off+32]
    im=Image.new('1',(16,16),1);p=im.load()
    for y in range(16):
        for h in range(2):
            for x in range(8):
                if (g[h*16+y]>>(7-x))&1:p[h*8+x,y]=0
    return im
def units(toks):
    """separa em unidades de texto (G,SP,NL,MODE,GRP) e controles"""
    out=[];cur=[]
    for k in toks:
        if k[0] in('G','SP','NL','MODE','GRP'):cur.append(k)
        else:
            if cur:out.append(('T',cur));cur=[]
            out.append(('C',k[1]))
    if cur:out.append(('T',cur))
    return out
def render_unit(u,wram,S=2):
    W=0;items=[]
    for k in u:
        if k[0]=='G':
            if k[2]==0 or k[1]<0x30: im=kana_img(k[1])
            else: im=kanji_img(wram,k[2],k[1])
            items.append(im)
        elif k[0]=='SP':items.append(Image.new('1',(8,16),1))
        elif k[0]=='NL':items.append('NL')
    # monta linhas
    lines=[[]]
    for it in items:
        if it=='NL':lines.append([])
        else:lines[-1].append(it)
    w=max(sum(i.width for i in l) for l in lines) if lines else 0
    im=Image.new('1',(max(w,8),16*len(lines)),1)
    for r,l in enumerate(lines):
        x=0
        for i in l:im.paste(i,(x,r*16));x+=i.width
    return im.resize((im.width*S,im.height*S),Image.NEAREST).convert('RGB')
def render_scene(i,wram,path):
    p=story.ptrs(rom)
    s=story.BASE+p[i]-0x8000
    e=story.BASE+(p[i+1] if i+1<len(p) else p[i]+0x400)-0x8000
    toks=story.tokenize(rom[s:e]);us=units(toks)
    rows=[]
    n=0
    for k,u in enumerate(us):
        if u[0]=='T':
            im=render_unit(u[1],wram)
            rows.append((n,im));n+=1
    H=sum(r[1].height+14 for r in rows)+4
    W=max([r[1].width for r in rows]+[200])+60
    sheet=Image.new('RGB',(W,H),(255,255,255));d=ImageDraw.Draw(sheet)
    y=2
    for n,im in rows:
        d.text((2,y+4),'%d.%d'%(i,n),fill=(200,0,0))
        sheet.paste(im,(42,y));y+=im.height+14
    sheet.save(path)
    return n

def pages(i):
    """-> lista de paginas; cada pagina = lista de unidades ('T',tokens)/('C',bytes) ate 00/01 inclusive"""
    p=story.ptrs(rom)
    s=story.BASE+p[i]-0x8000
    e=story.BASE+(p[i+1] if i+1<len(p) else END57)-0x8000
    toks=story.tokenize(rom[s:e]);us=units(toks)
    out=[];cur=[]
    for u in us:
        cur.append(u)
        if u[0]=='C' and u[1][:1] in(b'\x00',b'\x01'):
            out.append(cur);cur=[]
    if cur:out.append(cur)
    return out
END57=0xccdf+0x1800
def render_pages(i,wram,prefix,maxh=1500):
    pg=pages(i);S=2;W=960
    ims=[];cur=[];h=0
    for n,page in enumerate(pg):
        segs=[]
        # linha(s) de texto: junta unidades T com separador
        x=40;rowimgs=[];lines=[[]]
        parts=[u for u in page if u[0]=='T']
        if not parts:continue
        img=Image.new('RGB',(W,16*S*12+40),(255,255,255));d=ImageDraw.Draw(img)
        d.text((2,2),'%d.%d'%(i,n),fill=(200,0,0))
        x=40;y=2
        for ui,u in enumerate(parts):
            im=render_unit(u[1],wram,S)
            if x+im.width>W-10 and x>40:
                x=40;y+=im.height+4
            if im.height>16*S:   # multilinha: cola em nova linha
                if x>40:x=40;y+=16*S+4
            img.paste(im,(x,y));x+=im.width
            d.text((x+2,y+10),'|%d'%(ui+1),fill=(0,0,200));x+=26
            if im.height>16*S:y+=im.height-16*S;x=40;y+=16*S+4
        ctr=[u[1].hex() for u in page if u[0]=='C']
        d.text((40,y+16*S+2),' '.join(ctr),fill=(120,120,120))
        img=img.crop((0,0,W,y+16*S+16))
        ims.append((n,img))
    sheets=[];cur=[];h=0
    for n,im in ims:
        if h+im.height>maxh and cur:
            sheets.append(cur);cur=[];h=0
        cur.append(im);h+=im.height
    if cur:sheets.append(cur)
    paths=[]
    for k,s in enumerate(sheets):
        H=sum(x.height for x in s)
        sh=Image.new('RGB',(W,H),(255,255,255));y=0
        for x in s:sh.paste(x,(0,y));y+=x.height
        pth='%s_%d_%d.png'%(prefix,i,k);sh.save(pth);paths.append(pth)
    return paths
