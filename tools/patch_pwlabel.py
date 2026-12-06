#!/usr/bin/env python3
"""Rotulo 'PASSWORD' da tela de senha do modo historia (BG, bloco LZ em 0xC28EF, tiles 15-23/24-33/47-51 da grade x1..10,y19..21).
Uso: patch_pwlabel.py <rom.sfc> [preview.png ref.png]   (so ptBR; texto SENHA)"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp,bigfont2 as bf
from patch_menus import layout
OFF=0xc28ef
CELLS={}
for x,t in zip(range(1,10),range(15,24)):CELLS[(x,19)]=t
for x,t in zip(range(1,11),range(24,34)):CELLS[(x,20)]=t
for x,t in zip(range(3,8),range(47,52)):CELLS[(x,21)]=t
def rd(d,t):
    b=d[t*32:t*32+32];return [[sum((((b[y*2+o]>>(7-x))&1)<<pl) for pl,o in enumerate((0,1,16,17))) for x in range(8)] for y in range(8)]
def wr(d,t,T):
    for y in range(8):
        b=[0]*4
        for x in range(8):
            for pl in range(4):b[pl]|=((T[y][x]>>pl)&1)<<(7-x)
        d[t*32+y*2],d[t*32+y*2+1],d[t*32+16+y*2],d[t*32+16+y*2+1]=b
def build(d,text):
    d=bytearray(d);G={}
    for (cx,cy),t in CELLS.items():
        T=rd(d,t)
        for y in range(8):
            for x in range(8):G[((cx-1)*8+x,(cy-19)*8+y)]=T[y][x]
    R0,R1,C0,C1=6,14,3,78
    LET={9,10,5}
    for y in range(R0,R1+1):
        cand={}
        for x in range(C0,C1+1):
            v=G.get((x,y))
            if v is not None and v not in LET:cand[v]=cand.get(v,0)+1
        bgv=max(cand,key=cand.get)
        for x in range(C0,C1+1):
            if (x,y) in G and G[(x,y)] in LET:G[(x,y)]=bgv
    bf.XSCAP=float(os.environ.get('PWXS',1.0));bf.CAPAIR=2;bf.BRUSH2=True;bf.YS=float(os.environ.get('PWYS',0.64))
    P,tw=layout(text,1,2)
    ys=[y for _,y in P];top=min(ys);ox=35-tw//2;oy=R0-top
    PS_={(ox+px,oy+py) for px,py in P}
    for (qx,qy) in PS_:
        for q in ((qx,qy+1),(qx+1,qy+1)):
            if q in G and q not in PS_:G[q]=5
    for (px,py) in P:
        q=(ox+px,oy+py)
        if q in G:G[q]=10 if py-top in (3,4) else 9
    for (cx,cy),t in CELLS.items():
        wr(d,t,[[G[((cx-1)*8+x,(cy-19)*8+y)] for x in range(8)] for y in range(8)])
    return bytes(d)
def main(rom_path,prev=None):
    rom=bytearray(open(rom_path,'rb').read())
    d=lzp.dec(bytes(rom[OFF:OFF+0x8000]));orig=lzp.size(bytes(rom[OFF:OFF+0x8000]))
    nd=build(d,'SENHA');enc=lzp.enc(nd)
    if len(enc)>orig:raise SystemExit('rotulo senha: %d > %d'%(len(enc),orig))
    rom[OFF:OFF+len(enc)]=enc;rom[OFF+len(enc):OFF+orig]=b'\xff'*(orig-len(enc))
    open(rom_path,'wb').write(rom);return orig,len(enc)
if __name__=='__main__':
    print(main(sys.argv[1]))
