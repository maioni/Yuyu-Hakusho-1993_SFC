#!/usr/bin/env python3
"""Telas iniciais do 1993 (ptBR): 'Produced by' -> 'Produzido por', 'Presented By' -> 'Apresentando o', 'PROJECT' -> 'PROJETO'.
BG 16x16 (2bpp). Tiles A=$8F:95E5 (VRAM $0000), B=$8F:CE44 ($2000); mapas M1=$8F:EB91 ($6000), M2=$8F:EFC6 ($7000).
Uso: patch_intro.py rom.sfc [preview.png]"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from intro_lib import *
BLK={'A':(0x795e5,2574),'B':(0x7ce44,1409),'M1':(0x7eb91,413),'M2':(0x7efc6,213)}
CALLS={'A':0x4dce,'B':0x4dec}   # f4 bb bb ab ab a2 lo hi a0 vram ..
SPILL=[0x7f90a,0x677f1,0x5f539]   # areas FF livres (<2 MB, bancos baixos)
def segs(px,y0,y1,x0=0,x1=512):
    xs=[x for x in range(x0,x1) if any(px[y][x] for y in range(y0,y1+1))]
    out=[];s=xs[0];p=xs[0]
    for x in xs[1:]:
        if x>p+1:out.append((s,p));s=x
        p=x
    out.append((s,p));return out
def glyph(px,y0,y1,x0,x1):
    return [[1 if px[y][x] else 0 for x in range(x0,x1+1)] for y in range(y0,y1+1)]
class G:  # mascara com origem (linha absoluta y0)
    def __init__(s,rows,y0):s.r=[list(r) for r in rows];s.y0=y0;s.w=len(rows[0]) if rows else 0
def blank(w,y0,y1):return G([[0]*w for _ in range(y0,y1+1)],y0)
def rot180(g,ymid2):
    # espelha as linhas em torno de ymid2/2 (soma de y) e colunas
    ys=range(g.y0,g.y0+len(g.r));new={}
    for i,y in enumerate(ys):new[ymid2-y]=[g.r[i][g.w-1-x] for x in range(g.w)]
    lo=min(new);hi=max(new);return G([new[y] for y in range(lo,hi+1)],lo)
def flipv(g,ymid2):
    ys=range(g.y0,g.y0+len(g.r));new={}
    for i,y in enumerate(ys):new[ymid2-y]=list(g.r[i])
    lo=min(new);hi=max(new);return G([new[y] for y in range(lo,hi+1)],lo)
def crop_rows(g,ya,yb):
    return G([g.r[y-g.y0] for y in range(max(ya,g.y0),min(yb,g.y0+len(g.r)-1)+1)],max(ya,g.y0))
def compose(parts,gap,spaces=None):
    """parts: lista de G ou int (espaco em px). retorna lista (x relativo, G) e largura total"""
    out=[];x=0
    for p in parts:
        if isinstance(p,int):x+=p;continue
        out.append((x,p));x+=p.w+gap
    return out,x-gap
def erase(px,y0,y1,x0,x1):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):px[y][x]=0
def stamp(px,items,xstart,colour):
    """colour: funcao y->indice"""
    for xo,g in items:
        for i,row in enumerate(g.r):
            y=g.y0+i
            for x,v in enumerate(row):
                if v:px[y][xstart+xo+x]=colour(y)
def hline(g,y,x0,x1):
    for x in range(x0,x1+1):g.r[y-g.y0][x]=1
def draw_z(w,y0,y1,t):
    g=blank(w,y0,y1);h=y1-y0+1
    for y in range(y0,y0+t):hline(g,y,0,w-1)
    for y in range(y1-t+1,y1+1):hline(g,y,0,w-1)
    for y in range(y0,y1+1):
        f=(y-y0)/(h-1);xc=(w-1)-f*(w-1)      # diagonal do canto sup. direito ao inf. esquerdo
        for x in range(w):
            if abs(x-xc)<=3.0:g.r[y-g.y0][x]=1
    return g
def ellipse_ring(w,y0,y1,t):
    h=y1-y0+1;g=blank(w,y0,y1)
    for i in range(h):
        for x in range(w):
            cx=(x+.5-w/2)/(w/2);cy=(i+.5-h/2)/(h/2)
            d=cx*cx+cy*cy
            ox=(t/(w/2));oy=(t/(h/2))
            inner=((cx)/(1-ox))**2+((cy)/(1-oy))**2
            if d<=1 and inner>=1:g.r[i][x]=1
    return g
def draw_A(w,y0,y1,t,barrows):
    g=blank(w,y0,y1);h=y1-y0+1
    for i in range(h):
        f=i/(h-1);cx=w/2-.5
        half=f*(w/2-.5)
        for x in range(w):
            if abs(abs(x-cx)-half)<=t/2-0.25 or (i<2 and abs(x-cx)<=1.5):g.r[i][x]=1
    for y in barrows:hline(g,y,2,w-3)
    return g
def prof(px,y0,y1,x0,x1):
    d={}
    for y in range(y0,y1+1):
        vs=[px[y][x] for x in range(x0,x1+1) if px[y][x]]
        d[y]=max(set(vs),key=vs.count) if vs else None
    return d
def build():
    r=open(sys.argv[1],'rb').read() if len(sys.argv)>1 else None
    return r
def make_screens(r):
    dec=lambda k:lzp.dec(r[BLK[k][0]:BLK[k][0]+0x3000])
    A,B,M1,M2=dec('A'),dec('B'),dec('M1'),dec('M2')
    # ---------- tela 1: Produced by -> Produzido por ----------
    px,pal=canvas(M1,A)
    Y0,Y1=216,254
    sg=segs(px,Y0,Y1)
    names='Prodcedby'
    glyphs=[glyph(px,Y0,Y1,a,b) for a,b in sg]   # P r o d u c e d b y
    gp={n:G(g,Y0) for n,g in zip('P r o d u c e d b y'.split(),glyphs)}
    gp['d2']=gp['d']
    textpal=max(set(pal[y//16][x//16] for y in range(Y0,Y1+1) for x in range(134,383) if px[y][x]),key=lambda p:sum(1 for y in range(Y0,Y1+1) for x in range(134,383,16) if px[y][x] and pal[y//16][x//16]==p))
    colour=prof(px,Y0,Y1,134,382)
    d=gp['d']; b=gp['b']
    dstem=crop_rows(G([row[-6:] for row in d.r],Y0),224,245)
    i_g=blank(6,216,245)
    for y in range(216,222):hline(i_g,y,0,5)
    for y in range(224,246):hline(i_g,y,0,5)
    z_g=draw_z(18,224,245,4)
    p_g=flipv(b,469)
    parts=[gp['P'],gp['r'],gp['o'],gp['d'],gp['u'],z_g,i_g,gp['d'],gp['o'],12,p_g,gp['o'],gp['r']]
    items,wid=compose(parts,3)
    erase(px,Y0,Y1,128,390)
    xs=256-wid//2   # centro da tela (512/2)
    stamp(px,items,xs,lambda y:colour.get(y) or colour[max(k for k in colour if colour[k])])
    for cy in range(Y0//16,Y1//16+1):
        for cx in range(4,28):pal[cy][cx]=textpal
    N1,Mm1,s1=retile_extra(px,pal,M1,A)
    # ---------- tela 2: Presented By / PROJECT ----------
    p2,pal2=canvas(M2,B)
    sg=segs(p2,120,139)
    L=lambda a,b_:G(glyph(p2,120,139,a,b_),120)
    # P r e s e n t e d | B y
    names=['P','r','e','s','e','n','t','e','d','B','y']
    gl={}
    for n,(a,b_) in zip(names,sg):gl.setdefault(n,L(a,b_))
    ddd=gl['d']
    p_=rot180(ddd,258)          # d girado 180 graus = p
    a_=crop_rows(ddd,124,139)   # d sem a haste = a
    o_=ellipse_ring(10,124,134,2)
    A_=draw_A(13,120,134,2,[129,130])
    parts=[A_,p_,gl['r'],gl['e'],gl['s'],gl['e'],gl['n'],gl['t'],a_,gl['n'],gl['d'],o_,8,o_]
    items,wid=compose(parts,2)
    erase(p2,118,141,150,380)
    stamp(p2,items,256-wid//2,lambda y:3)
    # ordem PT: Apresentando o / PROJETO / logo  (logo desce 3 celulas, PROJETO sobe 6)
    logo=[[row[:] for row in p2[r*16:(r+1)*16]] for r in range(9,16)];lpal=[pal2[r][:] for r in range(9,16)]
    proj=[[row[:] for row in p2[r*16:(r+1)*16]] for r in range(16,18)];ppal=[pal2[r][:] for r in range(16,18)]
    for r in range(9,18):
        for y in range(r*16,r*16+16):p2[y]=[0]*512
        pal2[r]=[0]*32
    for k,r in enumerate(range(12,19)):
        for j in range(16):p2[r*16+j]=logo[k][j]
        pal2[r]=lpal[k]
    for k,r in enumerate(range(10,12)):
        for j in range(16):p2[r*16+j]=proj[k][j]
        pal2[r]=ppal[k]
    # PROJECT -> PROJETO
    Y0b,Y1b=160,180
    sgp=segs(p2,Y0b,Y1b)
    Pp=[G(glyph(p2,Y0b,Y1b,a,b_),Y0b) for a,b_ in sgp]  # P R O J E C T
    prof2=prof(p2,Y0b,Y1b,200,310)
    cols=collections_mode(p2,Y0b,Y1b,200,310)
    items2,wid2=compose([Pp[0],Pp[1],Pp[2],Pp[3],Pp[4],Pp[6],Pp[2]],3)
    erase(p2,Y0b,Y1b,200,320)
    # recolorir pelo valor original mais comum por linha
    stamp(p2,items2,256-wid2//2,lambda y:prof2.get(y) or cols)
    N2,Mm2,s2=retile_extra(p2,pal2,M2,B)
    return (N1,s1),Mm1,(N2,s2),Mm2
def collections_mode(px,y0,y1,x0,x1):
    import collections
    c=collections.Counter(px[y][x] for y in range(y0,y1+1) for x in range(x0,x1+1) if px[y][x])
    return c.most_common(1)[0][0]
def find_call(rom,off):
    import re
    lo=(off&0x7fff)|0x8000;bank=0x80|(off>>15)
    pat=bytes([0xf4,bank,bank,0xab,0xab,0xa2,lo&255,lo>>8,0xa0])
    m=[x.start() for x in re.finditer(re.escape(pat),bytes(rom))];assert len(m)==1,(hex(off),m)
    return m[0]
def patch(rom):
    (N1,s1),M1,(N2,s2),M2=make_screens(rom)
    FREE=[[0x7f90a,1782],[0x677f1,2064],[0x5f539,2759]]
    for a,n in FREE:assert set(rom[a:a+n])=={0xff},hex(a)
    def alloc(data):
        e=lzp.enc(bytes(data))
        for f in FREE:
            if len(e)<=f[1]-2:
                a=f[0];rom[a:a+len(e)]=e;f[0]+=len(e);f[1]-=len(e);return a
        raise SystemExit('sem espaco %d'%len(e))
    ref=lambda a:((a&0x7fff)|0x8000,0x80|(a>>15))
    # mapas (realocados) -> alterar a chamada de carga
    for key,data in (('M1',M1),('M2',M2)):
        c=find_call(rom,BLK[key][0]);a=alloc(data);lo,bank=ref(a)
        rom[c+1]=rom[c+2]=bank;rom[c+6]=lo&255;rom[c+7]=lo>>8
    # blocos extras (tiles novos) -> pequena rotina apos a carga do bloco B
    a1=alloc(N1);a2=alloc(N2)
    def call(a,vram):
        lo,bank=ref(a)
        return bytes([0xf4,bank,bank,0xab,0xab,0xa2,lo&255,lo>>8,0xa0,vram&255,vram>>8,0x22,0xdc,0xa5,0x80])
    stub=bytes([0x22,0xdc,0xa5,0x80])+call(a1,s1*8)+call(a2,0x2000+s2*8)+bytes([0x6b])
    sa=None
    for f in FREE:
        if len(stub)<=f[1]:
            sa=f[0];rom[sa:sa+len(stub)]=stub;f[0]+=len(stub);f[1]-=len(stub);break
    assert sa
    cb=find_call(rom,BLK['B'][0])+11
    assert rom[cb:cb+4]==bytes([0x22,0xdc,0xa5,0x80])
    lo,bank=ref(sa);rom[cb:cb+4]=bytes([0x22,lo&255,lo>>8,bank])
    return 'intro: N1 %d B, N2 %d B, stub %d B, mapas %d/%d B'%(len(N1),len(N2),len(stub),len(M1),len(M2))
if __name__=='__main__':
    rom=bytearray(open(sys.argv[1],'rb').read())
    print(patch(rom))
    open(sys.argv[1],'wb').write(rom)
