#!/usr/bin/env python3
"""Insere o texto de batalha em ingles na ROM JP do Yu Yu Hakusho (SFC 1993).
uso: build_battle_en.py <rom_jp> <saida.sfc> [ips]
1) fonte de kana (bloco LZ em 0x1A2CA4 -> tabela em +0xAE8, 16 B/codigo, 1bpp 8x16): grava glifos latinos em codigos livres
2) strings de batalha (ponteiros em 0x3CDDB, banco $87): reescreve em 0x3D021.. usando en/battle_en.tsv
"""
import sys,os,re,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
NB=0x200000
rom=bytearray(open(sys.argv[1],'rb').read())
rom+=bytes(0x200000)   # ROM de 4 MB (tamanho potencia de 2, banco novo $C0 em 0x200000)
# modo historia: continua com a fonte de kana ORIGINAL (copia do stream em $C0:E000); so a batalha usa a fonte modificada
rom[NB+0x6000:NB+0x6000+2154]=rom[0x1A2CCC:0x1A2CCC+2154]
rom[0x60051]=0xC0;rom[0x60053:0x60055]=(0xE000).to_bytes(2,'little')
rom[0xE17B]=0xC0
rom[0xE183:0xE185]=(0x8000-2).to_bytes(2,'little')
FONT_OFF=0x1A2CCC;FONT_MAX=2154;TAB=0
PTR0=0x3CDDB;NSTR=291;BASE0=0x38000
# banco novo ($C0, 32 KB no fim da ROM): tabela de ponteiros + strings; a rotina de texto ($80:E17A) passa a usar DB=$C0
NB=0x200000
PTR=NB;STR_START=NB+2*NSTR;STR_END=NB+0x8000;BASE=NB
tsv=sys.argv[3] if len(sys.argv)>3 and sys.argv[3].endswith('.tsv') else os.path.join(HERE,'..','en','battle_en.tsv')
tr={}
for ln in open(tsv,encoding='utf-8'):
    ln=ln.rstrip('\n')
    if ln.strip() and '\t' in ln:
        a,b=ln.split('\t',1);tr[int(a)]=b
# --- original strings
offs=[int.from_bytes(rom[PTR0+2*i:PTR0+2*i+2],'little') for i in range(NSTR)]
orig=[]
for o in offs:
    p=BASE0+(o&0x7fff);ws=[]
    while True:
        w=int.from_bytes(rom[p:p+2],'little');p+=2
        if w==0xFFFF:break
        ws.append(w)
    orig.append(ws)
# --- glyphs
font=bytearray(lzp.dec(bytes(rom[FONT_OFF:])))
used=set(w for ws in orig for w in ws if w<0x1000)
tab=font[TAB:]
ntab=len(tab)//16
# codigos que o texto traduzido ainda usa nao podem ser sobrescritos: calcula os usos restantes
still=set()
for i,ws in enumerate(orig):
    if i not in tr: still|=set(w for w in ws if w<0x1000)
cand=[c for c in range(0x21,ntab) if c not in still and True]
need="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?.,'\"-:;&%/()~ÁÀÂÃÇÉÊÍÓÔÕÚáàâãçéêíóôõú"
txt=set()
for t in tr.values(): txt|=set(t.replace('{S}','').replace('{L}','').replace('{R}','').replace('<<','').replace('>>',''))
chars=[c for c in need if c in txt]
chars_all=[c for c in need]
assert len(cand)>=len(chars),(len(cand),len(chars))
cmap={' ':0x20,'{L}':0x07,'{R}':0x08,'<<':0x0A,'>>':0x0B}
GJ=os.path.join(HERE,'..','en','latin_glyphs.json')
GL=json.load(open(GJ)) if os.path.exists(GJ) else {}
def glyph(ch):
    if ch in GL: return bytes.fromhex(GL[ch])
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf',16)
    im=Image.new('1',(8,16),0);ImageDraw.Draw(im).text((0,0),ch,font=f,fill=1)
    if im.getbbox() and ord(ch)>127:
        return bytes(sum((im.getpixel((x,y))&1)<<(7-x) for x in range(8)) for y in range(16))
    raise SystemExit('glifo ausente: '+ch)
