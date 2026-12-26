#!/usr/bin/env python3
"""Insere o roteiro do modo historia (abertura, cenas, encerramento) traduzido.
uso: build_story.py <rom_entrada> <rom_saida> <en|pt>
- le story/story_tr.tsv (chave cena.pagina <TAB> EN <TAB> PT-BR)
- reescreve o script do banco $8C (0x610A2..0x65664), com quebra de linha manual (28 colunas), atrasos maiores
- recria a fonte do modo historia (copia em $C0:E000) com glifos latinos nos codigos de kana nao mais usados
"""
import sys,os,re,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp,story
BASE=0x60000
SCRIPT_END=0x65664            # depois disso vem codigo do motor: nao mexer
FREE2=(0x677C4,0x68000)       # area livre no fim do banco
NB=0x200000
SB=0x3E8000                 # roteiro no banco $FE: arquivo SB+ptr (ptr>=0x8000 -> 0x3F0000...)
BANK_SCRIPT=0xFE
FONT_ROM=NB+0x6000            # fonte do modo historia ($C0:E000)
COLS=27
LANG=sys.argv[3] if len(sys.argv)>3 else 'en'
COL=1 if LANG=='en' else 2
rom=bytearray(open(sys.argv[1],'rb').read())
orig=bytes(JP_ if False else rom)
FONT0=lzp.dec(orig[0x1A2CCC:0x1A2CCC+2154]) if False else None

# ---------- fonte original de kana (stream original em 0x1A2CCC; o jogo ainda a le de la no ROM JP; aqui usamos a copia em $C0:E000 se existir)
JP=open(sys.argv[4] if len(sys.argv)>4 else '/tmp/y93/yy93/yy93.sfc','rb').read()
font=bytearray(lzp.dec(JP[0x1A2CCC:]))
assert len(font)==3328,len(font)
font+=bytes(3840-len(font))

