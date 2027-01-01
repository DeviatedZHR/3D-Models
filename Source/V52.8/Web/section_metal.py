"""V52.8 profile and thickness diagrams. Derived from exact rest-pose triangles saved by section528.py."""
from pathlib import Path
import numpy as np,json,math,sys
import shapely as geo
D=Path(__file__).resolve().parents[1];W=D/'Temp'
test=json.loads((W/'section-jobs.json').read_bytes())[0]['test']
data=json.loads((W/'section-readings.json' if test else D/'Audit/sections.json').read_bytes())
cases=data['cases'];chosen=data['chosen']
tr=np.load(W/'section-raw.npz',allow_pickle=False)
keys=['H0','R2','C1','C2','C3','D1','D2','D3']
def select_body(t):
    pts,f=np.unique(t.reshape(-1,3).round(3),axis=0,return_inverse=True)
    f=f.reshape(-1,3);ids=set([int(pts[:,0].argmax())])
    adj=[set()for pt in pts]
    for u,v,w in f:adj[u].update([v,w]);adj[v].update([u,w]);adj[w].update([u,v])
    todo=list(ids)
    while todo:
        for j in adj[todo.pop()]:
            if j not in ids:ids.add(j);todo.append(j)
    return t[np.isin(f[:,0],list(ids))]
def cut(t,ax,h):
    d=t[:,:,ax]-h;f=t[(d.max(axis=1)>0)&(d.min(axis=1)<=0)];b=np.roll(f,1,axis=1)
    hit=(f[:,:,ax]>h)!=(b[:,:,ax]>h)
    u,v=f[hit],b[hit];r=u+(v-u)*((h-u[:,ax])/(v[:,ax]-u[:,ax]))[:,None]
    return r.reshape(-1,2,3)
def casts(t,pt,k):
    a,b,c=t.transpose(1,0,2);u=b-a;v=c-a
    h=np.cross(k,v);den=np.sum(h*u,axis=1);den[abs(den)<1.e-10]=np.nan
    r=pt-a
    x=np.sum(r*h,axis=1)/den;q=np.cross(r,u);y=q@k/den;z=np.sum(v*q,axis=1)/den
    hit=np.where((x>=-1.e-7)&(y>=-1.e-7)&(x+y<=1.0000001)&(z>.00001))[0]
    if not len(hit):return []
    return [(z[i],i) for i in hit[np.argsort(z[hit])]]
def thickness(t,x,z):
    h=casts(t,[x,0.,z],np.array([0.,1.,0.]))
    if not h:return None
    d,idx=h[0];back=np.array([x,d,z]);a,b,c=t[idx]
    n=np.cross(b-a,c-a);n/=np.linalg.norm(n);n*=np.sign(n[1])
    r=casts(t,back,n)
    if not r:return None
    dist,j=r[0]
    return dict(back=back.tolist(),front=(back+dist*n).tolist(),mm=float(dist),axial_mm=float(h[-1][0]-d))
def profile(t):
    a,b=t[:,:,2].min(),t[:,:,2].max()
    rows=[]
    for v in np.linspace(.1,.9,81):
        z=a+(b-a)*v;h=thickness(t,.06,z)
        assert h is not None,(a,b,z)
        rows.append(h)
    d=np.array([w['back'][1]for w in rows]);e=d+[w['axial_mm']for w in rows];z=np.array([w['back'][2]for w in rows])
    def skew(r):
        th=math.atan2(r[0]-r[-1],z[-1]-z[0]);s=(r-np.linspace(r[0],r[-1],len(r)))*math.cos(th)
        return dict(tilt_deg=math.degrees(th),offsets=s.tolist(),peak_mm=float(np.max(s)),peak_abs_mm=float(np.max(abs(s))),min_mm=float(np.min(s)),chord_mm=math.hypot(r[-1]-r[0],z[-1]-z[0]))
    return dict(back=skew(d),front=skew(e),thickness_mm=float(np.median([w['mm']for w in rows])),mid=rows[40],stations=rows)
