"""Post-process hand/auditA.json using standard Python. No Blender changes."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent
report=json.loads((p/'auditA.json').read_text('utf8'))
data=report["checks"]
T=report["meta"]["frames"]
fps=report["meta"]["fps"]
def stats(frags):
 active=[f for f,n in frags if n>0]
 peak=max(frags,key=lambda k:k[1]);bouts=[];last=None
 for f in active:
  if last is None or f!=last+1:bouts.append([f,f])
  else:bouts[-1][-1]=f
  last=f
 longest=max(bouts,key=lambda v:v[1]-v[0])if active else []
 return dict(total=sum(n for f,n in frags),frames=len(active),seconds=round(len(active)/fps,3),peak=peak[1],peak_at=peak[0] if peak[1]>0 else None,longest=longest)
def metric(frame,ver,ix):
 return sum(row[k] for row in data[str(frame)][ver]for k in ix)
def subset(ix,fr):
 return {ver:stats([(f,metric(f,ver,ix))for f in fr])for ver in ['original','after']}
out={'notes':'Triangular pair counts, not vertex count or volume. Same-set baseline from live, final from reopened approved.blend. Supplementary pairs incl shirt, collar, thighs, inner sleeves, left/right flap measured only in approved.blend. Depth is max negative normal projection of a first-ring triangle neighbourhood. Open surfaces and opposite normals can bias depth, not a minimum translation distance.','objects':report['meta']['objects']}
out["comparable"]=subset([0,1,2],T)
out["torso"]=subset([0],T);out["armsHandsCuffs"]=subset([1],T);out["blueWhite"]=subset([2],T)
out["windows"]={f"{start}-{end}":subset([0,1,2],range(start,end+1))for start,end in [(701,795),(796,885),(886,935),(936,1045),(1046,1093),(1094,1276)]}
out["keys"]={f:data[str(f)]["pairs"] for f in [701,740,750,844,915,920,944,1000,1055,1056,1057,1058,1059,1060,1061,1062,1063,1065,1192]}
out["pairs"]={}
for k in sorted({k for x in data.values()for k in x["pairs"]}):
 q=stats([(f,data[str(f)]["pairs"].get(k,0))for f in T]);out["pairs"][k]=q
 m=max([(f,data[str(f)]["normal_patch_mm"].get(k,0))for f in T],key=lambda t:t[1])
 if m[1]>0:q['patch_mm']=m[1];q['patch_frame']=m[0]
out['source']=report['meta']['source']
out['palmar_patch']={k:q['palmar_patch']for k,q in data.items() if 'palmar_patch'in q}
out['all']=stats([(f,sum(data[str(f)]['pairs'].values()))for f in T])
(p/'auditA_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print(json.dumps({k:v for k,v in out.items() if k not in ('notes','objects','windows')},ensure_ascii=False))
