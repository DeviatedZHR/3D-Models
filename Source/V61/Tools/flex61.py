"""Measure two-sided hip flexion against the original KS garment pose library."""
def flex61(d):
 import numpy as np
 legs=np.asarray(d['legs'])
 theta=np.arctan2(-legs[:,:,1],-legs[:,:,2])
 common=theta.min(axis=1)
 if common.max()<.12:return {}
 pitch=theta.mean(axis=1)
 u=np.clip((common-.025)/.085,0.,1.)
 pitch=np.maximum(0.,pitch)*u*u*(3.-2.*u)
 # Pose library abscissae from the original drape rig, not source time.
 phase=np.interp(pitch,[0.,.415,.593,.827,1.194,1.384],[130.,140.,145.,150.,155.,160.])
 phase[pitch<.012]=171.
 legacy=ks.animation_data.nla_tracks[0].strips[0]
 curves=legacy.action.layers[0].strips[0].channelbag(legacy.action_slot).fcurves
 cloth={}
 for c in curves:
  p=c.data_path
  if 'Drape_' not in p and 'clothes_' not in p:continue
  if p not in cloth:cloth[p]=np.zeros((len(legs),4 if 'rotation_quaternion' in p else 3))
  cloth[p][:,c.array_index]=[c.evaluate(float(t))for t in phase]
 if not cloth:raise RuntimeError('缺少 KS 服装屈髋姿态库，无法解算屈膝区间。')
 return cloth
