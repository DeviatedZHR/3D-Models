"""Blender -b -t 2 -P Tools/cuts5310.py. Add -- w2test to validate with the control master alone.
Evaluated world triangles, no profile smoothing. All original cut538 millimetre axes retained.
"""
import sys,json,base64,hashlib,time
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'Tools'),str(R.parent/'V53.9/Tools'),str(R.parent/'V53.8/Tools')]
from base539 import B,C,bpy,np,ids,activate,geom,p9,k
from cut538 import packed,section
TEST='w2test' in sys.argv
M=R/'Blender/基石少女-V53.10-贴合与全身形变.blend'
if TEST:M=p9
folder=R/('Temp' if TEST else 'Review')
audit=R/('Temp' if TEST else 'Audit')
poses={171:'自然垂臂',0:'A 字',13:'平举',37:'双臂上举',85:'挥手',130:'交臂',140:'迈步',150:'屈膝',160:'坐姿',163:'起身'}
ver={'W2':'V53.9 对照','X1':'V53.10 试版'} if not TEST else {'W2':'V53.9 对照'}
xs=[0,2,18,30,45,60,76,90,105,120,135,150,180,-45,-60,-76,-105,-135,-150,-180]
zs=[1390,1370,1340,1323,1310,1290,1255,1220,1160,1100,1050,980,915,850,798,700,559,525,493,450,410,350,275,160,70]
groups=dict(skin='0972',dress='Dress',coat='0940',lapel='0937',seam='0943',arm='0938 0939 0935 0936 0941 0942',buckle='Metal',mount='Seat Pin',bow='0948 0949 0950',skirt='Cascade Middle Turn',short='0973',stock='0959 0960 0961 0962 0963 0964 0965 0966',trim='0000 0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728 0845 0846 0847 0952 0953 0954 0955 0956 0958 0974',head=k.head)
def cut():
 start=time.perf_counter()
 bpy.ops.wm.open_mainfile(filepath=str(M),load_ui=False)
 pool=[];seen={};columns={};counts={};offset={};knee={};heights={};hip={};objects={};legs={}
 for tag in ver:
  sc=next(s for s in B.scenes if s.get('trial')==tag)
  oo=ids(sc);activate(sc,0)
  # Restore shoe-interior feet in a temporary object. The master is never saved.
  b=oo['0972'].copy()
  for mod in list(b.modifiers):
   if mod.type=='MASK':b.modifiers.remove(mod)
  sc.collection.objects.link(b);oo['0972']=b
  rest=geom(b,C.evaluated_depsgraph_get())
  center=rest[0][rest[1]].mean(1);x,y,z=center.T
  isarm=((abs(x)>134)&(z>1110)&(z<1410))|((abs(x)>212)&(z>760))
  arm=next(m.object for m in b.modifiers if m.type=='ARMATURE')
  allnames=' '.join(groups.values()).split()
  assert len(set(allnames))==len(allnames) and set(oo).issuperset(allnames)
  grp=dict(groups,plume=' '.join(sorted(set(oo)-set(allnames))))
  objects[tag]=grp
  def joint(n):return np.array(arm.matrix_world@arm.pose.bones[n].head,dtype=float)*1000
  rows=columns[tag]={};ct=0
  for f in poses:
   activate(sc,f);dg=C.evaluated_depsgraph_get()
   g,h,i,j=map(joint,['DEF-Chest','DEF-Thigh_1.L','DEF-Knee_1.L','DEF-Foot.L'])
   legs.setdefault(tag,{})[f]=np.round([h,i,j],4).tolist()
   if tag=='W2':
    if f==171:base=g.copy()
    offset[f]=[int(round(base[1]-g[1])),int(round(g[2]-base[2]))]
    knee[f]=[round(-i[1],3),round(i[2],3)]
    hip[f]=[round(-h[1],3),round(h[2],3)]
    heights[f]={z:z+(offset[f][1] if z>=798 else round(h[2]-953) if z==700 else round(i[2]-559) if z>=275 else 0)for z in zs}
   row=rows[f]={}
   cuts=[(0,x,'x'+str(x))for x in xs]+[(2,z,'z'+str(key))for key,z in heights[f].items()]
   for name,labels in grp.items():
    v=[];t=[];l=0
    for n in labels.split():
     p,q=geom(oo[n],dg)
     v.append(p);t.append(q+l);l+=len(p)
    if not v:continue
    p,q=np.vstack(v),np.vstack(t)
    assert np.isfinite(p).all()
    if name=='skin':assert np.array_equal(q,rest[1])
    for label,tris in ([('skin',q[~isarm]),('limb',q[isarm])] if name=='skin' else [(name,q)]):
     lo=p.min(0);hi=p.max(0)
     for ax,at,key in cuts:
      item=row.setdefault(key,{})
      if not lo[ax]<=at<=hi[ax]:continue
      seg=section(p,tris,ax,at)
      if not len(seg):continue
      payload,num=packed(seg)
      if not num:continue
      if payload not in seen:
       seen[payload]=len(pool)
       pool.append(base64.b64encode(payload).decode())
      item[label]=seen[payload];ct+=num
   print(tag,f,ct,'empty', [a for a,b in row.items() if not b],round(time.perf_counter()-start,2),flush=True)
  counts[tag]=ct
  bpy.data.objects.remove(b,do_unlink=True)
 data=dict(versions=ver,poses=poses,poseOrder=list(poses),offset=offset,heights=heights,knee=knee,hip=hip,x=xs,z=zs,sections=columns,pool=pool,scale=100,segmentCount=counts)
 raw=json.dumps(data,separators=(',',':'),ensure_ascii=False)
 (audit/'cuts5310.json').write_text(raw,'utf8')
 (audit/'cutsInfo.json').write_text(json.dumps(dict(master=M.name,sha256=hashlib.sha256(M.read_bytes()).hexdigest(),objects=objects,legJoints=legs,counts=counts,section_count=len(poses)*(len(xs)+len(zs))*len(ver),scale=100),indent=1,ensure_ascii=False),'utf8')
 print(counts,len(raw))
def emit():
 raw=(audit/'cuts5310.json').read_text('utf8')
 data=json.loads(raw)
 src=(R/'Tools/cuts5310.js').read_text('utf8')
 page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>基石少女 V53.10 · 完整纵横剖面</title><style>body{margin:5px;background:#ecf1f6}</style><main></main><script>'+src+'\ncuts5310(document.querySelector("main"),'+raw+')</script></html>'
 (folder/'cuts5310.html').write_text(page,'utf8')
 import cutsBoard
 cutsBoard.draw(data,folder)
if __name__=='__main__':
 if 'reuse' not in sys.argv:cut()
 emit()
