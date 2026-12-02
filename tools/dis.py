import sys
# 65816 disassembler minimal; modes: imp,acc,imm(M),immX,imm8,dp,dpx,dpy,abs,abx,aby,lng,lnx,ind,inx,iny,idl,ily,dpi,sr,sry,rel,rll,blk,abi,ail,abxi,pea,pei,pc
N={}
def d(op,m,mode):N[op]=(m,mode)
ALU=['ORA','AND','EOR','ADC','STA','LDA','CMP','SBC']
# group1 (cc=01)
g1=['dpxi','sr','dp','dpil','imm','abs','lng','sry']
g1m={0:'inx',1:'sr',2:'dp',3:'idl',4:'immM',5:'abs',6:'lng',7:'?'}
for i,a in enumerate(ALU):
    base=i*32
    for opc,mode in ((0x01,'inx'),(0x03,'sr'),(0x05,'dp'),(0x07,'idl'),(0x09,'immM'),(0x0D,'abs'),(0x0F,'lng'),
                     (0x11,'iny'),(0x13,'sry'),(0x15,'dpx'),(0x17,'ily'),(0x19,'aby'),(0x1D,'abx'),(0x1F,'lnx'),(0x12,'dpi')):
        d(base+opc,a,mode)
d(0x89,'BIT','immM');d(0x92,'STA','dpi')
for op,m,mode in [
(0x00,'BRK','imm8'),(0x02,'COP','imm8'),(0x04,'TSB','dp'),(0x0C,'TSB','abs'),(0x14,'TRB','dp'),(0x1C,'TRB','abs'),
(0x06,'ASL','dp'),(0x0A,'ASL','acc'),(0x0E,'ASL','abs'),(0x16,'ASL','dpx'),(0x1E,'ASL','abx'),
(0x26,'ROL','dp'),(0x2A,'ROL','acc'),(0x2E,'ROL','abs'),(0x36,'ROL','dpx'),(0x3E,'ROL','abx'),
(0x46,'LSR','dp'),(0x4A,'LSR','acc'),(0x4E,'LSR','abs'),(0x56,'LSR','dpx'),(0x5E,'LSR','abx'),
(0x66,'ROR','dp'),(0x6A,'ROR','acc'),(0x6E,'ROR','abs'),(0x76,'ROR','dpx'),(0x7E,'ROR','abx'),
(0x08,'PHP','imp'),(0x28,'PLP','imp'),(0x48,'PHA','imp'),(0x68,'PLA','imp'),(0x5A,'PHY','imp'),(0x7A,'PLY','imp'),(0xDA,'PHX','imp'),(0xFA,'PLX','imp'),
(0x0B,'PHD','imp'),(0x2B,'PLD','imp'),(0x4B,'PHK','imp'),(0x6B,'RTL','imp'),(0x8B,'PHB','imp'),(0xAB,'PLB','imp'),
(0x10,'BPL','rel'),(0x30,'BMI','rel'),(0x50,'BVC','rel'),(0x70,'BVS','rel'),(0x80,'BRA','rel'),(0x90,'BCC','rel'),(0xB0,'BCS','rel'),(0xD0,'BNE','rel'),(0xF0,'BEQ','rel'),(0x82,'BRL','rll'),
(0x18,'CLC','imp'),(0x38,'SEC','imp'),(0x58,'CLI','imp'),(0x78,'SEI','imp'),(0xB8,'CLV','imp'),(0xD8,'CLD','imp'),(0xF8,'SED','imp'),
(0x1A,'INC','acc'),(0x3A,'DEC','acc'),(0xE6,'INC','dp'),(0xEE,'INC','abs'),(0xF6,'INC','dpx'),(0xFE,'INC','abx'),
(0xC6,'DEC','dp'),(0xCE,'DEC','abs'),(0xD6,'DEC','dpx'),(0xDE,'DEC','abx'),
(0xE8,'INX','imp'),(0xC8,'INY','imp'),(0xCA,'DEX','imp'),(0x88,'DEY','imp'),
(0x20,'JSR','abs'),(0x22,'JSL','lng'),(0x4C,'JMP','abs'),(0x5C,'JML','lng'),(0x6C,'JMP','ail'),(0x7C,'JMP','abxi'),(0xDC,'JML','ail'),(0xFC,'JSR','abxi'),
(0x60,'RTS','imp'),(0x40,'RTI','imp'),
(0xA0,'LDY','immX'),(0xA2,'LDX','immX'),(0xC0,'CPY','immX'),(0xE0,'CPX','immX'),
(0xA4,'LDY','dp'),(0xAC,'LDY','abs'),(0xB4,'LDY','dpx'),(0xBC,'LDY','abx'),
(0xA6,'LDX','dp'),(0xAE,'LDX','abs'),(0xB6,'LDX','dpy'),(0xBE,'LDX','aby'),
(0x84,'STY','dp'),(0x8C,'STY','abs'),(0x94,'STY','dpx'),(0x86,'STX','dp'),(0x8E,'STX','abs'),(0x96,'STX','dpy'),
(0x64,'STZ','dp'),(0x74,'STZ','dpx'),(0x9C,'STZ','abs'),(0x9E,'STZ','abx'),
(0xC4,'CPY','dp'),(0xCC,'CPY','abs'),(0xE4,'CPX','dp'),(0xEC,'CPX','abs'),
(0x24,'BIT','dp'),(0x2C,'BIT','abs'),(0x34,'BIT','dpx'),(0x3C,'BIT','abx'),
(0xAA,'TAX','imp'),(0xA8,'TAY','imp'),(0x8A,'TXA','imp'),(0x98,'TYA','imp'),(0x9A,'TXS','imp'),(0xBA,'TSX','imp'),(0x9B,'TXY','imp'),(0xBB,'TYX','imp'),
(0x5B,'TCD','imp'),(0x7B,'TDC','imp'),(0x1B,'TCS','imp'),(0x3B,'TSC','imp'),(0xEB,'XBA','imp'),(0xFB,'XCE','imp'),
(0xC2,'REP','imm8'),(0xE2,'SEP','imm8'),(0xEA,'NOP','imp'),(0xCB,'WAI','imp'),(0xDB,'STP','imp'),(0x42,'WDM','imm8'),
(0xF4,'PEA','abs'),(0xD4,'PEI','dp'),(0x62,'PER','rll'),(0x44,'MVP','blk'),(0x54,'MVN','blk')]:
    d(op,m,mode)
