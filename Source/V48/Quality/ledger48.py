"""Aggregate disjoint per-action, per-part data from the independent audits."""
from sections import *
from depth import put
from collections import defaultdict
from itertools import groupby
from functools import lru_cache
VALID=Q/'Validation/Results'
SUN=P/'Baseline'
NOW=P/'Final'
actions=clips()
for c in json.loads((Q/'Blind/clips.json').read_bytes()):
 actions[c['id']]=dict(**c,folder=Q/'Blind')
primary=[k for k in clips() if k not in ['legacy','pivot','reach','squat','twist']]
assert len(primary)==13
categories=dict(main=primary,stress=['reach','squat','twist'],pivotOnly=['pivot'],legacyOnly=['legacy'],all2372=list(clips()))
categories['holdout']=[k for k in actions if k not in clips()and k not in ['overhead','wrist','guide']]
tape=lambda k,i:(701+i if i<576 else 1301+i-576) if k=='legacy' else i+1
def group_rows(hit,key):
 hit=list(map(int,hit));mark=0
 for j,g in groupby(hit):
  k=sum(1 for _ in g)
  if j:
   a,b=mark,mark+k-1
   if key=='legacy' and a<576<=b:
    yield (a,575);yield (576,b)
   else:yield (a,b)
  mark+=k
def span(hit,key):
 streak=list(group_rows(hit,key))
 if not streak:return [0,None,None,0.]
 a,b=max(streak,key=lambda a:a[1]-a[0]);n=b-a+1
 return [n,tape(key,a),tape(key,b),n/24.]
def peak(values,key):
 assert np.isfinite(values).all()
 j=int(values.argmax())
 return [float(np.percentile(values,95)),float(values[j]),tape(key,j)if values[j]>0 else None]
def number(x):
 if isinstance(x,np.generic):x=x.item()
 if isinstance(x,float):return round(x,7)
 return x
def rec(header,rows,v):
 put(P,v+'.csv',header,([number(x)for x in row]for row in rows))
def selections(names):
 return [(k,[n])for n,k in enumerate(names)]+[('primary8',list(range(8))),('other7',[0,1,2,3,4,6,7]),('support3',[8,9,10]),('combined11',list(range(11)))]
def read_layer(key,version):
 if version==46:
  d=dict(np.load(Q/'QA/V46'/(key+'.npz')))
  return d['hits'],d['views'],list(grp)[:11],np.load(Q/'QA/V46'/(key+'-projection.npz'))['data']
 root=SUN if version==47 else NOW
 d=dict(np.load(root/'Layers'/(key+'.npz')))
 names=list(d['groups'])
 assert len(names)==d['geometry'].shape[1]
 assert d['geometry'].shape[0]==actions[key]['frames']
 assert np.array_equal(d['frames'],np.arange(1,len(d['frames'])+1))
 return d['geometry'],d['visibility'],names,d['projections']
def layer_summaries(g,v,names,k):
 pairs=g[:,:,0];lens=g[:,:,1];depth=g[:,:,2];proj=v[:,:,:,0].max(2)
 s={}
 for label,J in selections(names):
  n=pairs[:,J].sum(1)
  r=proj[:,J].max(1)
  l=lens[:,J].sum(1)
  dep=depth[:,J].max(1)
  s[label]=dict(hits=int((n>0).sum()),pairs=int(n.sum()),max_pairs=int(n.max()),length=float(l.sum()),hasView=int((r>0).sum()),ge12=int((r>=12).sum()),ge40=int((r>=40).sum()),geo_span=span(n>0,k),span12=span(r>=12,k),span40=span(r>=40,k),cross=peak(l,k),visible=peak(r,k),plane=peak(dep,k))
 return s
