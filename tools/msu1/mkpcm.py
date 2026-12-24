"""mkpcm.py in.wav out.pcm  ->  acha o loop do áudio do SPC (32040 Hz) e grava PCM MSU-1 44,1 kHz com ponto de loop."""
import sys,wave,subprocess,struct,numpy as np
def load(p):
    w=wave.open(p);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2);return a,sr
def find_loop(a,sr):
    """Procura o período exato: o SPC repete o loop amostra a amostra."""
    x=a.astype(np.int32)
    v=np.abs(x).max(1);nz=np.nonzero(v>8)[0]
    if len(nz)==0: return None
    if nz[-1]<len(x)-sr*5: return ('once',int(nz[-1])+1)   # acabou e ficou em silêncio
    xm=x.mean(1).astype(np.float32)
    H=1024;N=2048;nf=(len(xm)-N)//H
    idx=np.arange(N)[None,:]+H*np.arange(nf)[:,None]
    F=np.log1p(np.abs(np.fft.rfft(xm[idx]*np.hanning(N),axis=1))[:,:400])
    F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-9
    fps=sr/H;T=int(20*fps);cand=[]
    for L in range(int(4*fps),nf-T-1):
        t=np.arange(nf-L-T,nf-L)
        d=1-np.mean(np.sum(F[t]*F[t+L],axis=1));cand.append((d,L))
    cand.sort()
    def prof(P):
        B=sr//4;n=(len(x)-P)//B
        if n<40: return None
        be=np.abs(x[:n*B]-x[P:P+n*B]).reshape(n,-1).mean(1)
        lv=np.abs(x[:n*B]).reshape(n,-1).mean(1)+64
        return be/lv
    def refine(L):
        # correlação por FFT: janela de 4 s no fim contra a região ~L quadros antes
        W=4*sr;t1=len(xm)-W-2*H;P0=L*H
        lo=t1-P0-H
        if lo<0: return None
        seg=xm[t1:t1+W];reg=xm[lo:lo+W+2*H]
        n=1<<int(np.ceil(np.log2(len(reg)+W)))
        c=np.fft.irfft(np.fft.rfft(reg,n)*np.conj(np.fft.rfft(seg,n)),n)[:2*H+1]
        e2=np.cumsum(np.concatenate([[0],reg**2]));en=e2[W:W+2*H+1]-e2[:2*H+1]
        k=int(np.argmax(c/np.sqrt(en+1e-9)))
        P=t1-(lo+k)
        r=prof(P)
        return None if r is None else (float(np.median(r)),P)
    good=[]
    for d,L in cand[:12]:
        if d>0.02: break
        r=refine(L)
        if r and r[0]<0.03: good.append((r[1],r[0]))
        if r and not good and d==cand[0][0] and r[0]<0.15: good.append((r[1],r[0]))  # 1993: repetição menos exata
    if not good:
        # repetição só no espectro (notas com fase variando): menor período com distância ~mínima
        dmin=cand[0][0]
        if dmin>0.06: return ('once',len(x))
        L=min(L for d,L in cand[:12] if d<=dmin*1.3+1e-4) if dmin<=0.01 else cand[0][1]  # com variação: o período mais fiel
        dist=1-np.sum(F[:nf-L]*F[L:nf],axis=1)
        ok=np.convolve(dist<max(4*dmin,0.01),np.ones(int(2*fps)),'valid')>=int(2*fps)-1
        t=int(np.argmax(ok)) if ok.any() else 0
        s0=t*H;W=sr//2
        # alinha a emenda pela forma de onda
        seg=xm[s0:s0+W];best=None
        for P in range(L*H-H,L*H+H+1):
            if s0+P+W>len(xm): break
            c=float(np.dot(seg,xm[s0+P:s0+P+W]))
            if best is None or c>best[0]: best=(c,P)
        return ('loop',s0,best[1],round(float(dmin),4),'espectral')
    P,m=min(good)                       # menor período que repete
    r=prof(P);B=sr//4
    ok=np.convolve(r<0.05,np.ones(8),'valid')>=7   # 2 s seguidos parecidos
    k=int(np.argmax(ok)) if ok.any() else 0
    s=k*B
    return ('loop',s,P,round(m,4))
    return ('once',len(x))
def write_pcm(a,sr,out,s,P):
    raw=out+'.tmp.raw'
    end=(s+P) if P else len(a)
    seg=a[:min(len(a),end+sr)]  # um pouco a mais para o resampler não fechar o loop no zero
    p=subprocess.run(['ffmpeg','-loglevel','error','-y','-f','s16le','-ar',str(sr),'-ac','2','-i','-','-af','aresample=44100:resampler=soxr:precision=28','-f','s16le',raw],input=seg.tobytes())
    assert p.returncode==0
    b=np.fromfile(raw,np.int16).reshape(-1,2)
    import os;os.remove(raw)
    k=44100/sr;s44=int(round(s*k));e44=int(round(end*k)) if P else len(b)
    b=b[:e44]
    with open(out,'wb') as f: f.write(b'MSU1'+struct.pack('<I',s44 if P else 0));f.write(b.tobytes())
    return s44,e44
def seam(a,sr,s,P):
    """Escolhe o início do loop (>= s) onde o fim emenda melhor com o começo: corr. da janela antes de cada ponto."""
    x=a.astype(np.float32).mean(1);N=sr//20;best=(-2,s)
    for t in range(max(s,N),min(s+P,len(x)-P-1),sr//8):
        u=x[t-N:t];v=x[t+P-N:t+P]
        c=float(np.dot(u,v)/np.sqrt(np.dot(u,u)*np.dot(v,v)+1e-9))
        if c>0.98: return t,c
        if c>best[0]: best=(c,t)
    return best[1],best[0]
if __name__=='__main__':
    a,sr=load(sys.argv[1]);r=find_loop(a,sr);print(sys.argv[1],r)
    if r is None: sys.exit(1)
    if r[0]=='loop':
        t,c=seam(a,sr,r[1],r[2]);print('emenda',t,round(c,3))
        print(write_pcm(a,sr,sys.argv[2],t,r[2]))
    else: print(write_pcm(a[:r[1]],sr,sys.argv[2],0,0))
