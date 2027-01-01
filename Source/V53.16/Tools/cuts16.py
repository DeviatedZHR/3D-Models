"""Embeddable cross-section and geometric fit viewer. Generate .json data using cutmesh16.py first."""
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1]
def follow(pack):
 import base64,numpy as np
 def val(key):
  return np.frombuffer(base64.b64decode(pack['pool'][key]),dtype='<u2').reshape(-1,3)
 edges={};tracks={'arm':[],'collar':[]}
 for vk,tk,lo,ds,*residual in pack['geometry']['D1']['dress']:
  if tk not in edges:
   t=val(tk)
   e,c=np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1),axis=0,return_counts=True)
   edges[tk]=e[c==1]
  e=edges[tk]
  xyz=val(vk).astype(float)
  if residual:xyz+=np.frombuffer(base64.b64decode(pack['pool'][residual[0]]),dtype='i1').reshape(-1,3)/256
  p=xyz*ds+lo
  for i,a,key in [(2,330,'arm'),(0,0,'collar')]:
   sel=e[(p[e,i].min(1)<=a)&(p[e,i].max(1)>a)]
   sel=sel[p[sel,0].min(1)>5] if i==2 else sel[p[sel,2].min(1)>350]
   assert len(sel)
   p0,p1=p[sel[np.argmin(p[sel,1].mean(1))]]
   hit=p0+(p1-p0)*(a-p0[i])/(p1[i]-p0[i])
   tracks[key].append(np.delete(hit,i).round(4).tolist())
 return tracks
def html(test=False):
 pack={'pool':{},'geometry':{},'stats':{}}
 for tag in ('C1','D1','D','X'):
  src='C1' if tag=='D1' and test else tag
  g=json.loads((R/'Temp'/('cuts16'+src+'.json')).read_text('utf-8'))
  pack['pool'].update(g['pool'])
  pack['geometry'][tag]=g['layers']
  if 'frames'in pack:assert pack['frames']==g['frames'] and pack['origins']==g['origins']
  pack['frames']=g['frames'];pack['origins']=g['origins']
  t=json.loads((R/'Audit'/('cuts16'+src+'.json')).read_text('utf8'))
  assert len(t['frames'])==172
  pack['stats'][tag]=t
  if tag in ['C1','D1']:
   pack.setdefault('therm',{})[tag]=json.loads((R/'Temp'/f'cutMap{src}.json').read_text('utf8'))
   pack.setdefault('oriented',{})[tag]=json.loads((R/'Audit'/f'cuts16signed{src}.json').read_text('utf8'))['stats']
 if not test:
  assert pack['geometry']['D1']['coat']!=pack['geometry']['C1']['coat']
  assert pack['geometry']['D1']['body']==pack['geometry']['C1']['body']
 pack['tracks']=follow(pack)
 pack['matched']=json.loads((R/('Temp/cuts16drymatched.json' if test else 'Audit/cuts16matched.json')).read_text('utf8'))['rows']
 ui=(R/'Tools/cuts16.txt').read_text('utf8')
 return ui.replace('___MESH___',json.dumps(pack,ensure_ascii=False,separators=(',',':'),allow_nan=False))
if __name__=='__main__':
 preview='test' in sys.argv
 p=R/'Temp/cutReview16.html'
 p.write_text('<!doctype html><meta charset="UTF-8"><style>body{margin:20px;background:#eff4f7}</style>'+html(preview),'utf8')
 addon="""<script>(()=>{const h=location.hash.slice(1),root=document.querySelector('#cross16').shadowRoot;const q=s=>root.querySelector(s),click=(s,i)=>q('#'+s).children[i].click();if(h==='heat'){click('fields',2);click('camera',1);click('study',3);q('#thermal').scrollIntoView()} if(h==='map'){q('#thermal').scrollIntoView()} if(h==='arm'){click('areas',8)} if(h==='arm37'){click('areas',8);click('moves',2)} if(h==='collar'){click('areas',9)} if(h==='lower'){click('areas',7);q('#key .pair:last-child input').click()} if(h==='refs'){click('moves',2);click('refTypes',1);q('#refPlot').scrollIntoView({block:'end'})} if(h==='side'){click('areas',2);click('moves',2);q('#white').click()} if(h==='mid'){click('areas',1);q('#white').click()} if(h==='replay'){for(let i=0;i<10;i++)click('areas',i);for(let i=0;i<3;i++)click('axes',i);for(let i=0;i<8;i++)click('moves',i);for(let i=0;i<35;i++)q('#prev').click();for(let i=0;i<2;i++)click('refTypes',i);for(let i=0;i<3;i++)click('refMetric',i);for(let i=0;i<4;i++)click('col',i);q('#mode').textContent='UI OK';}})()</script>"""
 with p.open('a',encoding='utf8') as target:target.write(addon)
 print('TEST' if preview else 'READY',p,p.stat().st_size)
