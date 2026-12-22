#!/usr/bin/env python3
"""Tela de titulo: linhas de copyright (e "PRESS START" em ptBR). Os textos sao tiles 4bpp de 1 cor
(bloco LZ 0x846BC, indice 1=branco, 6=amarelo) dispostos pelo mapa BG3 do bloco LZ 0xF7911 (linhas 19-24 e 28-29).
uso: patch_title.py <rom.sfc> <enUS|ptBR> [preview.png]"""
import sys,os,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
sys.argv_save=sys.argv
TIL=0x846bc;MAP=0xf7911
# reaproveita o desenhista de glifos do patch_headers
import importlib.util
spec=importlib.util.spec_from_file_location('ph',os.path.join(HERE,'patch_headers.py'));ph=importlib.util.module_from_spec(spec);spec.loader.exec_module(ph)
glyph=ph.glyph
L1={'enUS':'© Yoshihiro Togashi/Shueisha','ptBR':'© Yoshihiro Togashi/Shueisha'}
L2={'enUS':'© Fuji TV/Studio Pierrot','ptBR':'© Fuji TV/Studio Pierrot'}
PS={'ptBR':'PRESSIONE START'}
SUB={'enUS':'YU YU HAKUSHO - GHOST FILES','ptBR':'YU YU HAKUSHO - RELATÓRIO DO MUNDO ESPIRITUAL'}
COPY=['..ggggg..','.g.....g.','g..ggg..g','g.g.....g','g.g.....g','g.g.....g','g..ggg..g','.g.....g.','..ggggg..']
def copy_glyph():
    return {(x,y+3) for y,r in enumerate(COPY) for x,c in enumerate(r) if c=='g'},9
def layout(text,bold=False):
    P=set();x=0
    for ch in text:
        if ch==' ':x+=4 if not bold else 5;continue
        p,w=copy_glyph() if ch=='©' else glyph(ch)
        P|={(x+a,b) for a,b in p};x+=w+1
    return P,x-1
def settile(d,t,rows,ink):  # rows: 8x8 de 0/1
    b=bytearray(32)
    for y in range(8):
        for x in range(8):
            if rows[y][x]:
                for pl,o in enumerate((0,1,16,17)):
                    if (ink>>pl)&1:b[y*2+o]|=1<<(7-x)
    d[t*32:t*32+32]=b
def scale(P,sx,sy):
    W=max(a for a,_ in P)+1;H=max(b for _,b in P)+1
    return {(X,Y) for X in range(int(W*sx)+1) for Y in range(int(H*sy)+1) if (int(X/sx),int(Y/sy)) in P}
ORIG={}
def grab_orig(d,m):
    P=set()
    for r in (28,29):
        for c in range(32):
            t=struct.unpack_from('<H',m,(r*32+c)*2)[0]&0x3ff
            if not t:continue
            for y in range(8):
                for x in range(8):
                    v=sum((((d[t*32+y*2+o]>>(7-x))&1)<<pl) for pl,o in enumerate((0,1,16,17)))
                    if v:P.add((c*8+x,(r-28)*8+y))
    ORIG['P']=P
NEWG={
'I':["########","########","  ####  ","   ##   ","   ##   ","   ##   ","   ##   ","   ##   ","   ##   ","   ##   ","   ##   ","   ##   ","   ##   ","########","########"],
'O':["  #######  "," ######### ","###     ###","##       ##","##       ##","##       ##","##       ##","##       ##","##       ##","##       ##","##       ##","##       ##","###     ###"," ######### ","  #######  "],
'N':["#####    ####","######   ####"," ###     ## ##"," ###      ### "," ###  #    ## "," ###  ##   ## "," ###  ###  ## "," ###   ###  # "," ###    ###  # "[:13],"","","","","",""],
}
def glyphs_orig():
    P=ORIG['P']
    def cut(a,b):return {(x-a,y) for x,y in P if a<=x<=b}
    g={'P':cut(57,67),'R':{(x-173,y) for x,y in P if 173<=x<=187 and not (x==173 and y>=12)},'E':cut(84,94),'S':cut(98,107),'T':cut(147,158),'A':{(x-159,y) for x,y in P if 159<=x<=173 and not (x==173 and y<12)}}
    return g
