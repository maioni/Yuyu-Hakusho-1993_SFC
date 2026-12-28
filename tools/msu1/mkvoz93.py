"""Monta o .msu de 1993 com as vozes em BRR, para a msu93_voz.py.

uso: python3 tools/msu1/mkvoz93.py vozes_wav/ rom_jp.sfc saida.msu
vozes_wav/B_I.wav (mono): B = lutador (0..18, ordem da tabela $8B:D975), I = voz do lutador (0..7).

A taxa do .wav é a da voz: 8000 (tratada, amostra de 4 kHz), 10667 (tratada, de 6 kHz) ou 16000 (CD).

.msu: em (B*8+I)*8, 'V' + taxa (0 a 2) + posição (4 bytes) + tamanho (2 bytes). Dados: só BRR, com fim no último bloco.
"""
import os, struct, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TAB, ESPACO = 0x5D975, 0xD400 - 0x6C00
HZS = (8000, 10667, 16000)
fo = lambda b, a: ((b & 0x7F) << 15) | (a & 0x7FFF)

def dec(b):
    p = q = 0; out = []
    for i in range(0, len(b) - 8, 9):
        r, f = b[i] >> 4, b[i] >> 2 & 3
        for k in range(16):
            n = b[i + 1 + k // 2] >> (0 if k & 1 else 4) & 15; n -= 16 * (n > 7)
            s = (n << r) >> 1
            s += (0, p + (-p >> 4), 2 * p + (-3 * p >> 5) - q + (q >> 4), 2 * p + (-13 * p >> 6) - q + (3 * q >> 4))[f]
            s = max(-16384, min(16383, s)); q, p = p, s; out.append(s)
        if b[i] & 1: break
    return np.array(out, float)

def bancos(r):
    """[(ponteiro, banco, [posição na ROM das 8 vozes])] dos 19 lutadores."""
    B = []
    for k in range(19):
        a, b, c, d = struct.unpack('<HBHB', r[TAB + 8 * k:TAB + 8 * k + 6])
        q = fo(d, c); assert r[q:q + 4] == bytes.fromhex('2000701c')
        B.append((a, b, [fo(b, a) + 8 + struct.unpack('<H', r[q + 4 + 4 * i:q + 6 + 4 * i])[0] - 0x6C00 for i in range(8)]))
    return B

if __name__ == '__main__':
    pasta, rom, saida = sys.argv[1:4]; r = open(rom, 'rb').read(); enc = '/tmp/brrenc'
    c94 = os.environ.get('BRRENC', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brrenc.c'))
    subprocess.run(['gcc', '-O2', '-o', enc, c94], check=True)
    rms = lambda v: np.sqrt((v[np.abs(v) > .02 * np.abs(v).max()] ** 2).mean())
    ind, dados, feito = bytearray(19 * 8 * 8), b'', {}
    for b, (_, _, pos) in enumerate(bancos(r)):
        for i, p in enumerate(pos):
            if p not in feito:
                w = wave.open(os.path.join(pasta, f'{b}_{i}.wav')); t = HZS.index(w.getframerate()); assert w.getnchannels() == 1
                x = np.frombuffer(w.readframes(1 << 30), '<i2').astype(float); x = x[:np.flatnonzero(np.abs(x) > 1e-3 * np.abs(x).max())[-1] + 1]
                x = x * min(rms(dec(r[p:p + 0x4000])) * 2 / rms(x), 30000 / np.abs(x).max())   # mesmo volume da voz original
                d = subprocess.run([enc], input=np.rint(x).astype('<i2').tobytes(), capture_output=True, check=True).stdout
                assert len(d) % 9 == 0 and len(d) <= ESPACO and d[-9] & 3 == 1
                feito[p] = b'V' + bytes([t]) + struct.pack('<IH', len(ind) + len(dados), len(d)); dados += d
            ind[(b * 8 + i) * 8:(b * 8 + i) * 8 + 8] = feito[p]
    open(saida, 'wb').write(ind + dados); print(len(feito), 'vozes,', len(ind + dados), 'bytes')
