import sys
a=open(sys.argv[1],'rb').read();b=open(sys.argv[2],'rb').read();a=a+bytes(len(b)-len(a)) if len(b)>len(a) else a;assert len(a)==len(b)
out=bytearray(b'PATCH');i=0;n=len(a)
while i<n:
    if a[i]!=b[i]:
        j=i
        while j<n and a[j]!=b[j] and j-i<0xFFFF: j+=1
        # junta lacunas pequenas
        while True:
            k=j
            while k<n and k-j<6 and a[k]==b[k]: k+=1
            if k<n and a[k]!=b[k] and k-j<6 and k-i<0xFFFF:
                j=k
                while j<n and a[j]!=b[j] and j-i<0xFFFF: j+=1
            else: break
        out+=i.to_bytes(3,'big')+(j-i).to_bytes(2,'big')+b[i:j];i=j
    else: i+=1
out+=b'EOF';open(sys.argv[3],'wb').write(out)