def bmp(rows):return {(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c=='#'}
def fontOrig():
    g=glyphs_orig()
    I=bmp(NEWG['I'])
    O=bmp(NEWG['O'])
    N=set()
    for y in range(15):
        for x in range(13):
            stemL=1<=x<=2 and 2<=y<=12;stemR=9<=x<=10 and 2<=y<=12
            dx=3+(y-2)*0.55
            diag=dx-0.5<=x<=dx+1.9 and 2<=y<=12
            top=y<=1 and (x<=4 or x>=8);bot=y>=13 and (x<=4 or x>=7)
            if stemL or stemR or diag or top or bot:N.add((x,y))
    g['I']=I;g['O']=O;g['N']=N
    out=set();x=0
    for ch in 'PRESSIONE START':
        if ch==' ':x+=8;continue
        G=g[ch];x0=min(a for a,_ in G)
        out|={(x+a-x0,b) for a,b in G};x+=max(a for a,_ in G)-x0+1+2
    return out,x-2
def fontImg(H=14):
    from PIL import Image
    im=Image.open(os.path.join(HERE,'..','en','pressione_start_ref.png')).convert('RGB')
    px=im.load();Wi,Hi=im.size
    Y={(x,yy) for x in range(Wi) for yy in range(Hi) if px[x,yy][0]>200 and px[x,yy][1]>180 and px[x,yy][2]<110}
    x0=min(x for x,_ in Y);x1=max(x for x,_ in Y);y0=min(v for _,v in Y);y1=max(v for _,v in Y)
    w=x1-x0+1;h=y1-y0+1
    y=Image.new('L',(w,h),0)
    for (x,v) in Y:y.putpixel((x-x0,v-y0),255)
    W=round(w*H/h)
    m=y.resize((W,H),Image.BOX).point(lambda v:255 if v>100 else 0)
    P={(x,yy) for x in range(W) for yy in range(H) if m.getpixel((x,yy))}
    return P,W
def fontP(text,size=int(os.environ.get('PSZ',20)),xs=float(os.environ.get('PXS',0.85)),thick=int(os.environ.get('PTH',0))):
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf',size)
    if text=='PRESSIONE START':return fontOrig()
    P=set();x=0
    for ch in text:
        if ch==' ':x+=9;continue
        im=Image.new('L',(40,30),0);ImageDraw.Draw(im).text((2,0),ch,font=f,fill=255)
        if xs!=1:im=im.resize((int(40*xs),30),Image.LANCZOS)
        im=im.point(lambda v:255 if v>110 else 0).convert('1')
        pts={(a,b) for a in range(im.size[0]) for b in range(30) if im.getpixel((a,b))}
        x0=min(a for a,_ in pts);x1=max(a for a,_ in pts)
        P|={(x+a-x0,b) for a,b in pts};x+=x1-x0+3
    y0=min(b for _,b in P);P={(a,b-y0) for a,b in P}
    h=max(b for _,b in P)
    if thick:P|={(a+1,b) for a,b in P}   # traco mais grosso
    return P,max(a for a,_ in P)+1
def big(text):  # linhas de copyright: altura/traco proximos dos kanji do JP (13 px, traco 2 px); o © nao engrossa
    P=set();C=set();x=0;cx=0
    for ch in text:
        if ch==' ':x+=5;continue
        if ch=='©':
            cx=x;x+=14;continue
        p,w=glyph(ch);P|={(x+a,b) for a,b in p};x+=w+2
    P|={(a+1,b) for a,b in P};P=scale(P,1,1.35)
    CC=["...#####...",".##.....##.",".#.......#.","#...###...#","#..#......#","#..#......#","#..#......#","#...###...#",".#.......#.",".##.....##.","...#####..."]
    yc=(min(b for _,b in P)+max(b for _,b in P))//2   # (c) redondo 11x11 como no JP
    P|={(cx+dx,yc-5+dy) for dy,r in enumerate(CC) for dx,c in enumerate(r) if c=='#'}
    return P,max(a for a,_ in P)+1
def build(text,ink,bold,nrows_y,DX=0,DY=0):
    P,w=layout(text,bold) if bold or ink not in(1,6) else big(text)
    if bold:
        P,w=fontP(text)
        nrows_y=15-max(b for _,b in P)
    else:
        nrows_y=min(0,15-max(b for _,b in P))+DY
    x0=128-w//2+DX;col0=x0//8;sh=x0%8
    ncol=(sh+w+7)//8
    tiles={}  # (r,c)->bytes rows
    for r in range(2):
        for c in range(ncol):
            rows=[[0]*8 for _ in range(8)]
            for (a,b) in P:
                X=a+sh-c*8;Y=b+nrows_y-r*8
                if 0<=X<8 and 0<=Y<8:rows[Y][X]=1
            tiles[(r,c)]=rows
    return col0,ncol,tiles
def main():
    rom=bytearray(open(sys.argv[1],'rb').read());lang=sys.argv[2]
    d=bytearray(lzp.dec(bytes(rom[TIL:])));m=bytearray(lzp.dec(bytes(rom[MAP:])))
    grab_orig(d,m)
    tsz=lzp.size(bytes(rom[TIL:]));msz=lzp.size(bytes(rom[MAP:]))
    pool=list(range(0x105,0x14d))+(list(range(0x178,0x19a)) if lang in PS else [])
    EXT=90
    d+=bytes(32*EXT)
    pool+=list(range(len(d)//32-EXT,len(d)//32))
    def setmap_(m_,row,col,t):
        struct.pack_into('<H',m_,(row*32+col)*2,(0x800|t) if t else 0x800)
    jobs=[(19,L1[lang],1,False,1),(21,L2[lang],6,False,1)]
    if lang in PS:jobs.append((28,PS[lang],6,True,1))
    if lang in PS:
        old={struct.unpack_from('<H',m,(r_*32+c_)*2)[0]&0x3ff for r_ in (28,29) for c_ in range(32)}-{0}
        pool+=sorted(t_ for t_ in old if t_ not in pool);print('pool extra',len(old))
    for row0,*_ in jobs:
        for rr in range(2):
            for c in range(32):setmap_(m,row0+rr,c,0)
    cands=[]
    for row0,text,ink,bold,yo in jobs:
        L=[]
        for DX,DY in [(a_,b2) for a_ in {19:range(-1,2),21:range(1,4),28:range(0,1)}.get(row0,range(-14,15)) for b2 in ((0,) if ink in (1,6) else (0,-1,-2) if not bold else (0,))]:
            c0,nc,tl=build(text,ink,bold,yo,DX,DY)
            n=len({tuple(map(tuple,r)) for r in tl.values() if any(any(x) for x in r)})
            L.append((n,c0,nc,tl))
        L.sort(key=lambda z:z[0]);best=L[0][0]
        cands.append([z for z in L if z[0]<=best+1][:6])
    import itertools
    def place(choice):
        m2=bytearray(m);d2=bytearray(d);pl=list(pool);seen={}
        def alloc(rows,ink):
            key=(tuple(map(tuple,rows)),ink)
            if not any(any(r) for r in rows):return 0
            if key in seen:return seen[key]
            t=pl.pop(0);settile(d2,t,rows,ink);seen[key]=t;return t
        for (row0,text,ink,bold,yo),(n,col0,ncol,tiles) in zip(jobs,choice):
            for (r,c),rows in sorted(tiles.items()):setmap_(m2,row0+r,col0+c,alloc(rows,ink))
        return m2,d2,pl
    bestc=None
    for ch in itertools.product(*cands):
        try:m2,d2,pl=place(ch)
        except IndexError:continue
        sz=len(lzp.enc(bytes(m2)))
        if bestc is None or sz<bestc[0]:bestc=(sz,m2,d2,pl,ch)
    if bestc is None:raise SystemExit('TITLE: tiles insuficientes')
    print('mapa sem furigana',bestc[0])
    _,m,d,pool,ch=bestc
    for (row0,text,*_),(n,c0,nc,tl) in zip(jobs,ch):print(lang,text,'cols',c0,nc)
    setmap=lambda row,col,t:setmap_(m,row,col,t)
    # furigana branca acima do logo (ゆうゆうはくしょ) -> YU YU HAKUSHO (fonte 3x5 de ruby), linha de tiles 3
    import json
    rf=json.load(open(os.path.join(HERE,'..','en','ruby_font3x5.json')))
    P=set();x=0
    for ch in SUB[lang]:
        if ch==' ':x+=3;continue
        yo=2 if lang=='ptBR' else 0   # ptBR desce 2 px para caber o acento
        if ch=='Ó':P.add((x+1,0));ch='O'
        for yy,rw in enumerate(rf[ch]):
            for xx,c in enumerate(rw):
                if c=='1':P.add((x+xx,yy+yo))
        x+=4
    w=x-1;x0=128-w//2
    for c in range(0,32):
        setmap(2,c,0);setmap(3,c,0)
    fpool=list(range(1,12))
    for c in range(x0//8,(x0+w+7)//8):
        rows=[[0]*8 for _ in range(8)]
        for a,b in P:
            X=a+x0-c*8
            if 0<=X<8:rows[b][X]=1
        if any(any(r) for r in rows):
            t=fpool.pop(0) if fpool else pool.pop(0);settile(d,t,rows,1);setmap(3,c,t)
    for t in fpool:d[t*32:t*32+32]=bytes(32)
    # credito do tradutor embaixo, mesma fonte 3x5 branca do subtitulo (linha de tiles 26)
    T=('EN-US' if lang=='enUS' else 'PT-BR')+' MAIONI-2026';P=set();x=0
    for ch in T:
        if ch==' ':x+=3;continue
        for yy,rw in enumerate(rf[ch]):
            for xx,c in enumerate(rw):
                if c=='1':P.add((x+xx,yy+1))
        x+=4
    w=x-1;x0=128-w//2
    for c in range(32):setmap(26,c,0)
    for c in range(x0//8,(x0+w+7)//8):
        rows=[[0]*8 for _ in range(8)]
        for a,b in P:
            X=a+x0-c*8
            if 0<=X<8:rows[b][X]=1
        if any(any(r) for r in rows):
            t=pool.pop(0);settile(d,t,rows,1);setmap(26,c,t)
    # tiles nao usados: limpa
    for t in pool:d[t*32:t*32+32]=bytes(32)
    e=lzp.enc(bytes(d));print('tiles',len(e),'(realocado)')
    if len(rom)<0x310000+len(e):rom.extend(b'\xff'*(0x310000+len(e)-len(rom)))
    rom[0x310000:0x310000+len(e)]=e
    assert rom[0x4f4c:0x4f51]==bytes([0xa9,0x90,0xa0,0xbc,0xc6]),rom[0x4f48:0x4f54].hex()
    rom[0x4f4d]=0xe2;rom[0x4f4f]=0x00;rom[0x4f50]=0x80
    # mapa BG3 realocado para o banco $E0 (arquivo 0x300000): o limite do bloco original era 1013 B
    e=lzp.enc(bytes(m));print('mapa',len(e),'(realocado)')
    if len(rom)<0x300000+len(e):rom.extend(b'\xff'*(0x300000+len(e)-len(rom)))
    rom[0x300000:0x300000+len(e)]=e
    assert rom[0x4f3b:0x4f3f]==bytes([0xa9,0x9e,0xa0,0x11]) and rom[0x4f3f]==0xf9,rom[0x4f38:0x4f44].hex()
    rom[0x4f3c]=0xe0;rom[0x4f3e]=0x00;rom[0x4f3f]=0x80
    open(sys.argv[1],'wb').write(rom)
main()
