"""Converte uma faixa remix (WAV 44,1 kHz estéreo) em .pcm MSU-1 com loop musical.

uso: python3 mkremix.py entrada.wav saida.pcm referencia.pcm [once | periodo=segundos]
O remix não repete amostra a amostra: procura dois pontos onde a música soa igual (espectro, 6 s em volta),
alinha pela forma de onda e faz um crossfade curto na emenda. O volume é igualado ao da faixa de referência.
periodo=: faixa original do CD com pouco mais de uma volta; usa a duração do loop medida na gravação do jogo.
"""
import sys, struct, wave
import numpy as np
SR, H, W, XF = 44100, 2048, 4096, int(0.12 * 44100)

def features(m):
    n = (len(m) - W) // H
    hz = np.fft.rfftfreq(W, 1 / SR); e = np.geomspace(60, 8000, 61)
    F = np.empty((n, 60), np.float32); win = np.hanning(W).astype(np.float32)
    idx = [np.flatnonzero((hz >= a) & (hz < max(b, a + 12))) for a, b in zip(e, e[1:])]
    for i in range(n):
        s = np.abs(np.fft.rfft(m[i * H:i * H + W] * win)); F[i] = [s[j].mean() for j in idx]
    F = np.log1p(F / F.mean() * 10); F -= F.mean(1, keepdims=True)
    return F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9)

def find_loop(m, per=0):
    F = features(m); n = len(F); fps = SR / H; K = int((1.25 if per else 3) * fps)   # janela para cada lado
    lev = np.convolve(np.sqrt(np.add.reduceat(m ** 2, np.arange(0, n * H, H))[:n] / H), np.ones(int(fps)) / int(fps), 'same')
    good = np.flatnonzero(lev > 0.7 * np.median(lev)); last = good[-1] - int(fps)     # fim útil, antes do fade
    best = (-1, 0, 0)
    lags = range(int(per * fps) - 2, int(per * fps) + 4) if per else range(int(max(30 * fps, 0.3 * last)), last - K)
    for lag in lags:
        d = (F[:n - lag] * F[lag:]).sum(1); c = np.concatenate([[0], np.cumsum(d)])
        s = np.arange(max(K, 0 if per else int(0.75 * last) - lag), last - lag - (K if per else 0))           # usa pelo menos 3/4 da música
        if not len(s): continue
        hi = np.minimum(s + K, len(d)); v = (c[hi] - c[s - K]) / (hi - s + K) + 0.05 * lag / last     # prefere loops longos
        i = int(v.argmax())
        if v[i] > best[0]: best = (float(v[i]), int(s[i]), lag)
    v, s, lag = best; S = s * H; P0 = lag * H; N = SR; u = m[S:S + N]              # alinha 1 s pela forma de onda
    lo = P0 - 2 * H; seg = m[S + lo:S + P0 + 2 * H + N]; M = 1 << int(np.ceil(np.log2(len(seg) + N)))
    c = np.fft.irfft(np.fft.rfft(seg, M) * np.conj(np.fft.rfft(u, M)), M)[:len(seg) - N + 1]
    return S, lo + int(c.argmax()), v - 0.05 * lag / last

def main():
    w = wave.open(sys.argv[1]); assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 2, 2)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)
    a = a[int(np.argmax(np.abs(a).max(1) > 200)):]
    lp = 0; info = 'uma vez'
    if 'once' not in sys.argv:
        S, P, q = find_loop(a.mean(1), next((float(x[8:]) for x in sys.argv if x.startswith('periodo=')), 0)); E = S + P; assert S > XF and E <= len(a)
        t = np.linspace(0, 1, XF, dtype=np.float32)[:, None]; b = a[:E].copy()
        b[E - XF:] = a[E - XF:E] * np.sqrt(1 - t) + a[S - XF:S] * np.sqrt(t)    # termina no som que vem antes do loop
        assert np.abs(b[-1] - a[S - 1]).max() < 1; a, lp = b, S
        info = f'loop {S/SR:.1f}s -> {E/SR:.1f}s, semelhança {q:.3f}'
    ref = np.fromfile(sys.argv[3], np.int16, offset=8).astype(np.float32)
    g = min(np.sqrt((ref ** 2).mean()) / np.sqrt((a ** 2).mean()), 32000 / np.abs(a).max())
    with open(sys.argv[2], 'wb') as f:
        f.write(b'MSU1' + struct.pack('<I', lp)); f.write(np.rint(a * g).astype(np.int16).tobytes())
    print(sys.argv[2], f'{len(a)/SR:.1f}s', info, f'ganho {g:.2f}')

if __name__ == '__main__': main()
