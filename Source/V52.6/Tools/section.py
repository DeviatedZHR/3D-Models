"""V52.6 measured garment sections, Blender 5.3.
Use -- demo (V52.5 fixture), -- draft NAME (Temp/NAME.blend) or -- [K1|K2|K3]. With no argument the measured P1 X-span selects the matching K.
The geometry is only read. Follow this script with Web/sections.ps1 for the PNGs.
"""
import bpy,sys,math,hashlib,json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]
tmp=D/'Temp';tmp.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
demo='demo' in args;draft='draft' in args;test=demo or draft
src=tmp/(args[args.index('draft')+1]+'.blend') if draft else next(((D.parent/'V52.5' if demo else D)/'Blender').glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
C=bpy.context
scenes={sc.get('trial'):sc for sc in bpy.data.scenes}
chosen=next((v for v in args if v in ('K1','K2','K3')),None)
if chosen is None and demo:chosen='K3'
sides=(-32.,32.)  # Position of the two lateral mounting pads.
levels=(1350.,1323.,1314.,1277.)  # Crown, wing root, socket, lower section.
anchors=[(sides[0],1320.),(sides[1],1326.),(0.,1323.)]
planes=[('middle','中央纵剖',0,0.),('left','左侧纵剖',0,sides[0]),('right','右侧纵剖',0,sides[1]),
        ('star','星冠横剖',2,levels[0]),('wings','翼根横剖',2,levels[1]),('loop','带环横剖',2,levels[2]),('bottom','下缘横剖',2,levels[3])]
rise=3./32
oblique_length=math.hypot(1.,rise)
layer_info={
 'body':('人体表面','#bb526c',3.7,['0972']),
 'inner':('白色内搭','#008f80',3.8,['Dress']),
 'coat':('蓝色外衣','#5a73ab',3.5,['0940']),
 'lapel':('蓝色翻领','#173688',4.1,['0937']),
 'sash':('浅蓝飘带','#119fd1',3.5,['0950']),
 'silk':('白色丝带','#9360b2',3.7,['0948','0949']),
 'metal':('胸扣主体','#a75a16',3.7,['0957','0969','0970','Metal']),
 'seat':('固定结构','#649900',4.4,['Seat'])}
idmap={n:k for k,(_,_,_,ids) in layer_info.items() for n in ids}
def gather(sc):
    C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
    dg=C.evaluated_depsgraph_get()
    out={g:[] for g in layer_info};ids=[]
    for ob in sc.objects:
        n=ob.get('id524',ob.get('id523',''))
        if ob.type!='MESH' or n not in idmap:continue
        ids.append((n,ob.name))
        o=ob.evaluated_get(dg);me=o.data
        p=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',p.ravel())
        m=np.asarray(o.matrix_world);p=(p@m[:3,:3].T+m[:3,3])*[1000,-1000,1000]
        me.calc_loop_triangles()
        f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
        tris=p[f]
        near=(tris[:,:,2].max(1)>1190)&(tris[:,:,2].min(1)<1420)&(tris[:,:,0].max(1)>-115)&(tris[:,:,0].min(1)<115)&(tris[:,:,1].max(1)>=0)
        out[idmap[n]].append(tris[near])
    if not demo and sc['trial'][1] in 'KP':assert out['seat'],(sc.name,ids)
    for k in layer_info:
        if k!='seat':assert out[k],(k,sc.name,ids)
    return {n:np.concatenate(v) if v else np.zeros((0,3,3)) for n,v in out.items()},ids
def cut(tris,axis,value):
    # Half-open straddle convention prevents double-counting a face on a section plane.
    d=tris[:,:,axis]-value
    a=tris[(d.max(axis=1)>0)&(d.min(axis=1)<=0)]
    if not len(a):return np.empty((0,2,3))
    b=np.roll(a,1,axis=1);cross=(a[:,:,axis]>value)!=(b[:,:,axis]>value)
    u,v=a[cross],b[cross]
    p=u+(v-u)*((value-u[:,axis])/(v[:,axis]-u[:,axis]))[:,None]
    seg=p.reshape(-1,2,3)
    return seg[np.linalg.norm(seg[:,0]-seg[:,1],axis=1)>1.e-7]
def depths(segments,axis,value):
    d=segments[:,:,axis]-value
    i=(d.min(axis=1)<=1.e-7)&(d.max(axis=1)>=-1.e-7)&(abs(d[:,0]-d[:,1])>1.e-7)
    a,b=segments[i,0],segments[i,1]
    p=a+(b-a)*((value-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]
    return sorted(float(u) for u in p[:,1] if u>=0)
def probe(cuts,x,z,vertical=True):
    a={n:depths(v,2 if vertical else 0,z if vertical else x) for n,v in cuts.items()}
    cloth=max(((max(a[n]),n) for n in ['inner','lapel','coat'] if a[n]),default=(None,None))
    rec=dict(X=x,Z=z,front_cloth=cloth[1],front_D=cloth[0],rays=a)
    for k in ['seat','metal']:
        rec[k+'_rear']=min(a[k]) if a[k] else None
        rec[k+'_gap']=min(a[k])-cloth[0] if a[k] and cloth[0] is not None else None
    rec['dress_body']=max(a['inner'])-max(a['body']) if a['inner'] and a['body'] else None
    return rec
def inspect(key):
    trial='R'+key
    if demo and trial not in scenes:trial='RH21'
    sc=scenes[trial];tris,ids=gather(sc)
    cuts={k:{n:cut(t,axis,value) for n,t in tris.items()} for k,_,axis,value in planes}
    # A second section follows the slope of the beam. In this plane D stays fixed
    # and S increases by sqrt(1+(3/32)^2) mm for each mm of X.
    def beam_cut(t):
        a=t.copy()
        a[:,:,2]-=1323+rise*a[:,:,0]
        return cut(a,2,0.)
    cuts['beam']={n:beam_cut(t) for n,t in tris.items()}
    m=tris['metal'].reshape(-1,3)
    tip=float(cuts['middle']['metal'][:,:,2].max())
    top=probe(cuts['middle'],0.,tip-.2)
    x=float(m[:,0].max())-.5
    edge={n:cut(t,0,x) for n,t in tris.items()};z0=m[m[:,0].argmax(),2]
    ze=edge['metal'][:,:,2];ze=ze[np.abs(ze-z0)<5];z=float((ze.min()+ze.max())*.5)
    wings={n:cut(t,2,z) for n,t in tris.items()}
    wing=probe(wings,x,z,False);mirror=probe(wings,-x,z,False)
    samples={n:probe(cuts[n],x,z) for n,(x,z) in zip(['left','right','middle'],anchors)}
    for n,_,axis,z in planes:
        if axis!=2: continue
        samples[n]=probe(cuts[n],0.,z,False)
        # Independent extraction in perpendicular plane.
        for x0,k in [(0.,'middle'),(sides[0],'left'),(sides[1],'right')]:
            a=probe(cuts[k],x0,z);b=probe(cuts[n],x0,z,False)
            for metric in ('metal_gap','seat_gap','dress_body'):
                if a[metric] is not None and b[metric] is not None:
                    assert abs(a[metric]-b[metric])<1.e-3,(key,k,n,metric,a[metric],b[metric])
    for n,(x,z) in zip(['left','right','middle'],anchors):
        m_check=probe(cuts['beam'],x,z,False)
        for metric in ('metal_gap','seat_gap','dress_body'):
            a,b=samples[n][metric],m_check[metric]
            if a is not None and b is not None:assert abs(a-b)<.001,(key,n,metric,a,b)
    row=dict(trial=sc['trial'],objects=ids,top_Z=tip,top=top,wing=wing,wingMirror=mirror,width_X_mm=float(np.ptp(m[:,0])) if key!='H0' else float(np.ptp(m[m[:,2]>1314,0])),
             samples=samples,segments={k:{n:len(s) for n,s in v.items()} for k,v in cuts.items()})
    print(key,'top',top['metal_gap'],'wing',wing['metal_gap'],'mount',[(i,samples[i]['seat_gap'])for i in ('left','right','middle')],flush=True)
    return row,cuts
codes=['H0','H21','K1','K2','K3','P1','P2','P3']
aud={};series={}
for key in codes:aud[key],series[key]=inspect(key)
if not demo:
    widths={c:aud[c]['width_X_mm'] for c in codes[2:]}
    selection=min(codes[2:5],key=lambda h:abs(widths[h]-widths['P1']))
    assert chosen is None or chosen==selection,(chosen,selection,widths)
    chosen=selection
    assert all(abs(widths[q]-widths[chosen])<.02 for q in ('P1','P2','P3')),widths
data=dict(blend=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),unit='mm',pose='R',frame=1,chosen=chosen,
          axes='X right in front view, D=-Y to front, Z up. Only the front half of each model is measured.',
          method='D of rear clasp or mount minus D of frontmost Dress, 0937 or 0940 at X,Z. Excludes ribbons. Signed axial difference, not global or normal distance. Null where a component is absent. Top is 0.2 below the zenith at X0, wing 0.5 inside maximum X.',
          planes=planes,oblique='Z=1323+3X/32 ; S=X*sqrt(1+(3/32)^2)',probe_XZ=anchors,cases=aud)
out=tmp/'sec-readings.json' if test else D/'Audit/sections.json'
out.write_text(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False),'utf8')