for ch,c in zip(chars,cand):
    cmap[ch]=c;font[TAB+c*16:TAB+c*16+16]=glyph(ch)
enc=lzp.enc(bytes(font))
print('fonte: %d glifos novos, comprimida %d B (max %d)'%(len(chars),len(enc),FONT_MAX))
assert len(enc)<=FONT_MAX
# o jogo encadeia blocos LZ (o proximo comeca onde este termina): o tamanho tem de ser EXATO
def pad_to(e,n):
    e=bytearray(e[:-1]) # sem o terminador
    k=n-len(e)-1
    assert k>=0
    while k>0:
        if k==1: raise SystemExit('pad impossivel')
        m=min(k-1,6)       # grupo: flag + m literais (m<=6) => m+1 bytes
        if k-(m+1)==1: m-=1
        e+=bytes([(1<<m)|((1<<m)-1)])+bytes(m);k-=m+1
    e.append(0);return bytes(e)
enc=pad_to(enc,FONT_MAX)
assert len(enc)==FONT_MAX
rom[FONT_OFF:FONT_OFF+len(enc)]=enc
# --- furigana (ruby) em romaji: bloco LZ em 0x19E761 (16x8 px por glifo, 208 codigos)
RUBY_OFF=0x19E761;RUBY_MAX=2700
rtsv=os.path.join(HERE,'..','en','ruby_en.tsv')
rubyt={}
if os.path.exists(rtsv):
    for ln in open(rtsv,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if '\t' in ln:
            a,b=ln.split('\t',1);rubyt[int(a)]=b.upper() if not b.startswith('@') else '@'+b[1:].upper()
RF=json.load(open(os.path.join(HERE,'..','en','ruby_font3x5.json')))
def ruby_glyph(chunk):
    chunk=chunk.ljust(4)
    rows=[0]*8
    for k,ch in enumerate(chunk):
        g=RF[ch]
        for r in range(5):
            for c in range(3):
                if g[r][c]=='1':
                    x=k*4+c;rows[r+1]|=1<<(15-x)
    return bytes([x>>8 for x in rows])+bytes([x&255 for x in rows])
rfont=bytearray(lzp.dec(bytes(rom[RUBY_OFF:])))
rcodes={};rchunks=[]
def ruby_opcoes(t,maxc):
    """cortes possiveis em celulas de 4 letras: nunca ha folga dentro de uma palavra, so 1 a 4 espacos entre elas"""
    ws=t.split(' ');op=['']
    for k,w in enumerate(ws):
        op=[o+(' '*g)+w for o in op for g in ((0,1) if k==0 else (1,2,3,4))]
    op={tuple(o[i:i+4].rstrip() for i in range(0,len(o),4)) for o in op if len(o)<=4*maxc}
    return sorted(op,key=lambda c:(len(c),c)) or [tuple(t[i:i+4].rstrip() for i in range(0,len(t),4))]
def ruby_plano(ts):
    """escolhe um corte por leitura para caber em 208 glifos (busca local)"""
    from collections import Counter
    import random
    op={t:ruby_opcoes(t,max(-(-len(t)//4)+1,2)) for t in sorted(set(ts))};best=None
    for semente in range(40):
        rnd=random.Random(semente);es={t:rnd.choice(o) if semente else o[0] for t,o in op.items()}
        n=Counter(c for x in es.values() for c in set(x) if c);ordem=list(op)
        for _ in range(12):
            mud=0;rnd.shuffle(ordem)
            for t in ordem:
                for c in set(es[t]):
                    if c:n[c]-=1
                m=min(op[t],key=lambda x:(sum(n[c]==0 for c in set(x) if c),len(x),x[0][:1] in ('',' '),x))
                mud+=m!=es[t];es[t]=m
                for c in set(m):
                    if c:n[c]+=1
            if not mud:break
        g=sum(v>0 for v in n.values())
        if best is None or g<best[0]:best=(g,dict(es))
    return best[1]
RPLANO=ruby_plano([x.lstrip('@') for x in rubyt.values()])
def ruby_chunks(t): return list(RPLANO[t])
def ruby_cell(ch):
    if ch not in rcodes:
        rcodes[ch]=len(rcodes);assert len(rcodes)<=208,'glifos de ruby demais'
        rfont[rcodes[ch]*16:rcodes[ch]*16+16]=ruby_glyph(ch)
    return 0x2000|rcodes[ch]
def ruby_apply(i,txt):
    """intercala r-words a cada 2 caracteres; celulas que faltam vao depois do fim, sobre espacos"""
    ch=ruby_chunks(rubyt[i].lstrip('@'))
    n=len(txt);cells=max((n+1)//2,len(ch))
    ch+=['']*(cells-len(ch))
    bb=[]
    for k,x in enumerate(txt):
        if k%2==0 and ch[k//2]: bb.append(ruby_cell(ch[k//2]))
        bb.append(x)
    for e in range((n+1)//2,cells): bb+=[ruby_cell(ch[e]),cmap[' ']]
    return bb
# --- strings
def encode(t):
    ws=[];i=0
    while i<len(t):
        for tok in ('{L}','{R}','<<','>>'):
            if t.startswith(tok,i): ws.append(cmap[tok]);i+=len(tok);break
        else:
            ws.append(cmap[t[i]]);i+=1
    return ws
pos=STR_START;newoffs=[];cache={}
for i,ws in enumerate(orig):
    if i in tr and tr[i].startswith('{S}'):   # etiqueta de tecnica: mantem o recuo de [kB0] do original
        body=encode(tr[i][3:])
        k=max(0,(28-len(body))//4)          # centraliza: cada [kB0] ocupa 2 colunas
        if i in rubyt:
            body=ruby_apply(i,body)
        w=[0x10B0]*k+body
    else:
        w=encode(tr[i]) if i in tr else ws
        if i in tr and i in rubyt:
            st=0
            if not rubyt[i].startswith('@'):
                st=1+max(w.index(x) for x in (cmap['{L}'],cmap['<<']) if x in w[:12]) if (cmap['{L}'] in w[:12] or cmap['<<'] in w[:12]) else 0
                st=1+min(w.index(x) for x in (cmap['{L}'],cmap['<<']) if x in w)
            en=len(w)-1 if st else min(len(w),(st+4))
            if not st:
                nm=w.index(cmap[' ']) if cmap[' '] in w else 4
                en=nm
            txt=w[st:en]
            bb=ruby_apply(i,txt)
            w=w[:st]+bb+w[en:]
    key=tuple(w)
    if key in cache: newoffs.append(cache[key]);continue
    cache[key]=0x8000|(pos-BASE)&0x7fff
    newoffs.append(cache[key])
    b=b''.join(x.to_bytes(2,'little') for x in w)+b'\xff\xff'
    assert pos+len(b)<=STR_END,'sem espaco'
    rom[pos:pos+len(b)]=b;pos+=len(b)
for i,o in enumerate(newoffs): rom[PTR+2*i:PTR+2*i+2]=o.to_bytes(2,'little')
print('strings: %d traduzidas, usados %d B (disp. %d)'%(len(tr),pos-STR_START,STR_END-STR_START))
renc=pad_to(lzp.enc(bytes(rfont)),RUBY_MAX)
rom[RUBY_OFF:RUBY_OFF+RUBY_MAX]=renc
print('ruby: %d glifos romaji, bloco %d B'%(len(rcodes),len(renc)))
rom[0x7FD7]=0x0C   # tamanho da ROM no cabecalho: 4 MB
rom[0x3FFFFF]=0xFF # forca o IPS a estender o arquivo ate 4 MB
rom[0x7FDC:0x7FE0]=bytes(4)
ck=sum(rom)&0xFFFF
rom[0x7FDC:0x7FDE]=((ck^0xFFFF)).to_bytes(2,'little');rom[0x7FDE:0x7FE0]=ck.to_bytes(2,'little')
open(sys.argv[2],'wb').write(rom)
