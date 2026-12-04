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
    toks=[];i=0;n=len(data)
    while i<n:
        best=(0,0)
        for d in range(1,256):
            if i-d<0:break
            l=0
            while l<255 and i+l<n and data[i+l]==data[i+l-d]:l+=1
            if l>best[0]:best=(l,d)
        if best[0]>=3:
            toks.append(('m',best[0],best[1]));i+=best[0]
        else:
            toks.append(('l',data[i]));i+=1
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
