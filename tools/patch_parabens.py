#!/usr/bin/env python3
"""1993 ptBR: tela de vitória do torneio secreto, "Congratulations!!" -> "Parabéns!!". uso: patch_parabens.py <rom.sfc>
Arte em parabens.txt (. fundo, # amarelo, x rosa), enviada pelo Daniel. Mapa e tiles 2bpp em LZ, carregados em 0x6428 (mapa) e 0x6437 (tiles)."""
import os,sys
A=os.path.dirname(os.path.abspath(__file__));sys.path.append(A)
import lzp
X,Y=36,68                                  # canto da arte no mapa de 256x256 (a tela mostra a partir de y=32)
LT,LM=0x6437,0x6428                        # JSL $80A5DC de cada bloco
NOVO,FIM=0x1f9db,0x20000                   # área livre no banco $83: os blocos novos não cabem no lugar dos antigos
r=bytearray(open(sys.argv[1],'rb').read())
L=open(os.path.join(A,'parabens.txt')).read().split()
I=[[0]*256 for _ in range(256)]
for y,l in enumerate(L):
    for x,c in enumerate(l):I[Y+y][X+x]='.#x'.index(c)
T=[bytes(16)];M=bytearray()
for y in range(0,256,8):
    for x in range(0,256,8):
        b=bytearray()
        for k in range(8):
            q=I[y+k][x:x+8];b+=bytes([sum((v&1)<<7-i for i,v in enumerate(q)),sum((v>>1)<<7-i for i,v in enumerate(q))])
        if bytes(b) not in T:T.append(bytes(b))
        M+=T.index(bytes(b)).to_bytes(2,'little')
assert set(r[NOVO:FIM])<={0,255},'área ocupada'
p=NOVO
for jsl,d in ((LT,b''.join(T)),(LM,bytes(M))):
    assert r[jsl:jsl+4]==b'\x22\xdc\xa5\x80'and r[jsl-11]==0xf4 and r[jsl-6]==0xa2,r[jsl-12:jsl+4].hex()
    e=lzp.enc(d);assert p+len(e)<=FIM,(hex(p),len(e));r[p:p+len(e)]=e
    r[jsl-10]=r[jsl-9]=0x80|p>>15;r[jsl-5:jsl-3]=(0x8000|p&0x7fff).to_bytes(2,'little');p+=len(e)
r[0x7fdc:0x7fe0]=b'\xff\xff\0\0';s=sum(r)&0xffff;r[0x7fdc:0x7fe0]=(s^0xffff).to_bytes(2,'little')+s.to_bytes(2,'little')
open(sys.argv[1],'wb').write(r);print('Parabéns:',len(T),'tiles, até',hex(p))
