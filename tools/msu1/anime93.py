"""Músicas do anime (.pcm) para a versão MSU-1 de 1993, a partir dos seus CDs. / Anime music set, from your own CDs.
uso: python3 anime93.py pasta_das_músicas pasta_pcm_original saida [n ...]
pasta_das_músicas tem uma pasta por CD: "... Original Soundtrack", "... Vol. 2 ..." e "Yu Yu Hakusho Smile Bomb".
A lista está em docs/msu1/LEIA-ME_MSU-1_1993_Anime.txt."""
import sys,os,glob,struct,subprocess,numpy as np
TL=os.path.dirname(os.path.abspath(__file__));U,O,S=sys.argv[1:4];import anime94 as A;from mkremix import features,SR,XF,H
V={1:glob.glob(U+'/*Original Soundtrack')[0],2:glob.glob(U+'/*Vol. 2*')[0],3:U+'/Yu Yu Hakusho Smile Bomb'}
# .pcm: (CD, faixa, início em s, once|loop)
F={3:(2,'06',0,'loop'),33:(1,'07',0,'once'),1:(2,'12',30,'loop'),4:(1,'09',118,'loop'),18:(2,'07',148.87,'loop'),17:(1,'09',30,'loop'),25:(1,'10',120,'once'),27:(1,'02',32.4,'loop'),11:(1,'02',0,'intro'),20:(1,'12',0,'loop'),26:(1,'11',0,'once'),9:(2,'04',0,'loop'),
15:(2,'08',0,'loop'),12:(2,'06',39.66,'loop'),8:(2,'02',70.03,'loop'),10:(2,'07',120,'loop'),13:(2,'10',0,'loop'),14:(1,'05',50.45,'loop'),21:(2,'09',150,'loop'),2:(1,'03',125,'loop'),6:(1,'04',0,'loop'),7:(1,'05',0,'loop'),16:(1,'08',0,'loop'),19:(1,'06',0,'loop'),34:(1,'12',0,'loop'),32:(3,'04',0,'once')}
def curta(a,T,p,ref):   # trecho no fim da música: volta para o próprio começo, no ponto em que o som mais parece com ele
    x=a[int(T*SR):];lev=np.sqrt(np.convolve(x.mean(1)**2,np.ones(SR)/SR,'same'));fim=int(np.flatnonzero(lev>.7*np.median(lev))[-1])-SR//2
    G=features(x.mean(1));K=int(1.5*SR/H);n=[(float((G[:K]*G[i:i+K]).sum(1).mean())+.1*i*H/fim,i*H) for i in range(int(.45*fim/H),fim//H-K)];q,E=max(n)
    u=x[:SR].mean(1);y=x[E-2*H:E+2*H+SR].mean(1);c=np.correlate(y,u,'valid');E=E-2*H+int(c.argmax());ini=int(T*SR);w=np.linspace(0,1,XF,dtype='f4')[:,None];b=x[:E].copy();b[-XF:]=x[E-XF:E]*np.sqrt(1-w)+a[ini-XF:ini]*np.sqrt(w)
    r=np.fromfile(ref,np.int16,offset=8).astype('f4');g=min(np.sqrt((r**2).mean())/np.sqrt((b**2).mean()),32000/np.abs(b).max());open(p,'wb').write(b'MSU1\0\0\0\0'+np.rint(b*g).astype('<i2').tobytes());return f'trecho de {E/SR:.1f}s, semelhança {q:.2f}'
def intro(a,p,ref):     # só os primeiros 30 s (a parte calma) e volta: procura o par de pontos que mais se parecem
    a=a[int(np.argmax(np.abs(a).max(1)>200)):int(32.2*SR)];G=features(a.mean(1));K=int(1.5*SR/H);C=G@G.T
    q,i,j=max((float(np.trace(C[i:i+K,j:j+K]))/K,i,j) for i in range(4,int(8*SR/H)) for j in range(int(29*SR/H),len(G)-K));S0,E=i*H,j*H
    u=a[S0:S0+SR].mean(1);y=a[E-2*H:E+2*H+SR].mean(1);E=E-2*H+int(np.correlate(y[:SR+4*H],u,'valid').argmax());w=np.linspace(0,1,XF,dtype='f4')[:,None];b=a[:E].copy();b[-XF:]=a[E-XF:E]*np.sqrt(1-w)+a[S0-XF:S0]*np.sqrt(w)
    r=np.fromfile(ref,np.int16,offset=8).astype('f4');g=min(np.sqrt((r**2).mean())/np.sqrt((b**2).mean()),32000/np.abs(b).max());open(p,'wb').write(b'MSU1'+struct.pack('<I',S0)+np.rint(b*g).astype('<i2').tobytes());return f'0 a {E/SR:.1f}s, volta para {S0/SR:.1f}s, semelhança {q:.2f}, ganho {g:.2f}'
if __name__=='__main__':
    for n in map(int,sys.argv[4:] or F):
        c,k,t,m=F[n];p=f'{S}/YuYuHakusho1993_MSU1-{n}.pcm';ref=f'{O}/YuYuHakusho1993_MSU1-{16 if n==34 else n}.pcm';f=sorted(glob.glob(f'{glob.escape(V[c])}/{k}[-. ]*'),key=lambda x:not x.endswith('.flac'))[0];r=''
        if m=='intro':r=intro(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2).astype('f4'),p,ref)
        if m=='loop' and t:
            try:A.volta(f,t,p,ref);r='dá a volta na música inteira'
            except AssertionError:pass
            if not r and n in(18,):
                a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2).astype('f4');r=curta(a,t,p,ref)
        if not r:
            w=f'{S}/t{n}.wav';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-ac','2','-ar',str(SR),'-c:a','pcm_s16le',w],check=True)
            r=subprocess.run([sys.executable,TL+'/mkremix.py',w,p,ref]+(['once'] if m=='once' else []),capture_output=True,text=True).stdout.split('.pcm')[-1].strip();os.remove(w)
        print(n,os.path.basename(f),t,'|',r,round((os.path.getsize(p)-8)/176400,1),'s',flush=True)
