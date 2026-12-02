#!/usr/bin/env python3
"""Insere o texto de batalha em ingles na ROM JP do Yu Yu Hakusho (SFC 1993).
uso: build_battle_en.py <rom_jp> <saida.sfc> [ips]
1) fonte de kana (bloco LZ em 0x1A2CA4 -> tabela em +0xAE8, 16 B/codigo, 1bpp 8x16): grava glifos latinos em codigos livres
2) strings de batalha (ponteiros em 0x3CDDB, banco $87): reescreve em 0x3D021.. usando en/battle_en.tsv
"""
import sys,os,re,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
rom=bytearray(open(sys.argv[1],'rb').read())
FONT_OFF=0x1A2CCC;FONT_MAX=2154;TAB=0
PTR=0x3CDDB;NSTR=291;STR_START=0x3D021;STR_END=0x40000;BASE=0x38000
tsv=os.path.join(HERE,'..','en','battle_en.tsv')
tr={}
for ln in open(tsv,encoding='utf-8'):
    ln=ln.rstrip('\n')
    if ln.strip() and '\t' in ln:
        a,b=ln.split('\t',1);tr[int(a)]=b
# --- original strings
offs=[int.from_bytes(rom[PTR+2*i:PTR+2*i+2],'little') for i in range(NSTR)]
orig=[]
for o in offs:
    p=BASE+(o&0x7fff);ws=[]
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
need="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?.,'\"-:;&%/()~"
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
            a,b=ln.split('\t',1);rubyt[int(a)]=b.upper()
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
def ruby_words(i,nlet):
    cells=(nlet+1)//2
    t=rubyt[i];room=4*cells
    assert len(t)<=room,(i,t,room)
    t=(' '*((room-len(t))//2)+t).ljust(room)
    ws=[]
    for c in range(cells):
        ch=t[c*4:c*4+4]
        if ch not in rcodes:
            rcodes[ch]=len(rcodes);assert len(rcodes)<=208
            rfont[rcodes[ch]*16:rcodes[ch]*16+16]=ruby_glyph(ch)
        ws.append(0x2000|rcodes[ch])
    return ws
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
            rw=ruby_words(i,len(body));bb=[]
            for c,x in enumerate(body):
                if c%2==0: bb.append(rw[c//2])
                bb.append(x)
            body=bb
        w=[0x10B0]*k+body
    else:
        w=encode(tr[i]) if i in tr else ws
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
open(sys.argv[2],'wb').write(rom)
