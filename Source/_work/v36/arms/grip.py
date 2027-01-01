"""Compact fist at frame 149. All other keys are preserved."""
import bpy
from mathutils import Euler
from math import radians as d
def apply(s):
 R=s.objects['RIG_FEMEND']
 keys={}
 for side,h in [('L',1),('R',-1)]:
  def move(n,x,z=0):
   keys['pose.bones["FK-Finger_'+n+'.'+side+'"].rotation_quaternion']=Euler((d(x),0,d(z*h)),'XYZ').to_quaternion()
  for j,digit in enumerate(['Index','Middle','Ring','Pinky']):
   for i,amt in enumerate(((78,55,68),(79,56,69),(73,54,68),(81,49,58))[j],1):
    move(digit+str(i),amt)
  move('Thumb1',-8,-4);move('Thumb2',37,1);move('Thumb3',38)
 n=0
 for fc in R.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  if fc.data_path not in keys:continue
  for k in fc.keyframe_points:
   if k.co.x==149:
    k.co.y=keys[fc.data_path][fc.array_index];fc.update();n+=1;break
 assert n==120,n
 R.animation_data.action.update_tag()
 s.frame_set(s.frame_current)
 return n
