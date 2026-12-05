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
L1={'enUS':'© Y. Togashi/Shueisha','ptBR':'© Y. Togashi/Shueisha'}
L2={'enUS':'© Fuji TV/Studio Pierrot','ptBR':'© Fuji TV/Studio Pierrot'}
PS={'ptBR':'PRESSIONE START'}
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
def build(text,ink,bold,nrows_y,DX=0,DY=0):
    P,w=layout(text,bold)
    if bold:
        P=scale(P,1.2,1.25);P=P|{(a+1,b) for a,b in P};w=max(a for a,_ in P)+1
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
    tsz=lzp.size(bytes(rom[TIL:]));msz=lzp.size(bytes(rom[MAP:]))
    pool=list(range(0x105,0x14d))+(list(range(0x178,0x19a)) if lang in PS else [])
    seen={}
    def alloc(rows,ink):
        key=(tuple(map(tuple,rows)),ink)
        if not any(any(r) for r in rows):return 0
        if key in seen:return seen[key]
        t=pool.pop(0);settile(d,t,rows,ink);seen[key]=t;return t
    def setmap(row,col,t):
        struct.pack_into('<H',m,(row*32+col)*2,(0x800|t) if t else 0x800)
    jobs=[(19,L1[lang],1,False,1),(21,L2[lang],6,False,1)]
    if lang in PS:jobs.append((28,PS[lang],6,True,1))
    # limpa as linhas (mapa) dos textos redesenhados
    for row0,*_ in jobs:
        for rr in range(2):
            for c in range(32):setmap(row0+rr,c,0)
    for row0,text,ink,bold,yo in jobs:
        best=None
        for DX,DY in [(a,b2) for a in range(-14,15) for b2 in ((0,-1,-2) if not bold else (0,))]:
            c0,nc,tl=build(text,ink,bold,yo,DX,DY)
            n=len({tuple(map(tuple,r)) for r in tl.values() if any(any(x) for x in r)})
            if best is None or n<best[0]:best=(n,c0,nc,tl)
        _,col0,ncol,tiles=best
        print(lang,text,'cols',col0,ncol)
        for (r,c),rows in tiles.items():setmap(row0+r,col0+c,alloc(rows,ink))
    # furigana branca acima do logo (ゆうゆうはくしょ) -> YU YU HAKUSHO (fonte 3x5 de ruby), linha de tiles 3
    import json
    rf=json.load(open(os.path.join(HERE,'..','en','ruby_font3x5.json')))
    P=set();x=0
    for ch in 'YU YU HAKUSHO':
        if ch==' ':x+=3;continue
        for yy,rw in enumerate(rf[ch]):
            for xx,c in enumerate(rw):
                if c=='1':P.add((x+xx,yy))
        x+=4
    w=x-1;x0=128-w//2
    for c in range(12,20):
        setmap(2,c,0);setmap(3,c,0)
    fpool=list(range(1,12))
    for c in range(x0//8,(x0+w+7)//8):
        rows=[[0]*8 for _ in range(8)]
        for a,b in P:
            X=a+x0-c*8
            if 0<=X<8:rows[b][X]=1
        if any(any(r) for r in rows):
            t=fpool.pop(0);settile(d,t,rows,1);setmap(3,c,t)
    for t in fpool:d[t*32:t*32+32]=bytes(32)
    # tiles nao usados: limpa
    for t in pool:d[t*32:t*32+32]=bytes(32)
    for nm,off,data,osz in (('tiles',TIL,d,tsz),('mapa',MAP,m,msz)):
        e=lzp.enc(bytes(data));print(nm,len(e),'/',osz);assert len(e)<=osz
        rom[off:off+osz]=lzp.pad(e,osz)
    open(sys.argv[1],'wb').write(rom)
main()
