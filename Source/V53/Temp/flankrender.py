import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
W=Path(__file__).resolve().parents[1];Q=W.parent/'V52.16'
sys.path[:0]=[str(Q/'Tools'),str(W/'Tools')]
from core16 import *
from sleeve12 import spin,mesh,points
import hits16
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='C3');ob=ids(sc);activate(sc,171)
import flank53
flank53.apply(sc,ob,float(args[0]))
a=0;ctr=(0,-10,1210);scale=690
rr.local['studio']=(a,0,*ctr,scale)
activate(sc,171);rr.camera(sc,'studio')
sc.render.resolution_x,sc.render.resolution_y=(944,756)
sc.render.image_settings.quality=96
sc.cycles.device='CPU';sc.cycles.samples=4;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=False
sc.render.filepath=str(W/'Temp'/('flank_'+args[1]+'.webp'));C.view_layer.update();bpy.ops.render.render(write_still=True,scene=sc.name)

