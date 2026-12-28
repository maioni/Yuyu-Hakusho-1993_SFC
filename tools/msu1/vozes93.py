"""Vozes de 1993 em .wav para o mkvoz93.py: do CD, do cartucho de 1994 ou do próprio cartucho.

uso: python3 tools/msu1/vozes93.py rom_jp_1993.sfc rom_jp_1994.sfc pasta_pcm_do_CD pasta_saida
Usa vozes_cartucho.py do repositório de 1994 (pasta em TOOLS94). pasta_pcm_do_CD: os N.pcm das vozes da versão de 1994.

As vozes de 1993 (4 kHz) são as mesmas gravações das de 1994 (6 kHz) e do CD. IGUAL liga cada uma à fala N de 1994.
"""
import json, os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import resample_poly
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.environ.get('TOOLS94', '')]
from mkvoz93 import bancos, dec
from vozes_cartucho import EQ4, SEM_CD, natural, nrm, voz
IGUAL = {'0_5': 109, '1_0': 138, '1_1': 139, '1_2': 140, '1_3': 141, '1_5': 132, '1_6': 133, '1_7': 134, '2_0': 4, '2_2': 7, '2_3': 8, '2_4': 6,
         '2_6': 2, '2_7': 3, '3_1': 79, '3_4': 74, '3_6': 70, '3_7': 69, '4_1': 27, '4_2': 28, '4_5': 21, '6_0': 44, '6_1': 47, '6_2': 46, '6_3': 42,
         '6_7': 41, '9_0': 88, '9_1': 88, '9_2': 88, '9_3': 88, '9_4': 88, '9_5': 88, '9_6': 87, '10_0': 59, '10_2': 62, '10_3': 60, '10_4': 61,
         '10_6': 57, '10_7': 58, '12_1': 85, '12_2': 82, '12_3': 86, '12_4': 84, '12_5': 80, '12_6': 81, '12_7': 83, '15_7': 20, '16_0': 68, '16_1':
         68, '16_2': 68, '16_3': 68, '16_4': 68, '16_5': 66, '16_6': 67, '17_0': 54, '17_1': 54, '17_2': 54, '17_3': 54, '17_5': 49, '17_6': 50,
         '18_3': 52, '18_4': 53, '18_7': 51}      # 'lutador_voz': fala de 1994
CD_HZ, C94_HZ, C93_HZ = 16000, 10667, 8000

if __name__ == '__main__':
    r3, r4 = (open(f, 'rb').read() for f in sys.argv[1:3]); cd, saida = sys.argv[3:5]; os.makedirs(saida, exist_ok=True); c = {}
    pcm = {int(re.search(r'(\d+)\.pcm$', f)[1]): os.path.join(cd, f) for f in os.listdir(cd) if f.endswith('.pcm')}
    for b, (_, _, pos) in enumerate(bancos(r3)):
        for i, p in enumerate(pos):
            n = IGUAL.get(f'{b}_{i}')
            if n is None: x, hz = resample_poly(natural(dec(r3[p:p + 0x4000]), 3960, EQ4), 1, 2), C93_HZ
            elif n in SEM_CD: x, hz = resample_poly(voz(r4, n), 2, 3), C94_HZ
            else:
                x = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', '44100', '-ac', '2', '-i', '-', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                   input=open(pcm[n], 'rb').read()[8:], capture_output=True, check=True).stdout
                x, hz = nrm(np.frombuffer(x, np.float32).astype(float)), CD_HZ
            x = nrm(x); z = np.rint(x / np.abs(x).max() * 28000).astype('<i2')
            with wave.open(os.path.join(saida, f'{b}_{i}.wav'), 'wb') as w: w.setparams((1, 2, hz, 0, 'NONE', '')); w.writeframes(z.tobytes())
            k = 'CD' if hz == CD_HZ else '1994' if hz == C94_HZ else '1993'; c.setdefault(k, set()).add(p)
    print({k: len(v) for k, v in c.items()})
