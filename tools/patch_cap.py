#!/usr/bin/env python3
"""Caixa azul do capitao em UMA linha (CAPTAIN/CAPITAO) e simbolo ordinal PT na metade direita.
A metade direita k6 era compartilhada pelas caixas 4 e CAP; um gancho no NMI ($00:83C8 -> $FF:8000) procura na OAM
(WRAM $0A00) a sequencia de tiles das 5 caixas e troca o tile direito da caixa 4 para k1 (0x42).
Nao mexe na VRAM nem no carregador. uso: patch_cap.py <rom> <enUS|ptBR>"""
import sys
r=bytearray(open(sys.argv[1],'rb').read())
H=0x3f8000
seq=[0x40,0x42,0x44,0x42,0x46,0x48,0x4a,0x4c,0x4e,0x4c]
# Cada uma das 10 posicoes iniciais tem um pre-teste barato (9 ciclos se nao bate); so no acerto do 1o tile roda a verificacao completa
# (o gancho anterior varria tudo no NMI e a DMA de VRAM da tela de SOM perdia os ultimos bytes). Falhou -> proxima posicao.
BASE=0x8000;head=[0x08,0xC2,0x10,0xE2,0x20,0x48,0xDA]
Q0=len(head);DEEP0=Q0+10*10+3;DEEP=100;DONE=DEEP0+10*DEEP
def j(off):return [0x4C,(BASE+off)&255,(BASE+off)>>8]
prog=bytearray(head)
for s_ in range(10):
    prog+=bytes([0xAD,(4*s_+2)&255,0x0A,0xC9,seq[0],0xD0,0x03]+j(DEEP0+s_*DEEP))
prog+=bytes(j(DONE))                                  # nenhum acerto
assert len(prog)==DEEP0
for s_ in range(10):
    nxt=Q0+(s_+1)*10 if s_<9 else DONE
    nxt=Q0+(s_+1)*10 if s_<9 else DEEP0-3
    for k in range(1,10):prog+=bytes([0xAD,(4*(s_+k)+2)&255,0x0A,0xC9,seq[k],0xF0,0x03]+j(nxt))
    prog+=bytes([0xA9,0x42,0x8D,(4*(s_+7)+2)&255,0x0A]+j(DONE))
    prog+=bytes(DEEP-(len(prog)-(DEEP0+s_*DEEP)))
assert len(prog)==DONE,(len(prog),DONE)
prog+=bytes([0xFA,0x68,0x28,0xA2,0x00,0x0A,0x8E,0x72,0x43,0x6B]);prog=bytes(prog)
assert not any(r[H:H+len(prog)]);r[H:H+len(prog)]=prog
o=0x3c8;assert bytes(r[o:o+6])==bytes([0xA2,0x00,0x0A,0x8E,0x72,0x43]);r[o:o+6]=bytes([0x22,0x00,0x80,0xFF,0xEA,0xEA])
open(sys.argv[1],'wb').write(r);print('gancho',len(prog))
