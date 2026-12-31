"""Músicas do anime (.pcm) para a versão MSU-1 de 1994, a partir dos seus CDs. / Anime music set, from your own CDs.

uso: python3 anime94.py pasta_ost1 pasta_ost2 pasta_smile_bomb pasta_pcm_original pasta_saida [n ...]
Precisa de ffmpeg e numpy. pasta_pcm_original: os .pcm do conjunto original (volume de referência; a -9 é copiada de lá).
Cada música começa no ponto escolhido para a cena. A lista está em docs/msu1/LEIA-ME_MSU-1_1994_Anime.txt.
"""
import glob, os, shutil, struct, subprocess, sys
import numpy as np
from mkremix import find_loop, SR, XF
# .pcm: (CD, faixa, começo em s, modo[, duração])   once = uma vez; loop = a partir do começo; volta = dá a volta na música inteira
F = {1: (1, '01', 0, 'once'), 2: (2, '04', 0, 'loop'), 3: (1, '09', 118, 'volta'), 4: (1, '03', 125, 'volta'), 5: (2, '03', 30, 'loop'), 6: (2, '05', 0, 'loop'),
     7: (2, '02', 0, 'loop'), 8: (3, '05', 13.5, 'once', 91.2), 10: (1, '10', 120, 'volta'), 11: (2, '01', 0, 'loop'), 12: (2, '12', 0, 'once')}

def volta(f, t, saida, ref):
    # laço S->E achado na música inteira; o arquivo é x[t:E] + x[S:t] e repete do zero (a passagem t->t é a da própria música)
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).reshape(-1, 2).astype(np.float32)
    S, P, _ = find_loop(a.mean(1)); E = S + P; T = int(t * SR); assert XF < S < T < E <= len(a), (S / SR, t, E / SR)
    w = np.linspace(0, 1, XF, dtype=np.float32)[:, None]; x = a[T:E].copy()
    x[-XF:] = a[E - XF:E] * np.sqrt(1 - w) + a[S - XF:S] * np.sqrt(w)
    b = np.concatenate([x, a[S:T]]); r = np.fromfile(ref, np.int16, offset=8).astype(np.float32)
    g = min(np.sqrt((r ** 2).mean()) / np.sqrt((b ** 2).mean()), 32000 / np.abs(b).max())
    with open(saida, 'wb') as h: h.write(b'MSU1' + struct.pack('<I', 0) + np.rint(b * g).astype(np.int16).tobytes())

def main(F=F, jogo=1994, copia=(9,)):
    if len(sys.argv) < 6: sys.exit(sys.modules['__main__'].__doc__)
    cds, orig, out = sys.argv[1:4], sys.argv[4], sys.argv[5]; os.makedirs(out, exist_ok=True)
    nome = lambda d, n: os.path.join(d, f'YuYuHakusho{jogo}_MSU1-{n}.pcm')
    for n in [int(x) for x in sys.argv[6:]] or sorted([*F, *copia]):
        if n in copia: shutil.copy(nome(orig, n), nome(out, n)); continue
        cd, k, t, modo, *dur = F[n]; fs = sorted(glob.glob(os.path.join(glob.escape(cds[cd - 1]), k + '[-. ]*')))
        if not fs: sys.exit(f'Falta a faixa {k} em {cds[cd - 1]}')
        if modo == 'volta': volta(fs[0], t, nome(out, n), nome(orig, n)); print(n, os.path.basename(fs[0]), flush=True); continue
        w = os.path.join(out, f'tmp{n}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), *(['-t', str(dur[0])] if dur else []), '-i', fs[0], '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s16le', w], check=True)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mkremix.py'), w, nome(out, n), nome(orig, n), *(['once'] if modo == 'once' else [])], check=True); os.remove(w)

if __name__ == '__main__': main()