# ---------- traducoes
tr={}
for ln in open(os.path.join(HERE,'..','story','story_tr.tsv'),encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln.strip() or ln.startswith('#'):continue
    p=ln.split('\t')
    assert len(p)>=3,ln[:60]
    tr[p[0]]=p[COL]
# cena 4 (depois da luta com o Kurama): as imagens nao esperam pelo texto. Se uma fala dura mais que o intervalo do jogo
# japones, o pedido da fala seguinte perde-se e dai em diante tudo atrasa. chave = 1a pagina da fala; valor = quadros ate a proxima
TEMPO=json.load(open(os.path.join(HERE,'..','story','tempo_cena4.json')))
def norm(t):
    t=re.sub(r'\.{3,}','...',t)
    return t

# ---------- paginas
def split_units(toks):
    out=[];cur=[]
    for k in toks:
        if k[0] in('G','SP','NL','MODE','GRP'):cur.append(k)
        else:
            if cur:out.append(('T',cur));cur=[]
            out.append(('C',k[1]))
    if cur:out.append(('T',cur))
    return out
def pages_of(i):
    p=story.ptrs(orig)
    s=BASE+p[i]-0x8000
    e=BASE+(p[i+1] if i+1<len(p) else SCRIPT_END-BASE+0x8000)-0x8000
    us=split_units(story.tokenize(orig[s:e]))
    out=[];cur=[]
    for u in us:
        cur.append(u)
        if u[0]=='C' and u[1][:1] in(b'\x00',b'\x01'):
            out.append(cur);cur=[]
    if cur:out.append(cur)
    return out
NSC=58
PAGES=[pages_of(i) for i in range(NSC)]

# ---------- creditos (cena 57, paginas 12..70): so linhas listadas mudam; '=' mantem a linha original
def lines_of(page):
    """tokens de texto da pagina -> lista de linhas (lista de tokens), separadas por NL"""
    lines=[[]]
    for u in page:
        if u[0]=='T':
            for k in u[1]:
                if k[0]=='NL':lines.append([])
                else:lines[-1].append(k)
    return lines

# ---------- alocacao de glifos
def used_codes_of_tokens(toks):
    s=set()
    for k in toks:
        if k[0]=='G' and (k[2]==0 or k[1]<0x30) and k[1]>=0x10 and k[1]!=0x30:s.add(k[1])
    return s
kept=set()
spec={}        # (cena,pagina) -> texto
credit={}
for i in range(NSC):
    for n,pg in enumerate(PAGES[i]):
        key='%d.%d'%(i,n)
        has_text=any(u[0]=='T' for u in pg)
        if not has_text:continue
        if key in tr:
            if i==57 and n>=12:
                credit[(i,n)]=norm(tr[key]).split('\\n')
                lines=lines_of(pg)
                ne=[l for l in lines if l]
                cl=credit[(i,n)]
                assert len(cl)==len(ne),(key,len(cl),len(ne))
                for l,c in zip(ne,cl):
                    if c=='=':kept|=used_codes_of_tokens(l)
            else:
                spec[(i,n)]=norm(tr[key])
        else:
            if i==57 and n>=71:continue   # codigo do motor
            for u in pg:
                if u[0]=='T':kept|=used_codes_of_tokens(u[1])
            if i<57 or n<12 or True: print('SEM TRADUCAO',key,file=sys.stderr)
allchars=set()
for t in spec.values():allchars|=set(t)
for cl in credit.values():
    for c in cl:
        if c!='=':allchars|=set(c)
allchars.discard('\n')
need=sorted(allchars)
free=[c for c in list(range(0x31,0x100))+list(range(0x10,0x30)) if c not in kept]
assert len(free)>=len(need),(len(free),len(need))
cmap={' ':0x30}
GL=json.load(open(os.path.join(HERE,'..','en','latin_glyphs.json')))
def glyph(ch):
    if ch in GL:return bytes.fromhex(GL[ch])
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf',16)
    im=Image.new('1',(8,16),0);ImageDraw.Draw(im).text((0,0),ch,font=f,fill=1)
    if im.getbbox():
        return bytes(sum((im.getpixel((x,y))&1)<<(7-x) for x in range(8)) for y in range(16))
    raise SystemExit('glifo ausente: %r'%ch)
fi=iter(free)
for ch in need:
    if ch==' ':continue
    c=next(fi);cmap[ch]=c
    font[(c-0x10)*16:(c-0x10)*16+16]=glyph(ch)
# glifos livres que sobraram nao precisam ser limpos

json.dump({**{v:k for k,v in cmap.items()}},open(os.environ.get('STORY_MAP',os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])),'mapa_%s.json'%LANG)),'w'))   # para tools/check_story.py
# ---------- codificacao
def enc_chars(s):
    return bytes(cmap[c] for c in s)
def wrap(text,indent,startcol=0):
    """quebra por palavras; devolve lista de linhas (str). indent: colunas de recuo nas linhas seguintes"""
    words=text.split(' ')
    if text.startswith(' '):words=[' '+text[1:].split(' ')[0]]+text[1:].split(' ')[1:]
    lines=[];cur=''
    for w in words:
        width=COLS-startcol if not lines else COLS-indent
        cand=w if not cur else cur+' '+w
        if len(cand)<=width:cur=cand
        else:
            if cur or startcol:lines.append(cur)      # palavra inteira para a linha de baixo (nunca partida, nem a pontuacao colada a ela)
            cur=w.lstrip(' ')
            assert len(cur)<=COLS-indent,cur
    lines.append(cur)
    return lines
def delay_bytes(nchars,floor=0):
    frames=max(30+3*nchars,floor) if not os.environ.get('EXACT') else max(floor,1)
    out=bytearray()
    while frames>0:
        d=min(frames,255);out+=bytes([6,d]);frames-=d
    return bytes(out)
def encode_lines(lines,indent):
    out=bytearray([7])
    for k,l in enumerate(lines):
        if k:
            out.append(4)
            if indent:out+=bytes([2]*indent)
        out+=enc_chars(l)
    return bytes(out)
