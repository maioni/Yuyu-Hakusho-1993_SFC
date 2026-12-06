#!/usr/bin/env python3
"""Caixa azul do capitao em UMA linha (CAPTAIN/CAPITAO) usando as duas metades (k7 + k6).
A metade direita k6 era compartilhada com a caixa do 4o; um gancho no NMI (antes da DMA da OAM, $00:83C8)
troca o tile direito do 4o para o tile em branco k1 (0x42) quando a tela de ordem esta ativa.
uso: patch_cap.py <rom> <enUS|ptBR>"""
import sys
r=bytearray(open(sys.argv[1],'rb').read())
H=0x3f8000
def blk(addr,tile):return [0xAD,addr,0x0A,0xC9,tile,0xD0,0]
code=[0x08,0xC2,0x10,0xE2,0x20,0x48]
checks=[(0x2A,0x4E),(0x28,0x70),(0x29,0xB8),(0x2E,0x4C),(0x26,0x4C)]
body=[];
for a,t in checks:body+=[0xAD,a,0x0A,0xC9,t,0xD0,0]
tail=[0xA9,0x42,0x8D,0x26,0x0A]
done=[0x68,0x28,0xA2,0x00,0x0A,0x8E,0x72,0x43,0x6B]
total=len(code)+len(body)+len(tail)
# offsets das BNE: destino = inicio de 'done'
pos=len(code)
for k in range(len(checks)):
    bpos=pos+k*7+6
    body[k*7+6]=(len(code)+len(body)+len(tail))-(bpos+1)
prog=bytes(code+body+tail+done)
assert set(r[H:H+len(prog)])=={0}
r[H:H+len(prog)]=prog
o=0x3c8
assert bytes(r[o:o+6])==bytes([0xA2,0x00,0x0A,0x8E,0x72,0x43])
r[o:o+6]=bytes([0x22,0x00,0x80,0xFF,0xEA,0xEA])
open(sys.argv[1],'wb').write(r)
print('gancho',len(prog),'bytes')
