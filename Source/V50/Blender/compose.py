"""Reassemble a V49 motion preview using only the split V49 modules."""
import sys, argparse, gzip, gc, re
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common49 import *
import pack48 as pack
offsets=read(rig/'offsets.json')
split=np.load(rig/'split.npz')
def unpack(p):
 data=gzip.decompress(p.read_bytes())
 ix=4+int.from_bytes(data[:4],'little')
 _,_,groups=json.loads(data[4:ix])
 for tag,k,rows,n in groups:
  ids=np.frombuffer(data,'<u4',n,ix)-offsets[k];ix+=4*n
  size=len(rows)*n*3
  delta=np.frombuffer(data,'<i2',size,ix).reshape(len(rows),n,3);ix+=size*3
  yield k,rows,ids,delta
 assert ix==len(data),p
def install_actions(s,role,info):
 bank=motion/(role+'-actions.blend')
 if digest(bank)!=info['bank_sha256']:raise ValueError('Motion bank changed. Author a new binding manifest first.')
 wanted=sorted({r['action']for r in info['bindings']})
 with bpy.data.libraries.load(str(bank),link=False)as (src,dst):
  assert set(wanted)<=set(src.actions)
  dst.actions=wanted.copy()
 actions=dict(zip(wanted,dst.actions))
 for row in info['bindings']:
  o=getattr(bpy.data,row['collection'])[row['owner']]
  ad=o.animation_data_create()
  if ad.action:raise ValueError('Conflicting action on '+o.name)
  a=actions[row['action']]
  ad.action=a
  ad.action_slot=next(slot for slot in a.slots if slot.identifier==row['slot'])
  ad.action_blend_type=row['blend'];ad.action_extrapolation=row['extrapolation'];ad.action_influence=row['influence']
  o.update_tag()
 for name,frame,cam in info['markers']:
  marker=s.timeline_markers.new(name,frame=frame)
  if cam:marker.camera=bpy.data.objects[cam]
def install_tables(objects,ctrlobj,ranges,cache):
 data={}
 for k in ['body','shorts']:
  labels=[];sets=[]
  for clip,frames in ranges.items():
   with np.load(cache/'Anatomy/Delta'/(clip+'.npz'))as u:
    arr=u[k]
    assert len(arr)==len(frames)
    sets.append((u[k+'_idx'],arr))
   labels.extend(frames)
  o=objects[k]
  data[k]=pack.direct(o,ctrlobj,'03 · 关节平滑与接触',o.name,np.asarray(labels),sets)
  del sets;gc.collect()
 print('BODY',len(labels),flush=True)
 for desc,layer in [(pack.GT,'pose'),(pack.GS,'collision')]:
  data[layer]={}
  blocks={}
  for clip,frames in ranges.items():
   if clip=='legacy' and layer=='pose':continue
   name='legacy-overlay' if clip=='legacy' else clip+'-'+layer
   blocks[clip]=list(unpack(cache/'SolverOutput'/(name+'.gz')))
  for k in sorted({k for g in blocks.values() for k,*rest in g}):
   o=objects[k];lookup=split[k]
   assert lookup.min()>=0 and lookup.max()<len(o.data.vertices)
   labels=[];sets=[]
   for clip,group in blocks.items():
    for objid,rows,ids,dx in group:
     if objid!=k:continue
     ix,first,inv=np.unique(lookup[ids],return_index=True,return_inverse=True)
     v=dx[:,first]
     assert np.max(np.abs(v[:,inv.reshape(-1)].astype('i')-dx))<=1
     labels.extend(ranges[clip][rows])
     sets.append((ix,v.astype('f')*.00001))
   data[layer][k]=pack.direct(o,ctrlobj,desc,k,np.asarray(labels),sets)
  print('LAYER',layer,len(data[layer]),flush=True)
  del blocks;gc.collect()
 return data
