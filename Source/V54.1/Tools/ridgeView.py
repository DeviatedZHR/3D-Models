from pathlib import Path
import sys,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R/'Tools'))
from fitView import *
import ridgeFinish
tag=sys.argv[-1]
s,o=load541('A1' if tag=='A1' else 'B1',out)
if tag not in ['B1','A1']:ridgeFinish.apply(s,o)
b16.activate(s,171);prep(s)
for k,a,e,ctr,w in [('user',40,62,(-105,-38,1350),297),('front',0,16,(0,-73,1320),430),('mirror',-40,62,(105,-38,1350),297),('neck',39,40,(-54,-61,1353),247)]:
 res=(519,717)if k in ['user','mirror'] else (700,482)
 camera(s,T/f'ridge{tag}_{k}_g.webp',a,e,ctr,w,res=res,neutral=True)
 sh=s.display.shading;sh.studio_light='studio.sl';sh.color_type='MATERIAL';sh.show_object_outline=True;sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_shadows=False
 s.render.filepath=str(T/f'ridge{tag}_{k}_w.webp');bpy.ops.render.render(write_still=True,scene=s.name)
 if tag not in ['A1','B1']:camera(s,T/f'ridge{tag}_{k}_c.webp',a,e,ctr,w,res=res,neutral=False)

