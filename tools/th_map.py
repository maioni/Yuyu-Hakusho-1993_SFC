import re,struct,json
r=open('/mnt/user-data/uploads/Yuu_Yuu_Hakusho_-_Tokubetsu_Hen__Japan_.sfc','rb').read()
txt=open('/mnt/user-data/uploads/battle_text.txt',encoding='utf-8').read()
blocks=re.findall(r'//POINTER #(\d+) @ \$([0-9A-F]+) - STRING #\d+ @ \$([0-9A-F]+)\n\n#WRITE\(Ptr, \$[0-9A-F]+\)\n//(.*?)<end>',txt)
print(len(blocks))
def words(o):
    w=[]
    while True:
        x=r[o]|r[o+1]<<8;o+=2
        if x==0xFFFF:break
        w.append(x)
    return w
kmap={}   # TH 10yy -> kanji
pair={}   # 20xx -> kanji
bad=0;TH={}
for n,p,s,com in blocks:
    ws=words(int(s,16)); TH[int(n)]=(ws,com)
    # tokenise comment
    toks=[];i=0
    com=com.strip()
    while i<len(com):
        m=re.match(r'<\$([0-9A-F]{2})>',com[i:])
        if m: toks.append(('b',int(m.group(1),16)));i+=m.end()
        else: toks.append(('c',com[i]));i+=1
    # walk words
    ti=0;ok=True;seq=[]
    for w in ws:
        if w in(0x000A,0x000B): 
            # '『' '』' chars in comment
            if ti<len(toks) and toks[ti][0]=='c' and toks[ti][1] in '『』': ti+=1
            continue
        if 0x2000<=w<0x3000:
            # two byte tokens
            if ti+1<len(toks) and toks[ti]==('b',w&255) and toks[ti+1]==('b',w>>8): ti+=2; seq.append(('r',w))
            else: ok=False;break
        elif 0x1000<=w<0x2000:
            if ti<len(toks) and toks[ti][0]=='c': seq.append(('k',w,toks[ti][1]));ti+=1
            else: ok=False;break
        else:
            ti+=1
    if not ok: bad+=1;continue
    last=None
    for it in seq:
        if it[0]=='r': last=it[1]
        else:
            kmap.setdefault(it[1],set()).add(it[2])
            if last is not None: pair.setdefault(last,set()).add(it[2])
            last=None
print('bad',bad,'kmap',len(kmap),'conflicts',sum(len(v)>1 for v in kmap.values()),'pair',len(pair),'pconf',sum(len(v)>1 for v in pair.values()))
json.dump({'k':{hex(a):list(b) for a,b in kmap.items()},'p':{hex(a):list(b) for a,b in pair.items()}},open('th_map.json','w'),ensure_ascii=False)
print([ (hex(a),list(b)) for a,b in list(pair.items())[:15]])
