import re,json,struct,collections
exec(open('th_map.py').read().split("print('bad'")[0])   # reuse TH parse (TH dict, kmap, pair)
N=open('yy93/yy93.sfc','rb').read()
def w93(o):
    w=[]
    while True:
        x=N[o]|N[o+1]<<8;o+=2
        if x==0xFFFF:break
        w.append(x)
    return w
# 1993 strings from pointer table $87:CDDB -> file 0x3CDDB, strings in bank 87 (file 0x38000+addr-0x8000)
S93=[]
for i in range(291):
    p=N[0x3CDDB+2*i]|N[0x3CDDB+2*i+1]<<8
    S93.append(w93(0x38000+p-0x8000))
print(len(S93),S93[7])
def skel(ws): return tuple(w if not (0x1000<=w<0x2000) else 'K' for w in ws)
thskel=collections.defaultdict(list)
for n,(ws,com) in TH.items(): thskel[skel(ws)].append(n)
m=0;unm=[]
for i,ws in enumerate(S93):
    if skel(ws) in thskel: m+=1
    else: unm.append(i)
print('structural matches',m,'of',len(S93))

# kana map from TH
kana={}
def toks(com):
    t=[];i=0;com=com.strip()
    while i<len(com):
        m=re.match(r'<\$([0-9A-F]{2})>',com[i:])
        if m:t.append(('b',int(m.group(1),16)));i+=m.end()
        else:t.append(('c',com[i]));i+=1
    return t
for n,(ws,com) in TH.items():
    tk=toks(com);ti=0;ok=True;pend=[]
    for w in ws:
        if w in(0x0A,0x0B):
            if ti<len(tk) and tk[ti][0]=='c' and tk[ti][1] in '『』':ti+=1
            continue
        if 0x2000<=w<0x3000:
            if ti+1<len(tk) and tk[ti]==('b',w&255) and tk[ti+1]==('b',w>>8):ti+=2
            else:ok=False;break
        elif 0x1000<=w<0x2000:
            ti+=1
        else:
            if ti<len(tk) and tk[ti][0]=='c': pend.append((w,tk[ti][1]))
            elif ti<len(tk) and tk[ti][0]=='b': pend.append((w,'<$%02X>'%tk[ti][1]))
            ti+=1
    if ok:
        for w,c in pend: kana.setdefault(w,collections.Counter())[c]+=1
kmapc={w:c.most_common(1)[0][0] for w,c in kana.items()}
print('kana codes',len(kmapc), 'conflicts',[ (hex(w),dict(c)) for w,c in kana.items() if len(c)>1][:10])
# 1993 kanji map
K93=collections.defaultdict(collections.Counter)
for i,ws in enumerate(S93):
    sk=skel(ws)
    for n in thskel.get(sk,[]):
        tws=TH[n][0]
        for a,b in zip(ws,tws):
            if 0x1000<=a<0x2000:
                ch=kmap_th=None
                for ch in kmap.get(b,[]): K93[a][ch]+=1
print('1993 kanji codes mapped',len(K93),'ambig',sum(len(v)>1 for v in K93.values()))
def dec93(ws):
    out=[]
    for w in ws:
        if w==0x0A: out.append('『')
        elif w==0x0B: out.append('』')
        elif 0x2000<=w<0x3000: out.append('<r%02X>'%(w&255))
        elif 0x1000<=w<0x2000: out.append(K93[w].most_common(1)[0][0] if w in K93 else '[k%02X]'%(w&255))
        else: out.append(kmapc.get(w,'<%02X>'%w))
    return ''.join(out)
res=[(i,dec93(ws)) for i,ws in enumerate(S93)]
open('s93_decoded.txt','w',encoding='utf-8').write('\n'.join('%03d %s'%x for x in res))
unk=sum(1 for _,s in res if '[k' in s or re.search(r'<[0-9A-F]{2}>',s))
print('strings with unknown',unk)
print('\n'.join('%03d %s'%x for x in res[:25]))
json.dump({'kana':{hex(w):c for w,c in kmapc.items()}},open('kana93.json','w'),ensure_ascii=False)
