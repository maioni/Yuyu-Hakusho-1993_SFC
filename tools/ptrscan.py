import sys
r=open('yy93.sfc','rb').read();N=len(r)
def lo(bank,addr): return (bank&0x7F)*0x8000+(addr-0x8000)
def isstr(off,maxw=200):
    n=0
    while off+1<N and n<maxw:
        w=r[off]|(r[off+1]<<8)
        if w==0xFFFF: return n
        if w>0x3FFF: return -1
        off+=2;n+=1
    return -1
hits=[]
# tabelas de ponteiros 16 bits no mesmo banco da tabela
for t in range(0,N-40):
    bank=0x80+(t>>15)
    ok=0
    for k in range(40):
        a=r[t+2*k]|(r[t+2*k+1]<<8)
        if a<0x8000: break
        o=lo(bank,a)
        if o>=N or isstr(o)<1: break
        ok+=1
    if ok>=8: hits.append((t,ok))
# compacta
out=[];last=-100
for t,ok in hits:
    if t>last+2: out.append((t,ok))
    last=t
print(len(out))
for t,ok in out[:40]:print(hex(t),ok)