# Each graph uses isotropic millimetre axes and the same scale across all variants.
scale=3.0
panel=678;origin=245;W=origin+panel*5+37
base='#152d52';dim='#506780';minor='#edf2f7';major='#cfdae7';mark='#be2944';teal='#146a79'
labels={'H0':'H0','H21':'H2.1','K1':'K1','K2':'K2','K3':'K3','P1':'P1','P2':'P2','P3':'P3'}
short={'H0':'原版','H21':'上版对照','K1':'90%','K2':'86%','K3':'82%','P1':'扣背承托','P2':'胸前柔弧','P3':'局部牵褶'}
descriptions=['前方 →','前方 →','前方 →','前方 ↑','前方 ↑','前方 ↑','前方 ↑']
def rect(x,y,w,h,fill,rx=0,stroke='none',sw=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}" stroke="{stroke}" stroke-width="{sw}"/>')
def path(d,color,sw=1.6,dash='none',alpha=1.):
    svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}" opacity="{alpha}"/>')
def line(x1,y1,x2,y2,c,w=1.6,dash='none'):
    path(f'M{x1} {y1}L{x2} {y2}',c,w,dash)
def txt(x,y,s,pt=22,c=base,b=False,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-weight="{700 if b else 400}" font-size="{pt}" text-anchor="{anchor}">{s}</text>')
def dot(x,y,r,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="white" stroke-width="1.3"/>')
def fmt(v):
    if v is None:return '—'
    return ('≈0' if abs(v)<.005 else f'{v:.2f}' if abs(v)<2 else f'{v:.1f}')
def plot(x,y,n,axis,cuts,case,key,clip):
    vertical=axis==0;oblique=n=='beam'
    u,v=(1,2) if vertical else (0,1)
    xmin,xmax=(0,200) if vertical else (-100,100)
    ymin,ymax=(1215,1400) if vertical else (20,180) if n=='star' else (40,200)
    if oblique:xmin,xmax,ymin,ymax=-50,50,75,165
    fac=scale*2 if oblique else scale
    grid=5 if oblique else 10
    bold=grid*4
    sx=lambda p:x+fac*(p-xmin)
    sy=lambda p:y+fac*(ymax-p)
    w=(xmax-xmin)*fac;h=(ymax-ymin)*fac
    rect(x,y,w,h,'#fbfcfe')
    svg.append(f'<clipPath id="clip{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#clip{clip})">')
    for tick in range(xmin,xmax+1,grid):line(sx(tick),y,sx(tick),y+h,minor if tick%bold else major,1.2)
    for tick in range(math.ceil(ymin/grid)*grid,ymax+1,grid):line(x,sy(tick),x+w,sy(tick),minor if tick%bold else major,1.2)
    if oblique:
        for xx in [0,*sides]:line(sx(xx*oblique_length),y,sx(xx*oblique_length),y+h,'#a5b4ca',1.7,'7 6')
    elif vertical:
        for z in levels:line(x,sy(z),x+w,sy(z),'#a5b4ca',1.7,'7 6')
    else:
        for xx in [0,*sides]:line(sx(xx),y,sx(xx),y+h,'#a5b4ca',1.7,'7 6')
    for k,(_,c,width,ids) in layer_info.items():
        seg=cuts[k]
        if oblique:seg=seg*[oblique_length,1.,1.]
        keep=(seg[:,:,u].max(axis=1)>=xmin)&(seg[:,:,u].min(axis=1)<=xmax)&(seg[:,:,v].max(axis=1)>=ymin)&(seg[:,:,v].min(axis=1)<=ymax)
        d=''.join(f'M{sx(a[u]):.2f} {sy(a[v]):.2f}L{sx(b[u]):.2f} {sy(b[v]):.2f}' for a,b in seg[keep])
        if d:path(d,c,width)
    svg.append('</g>')
    rect(x,y,w,h,'none',3,major,1.45)
    if vertical:
        for t in (1240,1280,1320,1360):txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (0,40,80,120,160):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+20,'Z',19,dim,True,'end')
        txt(x+w,y+h+25,'D',19,dim,True,'end')
    elif oblique:
        for t in (80,100,120,140,160):txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (-40,-20,0,20,40):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+6,'D',19,dim,True,'end')
        txt(x+w,y+h+25,'S',19,dim,True,'end')
    else:
        for t in (40,80,120,160):
            if t>ymin+1:txt(x-9,sy(t)+7,t,18,dim,False,'end')
        for t in (-80,-40,0,40,80):txt(sx(t),y+h+25,t,18,dim,False,'middle')
        txt(x-10,y+20,'D',19,dim,True,'end')
        txt(x+w,y+h+25,'X',19,dim,True,'end')
    def marker(m,kind,shift=1):
        if not m or m[kind+'_gap'] is None:return
        c=teal if kind=='seat' else mark
        val=m[kind+'_gap'];rear=m[kind+'_rear'];cl=m['front_D']
        if vertical:
            ax=sx(cl);bx=sx(rear);ay=by=sy(m['Z'])
            lx=(ax+bx)*.5+(-220 if n!='middle' else 0)
            ly=max(y+23,ay-57 if n!='middle' else ay-32)
        else:
            ax=bx=sx(m['X']);ay=sy(cl);by=sy(rear)
            lx=ax+shift*109;ly=min(ay,by)-(116 if shift==0 else 77)
        lx=max(x+56,min(x+w-56,lx));ly=max(y+25,min(y+h-23,ly))
        line(ax,ay,bx,by,c,2.9,'6 4' if abs(val)>4 else 'none')
        line(lx,ly,(ax+bx)/2,(ay+by)/2,c,1.8)
        for xx,yy in [(ax,ay),(bx,by)]:dot(xx,yy,4.6,c)
        rect(lx-52,ly-18,104,36,'#e1f4f2' if kind=='seat' else '#ffebef',5)
        txt(lx,ly+8,fmt(val),23,c,True,'middle')
    if n=='middle':marker(case['top'],'metal')
    elif n in ('left','right'):
        m=case['samples'][n]
        marker(m,'seat' if m['seat_gap'] is not None else 'metal')
    elif n=='star':marker(case['samples']['star'],'metal')
    elif n=='loop':marker(case['samples']['loop'],'seat' if case['samples']['loop']['seat_gap'] is not None else 'metal')
    elif n=='wings':
        c=case['samples']['wings']
        if c['seat_gap'] is not None: marker(c,'seat',0)
        for j,q in enumerate(sides):
            m=probe(cuts,q,levels[1],False);marker(m,'metal',1 if j else -1)
