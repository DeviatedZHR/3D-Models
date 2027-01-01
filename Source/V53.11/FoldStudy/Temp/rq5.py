"""Seat study. Shape samples from fit pose inform the spatial correction.
The runtime deformation is a smooth function of two hip rotations.
"""
import numpy as np
import bpy
from base5311 import activate,indexed
from cloth538 import attr

def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def pull(p,lab):
    x,y,z=p.T
    ax=abs(x)
    if lab=="Dress":
        curve=np.array([(-120,26),(-108,27),(-92,21),(-70,15),(-50,12),(-25,12),(0,15),(20,18),(40,21),(60,30),(80,33),(100,34),(120,20),(140,10),(160,4.5),(185,1),(204,0)])
        d=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,202,101)*smooth(y,-65,-2)
        d*=1.-(1.-smooth(x,-125,36))*(1.-smooth(z,0,70))
        d*=smooth(x,-118,-48)
        a=smooth(x,114,145)*smooth(x,190,165)*smooth(z,0,28)*smooth(z,76,51)
        d+=a*(9.-.24*(x-155)+.181*(z-36)-d)
    elif lab in ("0940","0953"):
        curve=np.array([(-120,62),(-105,60),(-90,52),(-70,46),(-45,39),(-20,31),(0,28),(20,26),(40,33),(60,40),(80,44),(100,49),(120,46),(140,39),(160,28),(180,13),(205,5),(237,0)])
        d=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,220,113)*smooth(y,-65,12)
        d*=1.-(1.-smooth(x,-94,46))*(1.-smooth(z,0,70))
        d*=smooth(x,-112,-48)
        d*=1.-.35*smooth(z,63,100)*smooth(x,79,19)
        a=smooth(x,-3,-37)*smooth(x,-192,-140)*smooth(z,-20,14)*smooth(z,94,58)*smooth(y,82,114)
        d+=a*(.19*(x+145)+.055*(z-28)-d)
    if lab in ('Dress','0940','0953'):
        scale = smooth(x,5,-65)
        if lab=='Dress':
            curve=np.array([(-120,11),(-90,11),(-70,9),(-50,7),(-25,8),(0,12),(20,16),(40,20),(60,25),(80,30),(100,35),(120,22),(140,10),(160,4.5),(185,1),(204,0)])
            candidate=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,188,103)*smooth(y,-65,-2)
        else:
            curve=np.array([(-120,15),(-95,17),(-75,19),(-55,22),(-35,26),(-15,23),(5,23),(30,27),(55,33),(75,40),(100,43),(120,44),(140,36),(160,25),(180,13),(205,5),(237,0)])
            candidate=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,195,124)*smooth(y,-65,12)
        d+=scale*(candidate-d)
    elif lab in anchors:
        d=(20+smooth(z,165,130)*9)*smooth(y,13,62)
        if lab in ("0610","0727"):d*=.14
        if lab in ("0611","0728"):d*=.5
    else:
        d=28*smooth(np.sqrt((ax-95)**2+(y-65)**2+(z-136)**2),295,50)
    if lab=='0610':d*=0;d-=8.
    if lab=='0727':d*=0;d-=3.
    if lab in ('Dress','0940'):
        # Local Y clearances computed from projected triangle pairs in the fold.
        # Lookup by world fit coordinates, not the variable evaluated coat order.
        for a,b,c,v in relief[lab]:
            j=np.argmin(np.linalg.norm(p-[a,b,c],axis=1))
            d[j]-=v
    return -d*.001

