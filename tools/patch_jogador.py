#!/usr/bin/env python3
"""ptBR: etiquetas '1P'/'2P' (selecao de personagens, tela de luta) viram '1J'/'2J' (Jogador).
Sao sprites 16x16 no bloco LZ 0x78000 (tiles 0-3 / 4-7, linhas 0-1): troca o 'P' por um 'J' no mesmo estilo (corpo 8, contorno 1).
uso: patch_jogador.py <rom.sfc> [preview.png]"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
OFF=0x78000
J=["xxxxxxxx","xxxxxxxx",".....xx.",".....xx.",".....xx.",".....xx.",".....xx.",".....xx.","xx...xx.","xx...xx.","xxxxxxx.",".xxxxx.."]   # chapeu na largura das outras letras
def run(rom):
    sz=lzp.size(rom[OFF:OFF+0x4000]);d=bytearray(lzp.dec(rom[OFF:OFF+0x4000]))
    def tp(x,y):return (y//8)*16+x//8,(y%8)*2,7-x%8
    def get(x,y):
        t,r,s=tp(x,y);b=d[t*32:t*32+32]
        return ((b[r]>>s)&1)|(((b[r+1]>>s)&1)<<1)|(((b[16+r]>>s)&1)<<2)|(((b[17+r]>>s)&1)<<3)
    def put(x,y,v):
        t,r,s=tp(x,y)
        for pl,o in enumerate((r,r+1,16+r,17+r)):
            i=t*32+o;d[i]=(d[i]&~(1<<s))|(((v>>pl)&1)<<s)
    for x0,bg in ((0,0xe),(32,0xd)):
        for y in range(1,15):
            for x in range(x0+16,x0+31):
                if get(x,y) in (1,8):put(x,y,bg)
        body={(x0+18+c,2+r) for r,row in enumerate(J) for c,ch in enumerate(row) if ch=='x'}
        for (x,y) in body:put(x,y,8)
        for (x,y) in body:
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    if (x+dx,y+dy) not in body and get(x+dx,y+dy)!=5:put(x+dx,y+dy,1)
    # COM -> CPU (tag 32x16 nos tiles 8-11/24-27 = x64..95)
    L={'C':[".xxxxxx.","xxxxxxxx","xx....xx"]+["xx......"]*6+["xx....xx","xxxxxxxx",".xxxxxx."],
       'P':["xxxxxxx.","xxxxxxxx"]+["xx....xx"]*3+["xxxxxxxx","xxxxxxx."]+["xx......"]*5,
       'U':["xx....xx"]*10+["xxxxxxxx",".xxxxxx."]}
    X0=64
    for y in range(1,15):
        for x in range(X0+1,X0+31):put(x,y,0xc)
    body=set()
    for i,ch in enumerate('CPU'):
        for r,row in enumerate(L[ch]):
            for c,v in enumerate(row):
                if v=='x':body.add((X0+2+i*10+c,2+r))
    for (x,y) in body:put(x,y,8)
    for (x,y) in body:
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                if (x+dx,y+dy) not in body:put(x+dx,y+dy,1)
    e=lzp.enc(bytes(d));assert len(e)<=sz,(len(e),sz)
    rom[OFF:OFF+sz]=lzp.pad(e,sz);return d
if __name__=='__main__':
    rom=bytearray(open(sys.argv[1],'rb').read());d=run(rom);open(sys.argv[1],'wb').write(rom)
    if len(sys.argv)>2:
        from PIL import Image
        pal=[(0,0,0)]*16
        im=Image.new('RGB',(64,16))
        for y in range(16):
            for x in range(64):
                t=(y//8)*16+x//8;b=d[t*32:t*32+32];r=(y%8)*2;s=7-x%8
                v=((b[r]>>s)&1)|(((b[r+1]>>s)&1)<<1)|(((b[16+r]>>s)&1)<<2)|(((b[17+r]>>s)&1)<<3)
                im.putpixel((x,y),(v*17,v*17,v*17))
        im.resize((512,128),Image.NEAREST).save(sys.argv[2])