def inset(x,y,n,cuts,clip):
    # Both pads in the same local longitudinal crop, centred at the mounting height.
    ox=103.;oz=anchors[0 if n=='left' else 1][1]
    fac=7.5;w=300;h=180
    sx=lambda v:x+(v-ox)*fac
    sy=lambda v:y+90+(oz-v)*fac
    rect(x,y,w,h,'#f8fafe',3)
    svg.append(f'<clipPath id="cut{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#cut{clip})">')
    for tick in range(105,144,5):line(sx(tick),y,sx(tick),y+h,minor if tick%10 else major,1.5)
    for tick in (-10,-5,0,5,10):line(x,sy(oz+tick),x+w,sy(oz+tick),major,1.4)
    line(x,sy(oz),x+w,sy(oz),'#849cb4',1.7,'7 6')
    for k,(_,c,width,ids)in layer_info.items():
        seg=cuts[k]
        valid=(seg[:,:,1].max(axis=1)>=ox)&(seg[:,:,1].min(axis=1)<=ox+40)&(seg[:,:,2].max(axis=1)>=oz-12)&(seg[:,:,2].min(axis=1)<=oz+12)
        d=''.join(f'M{sx(a[1]):.2f} {sy(a[2]):.2f}L{sx(b[1]):.2f} {sy(b[2]):.2f}' for a,b in seg[valid])
        if d:path(d,c,2.75)
    svg.append('</g>');rect(x,y,w,h,'none',3,major,1.4)
    txt(x+6,y+25,'左' if n=='left' else '右',21,dim,True)
    for v in (110,120,130,140):txt(sx(v),y+h+23,v,18,dim,False,'middle')