def wing(t):
    w=t[:,:,0].max()
    rows=[]
    for f in np.linspace(.7,.8,21):
        xx=w*f;z=cut(t,0,xx)[:,:,2];h=thickness(t,xx,.5*(z.min()+z.max()))
        assert h is not None,(w,f)
        rows.append(h)
    return dict(thickness_mm=float(np.median([w['mm']for w in rows])),mid=rows[10],stations=rows)
def radial(t):
    # At the outermost side of the oval band, sample mid-height across 55%-75% of band width.
    zs=t[:,:,2];mid=(zs.min()+zs.max())*.5
    x=cut(t,2,mid)[:,:,0].ravel();x=x[x>10]
    a,b=x.min(),x.max()
    rows=[]
    for i in np.linspace(.55,.75,21):
        v=thickness(t,a+(b-a)*i,mid)
        assert v is not None
        rows.append(v)
    return dict(thickness_mm=float(np.median([w['mm'] for w in rows])),mid=rows[10],stations=rows)
def rock(t):
    # Find the deviation of the rear edge, in side projection, from its own endpoint chord.
    p=t.reshape(-1,3);a=p[p[:,2].argmin()];b=p[p[:,2].argmax()]
    for target in (a,b):
        pick=p[np.abs(p[:,2]-target[2])<.005]
        target[:]=pick[pick[:,1].argmin()]
    return [a,b]
metal={};raw={}
for key in keys:
    old=key=='H0'
    if old:
        crown=tr['H0_0969'];w=select_body(tr['H0_0957'])
        main=np.concatenate([w,crown,tr['H0_0970']]);allparts=np.concatenate([tr['H0_0957'],tr['H0_0969'],tr['H0_0970']])
        rim=None
    else:
        crown=tr[key+'_part4'];w=tr[key+'_part10'];rim=tr[key+'_part2'];main=tr[key+'_Metal']
        allparts=np.concatenate([main,tr[key+'_Pin']]) if key+'_Pin' in tr else main
    header=profile(crown);fin=wing(w)
    ring=radial(rim) if rim is not None else None
    raw[key]=dict(crown=crown,wing=w,rim=rim,outline=allparts)
    metal[key]=dict(crown=header,wing=fin,rim=ring)
    print(key,[(k,round(r['thickness_mm'],3),round(r['mid']['mm'],3))for k,r in metal[key].items() if r is not None],round(header['back']['tilt_deg'],2),round(header['front']['peak_mm'],2),round(header['back']['peak_abs_mm'],2))
out=dict(sha256=data['sha256'],chosen=chosen,pose='R',unit='mm',cases=metal,method='X right, D front, Z up. H0 crown 0969, right wing within connected right-tip piece of 0957. New crown / wing / rim H21_part 4 / 10 / 2. Crown measured at X 0.06 across own Z range from 10% to 90% at 81 stations. Tilt relative to vertical. Chord deviations measured normal to own face chord, positive forward. Right wing uses 21 stations X = 70% to 80% of half-span at midpoint of profile height. Rim measured at mid-Z, 21 stations at 55% to 75% of positive X section width. At each station cast towards front, then along local geometric normal from first-hit back triangle through first exit from same component. Thickness is the median of these normal lengths. H0 has no direct analogue of the new band. No forces inferred.')
dest=(W/'section-metal-data.json')if test else (D/'Audit/sections-metal.json')
if '--verify'in sys.argv:
    assert out==json.loads(dest.read_bytes());print('VERIFIED',dest.name);sys.exit(0)
dest.write_text(json.dumps(out,indent=1,ensure_ascii=False,allow_nan=False),'utf8')


# Portrait sheet. Every silhouette is a union of the actual triangles in side view.
def silhouette(t):
    g=geo.polygons(t[:,:,1:])
    g=geo.union_all(g[geo.is_valid(g)],grid_size=.01)
    rings=[]
    for q in geo.get_parts(g):
        if q.geom_type!='Polygon' or q.area<.025:continue
        rings.extend(np.asarray(r.coords)for r in [q.exterior,*q.interiors] if geo.Polygon(r).area>=.025)
    return rings
