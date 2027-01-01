from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
# Keep every original base and engraving layer. Fine directional finish is on rest coordinates.
def apply(s,o):
 mats={};parts={}
 for k in ['Metal','Seat','Pin','0952','0953','0954','0955','0956','0958','0965','0966','0610','0727','0845','0000','Cascade','Middle','Turn','0935','0936']:
  if k not in o:continue
  ob=o[k]
  if k in ('0935','0936'):continue
  if ob.data.users>1:ob.data=ob.data.copy()
  parts[k]=[]
  for i,a in enumerate(ob.data.materials):
   if not a:continue
   name=a.name
   typ=('绣线' if k=='0000' else '叠裙' if k in ('Cascade','Middle','Turn') else '珐琅' if any(x in name for x in ['蓝','海','Inlay','凹线']) else '浅金' if '金挂钩' in name or '浅金' in name else '银缎')
   if (name,typ) in mats:
    ob.data.materials[i]=mats[name,typ];parts[k].append(mats[name,typ].name);continue
   n=a.copy();n.name='V54.1 · '+typ+' / '+name
   P=next((z for z in n.node_tree.nodes if z.type=='BSDF_PRINCIPLED'),None)
   if not P:continue
   ob.data.materials[i]=n;mats[name,typ]=n;parts[k].append(n.name)
   nt=n.node_tree;N=nt.nodes;link=nt.links.new
   fr=N.new('NodeFrame');fr.label='V54.1 / '+typ+' · 原色与雕纹保留';fr.location=(P.location.x-1530,P.location.y-1610)
   def nd(kind,label,x,y):
    nn=N.new('ShaderNode'+kind);nn.label=label;nn.parent=fr;nn.location=(x,y);return nn
   def connect(sock,v):
    if isinstance(v,(float,int)):sock.default_value=v
    else:link(v,sock)
   def mathop(op,name,x,y,u,v):
    q=nd('Math',name,x,y);q.operation=op;connect(q.inputs[0],u);connect(q.inputs[1],v);return q.outputs[0]
   silk=typ in ('绣线','叠裙')
   enamel=typ=='珐琅'
   tex=nd('TexCoord','静止坐标',0,150)
   axis=nd('VectorMath','纹路方向',200,150);axis.operation='MULTIPLY';link(tex.outputs['Generated'],axis.inputs[0])
   axis.inputs[1].default_value=(9,5,2)if silk else ((2,2,2)if enamel else (3,1.5,12))
   noise=nd('TexNoise','细拉丝与底纹',440,150);link(axis.outputs[0],noise.inputs[0])
   noise.inputs['Scale'].default_value=9 if silk else 4.5;noise.inputs['Detail'].default_value=2.0
   amp=mathop('SUBTRACT','居中',660,120,noise.outputs['Fac'],.5)
   var=mathop('MULTIPLY','局部粗糙度',865,120,amp,.048 if silk else .088)
   rr=P.inputs['Roughness'];orig=rr.links[0].from_socket if rr.is_linked else rr.default_value
   base=mathop('MULTIPLY','抛光',655,-211,orig,.97 if silk else (.75 if enamel else .88))
   link(mathop('ADD','微表面',1070,80,base,var),rr)
   if silk:
    P.inputs['Sheen Weight'].default_value=.14 if typ=='绣线' else .045
   else:
    P.inputs['Coat Weight'].default_value=.21 if enamel else .11
    P.inputs['Coat Roughness'].default_value=.16 if enamel else .24
    if not enamel and P.inputs.get('Anisotropic'):P.inputs['Anisotropic'].default_value=.22
   # preserve any original normal connections
   bn=nd('Bump','刻面微起伏',1240,-200)
   bn.inputs['Strength'].default_value=.09 if silk else .054;bn.inputs['Distance'].default_value=.000045 if silk else .000016
   link(noise.outputs['Fac'],bn.inputs['Height'])
   norm=P.inputs['Normal']
   if norm.is_linked:link(norm.links[0].from_socket,bn.inputs['Normal'])
   link(bn.outputs['Normal'],norm)
 (ROOT541/'Audit/decor541.json').write_text(json.dumps(parts,ensure_ascii=False,indent=1),'utf8')

