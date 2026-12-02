import re,pickle,sys
sys.path.insert(0,'/tmp/emu')
r=open('/tmp/yy93/yy93.sfc','rb').read()
def lo(bank,addr):
    return (bank&0x7F)*0x8000+(addr-0x8000)
def dec(off):
    i=off;out=bytearray()
    while True:
        f=r[i];i+=1
        if f==0:break
        bits=f
        while True:
            c=bits&1;bits>>=1
            if bits==0:break
            if c: out.append(r[i]);i+=1
            else:
                n=r[i];b2=r[i+1];i+=2
                n=n or 256;d=256-b2 or 256
                for _ in range(n):out.append(out[-d])
    return bytes(out),i-off
pat=re.compile(rb'\xf4(.)\1\xab\xab\xa2(..)\xa0(..)\x22\xdc\xa5\x80',re.S)
res=[]
for m in pat.finditer(r):
    pos=m.start();bank=m.group(1)[0];src=int.from_bytes(m.group(2),'little');dst=int.from_bytes(m.group(3),'little')
    off=lo(bank,src)
    try:
        d,n=dec(off)
    except Exception as e:
        d,n=None,0
    res.append((pos,bank,src,dst,off,n,None if d is None else len(d),d))
print(len(res),'chamadas com padrao completo')
for x in res[:60]:print('call@%X  src=%02X:%04X (file %X) dst=%04X  comp=%s out=%s'%(x[0],x[1],x[2],x[4],x[3],x[5],x[6]))
pickle.dump([(x[0],x[1],x[2],x[3],x[4],x[5],x[7]) for x in res],open('/tmp/yy93/assets.pkl','wb'))
