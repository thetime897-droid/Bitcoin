# clone_story.py NAME ARBEITSORDNER ref | gen <teil>/<von> [idx,..|-] [seedversatz]   – Text: examples/NAME_script.txt (eine Zeile = ein Satz)
import sys,json,re; from pathlib import Path; NAME,WD=sys.argv[1:3]; del sys.argv[1:3]
sys.path.insert(0,'/home/user/Bitcoin/caricature-videos/tools')
import numpy as np, torch, librosa, soundfile as sf
torch.set_num_threads(4 if sys.argv[1]=='ref' else 2)
import voice_clone_best as V
from chatterbox.mtl_tts import ChatterboxMultilingualTTS, T3Cond
W=Path(WD); L=Path('/home/user/Bitcoin/caricature-videos/examples/'+NAME+'_script.txt').read_text().split('\n'); L=[x for x in L if x.strip()]
m=ChatterboxMultilingualTTS.from_pretrained(device='cpu')
src=[('/tmp/claude-0/tt/tuerkei/roh.wav','tuerkei'),('/tmp/claude-0/tt/neu/roh.wav','kipp')]; segs=[]; refs=[Path('/tmp/claude-0/tt/clone/ref.wav')]
for p,n in src:
    v,sr=librosa.load(p,sr=24000); ws=json.load(open(f'/home/user/Bitcoin/caricature-videos/examples/{n}_words.json')); v16=librosa.resample(v,orig_sr=24000,target_sr=16000)
    segs+=[v16[int(s*16000):int(e*16000)] for s,e in V.ref_windows(v,sr,ws,k=8,target=5.0)]
    for k,(s,e) in enumerate(V.ref_windows(v,sr,ws,k=3)): q=W/f'ref_{n}{k}.wav'; sf.write(q,v[int(s*sr):int(e*sr)],sr); refs.append(q)
spk=m.ve.utt_to_spk_embed(m.ve.embeds_from_wavs(segs,sample_rate=16000))
sim=lambda w: float(m.ve.utt_to_spk_embed(m.ve.embeds_from_wavs([librosa.resample(w,orig_sr=m.sr,target_sr=16000)],sample_rate=16000))@spk)
def make(t,v):
    seed,ex,cfg,temp=v; torch.manual_seed(seed); np.random.seed(seed); c=m.conds.t3
    m.conds.t3=T3Cond(speaker_emb=torch.from_numpy(spk[None]).float(),cond_prompt_speech_tokens=c.cond_prompt_speech_tokens,emotion_adv=ex*torch.ones(1,1,1))
    return V.trim(m.generate(t,language_id='de',exaggeration=ex,cfg_weight=cfg,temperature=temp).squeeze(0).numpy(),m.sr)
if sys.argv[1]=='ref':
    r=[]
    for p in refs:
        m.prepare_conditionals(str(p),exaggeration=0.5); w=make(L[14],V.VARIANTS[0]); s=sim(w); r.append((s,str(p))); sf.write(W/f'test_{p.stem}.wav',w,m.sr); print(p.name,round(s,4),round(len(w)/m.sr,2),flush=True)
    (W/'best.txt').write_text(max(r)[1])
else:
    a,b=map(int,sys.argv[2].split('/')); off=int(sys.argv[4]) if len(sys.argv)>4 else 0; idx=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3]!='-' else range(len(L))
    m.prepare_conditionals((W/'best.txt').read_text(),exaggeration=0.5)
    for i in idx:
        if len(sys.argv)<=3 and i%b!=a or len(sys.argv)>3 and list(idx).index(i)%b!=a: continue
        for k,v in enumerate(V.VARIANTS[:3]):
            v=(v[0]+off,*v[1:]); w=make(L[i],v); s=sim(w); sf.write(W/f's{i:02d}_k{k+off}_{s:.4f}.wav',w,m.sr); print(i,k,round(s,4),round(len(w)/m.sr,2),L[i],flush=True)
