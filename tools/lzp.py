def dec(s):
    i=0;out=bytearray()
    while True:
        f=s[i];i+=1
        if f==0:break
        bits=f
        while True:
            c=bits&1;bits>>=1
            if bits==0:break
            if c: out.append(s[i]);i+=1
            else:
                n=s[i];b2=s[i+1];i+=2
                n=n or 256;d=256-b2 or 256
                for _ in range(n):out.append(out[-d])
    return bytes(out)
def enc(data):
    """LZ otimo (programacao dinamica) no mesmo formato do jogo"""
    n=len(data);ML=[0]*n;MD=[0]*n
    for i in range(n):
        bl=0;bd=0
        for d in range(1,256):
            if i-d<0:break
            l=0
            while l<255 and i+l<n and data[i+l]==data[i+l-d]:l+=1
            if l>bl:bl=l;bd=d
        ML[i]=bl;MD[i]=bd
    INF=1<<60;cost=[INF]*(n+1);cost[n]=0;ch=[None]*(n+1)
    for i in range(n-1,-1,-1):
        best=9+cost[i+1];c=('l',)
        for l in range(2,ML[i]+1):
            v=17+cost[i+l]
            if v<best:best=v;c=('m',l,MD[i])
        cost[i]=best;ch[i]=c
    toks=[];i=0
    while i<n:
        c=ch[i]
        if c[0]=='l':toks.append(('l',data[i]));i+=1
        else:toks.append(c);i+=c[1]
    out=bytearray()
    for k in range(0,len(toks),7):
        grp=toks[k:k+7]
        f=1<<len(grp)
        for j,t in enumerate(grp):
            if t[0]=='l':f|=1<<j
        out.append(f)
        for t in grp:
            if t[0]=='l':out.append(t[1])
            else:out+=bytes([t[1]&255,(256-t[2])&255])
    out.append(0)
    return bytes(out)
def size(s):
    """bytes realmente consumidos pelo bloco LZ (inclui o 0 final)"""
    i=0
    while True:
        f=s[i];i+=1
        if f==0:return i
        bits=f
        while True:
            c=bits&1;bits>>=1
            if bits==0:break
            i+=1 if c else 2

def pad(e,n):
    """completa o bloco LZ ate exatamente n bytes (o jogo encadeia blocos: o tamanho tem de ser exato)"""
    e=bytearray(e[:-1]);k=n-len(e)-1
    assert k>=0
    while k>0:
        if k==1:raise SystemExit('pad impossivel')
        m=min(k-1,6)
        if k-(m+1)==1:m-=1
        e+=bytes([(1<<m)|((1<<m)-1)])+bytes(m);k-=m+1
    e.append(0);return bytes(e)
