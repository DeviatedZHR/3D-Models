
def device():
 if 'gpu' not in args:return 'CPU'
 cp=bpy.context.preferences.addons['cycles'].preferences
 cp.compute_device_type='CUDA'
 cp.refresh_devices()
 for dv in cp.devices:dv.use=dv.type=='CUDA'
 print('DEVICES',[(d.type,d.name,d.use)for d in cp.devices],flush=True)
 return 'GPU' if any(d.use for d in cp.devices) else 'CPU'
DEVICE=device()
