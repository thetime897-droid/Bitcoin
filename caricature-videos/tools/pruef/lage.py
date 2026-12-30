import json,sys; n=sys.argv[1]; R='/home/user/Bitcoin/caricature-videos/remotion/'
p=json.load(open(R+f'public/{n}/plan.json')); g=json.load(open(R+f'src/generated/{n}.json'))
for q in p['stations']:
  a=int(q['t0']*30); b=int(q['t1']*30); L=[g['panda'][a+int((b-a)*k)] for k in (.15,.3,.5,.7,.9)]; print(q['room'], *[x and tuple(round(y,2) if y<5 else int(y) for y in x) for x in L], [round(x,2) for x in q['panda'] or []], q.get('panda_m'))
