"""V52.5 | Measured cuts of the evaluated meshes. Run with Blender in background.
-- demo uses V52.4 as a layout fixture and only writes into Temp.
-- draft NAME uses Temp/NAME.blend. No arguments selects the released Blender scene.
"""
import bpy, sys, json, hashlib, math
from pathlib import Path
import numpy as np

D=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
demo='demo' in args
draft='draft' in args
tmp=D/'Temp'
tmp.mkdir(parents=True,exist_ok=True)
src=(tmp/(args[args.index('draft')+1]+'.blend') if draft else
     next(((D.parent/'V52.4' if demo else D)/'Blender').glob('*.blend')))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
C=bpy.context
labels=['H0','H2','H2.1']
layers={'Dress':'inner','0937':'lapel','0940':'coat','Metal':'metal','0957':'metal','0969':'metal','0970':'metal',
        '0948':'silk','0949':'silk','0950':'sash'}
order=['inner','coat','lapel','sash','silk','metal']
Z=1330.0

def gather(sc):
    C.window.scene=sc
    sc.frame_set(1)
    C.view_layer.update()
    dg=C.evaluated_depsgraph_get()
    out={g:[] for g in order}
    ids=[]
    for o in sc.objects:
        code=o.get('id524',o.get('id523',''))
        if o.type!='MESH' or code not in layers: continue
        ids.append((code,o.name))
        ob=o.evaluated_get(dg)
        me=ob.data
        me.calc_loop_triangles()
        v=np.array([(ob.matrix_world@v.co)[:] for v in me.vertices])*1000
        v[:,1]*=-1
        f=np.array([tri.vertices[:] for tri in me.loop_triangles],dtype=int)
        out[layers[code]].append(v[f])
    print('objects',sc.name,ids,flush=True)
    return {k:np.concatenate(v) for k,v in out.items()},ids

def cut(tris,axis,value):
    # Each triangle straddling a plane contributes one exact straight segment.
    s=tris[:,:,axis]-value
    pick=(s.max(axis=1)>0)&(s.min(axis=1)<=0)
    a=tris[pick]
    if not len(a): return np.zeros((0,2,3))
    b=np.roll(a,1,axis=1)
    cross=(a[:,:,axis]>value)!=(b[:,:,axis]>value)
    u,v=a[cross],b[cross]
    p=u+(v-u)*((value-u[:,axis])/(v[:,axis]-u[:,axis]))[:,None]
    seg=p.reshape(-1,2,3)
    return seg[np.linalg.norm(seg[:,0]-seg[:,1],axis=1)>1e-7]

