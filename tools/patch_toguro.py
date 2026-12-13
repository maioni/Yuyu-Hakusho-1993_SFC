#!/usr/bin/env python3
"""Toguro 100% (so ele; o 80% usa outra paleta): pele cinza como no jogo de 1994. Entradas 3,4,5 e 12-15 (repetem a pele).
uso: patch_toguro.py <rom>"""
import sys,struct
# P1 = 0xFF400 (como o cinza do 1994); P2 (mesmo personagem) = 0xFF420, cinza um pouco mais claro para distinguir
PALS=((0xFF400,(0x531f,0x3639,0x1d52),{0x531f:0x56b5,0x3639:0x39ce,0x1d52:0x2108}),
      (0xFF420,(0x5b1f,0x3a1c,0x1d14),{0x5b1f:0x5ef7,0x3a1c:0x4210,0x1d14:0x2d6a}))
r=bytearray(open(sys.argv[1],'rb').read())
for P,chk,MAP in PALS:
    old=struct.unpack_from('<16H',r,P)
    assert old[3:6]==chk,'paleta inesperada'
    for i in (3,4,5,12,13,14,15):
        struct.pack_into('<H',r,P+i*2,MAP[old[i]])
open(sys.argv[1],'wb').write(r)
