from pathlib import Path
__file__=str(Path("V61/Tools/adapt61.py").resolve())
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
exec(tool('move61'))
exec(tool('adapt61'))
p=install_move61()
t=time.time();r=install_adapt61(first,p['count'])
print('elapsed',time.time()-t,flush=True)
(base/'Temp/adapt_move.json').write_text(json.dumps(r,indent=1,ensure_ascii=False),'utf8')
for f in np.unique(np.linspace(first,first+p['count']-1,27,dtype='i')):
 sample(int(f));o=evaluate(ks)
 print(int(f),'mm',np.round(np.array(r['focus'][f-first])*1000,2),flush=True)
