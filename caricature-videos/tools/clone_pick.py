# clone_pick.py NAME ARBEITSORDNER score | build ['{"satz":"k1"}' [tempo ['{"satz":pause_s}']]]   – Whisper je Kandidat, Auswahl, Zusammenbau + Wortzeiten
import sys,json,re,glob,difflib; NAME,WD=sys.argv[1:3]; del sys.argv[1:3]; import numpy as np, soundfile as sf
sys.path.insert(0,'/home/user/Bitcoin/caricature-videos/tools'); import voice_clone_best as V
K=WD.rstrip('/')+'/'; P='/home/user/Bitcoin/caricature-videos/'
sp=[l.strip() for l in open(P+'examples/'+NAME+'_script.txt') if l.strip()]; an=[l.strip() for l in open(P+'examples/'+NAME+'_anzeige.txt') if l.strip()]
NM={'ka-i':'ki','ki':'ki','open':'open','hundert':'hundert','100':'hundert','30':'dreissig','300':'dreihundert','20':'zwanzig','5':'fuenf','€':'euro','%':'prozent'}
def key(t):
    t=t.lower(); t=t.replace('e te eff','etf').replace('zent ','cent ').replace('open ei ai','openai').replace('open ai','openai').replace('a m d','amd').replace('m s c i','msci').replace('ka-i','ki').replace('€',' euro').replace('%',' prozent').replace('$',' dollar').replace('300','dreihundert').replace('100','hundert').replace('30','dreißig').replace('20','zwanzig').replace('5 ','fünf ')
    return re.sub(r'[^a-zäöüß]','',t).replace('ß','ss')
if sys.argv[1]=='score':
    from faster_whisper import WhisperModel; wm=WhisperModel('/tmp/claude-0/wm/model',device='cpu',compute_type='int8',cpu_threads=4)
    db=json.load(open(K+'heard.json')) if glob.glob(K+'heard.json') else {}
    for f in sorted(glob.glob(K+'s*_k*.wav')):
        if f in db: continue
        i=int(re.search(r'/s(\d+)_',f)[1]); w,sr=sf.read(f); s,_=wm.transcribe(V.resample(w.astype('f4'),sr,16000),language='de',beam_size=5,word_timestamps=True,initial_prompt='KI, Nvidia, OpenAI, Oracle, AMD, MSCI World, ETF, Limo.'); ws=[[x.word,x.start,x.end] for q in s for x in (q.words or [])]
        h=''.join(x[0] for x in ws); acc=difflib.SequenceMatcher(None,key(sp[i]),key(h),autojunk=False).ratio(); db[f]=dict(i=i,acc=acc,sim=float(f[-10:-4]),heard=h,ws=ws,dur=len(w)/sr); json.dump(db,open(K+'heard.json','w'),ensure_ascii=False)
    for i in range(len(sp)):
        for f,d in sorted(db.items()):
            if d['i']==i: print(i,f.split('/')[-1][4:-4],'acc %.2f dur %.2f'%(d['acc'],d['dur']),d['heard'])
