from pathlib import Path
d=Path(__file__).resolve().parents[1]/'Tools'
exec((d/'base.py').read_text('utf8'))
exec(tool('mesh'))
mon=get('0939')
record={}
targets=list(range(0,173))+list(range(1158,1427,3))+list(range(2691,2852,3))+list(range(180,870,23))+list(range(870,3739,36))
for f in sorted(set(targets)):
 sample(f);p=evaluate(mon).data.vertices
 u=(p[710].co-p[748].co).z
 v=(p[748].co-p[745].co).y
 w=smooth((u+.009)/.01)*smooth((v+.005)/.0023)
 if w>0:record[f]=[u,v,w]
 if f%30==0:print(f,len(record),flush=True)
(base/'Audit/armsOldCue.json').write_text(json.dumps(dict(checked=len(set(targets)),activated=record),indent=1),'utf8')
print(len(set(targets)),list(record)[:40])
