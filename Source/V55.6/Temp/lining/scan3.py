from pathlib import Path
exec(Path('V55.6/Temp/lining/scan.py').read_text('utf8').split('for f in [171')[0])
for i in [137,139,420,422]:print(i,fit(rest[i]),flush=True)
rows=[]
for f in [85,171,193,203,214,215,217,229,235,240,251]+list(range(445,516)):
 v,m=record(f);ts={k:build(k) for k in ['0940','0972','dress','0938','0939','0943']}
 c=v['0940'];dif=c[54,1]-c[951,1]
 w0=6.5*smooth((-.001-dif)/.017)
 move=(w[:,0]*w0)[:,None]*[-1,.32,0]+(w[:,1]*.54)[:,None]*[0,-1,0]
 tt=build('0940',c+move*.001)
 old=[len(ts['0940'].overlap(ts[n]))for n in ('0972','dress','0939','0943')]+[selftest('0940',ts['0940'])]
 rr=[len(tt.overlap(ts[n]))for n in ('0972','dress','0939','0943')]+[selftest('0940',tt)]
 rows.append([f,old,rr])
 if rr[0:2]!=[0,0] or old[2:]!=rr[2:]:
  ix=sorted({j for k,q in tt.overlap(ts['dress']) for j in m['0940'][k]})
  print(f,old,rr,ix,'w',round(w0,2),flush=True)
(D/'scan3.json').write_text(json.dumps(rows))
