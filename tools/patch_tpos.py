#!/usr/bin/env python3
"""ptBR: na tela de ordem, o "T" (time) passa para ANTES do nome ("T Zeru"): nomes deslocados 2 colunas p/ a direita
e o T escrito nas 2 colunas da esquerda da placa. Patches no codigo (banco $8B, ~0x5BBE5 e 0x5BC09). uso: patch_tpos.py <rom> <enUS|ptBR>"""
import sys
if sys.argv[2]!='ptBR':raise SystemExit
r=bytearray(open(sys.argv[1],'rb').read())
def chk(o,b):assert r[o]==b,(hex(o),hex(r[o]),hex(b))
chk(0x5bbe5,0xa9);chk(0x5bbe6,0x08);chk(0x5bbe7,0x24);r[0x5bbe6]=0x0c   # nome esquerdo col4 -> col6
chk(0x5bbf2,0xa9);chk(0x5bbf3,0x24);chk(0x5bbf4,0x24);r[0x5bbf3]=0x28   # nome direito col18 -> col20
o=0x5bc09;chk(o,0xa9);chk(o+1,0x60);chk(o+2,0x23)
seq=[0x18,0x34,0x1a,0x36,0x58,0x74,0x5a,0x76];new=[0x08,0x24,0x0a,0x26,0x48,0x64,0x4a,0x66]
# 9d xx 00 ... com INC (1a) entre pares
p=o+3;k=0
while k<8:
    if r[p]==0x1a:p+=1;continue
    chk(p,0x9d);chk(p+1,seq[k]);r[p+1]=new[k];p+=3;k+=1
open(sys.argv[1],'wb').write(r)