def dis(r,start,count,m=1,x=1,bank=None):
    # start = file offset; retorna lista de linhas; assume LoROM
    out=[];i=start
    for _ in range(count):
        if i>=len(r):break
        op=r[i];ent=N.get(op)
        pc=0x8000+(i&0x7FFF);bk=0x80+(i>>15)
        if not ent:
            out.append(('%02X:%04X  %02X        .db $%02X'%(bk,pc,op,op)));i+=1;continue
        mn,mode=ent
        ln={'imp':1,'acc':1,'imm8':2,'dp':2,'dpx':2,'dpy':2,'dpi':2,'idl':2,'ily':2,'inx':2,'iny':2,'sr':2,'sry':2,'rel':2,'abs':3,'abx':3,'aby':3,'ail':3,'abxi':3,'rll':3,'blk':3,'lng':4,'lnx':4}.get(mode)
        if mode=='immM':ln=2 if m else 3
        if mode=='immX':ln=2 if x else 3
        b=r[i+1:i+ln];v=int.from_bytes(b,'little')
        if mode in('imp','acc'):s=''
        elif mode in('imm8',):s='#$%02X'%v
        elif mode in('immM','immX'):s='#$%0*X'%(2*(ln-1),v)
        elif mode=='dp':s='$%02X'%v
        elif mode=='dpx':s='$%02X,X'%v
        elif mode=='dpy':s='$%02X,Y'%v
        elif mode=='dpi':s='($%02X)'%v
        elif mode=='idl':s='[$%02X]'%v
        elif mode=='ily':s='[$%02X],Y'%v
        elif mode=='inx':s='($%02X,X)'%v
        elif mode=='iny':s='($%02X),Y'%v
        elif mode=='sr':s='$%02X,S'%v
        elif mode=='sry':s='($%02X,S),Y'%v
        elif mode=='rel':
            t=(pc+2+(v-256 if v>127 else v))&0xFFFF;s='$%04X'%t
        elif mode=='rll':
            t=(pc+3+(v-65536 if v>32767 else v))&0xFFFF;s='$%04X'%t
        elif mode=='abs':s='$%04X'%v
        elif mode=='abx':s='$%04X,X'%v
        elif mode=='aby':s='$%04X,Y'%v
        elif mode=='ail':s='($%04X)'%v
        elif mode=='abxi':s='($%04X,X)'%v
        elif mode=='lng':s='$%06X'%v
        elif mode=='lnx':s='$%06X,X'%v
        elif mode=='blk':s='$%02X,$%02X'%(b[1],b[0])
        out.append('%02X:%04X  %-8s  %s %s'%(bk,pc,b.hex() if False else r[i:i+ln].hex(),mn,s))
        if mn=='REP':
            if v&0x20:m=0
            if v&0x10:x=0
        if mn=='SEP':
            if v&0x20:m=1
            if v&0x10:x=1
        i+=ln
    return out
if __name__=='__main__':
    r=open(sys.argv[1],'rb').read();st=int(sys.argv[2],16);n=int(sys.argv[3])
    m=int(sys.argv[4]) if len(sys.argv)>4 else 1;x=int(sys.argv[5]) if len(sys.argv)>5 else 1
    print('\n'.join(dis(r,st,n,m,x)))
