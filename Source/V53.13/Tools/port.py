from pathlib import Path
A=Path(__file__).resolve().parent;old=A.parents[1]/'V53.12/Tools'
def put(a,b,fn=lambda s:s):
 s=(old/a).read_text('utf8')
 (A/b).write_text(fn(s),'utf8')
def change(s):
 return s.replace("Z1","A1").replace("Y5","Z1").replace("get12(","get13(").replace("from b12 import","from b13 import").replace("path=p12;","path=p13;").replace("filepath=str(p12)","filepath=str(p13)").replace("V5312_","V5313_").replace("V53.11/FoldStudy/Temp","V53.12/Temp")
put("poses12.py","poses13.py")
for n in ["projection","basefit","collide12"]:
 put(n+".py",n+".py",lambda s:s.replace("from poses12","from poses13").replace("from b12","from b13"))
put("eval12.py","eval13.py",lambda s:change(s).replace("cacheF/","C12/").replace("extra=add_ons(sc,oo);","extra=sorted(add_ons(sc,oo),key=lambda ob:bool(ob.get('waist13')));cut=0;sz=0;").replace("q,t=geom(ex,dg);vv.append(q)","q,t=geom(ex,dg)\n    if ex.get('waist13'):cut=l;sz=len(q)\n    vv.append(q)").replace("f=np.array(xf,'i'))","f=np.array(xf,'i'),waist_start=cut,waist_count=sz)"))
put("readback.py","readback.py",lambda s:change(s).replace("Y=R.parent/'V53.11/FoldStudy'","Y=R.parent/'V53.12'").replace("str(Y/'Tools')","str(R.parent/'V53.11/FoldStudy/Tools')"))
put("ref12.py","ref13.py",lambda s:change(s).replace("str(RF/'Tools')","str(R.parent/'V53.11/FoldStudy/Tools')").replace("RF=R.parent/'V53.11/FoldStudy'","RF=R.parent/'V53.12'"))
put('section12.py','section13.py',lambda s:change(s).replace("Y/'FoldStudy/Temp'","Y.parent/'V53.12/Temp'").replace("if f not in (144,150,157,160,165,170) else","if False else").replace('if f in (144,150,157,160,165,170):','if True:'))
put('profile12.py','profile13.py',lambda s:change(s).replace("F144、150、157、160、165、170 可切换","F144–170 的每一帧均可切换").replace('拖帧时沿 X +76.3 mm 对比 F144–170','拖动时间条保持剖切位置'))
put('substrain.py','substrain.py',change)
put('detail12.py','detail13.py',change)
put('heat12.py','heat13.py',lambda s:change(s).replace('ref12','ref13').replace('heat12','heat13'))
put('heat12.txt','heat13.txt',change)
put('checkpage.ps1','checkpage.ps1')
put('shot12.ps1','shot13.ps1')
put("gl12.py","gl13.py",lambda s:change(s).replace("gl12","gl13").replace("groups.setdefault(swatch('0943',False),[]).append(extra['f'][frame]+len(v));v=np.vstack([v,extra['p'][frame]])","ef=extra['f'][frame];mask=ef.min(1)>=int(extra['waist_start']) if 'waist_start'in extra and int(extra['waist_count']) else np.zeros(len(ef),bool)\n            groups.setdefault(swatch('0943',False),[]).append(ef[~mask]+len(v))\n            if mask.any():groups.setdefault(swatch('0973',False),[]).append(ef[mask]+len(v))\n            v=np.vstack([v,extra['p'][frame]])"))
put("live12.py","live13.py",lambda s:change(s).replace('V53.12','V53.13'))
put("inspect12.py","inspect13.py",lambda s:change(s).replace("q={'frame':f}", """q={'frame':f}
 for ex in s.objects:
  if not ex.get('waist13'):continue
  vp,fp=geom(ex,dg);bt=tree(vp,fp)
  for name in ['Dress','0940','0972','0973','Cascade','Middle','Turn']:
   q['lining_'+name]=len(hits(bt,tr[name]))
  q['lining_self']=len(selfcheck(bt,fp))"""))
put("master12.py","master13.py",lambda s:change(s).replace("V53.12","V53.13").replace("V53.11","V53.12").replace("5312 ·","5313 ·").replace("裙幅与坐起","后幅与腰衬").replace("shutil.copyfile(masterF,copy)","shutil.copyfile(p12,copy)").replace('A1 调整双层裙摆与安全裤，使用双髋相对角度驱动。','A1 调整衣缘、腰腹内层和双层裙摆后幅，随髋部相对角度变化。'))

