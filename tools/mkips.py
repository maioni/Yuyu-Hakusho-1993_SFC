"""mkips.py rom_jp.sfc rom_nova.sfc saida.ips

Tudo o que passa do fim da ROM japonesa é gravado por extenso (zeros em RLE), junto com o
cabeçalho interno: o patch expande a ROM sozinho e também acerta uma ROM já expandida à mão."""
import sys
from itertools import groupby
a=open(sys.argv[1],'rb').read();b=open(sys.argv[2],'rb').read();n=len(a);assert len(b)>=n
out=bytearray(b'PATCH')
def rec(o,d):
    while d:
        assert o!=0x454F46                                   # "EOF"
        k=d[:0xFFFF];out.extend(o.to_bytes(3,'big')+len(k).to_bytes(2,'big')+k);o+=len(k);d=d[len(k):]
def rle(o,v,c):
    while c: k=min(c,0xFFFF);out.extend(o.to_bytes(3,'big')+b'\0\0'+k.to_bytes(2,'big')+bytes([v]));o+=k;c-=k
muda=lambda i: a[i]!=b[i] or 0x7FC0<=i<0x7FE0
i=0
while i<n:
    if not muda(i): i+=1;continue
    j=i+1;k=j
    while k<n and k-j<6:                                     # junta lacunas pequenas
        k+=1
        if muda(k-1): j=k
    rec(i,b[i:j]);i=j
i=j=n
for v,g in groupby(b[n:]):
    c=len(list(g))
    if c>=16: rec(i,b[i:j]);rle(j,v,c);i=j+c
    j+=c
rec(i,b[i:]);out+=b'EOF'
open(sys.argv[3],'wb').write(out)
