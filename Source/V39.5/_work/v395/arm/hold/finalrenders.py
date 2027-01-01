from pathlib import Path
import sys
p=Path(__file__).resolve().parent
src=(p/'render.py').read_text('utf8').replace("p/(name+'.blend')","p/('final_'+name+'.blend')").replace("p/(name+'_'","p/('final_'+name+'_'")
src=src.replace("runpy.run_path(str(p/'hair.py'))['check'](s,p)","""ns={}
  exec((p/'hair.py').read_text('utf8').replace('wavefull.json','final_wavefull.json').replace('hair_depth.json','final_hair_depth.json'),ns)
  ns['check'](s,p)""")
exec(src,globals())
