#!/usr/bin/env python3
"""Placas dos menus do 1993 (sprites 16x16, blocos LZ em tabela de 8 B em $8B:A260 = arquivo 0x5A260+8*n: dest(2) pal(3) gfx(3)).
Redesenha a faixa do rotulo de cada placa com a fonte pixel (tools/bigfont2.py, a mesma do Tokubetsu-hen).
Uso: patch_menus.py <rom.sfc> <enUS|ptBR> [preview.png]"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp,bigfont2 as bf
TABLE=0x5a260
def rows(y,xs,ts):return [(x,y,t) for x,t in zip(xs,ts)]
X6=[24,40,56,72,88,104]
LEFT=(rows(92,X6,[0x00,0x02,0x04,0x06,0x08,0x0a])+rows(108,X6,[0x0c,0x0e,0x20,0x22,0x24,0x26])+rows(124,X6,[0x28,0x2a,0x2c,0x2e,0x40,0x42])
     +rows(140,X6,[0x44,0x46,0x48,0x4a,0x4c,0x4e])+rows(156,X6,[0x60,0x62,0x64,0x66,0x68,0x6a]))
Y6=[136,152,168,184,200,216]
RIGHT=(rows(92,Y6,[0x80,0x82,0x84,0x86,0x88,0x8a])+rows(108,Y6,[0x8c,0x8e,0xa0,0xa2,0xa4,0xa6])+rows(124,Y6,[0xa8,0xaa,0xac,0xae,0xc0,0xc2])
      +rows(140,Y6,[0xc4,0xc6,0xc8,0xca,0xcc,0xce])+rows(156,Y6,[0xe0,0xe2,0xe4,0xe6,0xe8,0xea]))
# nome: (entrada da tabela, tile base do bloco, paleta OBJ, sprites, faixa (x,y,w,h) em coordenadas de tela, {lang: texto}, (xscap,capair,gap))
PLATES={
 'story':(0,0x00,0,LEFT,(26,150,92,12),{'enUS':'STORY','ptBR':'HISTÓRIA'},(0.8,2,1)),
 'free': (1,0x80,1,RIGHT,(138,150,92,12),{'enUS':'FREE BATTLE','ptBR':'COMBATE LIVRE'},(0.56,1,1)),
}
ACC={'~':[(0,1),(1,0),(2,0),(3,1)],'´':[(0,1),(1,0)],'`':[(0,0),(1,1)],'^':[(0,1),(1,0),(2,1)]}
BASE={'Ã':('A','~'),'Õ':('O','~'),'É':('E','´'),'Ê':('E','^'),'Á':('A','´'),'Â':('A','^'),'Í':('I','´'),'Ó':('O','´'),'Ô':('O','^'),'Ú':('U','´'),'À':('A','`'),'Ç':('C','ç')}
def layout(text,gap,capair):
    out=set();x=0;prev=None;base=0
    for ch in text:
        if ch==' ':x+=4;prev=None;continue
        b,a=BASE.get(ch,(ch,None))
        P,w=bf.raster(b)
        if prev is not None:x+=capair
        for (px,py) in P:out.add((x+px,py))
        base=max(base,max(py for _,py in P))
        if a:
            cx=x+w//2
            if a=='ç':out.add((cx,base+1))
            else:
                for (dx,dy) in ACC[a]:out.add((cx-2+dx,dy-2))
        x+=w+gap;prev=ch
    return out,x-gap
def get_sheet(d,cols=16):
    nt=len(d)//32;im={}
    for t in range(nt):
        b=d[t*32:t*32+32]
        for y in range(8):
            for x in range(8):
                p=0
                for pl,o in enumerate((0,1,16,17)):p|=((b[y*2+o]>>(7-x))&1)<<pl
                im[((t%cols)*8+x,(t//cols)*8+y)]=p
    return im
def put_sheet(im,nt,cols=16):
    d=bytearray(nt*32)
    for t in range(nt):
        for y in range(8):
            b=[0,0,0,0]
            for x in range(8):
                p=im[((t%cols)*8+x,(t//cols)*8+y)]
                for pl in range(4):b[pl]|=((p>>pl)&1)<<(7-x)
            d[t*32+y*2],d[t*32+y*2+1],d[t*32+16+y*2],d[t*32+16+y*2+1]=b
    return bytes(d)
def edit(d,spr,tile0,strip,text,font):
    """d: bloco descomprimido; retorna (novo bloco, preview-info)"""
    im=get_sheet(d)
    # mapa tela -> (px da folha)
    m={}
    for (sx,sy,t) in spr:
        t-=tile0
        for dy in range(2):
            for dx in range(2):
                tt=t+dx+dy*16
                for y in range(8):
                    for x in range(8):
                        m[(sx+dx*8+x,sy+dy*8+y)]=((tt%16)*8+x,(tt//16)*8+y)
    x0,y0,w,h=strip
    cnt={}
    for y in range(y0,y0+h):
        for x in range(x0,x0+w):
            v=im[m[(x,y)]];cnt[v]=cnt.get(v,0)+1
    bg=max((k for k in cnt if k not in (1,2)),key=lambda k:cnt[k])
    for y in range(y0,y0+h):
        for x in range(x0,x0+w):
            if im[m[(x,y)]] in (1,2):im[m[(x,y)]]=bg
    xs,air,gap=font
    bf.XSCAP=xs;bf.CAPAIR=air;bf.BRUSH2=False;bf.YS=0.82
    P,tw=layout(text,gap,air)
    ys=[y for _,y in P];top=min(ys);bot=max(ys);th=bot-top+1
    ox=x0+(w-tw)//2;oy=y0+(h-th)//2-top+1
    pts={(ox+px,oy+py) for px,py in P}
    for (x,y) in pts:
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                q=(x+dx,y+dy)
                if q not in pts and q in m and y0-1<=q[1]<y0+h+1:im[m[q]]=1
    for q in pts:
        if q in m:im[m[q]]=2
    return put_sheet(im,len(d)//32),bg,(tw,th)
def main(rom_path,lang,prev=None):
    rom=bytearray(open(rom_path,'rb').read());out=[];info={}
    for name,(ent,tile0,pal,spr,strip,texts,font) in PLATES.items():
        e=TABLE+8*ent;g=rom[e+5:e+8]
        off=((g[2]&0x7f)<<15)|((g[1]<<8|g[0])&0x7fff)
        d=lzp.dec(bytes(rom[off:off+0x4000]));orig=len(lzp.enc(d))
        best=None
        for k in range(20,9,-1):              # maior largura de letra que ainda cabe no espaco original
            f=(k/20.0,font[1],font[2]);nd,bg,sz=edit(d,spr,tile0,strip,texts[lang],f);enc=lzp.enc(nd)
            if len(enc)<=orig and sz[0]<=strip[2]-4:best=(nd,bg,sz,enc,k/20.0);break
        if not best:raise SystemExit('bloco %s: nao coube (%d > %d)'%(name,len(enc),orig))
        nd,bg,sz,enc,xsel=best;info[name]=(off,orig,len(enc),bg,sz,xsel)
        if len(enc)<=orig:rom[off:off+len(enc)]=enc;rom[off+len(enc):off+orig]=b'\xff'*(orig-len(enc))
        else:raise SystemExit('bloco %s maior (%d > %d): realocar'%(name,len(enc),orig))
    open(rom_path,'wb').write(rom);return info
if __name__=='__main__':
    print(main(sys.argv[1],sys.argv[2]))
