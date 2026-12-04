import sys,os
sys.path.insert(0,os.path.dirname(__file__))
import lzp
def t2(D,t):
    b=D[t*16:t*16+16]
    return [[((b[y*2]>>(7-x))&1)|(((b[y*2+1]>>(7-x))&1)<<1) for x in range(8)] for y in range(8)]
def canvas(M,D):
    """32x32 celulas de 16x16 (BG 16x16, 2bpp) -> px[512][512] indices, pal[32][32]"""
    px=[[0]*512 for _ in range(512)];pal=[[0]*32 for _ in range(32)]
    for i in range(1024):
        w=M[i*2]|M[i*2+1]<<8;t=w&0x3ff;fh=w>>14&1;fv=w>>15&1
        cx,cy=i%32,i//32;pal[cy][cx]=(w>>10)&7
        blk=[[0]*16 for _ in range(16)]
        for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
            T=t2(D,t+dx+dy*16)
            for y in range(8):
                for x in range(8):blk[dy*8+y][dx*8+x]=T[y][x]
        for y in range(16):
            for x in range(16):
                px[cy*16+y][cx*16+x]=blk[15-y if fv else y][15-x if fh else x]
    return px,pal
def retile(px,pal,prio=0x2000):
    """canvas -> (D,M) com blocos 16x16 unicos (sem flips), folha de 16 tiles de largura"""
    uniq={};order=[];M=bytearray(2048)
    for cy in range(32):
        for cx in range(32):
            blk=tuple(tuple(px[cy*16+y][cx*16:cx*16+16]) for y in range(16))
            if not any(any(r) for r in blk):
                M[(cy*32+cx)*2:(cy*32+cx)*2+2]=(0).to_bytes(2,'little');continue
            if blk not in uniq:uniq[blk]=len(order);order.append(blk)
            k=uniq[blk];tid=(k//8)*32+(k%8)*2
            w=tid|(pal[cy][cx]<<10)|prio
            M[(cy*32+cx)*2:(cy*32+cx)*2+2]=w.to_bytes(2,'little')
    rows=(len(order)+7)//8*2
    D=bytearray(rows*16*16)
    for k,blk in enumerate(order):
        r0=(k//8)*2;c0=(k%8)*2
        for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
            o=((r0+dy)*16+c0+dx)*16
            for y in range(8):
                p0=p1=0
                for x in range(8):
                    v=blk[dy*8+y][dx*8+x];p0|=(v&1)<<(7-x);p1|=(v>>1)<<(7-x)
                D[o+y*2]=p0;D[o+y*2+1]=p1
    return bytes(D),bytes(M)

def _blk_of(D,t):
    b=[[0]*16 for _ in range(16)]
    for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
        T=t2(D,t+dx+dy*16)
        for y in range(8):
            for x in range(8):b[dy*8+y][dx*8+x]=T[y][x]
    return b
def _flip(b,h,v):
    return [[b[15-y if v else y][15-x if h else x] for x in range(16)] for y in range(16)]
def _put(D,t,b):
    for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
        o=(t+dx+dy*16)*16
        if o+16>len(D):D.extend(bytes(o+16-len(D)))
        for y in range(8):
            p0=p1=0
            for x in range(8):
                v=b[dy*8+y][dx*8+x];p0|=(v&1)<<(7-x);p1|=(v>>1)<<(7-x)
            D[o+y*2]=p0;D[o+y*2+1]=p1
def retile_keep(px,pal,M,D,prio=0x2000):
    """mantem o layout original: celulas inalteradas ficam como estavam; blocos novos ocupam ids liberados."""
    D=bytearray(D);M2=bytearray(M)
    orig={}
    for i in range(1024):
        w=M[i*2]|M[i*2+1]<<8;t=w&0x3ff
        if t:orig[t]=_blk_of(bytes(D),t)
    cells={};used=set()
    for cy in range(32):
        for cx in range(32):
            i=cy*32+cx;w=M[i*2]|M[i*2+1]<<8;t=w&0x3ff;fh=w>>14&1;fv=w>>15&1
            b=[px[cy*16+y][cx*16:cx*16+16] for y in range(16)]
            blank=not any(any(r) for r in b)
            if blank and t==0:continue
            if t and _flip(orig[t],fh,fv)==b and ((w>>10)&7)==pal[cy][cx]:used.add(t);continue
            cells[i]=(b,blank)
    # blocos novos (dedupe)
    free=[t for t in sorted(orig) if t not in used]
    nxt=max(orig)+2 if False else None
    news={};order=[]
    for i,(b,blank) in cells.items():
        if blank:continue
        key=tuple(map(tuple,b))
        if key not in news:news[key]=None;order.append(key)
    # posicoes: ids livres primeiro, depois novas linhas
    top=max(orig)
    rows_end=(top//32+1)*2   # proxima linha de blocos (cada linha de blocos = 32 ids)
    extra=[(rows_end//2*32)+k*2 for k in range(0,200)]
    slots=free+extra
    for k,key in enumerate(order):
        news[key]=slots[k];_put(D,slots[k],[list(r) for r in key])
    for i,(b,blank) in cells.items():
        cx,cy=i%32,i//32
        if blank:M2[i*2:i*2+2]=(0).to_bytes(2,'little');continue
        t=news[tuple(map(tuple,b))]
        M2[i*2:i*2+2]=(t|(pal[cy][cx]<<10)|prio).to_bytes(2,'little')
    # zera blocos liberados nao reutilizados
    for t in slots[len(order):len(free)]:_put(D,t,[[0]*16 for _ in range(16)])
    while len(D)>0 and not any(D[-16:]):del D[-16:]
    return bytes(D),bytes(M2)

def retile_extra(px,pal,M,D,prio=0x2000):
    """blocos originais intactos; blocos novos vao para um bloco extra (N) que comeca na proxima linha de blocos.
    retorna (N bytes, mapa novo, tile inicial do extra)"""
    D=bytes(D);M2=bytearray(M)
    orig={}
    for i in range(1024):
        w=M[i*2]|M[i*2+1]<<8;t=w&0x3ff
        if t:orig[t]=_blk_of(D,t)
    ntiles=len(D)//16
    start=((ntiles+31)//32)*32        # primeira linha de blocos livre (tile id)
    news={};order=[];N=bytearray()
    for i in range(1024):
        cx,cy=i%32,i//32;w=M[i*2]|M[i*2+1]<<8;t=w&0x3ff;fh=w>>14&1;fv=w>>15&1
        b=[px[cy*16+y][cx*16:cx*16+16] for y in range(16)]
        blank=not any(any(r) for r in b)
        if blank and t==0:continue
        if t and _flip(orig[t],fh,fv)==b and ((w>>10)&7)==pal[cy][cx]:continue
        if blank:M2[i*2:i*2+2]=(0).to_bytes(2,'little');continue
        key=tuple(map(tuple,b))
        if key not in news:
            k=len(order);order.append(key)
            news[key]=start+(k//8)*32+(k%8)*2
        M2[i*2:i*2+2]=(news[key]|(pal[cy][cx]<<10)|prio).to_bytes(2,'little')
    buf=bytearray()
    for k,key in enumerate(order):
        _put(buf,(k//8)*32+(k%8)*2,[list(r) for r in key])
    return bytes(buf),bytes(M2),start