def omit_tail(t):
    # The tapered dark hanger in H0 is a separate component of 0957.
    pts,f=np.unique(t.reshape(-1,3).round(3),axis=0,return_inverse=True)
    f=f.reshape(-1,3);ids={int(pts[:,2].argmin())}
    adj=[set()for pt in pts]
    for u,v,w in f:adj[u].update([v,w]);adj[v].update([u,w]);adj[w].update([u,v])
    todo=list(ids)
    while todo:
        for j in adj[todo.pop()]:
            if j not in ids:ids.add(j);todo.append(j)
    return t[~np.isin(f[:,0],list(ids))]
old=np.concatenate([omit_tail(tr['H0_0957']),tr['H0_0969'],tr['H0_0970']])
sil={'H0':silhouette(old)}
for k in keys[1:]:
    sil[k]=silhouette(raw[k]['outline'])
width=3000;height=4910
svg=[f"""<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden}}text{{font-family:"Microsoft YaHei","Segoe UI",sans-serif;font-variant-numeric:tabular-nums}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">"""]
def rect(x,y,w,h,fill,rx=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}"/>')
def path(d,c,sw=2,fill='none',dash='none',alpha=1.):
    svg.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}" opacity="{alpha}"/>')
def line(x,y,a,b,c,sw=2,dash='none'):
    path(f'M{x:.2f} {y:.2f}L{a:.2f} {b:.2f}',c,sw,dash=dash)
