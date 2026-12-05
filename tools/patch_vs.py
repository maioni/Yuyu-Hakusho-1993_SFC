#!/usr/bin/env python3
"""Kanji 'tai' (vs) vermelho da tela de inicio da luta (6 sprites 16x16 em 3x2, bloco LZ 0x7E79E, VRAM 0x6C00) -> 'VS' vermelho com contorno branco.
indices: 0 transparente, 4 contorno, 6 vermelho.  uso: patch_vs.py <rom.sfc>"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
from PIL import Image,ImageDraw,ImageFont
OFF=0x7e79e
TILE0=[0,2,4,6,8,10]            # tile inicial de cada sprite (3x2): dentro do bloco k = t-0x60
def mask():
    best=None
    for fs in range(40,18,-1):
        f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-BoldItalic.ttf',fs)
        im=Image.new('1',(120,64),0);d=ImageDraw.Draw(im);d.text((2,0),'VS',font=f,fill=1)
        bb=im.getbbox()
        if bb and bb[2]-bb[0]<=42 and bb[3]-bb[1]<=26:
            return im.crop(bb)
    raise SystemExit('VS nao coube')
def main():
    rom=bytearray(open(sys.argv[1],'rb').read())
    d=bytearray(lzp.dec(bytes(rom[OFF:])));osz=lzp.size(bytes(rom[OFF:]))
    m=mask();w,h=m.size
    ox=(48-w)//2;oy=(32-h)//2
    ink={(ox+x,oy+y) for y in range(h) for x in range(w) if m.getpixel((x,y))}
    # engrossa 1 px para o traco ficar com a cara do original
    fat=set(ink)
    for (x,y) in ink:
        for dx,dy in((1,0),(0,1)):fat.add((x+dx,y+dy))
    out=set()
    for (x,y) in fat:
        for dy in range(-2,3):
            for dx in range(-2,3):
                if dx*dx+dy*dy<=4:out.add((x+dx,y+dy))
    def setpx(t,x,y,v):
        for pl in range(4):
            o=t*32+y*2+(pl//2)*16+(pl%2)
            if (v>>pl)&1:d[o]|=1<<(7-x)
            else:d[o]&=~(1<<(7-x))&255
    for si,t0 in enumerate(TILE0):
        sx=(si%3)*16;sy=(si//3)*16
        for dy in range(2):
            for dx in range(2):
                t=t0+dx+dy*16
                for y in range(8):
                    for x in range(8):
                        P=(sx+dx*8+x,sy+dy*8+y)
                        v=6 if P in fat else (2 if P in out else 0)
                        setpx(t,x,y,v)
    e=lzp.enc(bytes(d));print('vs',len(e),'/',osz)
    if len(e)>osz:raise SystemExit('bloco VS maior que o original')
    rom[OFF:OFF+osz]=lzp.pad(e,osz)
    open(sys.argv[1],'wb').write(rom)
main()