def compose(role,clip='all',raw=False,base=None,cache=None,appearance=False,stream=False,binary=None):
 info=read(motion/(role+'-bindings.json'))
 base=Path(base).resolve() if base else models/(role+'.blend')
 cache=Path(cache).resolve() if cache else root/'Cache'
 if not raw and not appearance and digest(base)!=info['model_sha256']:
  raise ValueError('Edited base: use --raw first. For appearance-only edits, verify manually and use --appearance. Changes to the body or garments need a remap and recomputation.')
 s=load(base)
 if node_tables() or not s.get('V49Mode','').startswith('EDIT'):raise ValueError('Expected a split base')
 expected=read(rig/(role+'-skeleton.json'))
 if pose_signature(s)!=expected:raise ValueError('Bone hierarchy or rest pose differs. Retarget the motion first.')
 if not raw and meshes(s,role)!=info['meshes']:raise ValueError('Mesh, binding or vertex mapping changed')
 ranges={'legacy':np.r_[701:1277,1301:1398]}
 ranges.update({n:np.arange(a,b+1)for n,a,b in info['tracks']})
 if binary:
  if not re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_-]{0,63}',clip) or clip!=binary.stem or clip in ('legacy','all'):raise ValueError('Pass a safe non-legacy --clip ID matching the file stem.')
  frame_count,trailing=divmod(binary.stat().st_size,156*7*4)
  if trailing or not 2<=frame_count<=4998:raise ValueError('A .bin preview needs 2–4998 frames. Segment longer tracks before the solve.')
  start=int(ranges[clip][0]) if clip in ranges and len(ranges[clip])==frame_count else 1501
  ranges={clip:np.arange(start,start+frame_count)}
 elif clip!='all':ranges={clip:ranges[clip]}
 if not raw and cache!=(root/'Cache'):
  report=read(cache/'report.json')
  for key,frames in ranges.items():
   record=report['clips'][key]
   streamfile=binary or root/'Motion/Clips'/(key+'.bin')
   if record['motion_sha256']!=digest(streamfile) or record['frames']!=len(frames):
    raise ValueError('The cache belongs to a different motion.')
   products=['Anatomy/Delta/'+key+'.npz']+['SolverOutput/'+key+'-'+s+'.gz' for s in (['overlay'] if key=='legacy' else ['pose','collision'])]
   for rel in products:
    if record['output_sha256'][rel]!=digest(cache/rel):raise ValueError('Recomputed file changed: '+rel)
  for rel,h in report['inputs_sha256'].items():
   if rel.startswith(('Model/Web/','Physics/Anatomy/')) and (not (root/rel).resolve().is_relative_to(root) or digest(root/rel)!=h):raise ValueError('Incompatible model: '+rel)
 start=min(int(frames[0])for frames in ranges.values());end=max(int(frames[-1])for frames in ranges.values())
 if clip=='all':start,end=info['range']
 if stream:
  if role!='game' or clip in ('all','legacy'):
   raise ValueError('Use --stream with game and a single named non-legacy clip.')
  from stream49 import install
  install(s,clip,ranges[clip],binary)
 else:
  install_actions(s,role,info)
  import sew50
  sew50.sync_action(s,role)
 c=s.objects[ctrl];mods={}
 if not raw:
  for k,v in info['control'].items():c[k]=v
  mods=install_tables(dict(zip(keys,targets(s,role))),c,ranges,cache)
  import sew50
  sew50.install(s,role,ranges,cache)
 c.update_tag()
 for k in [s]+[sc for sc in bpy.data.scenes if sc.name.startswith(('48.1','48.2'))]:
  k.frame_end=end;k.frame_start=start;k.frame_set(info['frame'] if clip=='all' else start)
 s['V49Mode']='PREVIEW / '+clip+(' / raw' if raw else ' / solved')
 s['GeneralMotion']='V50 · '+clip+' · '+str(sum(map(len,ranges.values())))+' frames'
 bpy.context.view_layer.update()
 return s,ranges,mods
def parse():
 parser=argparse.ArgumentParser()
 parser.add_argument('role',choices=roles)
 parser.add_argument('--clip',default='all')
 parser.add_argument('--raw',action='store_true')
 parser.add_argument('--appearance',action='store_true',help='Accept a cosmetically edited copy after the 33 driven meshes and bind transforms pass checks')
 parser.add_argument('--stream',action='store_true',help='Build a single game take from Motion/Clips; skip the original action bank')
 parser.add_argument('--binary',type=Path,help='Independent 156-bone .bin file. Pass --raw, or --cache with a matching Physics/solve.py report')
 parser.add_argument('--base',type=Path)
 parser.add_argument('--cache',type=Path)
 parser.add_argument('--name',default='')
 parser.add_argument('--check',action='store_true')
 parser.add_argument('--in-memory',action='store_true')
 return parser.parse_args(args())
def main():
 a=parse()
 if a.binary and not (a.stream and (a.raw or (a.cache and a.cache.resolve()!=root/'Cache'))):raise ValueError('Custom bone streams require --stream with --raw or a separately computed --cache')
 if a.appearance and (not a.base or a.raw):raise ValueError('Use --appearance only with --base for solved preview')
 if a.check and (a.raw or a.base or a.cache):raise ValueError('Use --check for the original solved split only')
 name=a.name or (a.role+'-'+a.clip+('-stream' if a.stream else '')+('-raw' if a.raw else ''))
 if not name or any(k not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for k in name):raise ValueError('Choose a short portable output name.')
 dest=temp/(name+'.blend')
 if not a.in_memory and dest.exists():raise FileExistsError('Select --name for another preview: '+str(dest))
 s,ranges,mods=compose(a.role,a.clip,a.raw,a.base,a.cache,a.appearance,a.stream,a.binary)
 if not a.in_memory:
  save(dest)
  s=load(dest)
  print('REOPENED',dest,dest.stat().st_size,flush=True)
 if a.check:
  from verify50 import compare
  compare(s,a.role,a.clip,ranges,name,None if a.in_memory else dest)
if __name__=='__main__':main()
