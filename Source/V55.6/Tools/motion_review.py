"""Blender batch audit for a P1-compatible character file with fixed topology.
blender -b --factory-startup --disable-autoexec --offline-mode -t 4 --python-exit-code 1 -P motion_review.py -- file.blend tag first_frame last_frame
Run on the motion take, or use --summarise to merge two previously computed full audits.
"""
import os,sys,json,re,hashlib
from pathlib import Path
toolsdir=Path(__file__).resolve().parent
source,key,begin,end,*opt=sys.argv[sys.argv.index('--')+1:]
source=Path(source).resolve(strict=True)
assert source.suffix.lower()=='.blend' and re.fullmatch(r'[A-Za-z0-9_]+',key)
assert int(end)>=int(begin)
frames=list(range(int(begin),int(end)+1))
dest=toolsdir.parent/'Audit'
def run(name,argv):
 script=toolsdir/(name+'.py')
 sys.argv=[name,'--']+argv
 space=dict(__file__=str(script),__name__='__main__',probe_path=str(source),start_support=int(begin))
 exec(compile(script.read_text('utf8'),str(script),'exec'),space)
if not opt:
 assert not any((dest/(n+key+'.json')).exists()for n in ('check-','contact-','review-')),'Choose a new tag'
 run('check555',[str(source),key,begin,end,'1'])
 run('contact556',[key,'1','read',*map(str,frames)])
else:assert opt==['--summarise']
def read(k):return json.loads((dest/(k+'-'+key+'.json')).read_text('utf8'))
audit=read('check');contacts=read('contact')
assert audit['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
assert frames==[row['f']for row in audit['frames']]==[row['f']for row in contacts['report']]
problems={};info={};flagged=set()
for a,c in zip(audit['frames'],contacts['report']):
 f=a['f']
 def collect(k,v,warning=True):
  group=problems if warning else info
  group.setdefault(k,[]).append((f,v))
  if warning:flagged.add(f)
 for k,v in a['hits'].items():collect(k,v)
 for k,v in c['interfaces'].items():collect('层间 '+k,v[0])
 for k,v in c['stool'].items():collect('坐凳 '+k,v)
 for k,v in a['inner'].items():collect('袖口内缘 '+k,v,False)
 for k,v in a['seam'].items():collect('接缝含共点 '+k,v,False)
 for i,(att,threshold) in enumerate(zip(c['anchors'],(33,35,97))):
  if att<threshold:collect('接条锚点减少 '+str(i),threshold-att)
 for i,n in enumerate(c['tab']):
  if n:collect('接条非共点 '+str(i),n,n>2)
 for side in 'LR':
  q=a[side]
  if q['gap']<-1:collect('脚底低于基准地面 1 mm '+side,-q['gap'])
  if q.get('slide',0)>4:collect('支撑脚单帧滑动大于 4 mm '+side,q['slide'])
 if not a['L']['contact'] and not a['R']['contact']:collect('双脚腾空，按动作判断',1)
def describe(group):
 def seq(a):
  ranges=[]
  for f,_ in a:
   if not ranges or ranges[-1][1]+1!=f:ranges.append([f,f])
   else:ranges[-1][1]=f
  return dict(count=len(a),ranges=ranges,peak_frame_and_value=max(a,key=lambda q:q[1]))
 return {k:seq(a)for k,a in group.items()}
out=dict(file=source.name,sha256=audit['sha256'],take=[frames[0],frames[-1]],tested_frames=len(frames),candidate_frames=sorted(flagged),candidates=describe(problems),seams_and_cuff_contacts=describe(info),velocity_peaks={k:audit['summary'][k] for k in ['peak_speed','peak_dv','peak_rot']},criterion='P1 同拓扑、静止地面和固定座椅。共边、接条非共点不超过两对和袖口内缘贴合另列。相交面数不等于可见穿模。腾空对跳跃可正常。速度峰值只供参考。')
(dest/('review-'+key+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print('review',key,len(frames),len(flagged),list(problems),flush=True)