relief = {"Dress":[[-185.1530969,-20.1416867,-67.0259113,0.1941038],
    [-182.0034087,55.6349201,14.9372702,0.1099437],
    [-175.5711734,-20.2136146,-70.0684304,-0.1934906],
    [-177.4283797,69.5854319,35.3348737,0.0447064],
    [-170.7029641,1.0824246,-45.6653352,-0.1250014],
    [-165.4330492,51.6846819,-19.3451757,0.0511865],
    [-161.8467271,71.6444446,-4.160356,0.0161604],
    [-159.7668827,66.1808295,-0.987422,-0.1061893],
    [-159.411639,77.8450115,22.05931,-0.3722708],
    [-155.7814032,1.1893256,-50.4542704,0.1243883],
    [-154.3279141,87.1468974,46.1964493,-0.0822881],
    [-151.4517367,52.1397038,-24.8683209,-0.0465483],
    [-150.9488374,82.0681198,16.287375,0.3217401],
    [-148.4552175,72.5171758,-9.295773,-0.1758401],
    [-148.2471526,90.2844114,41.0131102,0.084358],
    [-133.7037235,89.8394628,96.3454728,-2.3734986],
    [-141.8685019,73.8667144,-11.1271853,0.1550415],
    [-126.9530654,92.885886,92.9729228,-1.1972613],
    [-89.9920389,66.4123191,120.0675254,-0.9105306],
    [-120.6177771,13.8843549,-79.0156837,0.3851278],
    [-119.171083,10.8140452,-78.4303064,3.5312108],
    [-115.2346209,38.3797927,-60.0258226,1.3201683],
    [-81.4198181,73.7354053,118.9494019,-1.588051],
    [-113.7294918,35.557781,-59.0453262,4.1184058],
    [-111.7996648,66.4642645,-39.8900027,0.0052086],
    [-110.2396846,63.2516189,-38.5410304,0.4499523],
    [-52.7188294,13.3394195,221.6448669,-0.2497273],
    [-48.1513068,10.4158713,197.1254234,-0.0348381],
    [-38.6197008,18.4757603,222.9394202,-0.6235316],
    [-34.6897803,14.2514302,196.5365295,-0.5220542],
    [-68.0894256,75.1317931,-61.3725896,0.0107297],
    [-65.6977147,72.5776894,-60.6967921,2.3336821],
    [-65.0427565,93.6918153,-36.8925447,0.0426119],
    [-63.9377385,92.110206,-35.8156676,0.8553653],
    [-21.2860927,20.7347317,221.7343335,-0.3796508],
    [-16.7422425,107.6441003,61.8646626,-0.1112702],
    [-11.5504013,107.9273565,61.1265187,0.1321899],
    [16.0716549,106.7422373,38.2941251,-0.0041818],
    [16.0033945,107.126583,62.1133928,-0.0167379]],"0940":[[-137.3937577,94.1044433,108.7691073,1.3860556],
    [-108.4276661,41.354437,148.8821988,0.7739817],
    [-23.5587377,22.8274806,210.4903345,0.6334577],
    [-53.5984114,16.5808095,218.9666514,0.255217],
    [-39.6479927,19.4996936,215.8290629,0.9205807],
    [-23.4101843,33.3533181,189.4590144,0.0005467],
    [-97.0102474,56.2980963,142.4128895,-1.0218275],
    [-153.9511234,81.2446518,105.8422809,-1.1382098],
    [-126.5837401,101.6254468,102.20753,0.5369409],
    [-161.5460515,119.1141052,64.8673062,0.0655446],
    [-123.6830577,102.3954792,102.19698,1.7471673],
    [-80.7420462,67.7086009,141.2304525,0.0586747],
    [-63.0587563,78.8017852,136.0403781,0.7668844],
    [-120.2667654,103.4170581,101.1034136,2.2169711],
    [-97.7691859,111.0985322,94.1700225,-2.0458662],
    [-155.5864066,120.2654583,63.6127477,-2.0713965],
    [-128.5127699,128.9571567,57.5744395,2.4192228],
    [-116.8778241,103.9971901,104.7950869,2.3751985]]}
anchors='0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728'.split()
feathers='0612 0613 0614 0635 0636 0637 0658 0659 0660 0729 0730 0731 0752 0753 0754 0775 0776 0777'.split()
labels=['Dress','0940','0953']+anchors+feathers
def apply(sc,oo,src):
    frame=sc.frame_current
    activate(sc,160)
    dg=bpy.context.evaluated_depsgraph_get()
    c=np.mean([np.array(src.matrix_world@src.pose.bones[side+'足D'].head) for side in ('左','右')],0)*1000
    pos={n:indexed(oo[n],dg)[0]-c for n in labels}
    g=bpy.data.node_groups.new('Y3 · 后幅与羽饰联动','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    def node(ty,x,y):
        no=g.nodes.new(ty);no.location=(200*x,220*y);return no
    link=g.links.new
    a=node('ShaderNodeValue',-4,0);a.label='双髋共同屈曲'
    dr=a.outputs[0].driver_add('default_value').driver
    dr.type='SCRIPTED'
    for name,side in [('l','左'),('r','右')]:
        v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
        for b,t in zip([side+'足D','下半身'],v.targets):t.id=src;t.bone_target=b
    dr.expression='min(l,r)'
    k=node('ShaderNodeMapRange',-3,0);k.interpolation_type='SMOOTHSTEP';k.clamp=True
    link(a.outputs[0],k.inputs[0]);k.inputs[1].default_value=.75;k.inputs[2].default_value=1.38
    pin=node('GeometryNodeInputNamedAttribute',-3,1);pin.data_type='FLOAT';pin.inputs['Name'].default_value='fit_rear5311'
    mul=node('ShaderNodeMath',-2,0);mul.operation='MULTIPLY';link(k.outputs[0],mul.inputs[0]);link(pin.outputs[0],mul.inputs[1])
    off=node('ShaderNodeCombineXYZ',-1,0);link(mul.outputs[0],off.inputs[1])
    setp=node('GeometryNodeSetPosition',0,1);link(off.outputs[0],setp.inputs['Offset'])
    link(node('NodeGroupInput',-1,1).outputs[0],setp.inputs[0]);link(setp.outputs[0],node('NodeGroupOutput',1,1).inputs[0])
    for n,pp in pos.items():
        o=oo[n]
        attr(o,'fit_rear5311',pull(pp,n))
        m=o.modifiers.new('Y3 · 后幅与羽饰贴合','NODES');m.node_group=g
        o.update_tag()
    activate(sc,frame)
    bpy.context.view_layer.update()


