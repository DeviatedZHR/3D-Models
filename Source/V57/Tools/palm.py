from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
for f in [354,700,2460,2487,2505,2526,2540,2555,2572,2581]:
 sample(f);A=src.pose.bones
 side='左'
 def p(n):return src.matrix_world@A[side+n].head
 elbow=p('ひじ');wrist=p('手首');middle=p('中指１');index=p('人指１');little=p('小指１')
 print(f,coords([elbow,wrist,middle,p('中指３')]),'across',coords((index-little).normalized()),'palm',coords((index-little).cross(middle-wrist).normalized()),flush=True)
