"""MSU-1 1993: os créditos do torneio secreto (modo $14) pedem a faixa 34 em vez da 16 (Botan no barco).
Sem o arquivo -34.pcm, tocam a 16, como antes.  uso: creditos93.py rom.sfc  (rom já com msu93.py)
Na versão de teste com vozes em .pcm, a música que volta depois de uma fala é sempre a 16."""
import sys
from msu93 import Asm, BANK, fo, le3
ORG = 0xF000
r = bytearray(open(sys.argv[1], 'rb').read())
alvo = bytes.fromhex('c2208a8f042000e220af002000')            # start(): grava a faixa em $2004 e espera
i0 = fo(BANK, 0x8000); i = r.index(alvo, i0, i0 + 0x1000); assert r.find(alvo, i + 1, i0 + 0x1000) < 0
volta = le3(BANK << 16 | 0x8000 + i - i0 + 7).hex()
a = Asm(); e, br, at = a.emit, a.br, a.at
e('c220 e01000'); br(0xD0, 'normal')
e('af000000 c91400'); br(0xD0, 'normal')
e('a92200 8f042000 e220'); at('w'); e('af002000 8940'); br(0xD0, 'w')
e('8908'); br(0xF0, 'fim'); e('c220')
at('normal'); e('8a 8f042000')
at('fim'); e('5c' + volta); a.link()
o = fo(BANK, ORG); assert not any(r[o:o + 256]), 'espaço ocupado'
r[o:o + len(a.code)] = a.code
r[i:i + 7] = b'\x5c' + le3(BANK << 16 | ORG) + b'\xea' * 3
open(sys.argv[1], 'wb').write(r); print('créditos: faixa 34,', len(a.code), 'bytes')
