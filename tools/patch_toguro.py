#!/usr/bin/env python3
"""Toguro 100% (a forma transformada, de veias): pele cinza como no jogo de 1994. O Toguro normal NAO muda.
Paletas da ROM JP (enderecos impares, como estao no jogo): 0xFFCB9 (jogador 1) e 0xFFCD9 (jogador 2/espelho).
Pele: as cores do 1994 (1P cinza, 2P bege). uso: patch_toguro.py <rom>"""
import sys,struct
# mesmas cores do 1994 por posicao: 1P = cinza 56b5/39ce/2108; 2P (mesmo personagem) = bege 4ed9/31f2/150b
M1={0x2df7:0x56b5,0x1510:0x39ce,0x08ab:0x2108,0x0048:0x1084}
M2={0x2dda:0x4ed9,0x1514:0x31f2,0x088e:0x150b,0x0008:0x0886}
PALS=((0xFFCB9,M1),(0xFFCD9,M2))
r=bytearray(open(sys.argv[1],'rb').read())
for P,M in PALS:
    old=struct.unpack_from('<16H',r,P)
    for i in (3,4,5,13,14,15):
        assert old[i] in M,'paleta inesperada em %x'%P
        struct.pack_into('<H',r,P+i*2,M[old[i]])
open(sys.argv[1],'wb').write(r)
