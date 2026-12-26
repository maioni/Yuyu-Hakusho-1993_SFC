"""Grava as BGMs pelo teste de som: python3 rec_bgm.py 93|94 n0 n1 segundos"""
import sys,ctypes,wave,time
sys.path.insert(0,'/tmp/emu')
import emu as e, numpy as np
AUD=[]
def _abt(d,n): AUD.append(np.ctypeslib.as_array(d,shape=(n*2,)).copy());return n
e.abc=e.ABT(_abt);e.L.retro_set_audio_sample_batch(e.abc)
g,n0,n1,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
ROM={'93':'/tmp/b20/ptBR.sfc','94':'/tmp/pal/s94pt10.sfc'}[g]
ST={'93':'/tmp/msu/snd93.st','94':'/tmp/msu/snd94.st'}[g]
VAR={'93':0x246,'94':0x1c}[g]
for n in range(n0,n1):
    t=time.time()
    e.load(ROM);e.load_state(ST);e.run(1)
    e.press('DOWN',6,30)
    if g=='93': e.press('DOWN',6,30)
    ctypes.memmove(e.L.retro_get_memory_data(2)+VAR,bytes([n,0]),2)
    e.run(4);AUD.clear();e.run(6,1<<e.B['A'])
    e.run(int(secs*60.0988))
    a=np.concatenate(AUD)
    with wave.open(f'/tmp/msu/raw/{g}_{n:02d}.wav','wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(32040);w.writeframes(a.astype(np.int16).tobytes())
    e.shot(f'/tmp/msu/raw/{g}_{n:02d}.png')
    print(g,n,len(a)//2/32040,'s',round(time.time()-t,1),'s real',flush=True)