def intersect(segments,axis,value):
    c=segments[:,:,axis]-value
    i=(c.min(axis=1)<=1.e-7)&(c.max(axis=1)>=-1.e-7)&(abs(c[:,0]-c[:,1])>1.e-7)
    a,b=segments[i,0],segments[i,1]
    return a+(b-a)*((value-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]

def measure(cuts,horizontal_pos,on_axis):
    a={k:intersect(v,on_axis,horizontal_pos)[:,1] for k,v in cuts.items()}
    cloth=max(((float(a[k].max()),k) for k in ['inner','coat','lapel'] if len(a[k])),default=None)
    m=a['metal']
    if not len(m) or cloth is None or cloth[0]<0: return None
    return dict(garment=cloth[1],cloth_depth=cloth[0],metal_rear=float(m.min()),metal_front=float(m.max()),
                gap=float(m.min()-cloth[0]),span=float(m.max()-m.min()))

def inspect(sc):
    tris,ids=gather(sc)
    long={k:cut(f,0,0.) for k,f in tris.items()}
    hor={k:cut(f,2,Z) for k,f in tris.items()}
    metal=tris['metal'].reshape(-1,3)
    peak=float(metal[:,2].max())
    top=float(long['metal'][:,:,2].max())
    tip=top-0.2
    vertical=measure(long,tip,2)
    vertical.update(X=0.0,Z=tip)
    # Use the +X wing, 0.5 mm inside its end, at the mid-height of its section.
    extent=float(metal[:,0].max())
    x=extent-.5
    wingcuts={k:cut(f,0,x) for k,f in tris.items()}
    section=wingcuts['metal'][:,:,2]
    # Exclude lower hanging loops where the shaft spans a different Z interval.
    z_tip=metal[np.argmax(metal[:,0]),2]
    s=section[abs(section-z_tip)<5.]
    z=float((s.min()+s.max())*.5)
    wing=measure(wingcuts,z,2)
    wing.update(X=x,Z=z)
    res=dict(trial=sc['trial'],objects=ids,peak_Z=peak,midplane_peak_Z=top,X_extent=extent,
             top=vertical,wing=wing,commonX0_Z1355=measure(long,1355.,2),
             horizontal={str(int(x)):measure(hor,x,0) for x in (0.,20.,35.,40.,45.,50.,55.,60.,65.,70.)})
    print(sc.name,'top / wing / ring',vertical['gap'],wing['gap'],res['horizontal']['40'],flush=True)
    wing_level={k:cut(f,2,z) for k,f in tris.items()}
    independent=measure(wing_level,x,0)
    assert independent and abs(independent['gap']-wing['gap'])<1e-4,(independent,wing)
    # The G2 lapel is asymmetric. Keep the left mirror reading separate.
    mirror=measure(wing_level,-x,0)
    if mirror:mirror.update(X=-x,Z=z)
    res['wingMirror']=mirror
    print('mirror',mirror)
    return long,hor,res,wing_level

trials=['RH0','RH2T3','RH2T3'] if demo else ['RH0','RH2','RH21']
rows=[inspect(next(s for s in bpy.data.scenes if s.get('trial')==t)) for t in trials]
result=dict(blend=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
            unit='mm',axes='X right in front view, D=-Y toward front, Z up',
            plane_X=0.,plane_Z=Z,frame=1,pose='R',
            formula='gap = min(metal D) - max(Dress,0937,0940 D) at indicated X and Z. Signed axial interval, not minimum normal distance. Silks excluded. Null if the ray misses metal or front garment (D>=0).',
            samples='Top: 0.2 mm below highest centre-line point. Wing: 0.5 mm inside maximum +X, middle Z within 5 mm of tip height. WingMirror uses the same Z at negative X.',
            cases={k:v[2] for k,v in zip(labels,rows)})
out=(tmp if (demo or draft) else D/'Audit')/'sections.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),'utf8')

# Technical line drawing. One transform in both axes and for both cut planes.
W,H=2176,2346
scale=3.30
base='#172f53'
dim='#526988'
ring='#b0601b'
mark='#bd4054'
major='#d0ddeb'
minor='#e9eff6'
colors={'inner':'#1f9b94','coat':'#647eb1','lapel':'#294486','sash':'#47a0d7','silk':'#9b67ac','metal':ring}
series=['白裙','蓝外衣','翻领','浅蓝飘带','白丝带','胸扣']
svg=[f'''<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden}}text{{font-family:"Microsoft YaHei","Segoe UI",sans-serif;font-variant-numeric:tabular-nums}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">''']
def rect(x,y,w,h,fill,rx=0,outline='none',th=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}" stroke="{outline}" stroke-width="{th}"/>')
def path(d,color,w=1.6,dash='none',opacity=1):
    svg.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-dasharray="{dash}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>')
def line(x1,y1,x2,y2,c,w=1.6,dash='none'):
    path(f'M{x1} {y1}L{x2} {y2}',c,w,dash)
def txt(x,y,s,pt=22,c=base,bold=False,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-weight="{700 if bold else 400}" font-size="{pt}" text-anchor="{anchor}">{s}</text>')
def dot(x,y,r,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="white" stroke-width="1.3" fill="{c}"/>')
def plot(x,y,bounds,cuts,axis,key,res):
    u0,v0,u1,v1=bounds
    u,v=axis
    sx=lambda a:x+(a-u0)*scale
    sy=lambda b:y+(v1-b)*scale
    w=scale*(u1-u0)
    h=scale*(v1-v0)
    rect(x,y,w,h,'#f9fbfe',4)
    svg.append(f'<clipPath id="clip{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#clip{key})">')
    for px in range(math.ceil(u0/10)*10,u1+1,10):
        line(sx(px),y,sx(px),y+h,minor if px%20 else major,1.15)
    for py in range(math.ceil(v0/10)*10,v1+1,10):
        line(x,sy(py),x+w,sy(py),minor if py%20 else major,1.15)
    if v==2:
        line(x,sy(Z),x+w,sy(Z),'#8096b5',2.5,'9 8')
    else:
        line(sx(0),y,sx(0),y+h,'#8096b5',2.5,'9 8')
    for k in order:
        seg=cuts[k]
        keep=(seg[:,:,u].max(axis=1)>=u0)&(seg[:,:,u].min(axis=1)<=u1)&(seg[:,:,v].max(axis=1)>=v0)&(seg[:,:,v].min(axis=1)<=v1)
        d=''.join(f'M{sx(a[u]):.2f} {sy(a[v]):.2f}L{sx(b[u]):.2f} {sy(b[v]):.2f}' for a,b in seg[keep])
        if d:path(d,colors[k],3.6 if k=='metal' else 3.2)
    svg.append('</g>')
    if v==2:
        for n in (1260,1300,1340,1380):
            txt(x-11,sy(n)+7,n,19,dim,False,'end')
        for n in (40,80,120,160):
            txt(sx(n),y+h+26,n,19,dim,False,'middle')
        m=res['top']; ax=sx(m['cloth_depth']);bx=sx(m['metal_rear']);yy=sy(m['Z'])
        line(ax,yy,bx,yy,mark,2.8,'6 4')
        for xx in [ax,bx]:dot(xx,yy,5.3,mark)
        mid=(ax+bx)/2
        rect(mid-55,yy-50,110,38,'#ffedf0',6)
        txt(mid,yy-22,f"{m['gap']:.1f} mm",22,mark,True,'middle')
        txt(x-10,y+18,'Z',19,dim,True,'end')
        txt(x+w-2,y+h+26,'D',19,dim,True,'end')
    else:
        for n in (60,100,140):
            txt(x-11,sy(n)+7,n,19,dim,False,'end')
        for n in (-80,-40,0,40,80):
            txt(sx(n),y+h+26,n,19,dim,False,'middle')
        wing=key.startswith('w')
        for m in ([res['wing'],res['wingMirror']] if wing else [res['horizontal']['40']]):
            if m is None:
                if wing:txt(x+12,sy(150),'左侧未切到前衣层',19,dim)
                continue
            dx=sx(m['X'] if wing else 40); a=sy(m['cloth_depth']); b=sy(m['metal_rear'])
            line(dx,a,dx,b,mark,3.0)
            for yy in [a,b]:dot(dx,yy,5.3,mark)
            yy=min(sy(150),min(a,b)-72)
            xx=dx-54 if wing and m['X']>0 else dx+55
            line(dx,min(a,b),xx,yy+11,mark,2.0)
            rect(xx-52,yy-28,106,38,'#ffedf0',6)
            txt(xx+1,yy,f"{m['gap']:.1f} mm",22,mark,True,'middle')
        txt(x-10,y+18,'D',19,dim,True,'end')
        txt(x+w+9,y+h+26,'X',19,dim,True,'end')
    rect(x,y,w,h,'none',4,major,1.45)

rect(0,0,W,H,'#f2f6fb')
rect(52,0,W-104,7,'#263f75')
txt(53,81,'胸扣剖面与衣层间距',49,base,True)
txt(55,131,'自然垂臂　/　三排同一比例，每小格 10 mm　/　灰色虚线标出中心线及等高横剖位置',24,dim)
txt(W-56,67,'基石少女　V52.5',31,base,True,'end')
txt(W-56,116,'H0   /   H2   /   H2.1  '+(' ·  版式测试' if demo else ''),23,dim,False,'end')
for k,n,xx in zip(order,series,[55,222,410,572,805,1000]):
    line(xx,181,xx+42,181,colors[k],5)
    txt(xx+54,189,n,23,base,True)
line(1190,181,1232,181,mark,3,'6 4')
dot(1190,181,5,mark);dot(1232,181,5,mark)
txt(1246,189,'前后间距',23,mark,True)
txt(W-55,189,'D = −Y 朝角色正前方　·　单位 mm',23,dim,False,'end')
for i,(lg,hz,r,wing_hz) in enumerate(rows):
    xx=52+696*i; w=680
    target=(i==2)
    rect(xx,225,w,1886,'white',14,'#90adcc' if target else '#d9e4f1',2)
    rect(xx+20,245,112,49,'#254d7e' if target else '#e7eef8',7)
    txt(xx+76,279,labels[i],29,'white' if target else '#294d79',True,'middle')
    txt(xx+148,279,['原版对照','立体棱面对照','胸扣重建'][i],28,base,True)
    txt(xx+w-24,277,f"顶高 {r['peak_Z']:.1f}",23,dim,False,'end')
    line(xx+21,313,xx+w-21,313,major)
    txt(xx+22,356,'中央纵剖',25,base,True)
    txt(xx+w-22,355,'X = 0　 /　前方 →',22,dim,False,'end')
    plot(xx+72,383,(12,1242,188,1404),lg,(1,2),f'v{i}',r)
    txt(xx+22,1005,'等高横剖',25,base,True)
    txt(xx+w-22,1004,'Z = 1330　 /　前方 ↑',22,dim,False,'end')
    plot(xx+72,1031,(-88,52,88,168),hz,(0,1),f'h{i}',r)
    txt(xx+22,1505,'翼尖横剖',25,base,True)
    txt(xx+w-22,1504,f"Z = {r['wing']['Z']:.1f}　 /　前方 ↑",22,dim,False,'end')
    plot(xx+72,1531,(-88,52,88,168),wing_hz,(0,1),f'w{i}',r)
    line(xx+21,1964,xx+w-21,1964,major)
    for j,(cap,value) in enumerate([('上尖间距',r['top']['gap']),('右侧环面间距',r['horizontal']['40']['gap']),('右侧翼尖间距',r['wing']['gap'])]):
        cx=xx+110+228*j
        txt(cx,2009,cap,22,dim,False,'middle')
        txt(cx,2070,f'{value:.1f}',41,base,True,'middle')
        if j:line(cx-114,1992,cx-114,2074,major)
txt(55,2169,'读图方法',25,base,True)
txt(207,2169,'沿 D 轴从扣背量至白裙、蓝外衣或翻领最靠前的一层，不含丝带。读数是指定位置的前后间距，不能代表整件最小净距。',23,dim)
txt(55,2225,'采样位置',25,base,True)
txt(207,2225,'上尖取中央剖面顶端下方 0.2 mm。右侧环面取横剖 X = 40 mm。翼尖取正视画面右端向内 0.5 mm 处截面的高度中点，左侧取镜像点。',23,dim)
txt(55,2281,'计算依据',25,base,True)
txt(207,2281,'直接截取第 1 帧变形后的三角网格。剖线缺口表示该处未切到表面。顶部高度为模型坐标 Z，翼尖横剖高度随各版轮廓变化。',23,dim)
svg.append('</svg>')
(tmp/'section525.html').write_text(''.join(svg),'utf8')
(tmp/'section525.json').write_text(json.dumps(dict(width=W,height=H,test=(draft or demo),input=src.name)),'utf8')
