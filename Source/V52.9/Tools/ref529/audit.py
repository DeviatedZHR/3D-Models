"""Compare AR2 to complete PMX bodies using rest mesh, weights, and FK transfer outputs."""
from pathlib import Path
import numpy as np,json,sys,hashlib
T=Path(__file__).resolve().parent;V=T.parents[1];D=V/'Temp/ref'
s=dict(np.load(D/'sequence.npz'))
B=dict(np.load(D/'AR2.npz'));seq={name:i for i,name in enumerate(s['bn'])}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(T.parent/'pose529.py')==str(s['pose_sha'])
norm=lambda x:np.linalg.norm(x,axis=-1)
def stat(v):return np.percentile(v,[0,50,95,100],axis=0).round(3).tolist() if len(v) else []
def angle(a,b):
 return np.rad2deg(np.arctan2(norm(np.cross(a,b)),np.sum(a*b,axis=-1))).round(6)
def rounded(v):return np.asarray(v,dtype='d').round(4).tolist()
report=dict(source='V52.8/AR2',motion_sha256=str(s['pose_sha']),unit='mm',axis='X character left, Y rear, Z up',frame_step=3,frames=s['f'].tolist(),camera=dict(size=[440,600],orthographic_mm=2050,center=[0,0,940],yaw_deg=[0,-46],side_frames=list(range(1,110,12))),notes=[
 '三者颈根统一在 Z=1386.6。截面和顶点区间以各自初始姿态在同一坐标系测量。中心截面、中心最大前伸存在姿势、衣层、发型和躯干缺片差异，不直接做缩放。',
 'AR2 是原始基线，分区权重来自蒙皮前的骨骼组，体块来自同拓扑求值点或源点。PMX 按原始三角形及 BDEF1/2/4 重算，不引入辅助骨摆动。权重为区域内按顶点平均，分区可重叠。',
 '参考 FK 跟随新动作胸腰、颈头、肩根相对胸段的位移与旋转、臂与手腕方向及手指相对旋转。保留原骨长，手部落点不强制对齐。躯干与腿沿本动作，不另加步态、足 IK、关节动力学或物理摆动。并非原作动作。',
 '参考图橙色指上臂附属件，青色是小刻躯干部件。面部阴影贴片不显示。AR2 的动作统计仅为骨架数据，未假设与候选的修订蒙皮相同。向量及区间统计依次为最小、中位、95百分位、最大。'
],models={})
def profile(d,k):
 n=d['n'].tolist();P=d['parents'];p=d['p'];q=d['loc'];ids=d['ids'];w=d['ws'];part=d['part'];f=d['f'];X,Y,Z=p.T
 on=k=='AR2'
 ct=np.bincount(ids[w>1.e-7],minlength=len(n));loads=np.bincount(ids[w>1.e-7],w[w>1.e-7],minlength=len(n))
 out=report['models'][k]=dict(label={'AR2':'基石少女 V52.8·AR2','D':'女管理员·无面具','X':'小刻'}[k],sha256=str(d['sha']),n_bones=len(n),weighted_bones=int(np.sum(ct>0)),vertices=len(p),triangles=len(f),class_counts=np.bincount((w>1e-7).sum(axis=1)).tolist(),rest_bbox_mm=rounded(np.array([p.min(0),p.max(0)])),rig_fields=['name','parent_index','rest_XYZ','weighted_vertices','weight_sum'],rig=[[a,int(P[b]),rounded(q[b]),int(ct[b]),round(float(loads[b]),4)]for b,a in enumerate(n)])
 if not on:out.update(mmd_title=str(d['title']),scale_to_mm=float(d['scale']),mmd_BDEF124_SDEF_QDEF=d['cnt'].tolist())
 def I(a,b):return n.index(a if on else b)
 main={'spine':I('DEF-Spine','上半身'),'ribs':I('DEF-RibCage','上半身1'),'chest':I('DEF-Chest','上半身2'),'neck':I('DEF-Neck','首'),'head':I('DEF-Head','頭')}
 for side,a in [('R','右'),('L','左')]:
  for g,x,y in [('clavicle','Shoulder','肩'),('shoulder','UpperArm_1','腕'),('elbow','Forearm_1','ひじ'),('wrist','Wrist','手首'),('finger','Finger_Middle1','中指１'),('hip','Thigh_1','足'),('knee','Knee_1','ひざ'),('ankle','Foot','足首'),('toes','Toes','つま先')]:main[g+side]=I('DEF-'+x+'.'+side,a+y)
 out['landmarks']={a:rounded(q[b]) for a,b in main.items()}
 out['lengths']={a+'_'+b:round(float(norm(q[main[a]]-q[main[b]])),3) for a,b in [('shoulderR','shoulderL'),('hipR','hipL'),('neck','head'),('chest','neck'),('ribs','chest'),('spine','ribs'),('clavicleR','shoulderR'),('shoulderR','elbowR'),('elbowR','wristR'),('wristR','fingerR'),('hipR','kneeR'),('kneeR','ankleR'),('ankleR','toesR')]}
 out['lengths']['neck_to_hip_Z']=round(float(q[main['neck'],2]-q[main['hipR'],2]),3)
 zones=out['zones']={}
 def zone(name,mask):
  if not mask.any():zones[name]={'count':0};return
  ix=ids[mask].ravel();weights=w[mask].ravel()
  counts=np.bincount(ix[weights>1e-7],weights[weights>1e-7],minlength=len(n))
  zones[name]=dict(count=int(mask.sum()),bbox=rounded([p[mask].min(0),p[mask].max(0)]),center=rounded(p[mask].mean(0)),weight_pct={n[j]:round(float(counts[j]*100/counts.sum()),3)for j in np.argsort(-counts) if counts[j]>1.e-5})
  return
 zonesm={}
 if on:
  skin=part=='0972';cl=np.isin(part,['0935','0936','0937','0938','0939','0940','0941','0942','Dress','Cascade','Middle','Turn','0943','0974','0973','0960','0959','0961','0962','0963','0964'])
  for x in np.unique(part):zone('mesh_'+str(x),part==x)
  zonesm.update(hair=np.isin(part,['0538','0539']),hair_trim=np.isin(part,[x for x in np.unique(part)if '0540'<=x<'0935']),face=np.isin(part,['0010','0012','0422','0423']),arm_l=part=='0000',arm_r=part=='0954',shoulder_r=part=='0958',brooch=np.isin(part,['Metal','Pin','Seat']),silk=np.isin(part,['0948','0949','0950']))
 else:
  skin=part==9;cl=(part>=10)&(part<=13)
  grip=ids[np.arange(len(p)),w.argmax(1)]
  for x in np.unique(part):zone('pmx_mat_'+str(x),part==x)
  zonesm.update(hair=(part==7),face=part<7,arm_r=grip==85)
  if k=='X':zonesm.update(arm_l=grip==83,torso_r=grip==84,torso_l=grip==82,tail=part==14)
  if k=='D':zonesm['clavicle_l']=grip==n.index('jian_shiping_move_ctrl_jnt')
 for layer,mask in [('skin',skin),('garment',cl)]:
  for title,m in {'central_front':(abs(X)<78)&(Y<-25)&(Z>1210)&(Z<1335),'neck':(abs(X)<69)&(Z>1360)&(Z<1460),'shoulder_r':(X< -72)&(X> -134)&(Z>1280)&(Z<1390),'waist':(abs(X)<160)&(Z>1020)&(Z<1110),'pelvis':(abs(X)<170)&(Z>875)&(Z<970),'thigh':(abs(X)<170)&(Z>640)&(Z<790),'shin':(abs(X)<150)&(Z>260)&(Z<460),'shoes':(Z<175)}.items():
   zonesm[layer+'_'+title]=mask&m
  for title,first,second in [('upper_arm','shoulderR','elbowR'),('lower_arm','elbowR','wristR')]:
   u=q[main[first]];axis=q[main[second]]-u
   t=(p-u)@axis/(axis@axis);dperp=norm(p-u-t[:,None]*axis)
   in_zone=mask&(t>.21)&(t<.79)&(dperp<95)
   zonesm[layer+'_'+title+'_r']=in_zone
   out[layer+'_'+title+'_radius']=stat(dperp[in_zone])
  zonesm[layer+'_hand_r']=mask&(norm(p-q[main['fingerR']])<90)&(X<q[main['wristR'],0]+5)
 for name,mask in zonesm.items():zone(name,mask)
 # Robust centreline/front half-space slices. Include only triangles entirely within each material layer.
 profiles=out['slices']={}
 for label,mask in [('skin',skin),('garment',cl)]:
  tri=p[f[np.all(mask[f],axis=1)]];pr=profiles[label]={}
  for z in (1350,1330,1310,1290,1270,1250,1210,1140,1060,965,900,760,565,325,120):
   use=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>z)]
   a=use.reshape(-1,3);b=np.roll(use,1,axis=1).reshape(-1,3);cross=(a[:,2]>z)!=(b[:,2]>z)
   a=a[cross];b=b[cross];pts=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
   pts=pts[np.abs(pts[:,0])<=175]
   if len(pts):
    center=pts[(np.abs(pts[:,0])<22)&(pts[:,1]<0)]
    pr[z]=dict(x_range=rounded([pts[:,0].min(),pts[:,0].max()]),front_D=round(-float(pts[:,1].min()),2),center_front_D=round(-float(center[:,1].min()),2) if len(center) else None)
   else:pr[z]=None
 if on:Q=s['h']
 else:
  se=dict(np.load(D/(k+'seq.npz')));assert str(se['pose_sha'])==str(s['pose_sha']);Q=se['q'];v=se['v']
  for label,mask in zonesm.items():
   if not mask.any():continue
   z=zones[label];dif=v[:,mask,:]-v[:1,mask,:]
   z.update(delta_center_37=rounded(dif[12].mean(0)),motion_37_mm=stat(norm(dif[12])),motion_97_mm=stat(norm(dif[32])),max_motion_mm=round(float(norm(dif).max()),3))
  out['transfer']={}
  for side in 'RL':
   suffix='.'+side
   for start,end,src in [('shoulder','elbow','UpperArm_1'),('elbow','wrist','Forearm_1'),('wrist','finger','Wrist')]:
    u=Q[:,main[end+side]]-Q[:,main[start+side]];a=seq['DEF-'+src+suffix]
    out['transfer'][start+'_'+side+'_axis_error_deg']=stat(angle(u,s['t'][:,a]-s['h'][:,a]))
   out['transfer']['wrist_'+side+'_position_diff_mm']=stat(norm(Q[:,main['wrist'+side]]-s['h'][:,seq['DEF-Wrist'+suffix]]))
 out['frames']={}
 for j,frame in enumerate(s['f']):
  frame=int(frame);a=Q[j];info=dict(shoulder_span=round(float(norm(a[main['shoulderR']]-a[main['shoulderL']])),3))
  for key,i in main.items():info[key]=rounded(a[i])
  if not on:
   info['bounds']=rounded([v[j].min(0),v[j].max(0)])
   info['parts']={b:rounded(v[j,zonesm[b]].mean(0)) for b in ['arm_r','arm_l','torso_r','torso_l','clavicle_l'] if b in zonesm}
  out['frames'][frame]=info
 print(k,out['lengths'],'weighted',out['weighted_bones'], 'F37 shoulders',out['frames'][37]['shoulder_span'],out.get('transfer',{}))