else:
    GAP=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}; db=json.load(open(K+'heard.json')); force=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}; tempo=float(sys.argv[3]) if len(sys.argv)>3 else 1.0; out=[]; words=[]; T=0.0; SR=None
    for i in range(len(sp)):
        c=[(f,d) for f,d in db.items() if d['i']==i]
        f,d=next(((f,d) for f,d in c if str(i) in force and f'_{force[str(i)]}_' in f),(None,None)) or (None,None)
        if f is None: f,d=max(c,key=lambda q:(round(q[1]['acc'],1),q[1]['sim']-0.05*q[1]['dur']/min(z[1]['dur'] for z in c)))
        w,SR=sf.read(f); w=w.astype('f4'); ws=[tuple(x) for x in d['ws']]
        # Pausen über 0,26 s kürzen; Zeitabbildung mitführen
        cuts=[]; 
        for a,b in zip(ws,ws[1:]):
            if b[1]-a[2]>0.26: cuts.append((a[2]+0.13,b[1]-0.13))
        e=np.abs(w); nz=np.where(e>0.02*e.max())[0]; a0,a1=max(0,nz[0]/SR-0.02),min(len(w)/SR,nz[-1]/SR+0.07)
        # Atem-/Rauschrest nach dem letzten Wort weg: erste leise Stelle (90 ms unter 4 % der Spitze) ab Wortende
        h=int(0.03*SR); rm=np.sqrt(np.convolve(w**2,np.ones(h)/h,'same')); j=int((ws[-1][2]-0.04)*SR); g=0.05*rm.max(); o=int(0.09*SR)
        while j+o<len(w) and rm[j:j+o].max()>g: j+=h//3
        a1=min(a1,j/SR+0.09); seg=[]; p=a0
        for x,y in cuts: seg.append((p,x)); p=y
        seg.append((p,a1)); M=[]; t=T
        for x,y in seg:
            q=w[int(x*SR):int(y*SR)].copy(); n=int(0.006*SR); q[:n]*=np.linspace(0,1,n); n=int((0.06 if y==a1 else 0.006)*SR); q[-n:]*=np.linspace(1,0,n); out.append(q); M.append((x,y,t)); t+=len(q)/SR
        mp=lambda z: next((t0+min(max(z,x),y)-x for x,y,t0 in M if z<=y),M[-1][2]+M[-1][1]-M[-1][0])
        # Zeichenweise Zuordnung gehört → gesprochen → Anzeige
        H=''; HT=[]
        for x,s,e_ in ws: kk=key(x); H+=kk; HT+=[s+(e_-s)*(j+0.0)/max(1,len(kk)) for j in range(len(kk))]+[] 
        HE=[]; 
        for x,s,e_ in ws: kk=key(x); HE+=[s+(e_-s)*(j+1)/max(1,len(kk)) for j in range(len(kk))]
        toks=[(q.split('=')+[q.split('=')[0]])[:2] for q in an[i].split()]; full=''; span=[]
        for _,s in toks: kk=key(s.replace('_',' ')); span.append((len(full),len(full)+len(kk))); full+=kk
        xs,ys,ye=[],[],[]
        for m in difflib.SequenceMatcher(None,full,H,autojunk=False).get_matching_blocks():
            for j in range(m.size): xs.append(m.a+j); ys.append(HT[m.b+j]); ye.append(HE[m.b+j])
        for (dsp,spk),(x,y) in zip(toks,span): dsp=dsp.replace("~"," "); s=float(np.interp(x,xs,ys)); e_=float(np.interp(y-1,xs,ye)); words.append(dict(w=dsp,say=spk.replace("_"," ").replace("Ka-I","Ka Ih").replace("A M D","Ah Em De").replace("M S C I","Em Es Ze Ih"),s=mp(s),e=max(mp(e_),mp(s)+0.08)))
        gap=float(GAP.get(str(i),0.15)); out.append(np.zeros(int(gap*SR),'f4')); T=t+int(gap*SR)/SR
        print(i,f.split('/')[-1],'%.2f'%d['acc'],d['heard'])
    y=np.concatenate(out); import subprocess,os; os.makedirs('/tmp/claude-0/tt/'+NAME,exist_ok=True); sf.write(K+'raw.wav',V.resample(y,SR,48000),48000)
    subprocess.run(['ffmpeg','-y','-v','error','-i',K+'raw.wav','-af',f'rubberband=tempo={tempo}:formant=preserved' if tempo!=1 else 'anull','/tmp/claude-0/tt/'+NAME+'/voice.wav'],check=True)
    for q in words: q['s']=round(q['s']/tempo,3); q['e']=round(q['e']/tempo,3)
    # Euro/Prozent-Zeichen bleiben eigene Wörter, Reihenfolge streng steigend
    for a,b in zip(words,words[1:]): b['s']=max(b['s'],a['s']+0.05); a['e']=min(a['e'],b['s']) if a['e']>b['s'] else a['e']
    json.dump(words,open(P+'examples/'+NAME+'_words.json','w'),ensure_ascii=False,indent=0); print('Länge %.2f s'%(len(y)/SR/tempo),len(words),'Wörter')
