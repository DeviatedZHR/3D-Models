"""Translate the linear-space Blender iris node tree into a WebGL2 shader."""
import json,math
from pathlib import Path
d=Path(__file__).parent
n=json.loads((d/'iris_graph.json').read_text('utf8'))
src=['vec3 irisColor(vec2 uv,vec3 rest){','    vec2 q=vec2(rest.x>0.0?uv.x:1.0-uv.x,uv.y);','    float r=length(q-0.5);']
def f(v):
    a=('%.8f'%v).rstrip('0')
    return '0.0' if a=='-0.' else a+'0' if a.endswith('.') else a
def vec(v):return 'vec'+str(len(v))+'('+','.join(f(x)for x in v)+')'
def add(l):src.append('    '+l)
def inputs(i):return [a[1] for a in n[i]['ins']]
def ramp(name,k,t):
    assert n[k]['mode'] in ['EASE','LINEAR']
    stops=n[k]['stops']
    add('vec3 '+name+'='+vec(stops[0][1][:3])+';')
    for a,b in zip(stops,stops[1:]):
        t0=f(a[0]);t1=f(b[0])
        op=f'smoothstep({t0},{t1},{t})' if n[k]['mode']=='EASE' else f'clamp(({t}-{t0})/({t1}-{t0}),0.,1.)'
        add(f'{name}=mix({name},{vec(b[1][:3])},{op});')
def tint(c):
    if len(c)==4:return vec(c[:3])
    assert inputs(c[0])[0][0]==189
    h=f(min(1.,max(0.,n[189]['value'])))
    x,y=inputs(c[0])[1:]
    return 'mix('+vec(x[:3])+','+(vec(y[:3]) if len(y)==4 else 'rimShade')+','+h+')'
ramp('col',11,'q.y')
ramp('rimt',12,'r')
ramp('rimShade',182,'q.y')
add('col*=rimt;')
steps=[i for i in range(14,182) if n[i]['type']=='MIX_RGB']
last=13
for i in steps:
    amount,base,c=inputs(i)
    assert base[0]==last
    last=i
    af=amount[0]
    alpha=1.
    if n[af]['type']=='MATH':
        val,alpha=inputs(af)
        af=val[0]
    assert n[af]['type']=='MAP_RANGE' and n[af]['op']=='SMOOTHSTEP'
    dist,lo,hi,bl,bh=inputs(af)
    assert bl==0 and bh==1 and lo==1 and hi<1
    assert n[dist[0]]['op']=='LENGTH'
    mult=inputs(dist[0])[0][0]
    source,scale=inputs(mult)
    s=source[0];a=0.
    if n[s]['type']=='VECTOR_ROTATE':
        assert n[s]['rot']==['Z_AXIS',False]
        origin,center,a=inputs(s)
        assert center==[0.,0.,0.]
        s=origin[0]
    assert n[s]['op']=='SUBTRACT' and inputs(s)[0][0]==6
    origin=vec(inputs(s)[1][:2])
    ca,sa=math.cos(a),math.sin(a)
    mat=[ca*scale[0],sa*scale[1],-sa*scale[0],ca*scale[1]]
    op=('mat2('+','.join(f(x) for x in mat)+')') if a else vec(scale[:2])
    add(f'col=mix(col,{tint(c)},{f(alpha)}*(1.0-smoothstep({f(hi)},1.0,length({op}*(q-{origin})))));')
assert last==181
edge=inputs(183)
add(f'col=mix(col,{tint([190,"Color"])},smoothstep({f(edge[1])},{f(edge[2])},r));')
top=inputs(187)
add(f'col*=mix(vec3(1.0),{tint(inputs(188)[2])},smoothstep({f(top[1])},{f(top[2])},q.y));')
add('col*= '+f(inputs(185)[1])+';')
add('return clamp(mix(12.92*col,1.055*pow(max(col,vec3(0.)),vec3(1.0/2.4))-0.055,step(vec3(.0031308),col)),0.0,1.0);')
src.append('}')
(d/'iris.glsl').write_text('\n'.join(src)+'\n',encoding='ascii')
print(len(n),'nodes translated into',len(src),'lines,',len(steps),'crystal glints')

