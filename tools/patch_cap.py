#!/usr/bin/env python3
"""Caixas azuis da ordem (1..4, CAP): texto centralizado nas DUAS metades.
- Bloco extra de 8 sprites (tiles 0x20..0x3f da VRAM de sprites) carregado pelo mesmo carregador da tela:
  blocos antigos passam a WRAM 7F5400/7F5800, extra em 7F5000, DMA de 0xC00 bytes para a palavra VRAM 0x3200.
- Gancho no NMI ($00:83C8 -> $FF:8000) reescreve os tiles da OAM das caixas 1..4 (entradas 2..9) para os sprites extras.
uso: patch_cap.py <rom> <enUS|ptBR>  (depois de patch_order.py, que grava o bloco extra em 0x3F9000)"""
import sys
r=bytearray(open(sys.argv[1],'rb').read())
def chk(o,bs):assert bytes(r[o:o+len(bs)])==bytes(bs),(hex(o),bytes(r[o:o+len(bs)]).hex())
# ---- carregador ($8B:ABFA)
L=0x5abfa
chk(L+5,[0xa2,0x00,0x50]);r[L+7]=0x54            # bloco 1 -> 7F5400
chk(L+22,[0xa2,0x00,0x54]);r[L+24]=0x58          # bloco 2 -> 7F5800
chk(L+30,[0x22,0x07,0xa5,0x80]);r[L+30:L+34]=bytes([0x22,0x00,0x81,0xFF])  # 2a chamada -> rotina que tambem descomprime o extra
chk(L+0x1e+0x1a,[0xa9,0x00,0x08,0x8d,0x05,0x43]) if False else None
i=bytes(r).find(bytes([0xa9,0x00,0x08,0x8d,0x05,0x43,0xa9,0x00,0x34,0x8d,0xd0,0x00]),L)
assert 0<i-L<0x60,hex(i)
r[i+2]=0x0c          # tamanho 0x0800 -> 0x0C00
r[i+8]=0x32          # VRAM 0x3400 -> 0x3200
# ---- rotina da 2a chamada em $FF:8100: descomprime o bloco 2 (original) e depois o extra para 7F5000
EXO=0x3f9000;bank=0x80|(EXO>>15);addr=(EXO&0x7fff)|0x8000
rt=[0x22,0x07,0xA5,0x80, 0xA9,bank, 0xA0,addr&255,addr>>8, 0xA2,0x00,0x50, 0x22,0x07,0xA5,0x80, 0x6B]
H2=0x3f8100;assert not any(r[H2:H2+len(rt)]);r[H2:H2+len(rt)]=bytes(rt)
# ---- gancho do NMI: procura na OAM (WRAM $0A00) a sequencia de tiles das 5 caixas (posicao do indice varia entre telas)
H=0x3f8000
seq=[0x40,0x42,0x44,0x42,0x46,0x48,0x4a,0x4c,0x4e,0x4c]
code=[0x08,0xC2,0x10,0xE2,0x20,0x48,0xDA,0xA2,0x00,0x00]       # PHP REP#$10 SEP#$20 PHA PHX LDX #0
cks=[]
for j,t in enumerate(seq):cks+=[0xBD,(4*j+2)&255,0x0A,0xC9,t,0xD0,0]
st=[]
for j,tile in enumerate((0x20,0x22,0x24,0x26,0x28,0x2A,0x2C,0x2E)):st+=[0xA9,tile,0x9D,(4*j+2)&255,0x0A]
st+=[0x80,0]                                                     # BRA done
nxt=[0xE8,0xE8,0xE8,0xE8,0xE0,0xB0,0x01,0xD0,0]                  # INX x4 ; CPX #$01B0 ; BNE loop
done=[0xFA,0x68,0x28,0xA2,0x00,0x0A,0x8E,0x72,0x43,0x6B]
loop=len(code)
nstart=len(code)+len(cks)+len(st)
for j in range(len(seq)):
    p=len(code)+j*7+6;cks[j*7+6]=nstart-(p+1);assert cks[j*7+6]<128
dstart=nstart+len(nxt)
st[-1]=dstart-(len(code)+len(cks)+len(st))
nxt[-1]=(loop-(nstart+len(nxt)))&255
prog=bytes(code+cks+st+nxt+done)
assert not any(r[H:H+len(prog)]);r[H:H+len(prog)]=prog
o=0x3c8;chk(o,[0xA2,0x00,0x0A,0x8E,0x72,0x43]);r[o:o+6]=bytes([0x22,0x00,0x80,0xFF,0xEA,0xEA])
open(sys.argv[1],'wb').write(r);print('gancho',len(prog),'rotina',len(rt))
