exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
def fingers(a=(-8,5,30,0,42),p=0):
 u,w,b,z,c=a
 for side,h in [('L',1),('R',-1)]:
  def move(n,x,z=0):
   R.pose.bones['FK-Finger_'+n+'.'+side].rotation_quaternion=Euler((d(x),0,d(z*h)),'XYZ').to_quaternion()
  for j,digit in enumerate(['Index','Middle','Ring','Pinky']):
   for i,amt in enumerate(((78,55,68),(79,56,69),(73,54,68),(81,49,58))[j],1):
    move(digit+str(i),amt+p)
  move('Thumb1',u,w);move('Thumb2',b,z);move('Thumb3',c)
 bpy.context.view_layer.update()
for p in range(-2,5):
 fingers(p=p)
 print(p,test(objs[0],True),test(objs[1]),flush=True)
for u in [-10,-5,0,5,10]:
 for z in [-7,0,7,14]:
  for t in [30,40]:
   a=(u,z,t,2,35)
   fingers(a)
   k=test(objs[0])
   if k<4:
    p=R.pose.bones['DEF-Finger_Thumb3.L'].tail
    ds=[(p-R.pose.bones['DEF-Finger_'+j+'.L'].head).length*1000 for j in ['Index2','Index3','Middle2','Middle3']]
    print(a,np.round(ds,1),np.round(np.array(p)*1000,1),k,flush=True)