def page(tag,code_list,headline,lead):
    global svg
    heights=[555]*3+[480]*4+[540]
    ystart=338;sumtop=ystart+sum(h+52 for h in heights)+12
    detailtop=sumtop;sumtop+=241
    footer=sumtop+387;H=footer+253
    svg=[f"""<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden}}text{{font-family:"Microsoft YaHei","Segoe UI",sans-serif;font-variant-numeric:tabular-nums}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">"""]
    rect(0,0,W,H,'#eef3f9')
    rect(42,0,W-84,8,'#233e66')
    txt(45,86,headline,52,base,True)
    txt(46,139,lead,27,dim)
    txt(W-45,77,'基石少女　V52.6',33,base,True,'end')
    txt(W-45,134,'静态剖面　 /　自然垂臂　 /　毫米'+('　·　排版测试' if test else ''),25,dim,False,'end')
    for j,(k,(name,color,sw,_)) in enumerate(layer_info.items()):
        x=49+221*j
        line(x,194,x+49,194,color,6.5)
        txt(x+64,203,name,25,base,True)
    for x,c,desc in [(1855,mark,'扣背至衣物'),(2160,teal,'固定件至衣物')]:
        line(x,194,x+54,194,c,3,'6 4');dot(x,194,5,c);dot(x+54,194,5,c)
        txt(x+70,203,desc,25,c,True)
    txt(W-45,203,'01–07 同尺度　·　小格 10 mm　·　D = −Y 指向角色正前方',24,dim,False,'end')
    for i,key in enumerate(code_list):
        x=origin+panel*i;dark=key.startswith('P') or key==chosen
        rect(x,244,panel-10,74,'#204775' if dark else '#dae5f4',9)
        txt(x+22,293,labels[key],35,'white' if dark else base,True)
        txt(x+157,291,short[key],25,'#e5efff' if dark else base,True)
        val=aud[key]['top_Z'];width=aud[key]['width_X_mm'];txt(x+panel-30,291,f'翼宽 {width:.1f}　上尖 Z {val:.1f}',22,'#e5efff' if dark else dim,False,'end')
    y=ystart
    for j,((n,title,axis,val),hi) in enumerate(zip(planes+[('beam','托梁斜剖',3,0.)],heights)):
        rect(40,y-4,192,hi+38,'#e0eaf6',10)
        mid=y+hi*.5
        txt(136,mid-57,f'{j+1:02}',27,dim,True,'middle')
        txt(136,mid-4,title,29,base,True,'middle')
        if n=='beam':
            txt(136,mid+43,'三点共面 ×2',24,teal,True,'middle')
            txt(136,mid+88,'每格 5 mm',23,base,False,'middle')
            txt(136,mid+129,'前方 ↑',22,dim,False,'middle')
        else:
            txt(136,mid+43,('X'if axis==0 else'Z')+f' = {val:g}',24,base,False,'middle')
            txt(136,mid+91,descriptions[j],22,dim,False,'middle')
        for i,key in enumerate(code_list):
            x=origin+panel*i
            rect(x,y-4,panel-10,hi+38,'white',8)
            plot(x+55,y+3,n,axis,series[key][n],aud[key],key,tag+str(j)+str(i))
        y+=hi+52
    rect(40,detailtop,192,216,'#dcefeb',10)
    txt(136,detailtop+47,'固定点局部',27,teal,True,'middle')
    txt(136,detailtop+90,'纵剖 ×2.5',24,base,False,'middle')
    txt(136,detailtop+136,'每格 5 mm',23,dim,False,'middle')
    txt(136,detailtop+178,'前方 →',22,dim,False,'middle')
    for i,key in enumerate(code_list):
        x=origin+panel*i
        rect(x,detailtop,panel-10,216,'white',8)
        for j,n in enumerate(('left','right')):
            inset(x+24+319*j,detailtop+7,n,series[key][n],tag+n+str(i))
    rect(40,sumtop,W-80,365,'#fff',12)
    for j,(title,fn) in enumerate([
      ('上尖间距',lambda m:m['top']['metal_gap']),
      ('星冠间距',lambda m:m['samples']['star']['metal_gap']),
      ('中央托梁间距',lambda m:m['samples']['middle']['seat_gap']),
      ('左侧固定间距',lambda m:m['samples']['left']['seat_gap']),
      ('右侧固定间距',lambda m:m['samples']['right']['seat_gap']),
      ('左侧裙身间距',lambda m:m['samples']['left']['dress_body']),
      ('右侧裙身间距',lambda m:m['samples']['right']['dress_body'])]):
        yy=sumtop+39+50*j
        txt(54,yy,title,23,base,True)
        for i,key in enumerate(code_list):
            x=origin+panel*i
            if j==0:line(x,sumtop+13,x,sumtop+352,major,1.7)
            txt(x+75,yy,labels[key],20,dim,False,'start')
            txt(x+panel*.52,yy,fmt(fn(aud[key])),29,mark if j<2 else teal if j<5 else base,True,'middle')
        if j<6:line(53,yy+13,W-58,yy+13,minor)
    txt(45,footer+33,'量法',25,base,True)
    txt(160,footer+33,'按各版第 1 帧求值三角网格截取胸前区域。纵剖向右、横剖向上为前方。灰虚线标出另一组剖面的位置，空白表示该处未切到表面。彩线为便于辨识加粗，实际间距以标注为准。',24,dim)
    txt(45,footer+90,'读数',25,base,True)
    txt(160,footer+90,f'沿 D 轴量到白裙、翻领和外衣中最靠前的一层。上尖取各自顶下 0.2 mm，星冠取中线 Z = {levels[0]:g}。中央托梁取 Z = {anchors[2][1]:g}，侧面取左 Z = {anchors[0][1]:g}、右 Z = {anchors[1][1]:g}。',24,dim)
    txt(45,footer+147,'范围',25,base,True)
    txt(160,footer+147,'红色量至胸扣背面，青色量至固定件背面。读数不含丝带。负值表示沿该方向投影重叠，破折号表示没有对应读数。裙身间距为白裙至人体表面的轴向差。局部数据不代表最小净距或实际压力。',24,dim)
    txt(45,footer+204,'斜剖',25,base,True)
    txt(160,footer+204,'第 08 行按固定片和托梁的中心连线剖切，截面为 Z = 1323 + 3X / 32。S 为沿这条直线的距离，原点在中线。固定片与翻领之间的局部间距见下方左右纵剖和表格。',24,dim)
    svg.append('</svg>')
    (tmp/('sec-'+tag+'.html')).write_text(''.join(svg),'utf8')
    return dict(tag=tag,width=W,height=H,test=test,src=src.name)
jobs=[page('size',codes[:5],'胸扣尺寸与衣层剖面','对照原版及 H2.1，比较三种主翼跨度、星冠高度和穿带位置。'),
      page('fit',['H21',chosen,'P1','P2','P3'],'固定结构与衣层贴合',f'以 {chosen} 为试做尺寸，比较三种贴合处理。两侧固定片靠近翻领，中央托梁跨过白裙，分别观察两侧与中线的间距。')]
(tmp/'sec-jobs.json').write_text(json.dumps(jobs,ensure_ascii=False),'utf8')
