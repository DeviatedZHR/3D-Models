import runpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
src=(p.parents[1]/'v34/contact.py').read_text('utf8')
src=src.replace('args=sys.argv[sys.argv.index(\'--\')+1:]',"args=[p.parents[1]/'v34/master.blend','base']").replace('for sc in list(bpy.data.scenes):',"""print(runpy.run_path(str(p/'apply.py'))['apply'](s),flush=True)
for sc in list(bpy.data.scenes):""")
exec(src)