for k in ('AR2','D','X'):profile(B if k=='AR2' else dict(np.load(D/(k+'.npz'))),k)
report['tracked']=json.loads((D/'anchors.json').read_bytes())
report['tracked_method']='各参考在F1取近上臂或肘部骨主导衣面的30个最近附件点，锁定其服装三角形及重心坐标，逐帧测两点三维距离的第25、50、75百分位。不是实际缝线编号，也不等于两网格的最小距离。'
from PIL import Image
clips=report['renders']={}
for k in 'DX':
 for a,frames in [('f',s['f']),('s',list(range(1,110,12)))]:
  for f in frames:
   pic=D/f'{k}-{f:03d}-{a}.webp'
   with Image.open(pic)as im:
    im.load();assert im.size==(440,600) and im.mode=='RGBA'
    r=im.getchannel('A').getbbox()
    assert min(r[0],r[1],440-r[2],600-r[3])>=1,(pic,r)
    clips[pic.name]=dict(bounds_px=r,sha256=sha(pic))
assert len(clips)==94
path=V/'Audit/ref529.json' 
buf=json.dumps(report,ensure_ascii=False,indent=1).encode('utf8')
if '--verify'in sys.argv:assert buf==path.read_bytes()
else:path.write_bytes(buf)
print(path,len(buf))

