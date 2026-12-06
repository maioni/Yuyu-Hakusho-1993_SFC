#!/usr/bin/env python3
"""Caixa azul do capitao em UMA linha (CAPTAIN/CAPITAO) e simbolo ordinal PT na metade direita.
A metade direita k6 era compartilhada pelas caixas 4 e CAP; um gancho no NMI ($00:83C8 -> $FF:8000) procura na OAM
(WRAM $0A00) a sequencia de tiles das 5 caixas e troca o tile direito da caixa 4 para k1 (0x42).
Nao mexe na VRAM nem no carregador. uso: patch_cap.py <rom> <enUS|ptBR>"""
import sys
r=bytearray(open(sys.argv[1],'rb').read())
H=0x3f8000
seq=[0x40,0x42,0x44,0x42,0x46,0x48,0x4a,0x4c,0x4e,0x4c]
code=[0x08,0xC2,0x10,0xE2,0x20,0x48,0xDA,0xA2,0x00,0x00]
cks=[]
for j,t in enumerate(seq):cks+=[0xBD,(4*j+2)&255,0x0A,0xC9,t,0xD0,0]
st=[0xA9,0x42,0x9D,(4*7+2)&255,0x0A,0x80,0]
nxt=[0xE8,0xE8,0xE8,0xE8,0xE0,0x28,0x00,0xD0,0]   # procura so nas 10 primeiras entradas (custo no NMI)
done=[0xFA,0x68,0x28,0xA2,0x00,0x0A,0x8E,0x72,0x43,0x6B]
loop=len(code);nstart=len(code)+len(cks)+len(st)
for j in range(len(seq)):
    p=len(code)+j*7+6;cks[j*7+6]=nstart-(p+1);assert cks[j*7+6]<128
st[-1]=(nstart+len(nxt))-(len(code)+len(cks)+len(st))
nxt[-1]=(loop-(nstart+len(nxt)))&255
prog=bytes(code+cks+st+nxt+done)
assert not any(r[H:H+len(prog)]);r[H:H+len(prog)]=prog
o=0x3c8;assert bytes(r[o:o+6])==bytes([0xA2,0x00,0x0A,0x8E,0x72,0x43]);r[o:o+6]=bytes([0x22,0x00,0x80,0xFF,0xEA,0xEA])
open(sys.argv[1],'wb').write(r);print('gancho',len(prog))