def body_summaries(totals,k):
 out={}
 groups=[(n,[i])for i,n in enumerate(rig.zones)]+[('whole',list(range(9))),('five',list(range(5))),('pants',[9,10]),('shoulderBoth',[0,1]),('excludingHands',[0,1,2,3,4,7,8])]
 for n,J in groups:
  count=totals[:,J,0].sum(1);l=totals[:,J,1].sum(1);depth=totals[:,J,2].max(1)
  out[n]=dict(hits=int((count>0).sum()),pairs=int(count.sum()),span=span(count>0,k),pairsPeak=peak(count,k),length=peak(l,k),plane=peak(depth,k),sum_mm=float(l.sum()))
 return out
def combine(A,fields):
 out={};keys=A[0].keys()
 for n in keys:out[n]={f:sum(i[n][f] for i in A)for f in fields}
 return out
def total(s,names):
 rows=[s[i]for i in names]
 c=dict(n=sum(r['n']for r in rows))
 if 'body'in rows[0]:c['body']=combine([r['body']for r in rows],['hits','pairs','sum_mm'])
 c['cloth']=combine([r['cloth']for r in rows],['hits','pairs','hasView','ge12','ge40'])
 return c
def make(reference=False):
 sources=[(46,primary),(47,list(clips()))]+([]if reference else[(48,list(actions))])
 values=defaultdict(dict)
 layers=[];body=[];rows=[];views=[];clothframes=[];sections=[];time_rows=[]
 traces=[];keys=[];meta={}
 layerHeader=['version','clip','n','zone','geomFrames','pairs','peakPairs','lineMM','visibleFrames','risk12','risk40']
 for axis in ['geom','risk12','risk40']:layerHeader += [axis+'Longest',axis+'Start',axis+'End',axis+'Sec']
 for axis in ['line','proj','plane']:layerHeader += [axis+'P95',axis+'Peak',axis+'Worst']
 bodyHeader=['version','clip','n','zone','frames','pairs','sumMM','longest','start','end','sec']
 for axis in ['pairs','line','plane']:bodyHeader += [axis+'P95',axis+'Peak',axis+'Worst']
 for ver,labels in sources:
  for key in labels:
   n=actions[key]['frames']
   g,v,groups,p=read_layer(key,ver)
   s=values[str(ver)][key]=dict(n=n,cloth=layer_summaries(g,v,groups,key))
   for name,row in s['cloth'].items():
    layers.append([ver,key,n,name,*[row[j]for j in ['hits','pairs','max_pairs','length','hasView','ge12','ge40']],*row['geo_span'],*row['span12'],*row['span40'],*row['cross'],*row['visible'],*row['plane']])
   if ver==46:continue
   root=SUN if ver==47 else NOW
   b=dict(np.load((VALID if ver==47 else NOW)/'Auto'/(key+'.npz')))
   assert list(b['zones'])==rig.zones and len(b['totals'])==n
   t=b['totals'];s['body']=body_summaries(t,key)
   for name,row in s['body'].items():
    body.append([ver,key,n,name,row['hits'],row['pairs'],row['sum_mm'],*row['span'],*row['pairsPeak'],*row['length'],*row['plane']])
   signals=['body_litres','body_minAreaRatio','body_maxAreaRatio','body_flat','body_thin','body_back','body_fold150','body_edgeMin','body_edgeMax','body_peakDelta','hand_peakDelta','shorts_peakDelta','shorts_minAreaRatio','shorts_edgeMin','shorts_edgeMax','L_ankle_floor','R_ankle_floor','arm0_cross','arm1_cross','leg0_cross','leg1_cross']
   assert all(name in b for name in signals)
   s['shape']={name:[float(np.min(b[name])),tape(key,np.argmin(b[name]).item()),float(np.max(b[name])),tape(key,np.argmax(b[name]).item())]for name in signals}
   s['coverage']=np.sum(p,0).tolist()
   z=dict(np.load(root/'Layers'/(key+'.npz')))
   mask=lambda x:(x>0).sum(1)
   r=v[:,:,:,0].max(2)
   for i in range(n):
    hdr=[ver,key,i+1,tape(key,i)]
    sections.append([*hdr,*[b[name][i]for name in signals],*t[i,:,0].astype(int).tolist(),*t[i,:,1].tolist()])
    u=g[i,:,0]
    clothframes.append([*hdr,int(u[:8].sum()),r[i,:8].max(),r[i,[0,1,2,3,4,6,7]].max(),*u.astype(int).tolist(),*g[i,:,1].tolist(),*g[i,:,2].tolist(),*r[i].tolist(),*v[i,:,:,0].argmax(1).tolist()])
    views.extend([*hdr,j,*angles[j],*p[i,j]]for j in range(8))
    atom=[*hdr,int(t[i,:5,0].sum()),int(t[i,:9,0].sum()),int(t[i,11,0]),int(t[i,9:11,0].sum()),int(u[:8].sum()),r[i,:8].max(),r[i,[0,1,2,3,4,6,7]].max(),r[i,5],r[i,groups.index('sleeve_free')],100.*p[i,2,3]/p[i,2,0],100.*p[i,7,3]/p[i,7,0],z['peakDelta'][i],z['peakObj'][i],z['white_minAreaRatio'][i],z['coat_minAreaRatio'][i],b['body_litres'][i]]
    rows.append(atom)
    if key=='seat' and i+1 in [5,16,19,64,87,88,89,90,106,107,117,125] or key=='rise' and i+1 in [13,140]or key=='overhead'and i+1==29 or key=='legacy' and tape(key,i)in [1174,1193]:keys.append(atom)
   data=dict(np.load(root/'Trace'/(key+'.npz')))
   for j,st in enumerate(data['stages']):
    for l,k in enumerate(data['idx']):
     if 'available'in data and not data['available'][j,l]:continue
     x=data['data'][:,j,l]
     item=[ver,key,n,st,k]
     for col,name in enumerate(data['scores']):
      if 'Index'in name:continue
      y=x[:,col];small=name in ['minAreaRatio','edgeMin','attachmentMin']
      if small:y=-y
      q=peak(y,key)
      if small:q=[-q[0],-q[1],tape(key,int(y.argmax()))]
      item.extend(q)
     traces.append(item)
   if str(ver) not in meta:meta[str(ver)]=groups
  for label,ids in categories.items():
   if ids and set(ids)<=set(labels):
    values[str(ver)][label]=total(values[str(ver)],ids)
 data=dict(items=values,groups=categories,labels={k:c['label']for k,c in actions.items() if not reference or k in clips()})
 fh=P/('v47-index.json'if reference else 'summary.json')
 fh.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 for ver in values:
  main=values[ver]['main']['cloth']
  print(ver,[(n,main[n]['ge12'])for n in ['primary8','other7','sleeve_main','hand_main']])
  if ver!='46':print('body',[(n,values[ver]['all2372']['body'][n]['hits'])for n in ['whole','five','shorts','pants']])
 if reference:return
 assert meta['47']==meta['48']
 f=['version','clip','F','timeline']
 header=f+['jointPairs','bodyPairs','pantsSelf','bodyPants','geomPairs8','risk8','risk7','sleeve','sleeveFree','frontDownPct','rearLowPct','maxCorrect','object','whiteMin','coatMin','litres']
 rec(header,rows,'timeline');rec(header,keys,'keyframes')
 rec(layerHeader,layers,'layerStats');rec(bodyHeader,body,'bodyStats')
 rec(f+signals+['pairs_'+j for j in rig.zones]+['mm_'+j for j in rig.zones],sections,'bodyFrames')
 rec(f+['pairs8','risk8','risk7']+[a+'_'+name for a in ('pairs','length','plane','risk','argView')for name in meta['48']],clothframes,'layerFrames')
 rec(f+['view','yaw','pitch',*view_labels],views,'coverage')
 rec(['version','clip','n','stage','id']+[str(k)+'_'+m for k in data_scores()if not 'Index'in k for m in ['P95or05','worst','frame']],traces,'garmentStats')
def data_scores():return list(np.load(SUN/'Trace/seat.npz')['scores'])
if __name__=='__main__':make('--reference'in sys.argv)

