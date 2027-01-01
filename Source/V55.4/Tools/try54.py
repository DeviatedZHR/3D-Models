from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
def read(k):return (base/'Tools'/(k+'.py')).read_text('utf8')
exec(read('move'))
if mode=='test':
 animate554();exec(read('eyes'));express()
 if (base/'Tools/follow.py').exists() and tag not in ('T1','T2'):
  exec(read('follow'));follow554(s,ks,first,last,fits=False)
 if (base/'Tools/textile.py').exists() and tag!='T1':exec(read('textile'))
exec(read('render'))
for num in args[3:]:
 fr=int(num.split('_')[0]);s.frame_set(fr);update()
 p=ks.pose.bones
 a,b,c,d=[p['DEF-'+n+'.R'].head.copy() for n in ('UpperArm_1','Forearm_1','Wrist','Finger_Middle1')]
 print(fr,*(tuple(round(v,2) for v in q) for q in (a,b,c,d)),round(degrees((b-a).angle(c-b)),1),flush=True)
 if detail==1:continue
 shoot(tag+'-'+num,int(num.split('_')[1]) if '_' in num else 0,1.18,(-.06,-.03,1.192),round(900*detail/100),round(1070*detail/100),3,5)
