#!/usr/bin/env python3
"""ptBR: etiquetas '1P'/'2P' (selecao de personagens, tela de luta) viram '1J'/'2J' (Jogador).
Sao sprites 16x16 no bloco LZ 0x78000 (tiles 0-3 / 4-7, linhas 0-1): troca o 'P' por um 'J' no mesmo estilo (corpo 8, contorno 1).
uso: patch_jogador.py <rom.sfc> [preview.png]"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
OFF=0x78000
# J no estilo do P original (traco de 2 px, barra de 8 px de 1 linha) = mesmo J da placa do tipo de combate
J=["########.","##...##..",".....##.."]+[".....##.."]*6+["##...##..","##...##..",".######.."]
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
        body={(x0+19+c,2+r) for r,row in enumerate(J) for c,ch in enumerate(row) if ch=='#'}
        for (x,y) in body:put(x,y,8)
        for (x,y) in body:
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    if (x+dx,y+dy) not in body and get(x+dx,y+dy)!=5:put(x+dx,y+dy,1)
    # COM -> CPU no estilo do COM original: o C fica; P e U seguem o oval do O e do M (tracos finos, contorno de 1 px)
    X0=64
    C={(x,y) for y in range(1,15) for x in range(X0+1,X0+10) if get(x,y)==8}
    # P e U na grade do O original (colunas 10..18; contorno 1 px); U = O deslocado 10 colunas, sem a tampa de cima
    P={2:range(12,17),3:(11,12,16,17),4:(11,17),5:(11,17),6:(11,17),7:(10,11,17,18),8:(10,11,17,18),9:(11,12,16,17),10:range(10,17),11:(10,11),12:(10,11),13:(10,11)}
    U={2:(11,17),3:(11,17),4:(11,17),5:(11,17),6:(10,11,17,18),7:(10,11,17,18),8:(10,11,17,18),9:(10,11,17,18),10:(11,17),11:(11,17),12:(11,12,16,17),13:range(12,17)}
    U={y:tuple(c+10 for c in xs) for y,xs in U.items()}
    body=set(C)
    for rows in (P,U):
        for y,xs in rows.items():
            for x in xs:body.add((X0+x,y))
    for y in range(1,15):
        for x in range(X0+1,X0+31):put(x,y,0xc)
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