SPEAKER=re.compile(r'^([A-Z][A-Za-z\- .\']{1,24}|[A-Za-zÀ-ú ]{1,24}): ')
stats={'pages':0,'multi':0}
def encode_page(i,n,pg,text,state):
    """state['lines']: linhas ja usadas na janela atual"""
    pre=[];speed=None;mid=[];tail=[]
    us=pg
    tidx=[k for k,u in enumerate(us) if u[0]=='T']
    first,last=tidx[0],tidx[-1]
    for k,u in enumerate(us):
        if u[0]=='NL' and k>last:tail.append(u[1]);continue
        if u[0]!='C':continue
        c=u[1]
        if k<first:pre.append(c)
        elif k>last:tail.append(c)
        else:
            if c[0]==6:continue
            if c[0]==0xf and c[1]==1:
                if speed is None:speed=c
                continue
            mid.append(c)
    if speed is None:
        for c in pre:
            if c[0]==0xf and c[1]==1:speed=c
    pre=[c for c in pre if not(c[0]==0xf and c[1]==1)]
    if speed is not None:
        speed=bytes([0xf,1,max(2,speed[2]//2)])
    term=tail[-1] if tail else b'\x00'
    others=[c for c in tail[:-1] if c[0]!=6]
    tk=us[last][1];nl=0
    while nl<len(tk) and tk[-1-nl][0]=='NL':nl+=1
    others=[b'\x04']*nl+others
    m=SPEAKER.match(text)
    if m:
        # mesmo falante continuando na mesma linha (pagina anterior nao limpou a janela): nao repete o nome
        if state.get('midline') and state['lines']>0 and m.group(1)==state.get('spk'):
            text=' '+text[m.end():];m=None
        else:state['spk']=m.group(1)
    indent=1 if m else 0
    if state.get('midline') and state['lines']>0 and not m and text[:1] not in ' "' and state.get('last')!=' ':
        text=' '+text  # continuacao na mesma linha: separa da pagina anterior
    state['last']=text[-1:]
    sc=state.get('col',0) if (state.get('midline') and state['lines']>0 and not m) else 0
    if sc and state.get('ind') and state['lines']-1+len(wrap(text,1,sc))<=4:indent=1      # continuacao da fala: mantem o recuo
    lines=wrap(text,indent,sc)
    if state['lines'] and state['lines']+min(4,len(lines))-(1 if sc else 0)>4:   # nao cabe: janela nova, quebrada de novo a partir da coluna 0
        limpa=True;sc=0;text=text.lstrip(' ')
        if not m:indent=0
        lines=wrap(text,indent,0)
    else:limpa=False
    state['ind']=indent
    # duracao da pagina original (esperas + digitacao): a traducao nunca fica mais rapida que o japones
    spd0=state.get('jpspd',4);njp=0;wjp=0
    for u in us:
        if u[0]=='T':njp+=sum(1 for k in u[1] if k[0]=='G')
        elif u[0]=='C':
            c=u[1]
            if c[0]==6:wjp+=c[1]
            elif c[0]==0xf and c[1]==1:spd0=c[2]
    state['jpspd']=spd0
    spd1=speed[2] if speed else state.get('enspd') or max(2,spd0//2)
    # a digitacao nao pode demorar mais que a do japones (a cena tem tempo fixo): acelera se preciso
    nall=sum(len(l) for l in lines)
    if nall*spd1*2>njp*spd0 and njp:
        spd1=max(1,(njp*spd0)//(2*nall));speed=bytes([0xf,1,spd1])
    state['enspd']=spd1
    floor=wjp+njp*spd0-nall*spd1
    lim=state.get('lim')
    if lim:
        lim=max(12,lim*nall//max(1,state['limn']))
        spd1=max(1,min(spd1,lim*55//(100*max(1,nall))));speed=bytes([0xf,1,spd1]);state['enspd']=spd1
        lim=max(4,lim-nall*spd1)
    # divide em telas de 4 linhas
    chunks=[lines[k:k+4] for k in range(0,len(lines),4)]
    out=bytearray()
    # janela: se estoura 4 linhas, limpa antes
    if limpa:
        out+=bytes([1]);state['lines']=0
    for c in pre:out+=c
    if speed:out+=speed
    for c in mid:out+=c
    for ci,ch in enumerate(chunks):
        ind=indent if ci==0 else 0
        out+=encode_lines(ch,indent if ci==0 else 0) if ci==0 else encode_lines(ch,0)
        nch=sum(len(l) for l in ch)
        if ci<len(chunks)-1:
            assert not lim,(i,n,'fala com limite de tempo tem de caber em 4 linhas')
            out+=delay_bytes(nch)+bytes([1]);state['lines']=0
            stats['multi']+=1
        else:
            out+=delay_bytes(nch,floor) if not lim else bytes([6,min(255,max(4,min(lim,max(30+3*nch,floor))))])
            nl=any(c[0]==4 for c in others)
            if state['lines']-(1 if sc else 0)+len(ch)>=4:others=[c for c in others if c[0]!=4]   # 5a linha vazia faria a janela rolar
            for c in others:out+=c
            out+=term
            state['col']=len(ch[-1])+(indent if len(ch)>1 and ci==0 else 0)+(state.get('col',0) if (len(ch)==1 and ci==0 and sc) else 0)
            state['midline']=(term[0]!=1 and not nl)
            if term[0]==1:state['lines']=0
            else:state['lines']+=len(ch)-(1 if sc and ci==0 else 0)
    stats['pages']+=1
    return bytes(out)
def encode_credit(i,n,pg,cl):
    lines=lines_of(pg)
    out=bytearray()
    ci=0
    # reconstroi: cada linha original (nao vazia) -> substituida/mantida; NL entre linhas como no original
    first=True
    segs=[]
    for k,l in enumerate(lines):
        if l:
            c=cl[ci];ci+=1
            if c=='=':b=story.serialize(l)
            else:b=bytes([7])+enc_chars(c)
        else:b=b''
        segs.append(b)
    body=bytearray()
    for k,b in enumerate(segs):
        if k:body.append(4)
        body+=b
    # controles: tudo o que nao e texto, na ordem original
    pre=bytearray();post=bytearray();seen=False
    for u in pg:
        if u[0]=='T':seen=True
        else:
            (post if seen else pre).extend(u[1])
    return bytes(pre)+bytes(body)+bytes(post)

state={'lines':0}
new=[]
POFF={}
for i in range(NSC):
    b=bytearray()
    if i!=0 and False:pass
    state['lines']=0
    for n,pg in enumerate(PAGES[i]):
        POFF[(i,n)]=len(b)
        if n==0 or PAGES[i][n-1][-1][1][:1]==b'\x00':            # comeca uma fala nova (ate ao proximo 00)
            fim=next(k for k in range(n,len(PAGES[i])) if k==len(PAGES[i])-1 or PAGES[i][k][-1][1][:1]==b'\x00')
            q=TEMPO.get('%d.%d'%(i,n))
            state['lim']=q-10 if q else None                     # 10 quadros: limpar a janela e folga
            state['limn']=sum(len(spec[(i,k)]) for k in range(n,fim+1) if (i,k) in spec)
        if i==57 and n>=71:
            b+=story.serialize([('C',u[1]) if u[0]=='C' else None for u in pg]) if False else b''
        if (i,n) in spec and str(i) not in os.environ.get('SKIP','').split(','):b+=encode_page(i,n,pg,spec[(i,n)],state)
        elif (i,n) in credit:b+=encode_credit(i,n,pg,credit[(i,n)])
        else:
            for u in pg:
                if u[0]=='C':b+=u[1]
                else:b+=story.serialize(u[1])
            # pagina sem traducao: janela termina se terminou com 01
            if pg and pg[-1][0]=='C' and pg[-1][1][:1]==b'\x01':state['lines']=0
    new.append(bytes(b))
# a cena 57 inclui o codigo do motor depois da pagina 70? nao: SCRIPT_END fecha a cena 57 (codigo fica fora)
total=sum(len(x) for x in new)
avail=SCRIPT_END-(BASE+0x10A2-0x1000+0x0) if False else SCRIPT_END-0x610A2
print('script: %d B (original %d B, disponivel %d B + %d B livres)'%(total,SCRIPT_END-0x610A2,SCRIPT_END-0x610A2,FREE2[1]-FREE2[0]),file=sys.stderr)
# ---------- posiciona as cenas: roteiro movido para o banco $C1 (arquivo 0x200000+ptr); o motor le via trampolins
SITES=[0x601db,0x60223,0x60270,0x602c3,0x602e5,0x602fb,0x60347,0x60497,0x60558,0x605c8,0x605e1,0x60610,0x60706]
# so as leituras do interpretador de texto; as do leitor de sprites ($8C:88F7, 0x608f7+) leem dados fixos do banco $0C (arco-iris/gelo do final)
TR=0x677C4
tramp={}
t=TR
for a_ in SITES:
    assert rom[a_]==0xBD and rom[a_+2]==0,hex(a_)
    k=rom[a_+1]
    if k not in tramp:
        tramp[k]=t
        rom[t:t+5]=bytes([0xBF,k,0x00,BANK_SCRIPT,0x60]);t+=5   # LDA $FE0000+k,X ; RTS
    ad=tramp[k]-BASE+0x8000
    rom[a_:a_+3]=bytes([0x20,ad&255,ad>>8])               # JSR tramp
LIM=0x10000
pos=0x8000;ptrs=[]
for i,b in enumerate(new):
    assert pos+len(b)<=LIM,'sem espaco para a cena %d (%d B, faltam %d)'%(i,len(b),pos+len(b)-LIM)
    rom[SB+pos:SB+pos+len(b)]=b
    ptrs.append(pos);pos+=len(b)
json.dump({'%d.%d'%k:v for k,v in POFF.items()},open('/tmp/y93/poff_%s.json'%LANG,'w'))
# o banco $C1 volta a espelhar os dados do JP (a ROM original de 2 MB espelha o banco $01 ali); o motor tem leituras
# acidentais nessa area (cena do mar/ilha) e com texto la o jogo trava dependendo do tamanho do roteiro
for off in range(0x8000,0x10000):
    if rom[0x200000+off]==0:rom[0x200000+off]=JP[off]
print('roteiro: %d B de %d B no banco $FE'%(pos-0x8000,LIM-0x8000),file=sys.stderr)
for i,pv in enumerate(ptrs):
    rom[story.TAB+2*i:story.TAB+2*i+2]=pv.to_bytes(2,'little')
# ---------- saltos fixos do motor para a cena 57 (CAST/creditos): imediatos 16 bits LDA #xxxx ; STA $0D0E
def jp_page_at(i,joff):
    o=0
    for n,pg in enumerate(PAGES[i]):
        if o==joff:return n
        for u in pg:o+=len(u[1]) if u[0]=='C' else len(story.serialize(u[1]))
    raise SystemExit('salto sem pagina: %d+%x'%(i,joff))
JP57=jp_ptr57=None
for jt,jj in ((0xCD37,0xCD37-0xCC40),(0xD50C,0xD50C-0xCC40)):
    n57=jp_page_at(57,jj)
    newv=ptrs[57]+POFF[(57,n57)]
    pat=bytes([0xA9,jt&255,jt>>8,0x8D,0x0E,0x0D])
    at=bytes(rom[0xF000:0x10000]).find(pat)
    assert at>=0,hex(jt)
    at+=0xF000
    rom[at+1]=newv&255;rom[at+2]=newv>>8
    print('salto cena 57: %04X -> %04X (pagina %d)'%(jt,newv,n57),file=sys.stderr)
# ---------- fonte
enc=lzp.enc(bytes(font))
assert len(enc)<=0x2000
rom[FONT_ROM:FONT_ROM+0x2000]=bytes(0x2000)
rom[FONT_ROM:FONT_ROM+len(enc)]=enc
print('fonte: %d glifos, %d B comprimidos; livres %d'%(len(need),len(enc),len(free)-len(need)),file=sys.stderr)
rom[0x7FDC:0x7FE0]=bytes(4)
ck=sum(rom)&0xFFFF
rom[0x7FDC:0x7FDE]=(ck^0xFFFF).to_bytes(2,'little');rom[0x7FDE:0x7FE0]=ck.to_bytes(2,'little')
open(sys.argv[2],'wb').write(rom)
print('ok',stats,file=sys.stderr)
