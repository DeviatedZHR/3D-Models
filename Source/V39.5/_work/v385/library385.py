"""Regenerate V38.5 motion library from the supplied raw captures, Python 3 + numpy + scipy. 
All inputs are local. frame ranges 0-based inclusive, CMU frame 0 omitted.
"""
from retarget import *
import sys
jobs={
'waveclose': ('dataset-2_wave-left-hand_normal_001',0,196),
'wavefull': ('dataset-2_wave-left-hand_normal_001',0,196),
'shuffle': ('shuffle_turn_in_place',13700,14580),
'speedchange': ('Walk_Random_Speed_Transitions_Take_001',315,1135),
'startstop': ('S0_normal_walk_0',180,950),
'walk': ('dataset-2_walk_normal_001',46,121),
'walk_end': ('S0_normal_walk_0',650,950),
'wave': ('dataset-2_wave-left-hand_normal_001',0,80),
'bow': ('dataset-1_bow_normal_001',24,112),
'sit': ('14_31',136,424),
'rise': ('14_31',714,946),
'sitidle': ('14_31',427,709),
'idle': ('S0_normal_walk_0',0,180),
'holdwalk': ('S0_normal_walk_0',355,655),
'walkfeminine': ('dataset-2_walk_feminine_001',52,127),
'walkyouthful': ('dataset-2_walk_youthful_001',40,115),
'back': ('dataset-1_walk-back_normal_001',0,30),
'turnleft': ('dataset-2_walk-turn-left_normal_001',0,101),
'turnright': ('dataset-2_walk-turn-right_normal_001',0,99),
'waveboth': ('dataset-2_wave-both-hands_normal_001',0,200),
'bowhappy': ('dataset-1_bow_happy_001',15,106),
'sit32': ('14_32',190,454),
'rise32': ('14_32',560,811)}
def batch(root=ROOT/'data',selected=None,out=None):
 for name,(stem,a,z) in jobs.items():
  if selected and name not in selected:continue
  f=next(root.rglob(stem+'.bvh'),None)
  if not f:raise FileNotFoundError(stem)
  process(f,name,a,z,out=out)
if __name__=='__main__':batch(selected=sys.argv[1:])

