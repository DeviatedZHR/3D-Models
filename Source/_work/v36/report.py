from pathlib import Path
import json,math,hashlib,sys,csv,collections
p=Path(__file__).resolve().parent
def j(n):return json.loads((p/(n+'.json')).read_text('utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
a=j('candidate_qa');v=j('verification');b=j('candidate_bvh');M=j('motion');V=j('candidate_objs');Old=j('v35_objs');c=j('finalsecondary');ang=j('angles');D=j('direct');U=j('arms/old');motion=j('candidate_path')
assert v['sha256']==sha(p/'candidate.blend') and v['V35']==sha(p.parents[1]/'基石少女-v35-标准站姿定稿.blend')
assert a['samples']==a['hit_samples']==385 and not a['external']and not a['no_link']and a['pmx']['enabled']==31
assert all(a['checksums'].values()) and not a['finger_influence']
def mmax(k):return max(x[2]for x in a[k].values())
def fmt(x):return '%.6f'%x
def csvsave(n,rows):
 with (p/(n+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
rows=[['衣装','主动调整','直接开启旧绑定最大误差 mm','平均 mm','P95 mm','最大 mm','最大点序号 从0开始','V35世界坐标 mm','V36世界坐标 mm','大于0.5 mm','大于1 mm','排除修形后绑定最大误差 mm']]
for n,d in v['per_item'].items():
 rows.append([n,'挂领贴合' if d['designed']else '',fmt(D[n][2]),fmt(d['mean']),fmt(d['p95']),fmt(d['max']),d['index']]+[' / '.join(f'{t:.5f}'for t in d[k]) for k in ('V35_mm','V36_mm')]+[d['over_05'],d['over_1'],fmt(a['bind'][n][2])])
csvsave('A-pose',rows)
rows=[['01 可见部件','类型','旧父骨','新父骨','绑定方式及启用状态','有效权重组','形态键数','回位最大误差 mm，曲线不计']]
for n,q in V.items():
 if q['render']:
  rows.append([n,q['type'],Old[n]['bone'],q['bone'],' / '.join(str(t[1])+' '+('视图+渲染'if t[3]and t[4]else '部分')for t in q['mods'] if t[0]=='ARMATURE') or '父级 '+q['parent'],' / '.join(q['weights']),len(q['keys']),fmt(a['return'][n][2]) if n in a['return']else ''])
csvsave('binding',rows)
csvsave('contacts',[['帧']+list(b['1'])]+[[f]+list(t.values()) for f,t in b.items()])
csvsave('secondary',[['帧']+list(c['1'])]+[[f]+list(t.values())+['']*(len(c['1'])-len(t)) for f,t in c.items()])
sec={k:dict(maximum=max(x.get(k,0) for x in c.values()),frames=[int(f) for f,t in c.items()if t.get(k,0)],tested=sum(k in t for t in c.values())) for k in c['1']}
csvsave('sequence',[['标记','帧','秒','左肘 °','右肘 °','左膝 °','右膝 °','左脚踝 mm','右脚踝 mm','肩缝最大间距 mm']]+[[M['labels'][k],f,round((f-1)/24,3)]+[round(ang[str(f)][side][i],3)for i in range(3)for side in 'LR']+[fmt(motion[str(f)]['seam_max_mm'])] for k,f in M['frames'].items()])
total=dict(sha256=v['sha256'],V35_sha256=v['V35'],visible=len(rows)-1,rig=a['rest'],pose_preserved=v['other_scenes'],thumbnail_cache='Windows 用户目录缩略图缓存未写入，不影响内嵌工程。',paths=a['external'],weak_metadata=a['weak_metadata'],linked_libraries=a['linked_libraries'],checksums=a['checksums'],pmx=a['pmx'],controllers=len(M['controls']),curves=M['fcurves'],unchanged_count=v['sample_count'],unchanged_mm=v['unchanged_pieces_stats'][:3],bind_after_fit=mmax('bind'),leg_mm=a['compare']['双腿 · 原始轮廓'][2],pants_mm=a['compare']['35 · 安全裤 · 靛蓝贴身内层'][2],normalized=max(a['normalized'].values()),old_finger_count=sum(val['count'] for val in U['finger_groups'].values()),max_direct_mm=max(d[2]for d in D.values()),old_thumb_mm=max(d['max']for d in U['thumb']['LX'].values()),thumb_mm=mmax('thumb'),new_axis_max_mm=max(y[n][2]for y in v['test_axes'].values()for n in v['per_item']),seam_mm=a['seam_max_mm'],rigid_edge_pct=100*a['rigid_max'],return_meshes=len(a['return']),return_mm=mmax('return'),bone_return=a['bone_return'],body_pairs=len(b['1']),samples=len(b),major_hits=sum(sum(row.values())for row in b.values()),extra_samples=len(c),additional=sec)
(p/'result.json').write_text(json.dumps(total,ensure_ascii=False,indent=1),'utf8')
print(str(total)[:1400])