def txt(x,y,s,pt=24,c='#172c4a',bold=False,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-weight="{700 if bold else 400}" font-size="{pt}" text-anchor="{anchor}">{s}</text>')
def dot(x,y,r,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="white" stroke-width="1.3"/>')
def trace(p):
    return 'M'+' L'.join(f'{x:.2f} {y:.2f}'for x,y in p)
def clip(x,y,w,h,name):
    svg.append(f'<clipPath id="c{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#c{name})">')
def end():svg.append('</g>')
navy='#162c4d';teal='#0d776e';muted='#546e87';warm='#aa6030';grid='#dfe8ef';accent='#bd3c4e';dark='#234f90'
palette=dict(H0=warm,R2=dark,C1='#9053af',C2=teal,C3='#be3f66',D1='#956303',D2='#176eaa',D3='#b92e68')
titles=dict(H0='原版',R2='上版对照',C1='原版倾角',C2='自然浅弧',C3='低曲率',D1='轻度增厚',D2='原版比例',D3='加强浮雕')
rect(0,0,width,height,'#f0f4f8');rect(0,0,width,192,navy);rect(0,0,width,11,'#4cc4b5')
txt(55,91,'胸扣侧影、弯曲与截面厚度',51,'#fff',True)
txt(58,151,'自然垂臂　/　第 1 帧　/　正交侧视　/　长度单位 mm　/　按求值后的三角网格提取',26,'#d7e2f4')
txt(2940,103,'基石少女　/　V52.8'+('　排版测试' if test else ''),36,'#a8ebe2',True,'end')
def heading(y,k,t,s):
    txt(56,y,k,36,teal,True);txt(146,y,t,34,navy,True);txt(620,y,s,25,muted)
heading(258,'01','佩戴位置的侧影','保留各版在角色身上的实际坐标。金色虚线为 H0，蓝色点线为 R2，其余实线为当前列。每格 10 mm，前方朝右。')
def profile_cell(x,y,k,row):
    c=palette[k]
    rect(x,y,708,721,'#fff',13)
    txt(x+33,y+53,k,36,c,True);txt(x+118,y+50,titles[k],25,navy,True)
    txt(x+675,y+50,f"冠背后倾 {metal[k]['crown']['back']['tilt_deg']:.1f}°",24,muted,False,'end')
    fac=4.44
    sx=lambda x0:x+96+(x0-50)*fac
    sy=lambda y0:y+79+(1380-y0)*fac
    for i in range(50,181,10):
        line(sx(i),sy(1250),sx(i),sy(1380),grid,2 if i%20==0 else 1)
        if i%20==0:txt(sx(i),sy(1250)+36,i,20,muted,False,'middle')
    for i in range(1250,1381,10):
        line(sx(50),sy(i),sx(180),sy(i),grid,2 if i%20==0 else 1)
        if i%20==0:txt(sx(50)-13,sy(i)+7,i,20,muted,False,'end')
    txt(x+17,y+112,'Z',20,muted,True)
    txt(x+47,y+695,'D',19,muted,True)
    def contour(t):return ''.join(trace([(sx(d),sy(z))for d,z in p])+'Z' for p in sil[t])
    path(contour(k),'none',0,c,alpha=.16)
    path(contour('H0'),warm,3,dash='12 7')
    if k!='R2':path(contour('R2'),dark,2.8,dash='3 6')
    path(contour(k),c,3.7)
    pts=metal[k]['crown']['stations']
    for side in ('front','back'):
        path(trace([(sx(q['back'][1]+(q['axial_mm']if side=='front'else 0)),sy(q['back'][2]))for q in pts]),c,2.4)
    for q in (pts[0],pts[-1]):dot(sx(q['back'][1]),sy(q['back'][2]),4.6,c)
for r,codes in enumerate([['R2','C1','C2','C3'],[chosen,'D1','D2','D3']]):
    for i,k in enumerate(codes):profile_cell(53+729*i,295+741*r,k,r)
txt(55,1810,'侧影仅计胸扣外形，去除背部固定件、丝带及 H0 下方独立深色挂件。实线内的两条短线为冠脊中段纵剖的前缘、后缘，圆点为背缘弦端。',25,muted)
heading(1895,'02','消除安装倾角','星冠中央纵剖各取自身高度的 10%–90%。前面与背面各自连弦，沿垂直于弦的方向测偏移，正值为向前。')
def graph(x,y,side):
    rect(x,y,1430,620,'#fff',13)
    txt(x+42,y+54,'冠背 · 相对端点弦线的偏移' if side=='back' else '正棱 · 相对端点弦线的偏移',28,navy,True)
    group=['H0','R2','C1','C2','C3'] if side=='back' else ['H0','R2',chosen,'D1','D2','D3']
    for i,k in enumerate(group):
        x1=x+50+i*218
        line(x1,y+103,x1+41,y+103,palette[k],6,'7 7' if k in ('H0','R2')else 'none');txt(x1+54,y+111,k,23,palette[k],True)
        mm=metal[k]['crown'][side]['peak_abs_mm' if side=='back' else 'peak_mm'];txt(x1+103,y+111,f'{mm:.2f}',23,muted)
    x0=x+105;y0=y+155;endx=x+1365;endy=y+507
    mi=math.floor(min(min(metal[k]['crown'][side]['offsets']) for k in group)-.39)
    ma=math.ceil(max(max(metal[k]['crown'][side]['offsets']) for k in group)+.39)
    sx=lambda z:x0+(z-10)*(endx-x0)/80
    sy=lambda d:y0+(ma-d)*(endy-y0)/(ma-mi)
    for t in range(10,91,10):
        line(sx(t),y0,sx(t),endy,grid,1.8);txt(sx(t),endy+35,str(t)+'%',21,muted,False,'middle')
    for t in range(mi,ma+1):
        line(x0,sy(t),endx,sy(t),grid if t else '#8198ad',2 if t else 3)
        txt(x0-16,sy(t)+7,t,21,muted,False,'end')
    for k in group[::-1]:
        path(trace([(sx(10+i),sy(v))for i,v in enumerate(metal[k]['crown'][side]['offsets'])]),palette[k],3.8,dash='10 8' if k in ('H0','R2')else 'none')
    txt(x+710,y+592,'从根部到尖部的相对高度　/　图例数值为'+('背缘最大绝对偏差' if side=='back' else '正面最大向前起拱'),22,muted,False,'middle')
graph(53,1932,'back');graph(1511,1932,'front')
heading(2635,'03','局部分件的法向厚度','各格为穿过测点和背部法线的局部切片。红线从背面进入同一零件，到首次穿出为止。图中示例为单点，统计表为多点中位数。')

def local_cut(x,y,k,side,title):
    c=palette[k];r=metal[k][side]
    rect(x,y,466,373,'#fff',12)
    txt(x+26,y+43,title,25,navy,True)
    if r is None:
        txt(x+233,y+202,'H0 无同构双槽环',24,muted,False,'middle')
        return
    v=r['mid'];u=np.array(v['back']);n=np.array(v['front'])-u
    n=n/np.linalg.norm(n)
    ref=np.array([1.,0.,0.]) if side=='rim' else np.array([0.,0.,1.])
    ax=ref-n*(ref@n);ax/=np.linalg.norm(ax)
    p=np.cross(n,ax)
    tri=(raw[k][side]-u)@np.stack([n,ax,p],axis=1)
    segs=cut(tri,2,0.)
    txt(x+440,y+43,f"{v['mm']:.2f} mm",24,accent,True,'end')
    fac=10.;origin=x+233-fac*v['mm']/2.;y0=y+209
    clip(x+19,y+62,428,289,k+side)
    rect(x+19,y+62,428,289,'#f8fafc')
    for i in range(-5,7):
        line(origin+50*i,y+48,origin+50*i,y+360,grid,1.8)
        line(x+17,y0+50*i,x+450,y0+50*i,grid,1.8)
    def tosvg(a):return origin+a[0]*fac,y0-a[1]*fac
    path(''.join([trace([tosvg(a),tosvg(b)])for a,b in segs]),c,3.8)
    line(origin-160,y0,origin+480,y0,muted,1.6,'8 7')
    stop=origin+fac*v['mm']
    line(origin,y0,stop,y0,accent,5)
    for x0 in (origin,stop):dot(x0,y0,5.7,accent)
    end()
for i,k in enumerate(['H0','R2',chosen,'D1','D2','D3']):
    x=53+485*i
    rect(x,2676,466,54,palette[k],9)
    txt(x+233,2713,k+'　'+titles[k],27,'#fff',True,'middle')
    for j,(side,title) in enumerate([('crown','冠脊中高处'),('wing','翼展 75% 处'),('rim','环带 65% 处')]):
        local_cut(x,2742+388*j,k,side,title)
txt(55,3934,'每小格 5 mm。切片以局部法线为水平轴，左为背、右为正。冠、翼的竖轴指向上方，环带的竖轴指向外侧。',24,muted)
heading(4017,'04','厚度与弧面实测','倾角以竖直方向为基准。冠背偏差、正脊起拱见上图，后三列为沿几何法线测得的厚度中位数。')
cols=[87,837,1240,1640,2050,2470,2888]
rect(53,4052,2894,65,navy,8)
for i,(xx,s) in enumerate(zip(cols,['胸扣版本','冠背后倾','冠背偏差','正脊起拱','冠脊厚度','翼中厚度','双槽环厚度'])):
    txt(xx,4095,s,26,'#fff',True,'start' if not i else 'end')
for i,k in enumerate(keys):
    y=4117+65*i
    rect(53,y,2894,65,'#fff' if i%2==0 else '#f7f9fe')
    rect(53,y,8,65,palette[k]);txt(cols[0],y+43,k+'　'+titles[k],26,palette[k],True)
    r=metal[k];crown=r['crown']
    row=[f"{crown['back']['tilt_deg']:.2f}°",f"{crown['back']['peak_abs_mm']:.2f}",f"{crown['front']['peak_mm']:.2f}"]
    row+=[f"{r[k]['thickness_mm']:.2f}" if r[k] else '—' for k in ('crown','wing','rim')]
    for j,v in enumerate(row):txt(cols[j+1],y+43,v,27,navy,False,'end')
txt(55,4706,'测量口径',27,teal,True)
txt(247,4706,'冠脊取 X = 0.06 mm，避开中缝，在自身高度 10%–90% 内取 81 点。H0 取 0969，其他各版取胸扣金属第 4 分件。',24,muted)
txt(247,4754,'右翼取半展的 70%–80%，在各站截面的上下中点取样。环带取双槽主环中高处，自内沿向外取带宽的 55%–75%。各取 21 点。',24,muted)
txt(247,4802,'H0 为原始尺寸，未缩放。其翼部取 0957 右翼连通片。原版与新版的表面起伏和宽度不同，局部厚度不能直接代表整件用料。',24,muted)
txt(247,4850,'图中只比较静态三维形状。安装后的受力、弯曲刚度及实际制造容差均未作物理模拟。',24,muted)
svg.append('</svg>')
(W/'section-metal.html').write_text(''.join(svg),'utf8')
(W/'section-metal-job.json').write_text(json.dumps(dict(tag='metal',width=width,height=height,test=test)),encoding='utf8')
