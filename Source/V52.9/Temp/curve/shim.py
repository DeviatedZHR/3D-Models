from test import *
def relief(ob):
 q=c.xyz(ob);x,d,z=q.T
 M=c.ss((-x-37)/18)*c.ss((90+x)/18)*c.ss((z-1297)/18)*c.ss((1356-z)/17)*c.ss((d+.55*(z-1321)-103)/13)
 return -6.1*M
def apply(sc):
 for ob in sc.objects:
  if ob.type=='MESH' and test.getid(ob)=='0937':c.shift(ob,relief(ob))
 bpy.context.view_layer.update()
