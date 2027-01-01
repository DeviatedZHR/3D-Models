from pathlib import Path
__file__=str(Path('V61/Tools/adapt61.py').resolve())
exec((Path(__file__).parent/'ribcheck.py').read_text('utf8').split("if mode=='base':")[0])
exec(tool('mesh'));exec(tool('adapt61'))
first=5469;n=77
d=adapt_sample61(first,n)
g=bpy.data.node_groups['V60 · 丝带惯性 0950']
track=next(t for t in g.animation_data.nla_tracks if t.strips[0].frame_start==first)
st=track.strips[0];data={}
L=.094
for fc in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves:
 data[fc.data_path]=np.array([[fc.evaluate(i)]for i in range(n)])
pitch=np.arctan2(-d['legs'][:,:,1],-d['legs'][:,:,2]).min(axis=1)
lean=np.clip(d['C'][:,2,1],0.,.72)
print('pitch',pitch[::4],flush=True)
def sweep(mm,a,b,sl):
 curves={}
 for label in ('中段','末梢'):
  node=next(x for x in g.nodes if x.label==label)
  paths=[v.path_from_id('default_value') for v in node.inputs]
  f=np.clip((pitch-a)/(b-a),0.,1.)
  f=(f*f*(3.-2*f))[:,None]
  y=data[paths[1]]-mm*.001*f
  x=data[paths[0]]-.001*sl*f
  planned=L-np.sqrt(np.maximum(1e-10,L*L-y*y-x*x))
  curves[paths[0]]=x;curves[paths[1]]=y;curves[paths[2]]=np.where(f>0,planned,data[paths[2]])
 strip_action(g,'sweep',curves,first)
 return curves

g2=bpy.data.node_groups['V60 · 丝带惯性 0948']
st=next(t for t in g2.animation_data.nla_tracks if t.strips[0].frame_start==first).strips[0]
D2={fc.data_path:np.array([[fc.evaluate(i)]for i in range(n)]) for fc in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves}
for a,b in [(32,9),(32,17),(34,12),(34,23),(36,17),(36,25)]:
 curves=sweep(a,.55,1.,0.)
 curves2={}
 for label in ('中段','末梢'):
  node=next(x for x in g2.nodes if x.label==label)
  paths=[v.path_from_id('default_value') for v in node.inputs]
  f=np.clip((pitch-.55)/.45,0.,1.)
  f=(f*f*(3.-2*f))[:,None]
  y=D2[paths[1]]-b*.001*f
  x=D2[paths[0]]
  curves2[paths[1]]=y;curves2[paths[2]]=(y*y+x*x)/.16
 strip_action(g2,'join',curves2,first)
 out={}
 for i in [25,36,40,48]:
  _,hits=scan(first+i)
  if hits:out[i]=hits
 print(a,b,out,flush=True)
