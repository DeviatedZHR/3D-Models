from pathlib import Path
exec((Path('V61/Tools/base.py')).read_text('utf8'))
print('carrier',carrier.location[:],carrier.rotation_euler[:])
for n in ['上半身','上半身1','上半身2','首','頭','下半身','左足','左肩','左腕','左手首','左中指１','右中指１','全ての親']:
 b=src.pose.bones[n]; print(n,b.rotation_mode,np.round(b.rotation_quaternion[:],4).tolist(),b.location[:])
for k in ['0010','0012','0422','0423']:
 keys=obj(k).data.shape_keys
 print(k,[(b.name,round(b.value,3))for b in keys.key_blocks])
