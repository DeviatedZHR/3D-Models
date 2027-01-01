from pathlib import Path
import numpy as np,sys,os
R=Path(__file__).resolve().parents[1];U=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
from ctx538 import *
ns=['0940','0938','0939','0943','0937']
ang=np.deg2rad(39.)
T=np.array([[np.cos(ang),np.sin(ang),0.],[0.,0.,-1.],[np.sin(ang),-np.cos(ang),0]])
def proj(p):return (p-[0,-60,1270])@T.T*848/770+[424,327,0]
def openedge(b):
 E=np.vstack([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);u,idx,l=np.unique(np.sort(E,axis=1),axis=0,return_index=True,return_counts=True)
 return E[idx[l==1]]

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
import seam539,json,time
R9=seam539.R9;U9=R9/'Temp'
sc,oo,src=begin(p8,'W1')
seam539.apply(sc,oo,src)
from studio535 import engine,shot
engine()
sc.render.image_settings.file_format='WEBP'
for f,angle in [(37,39),(37,-39),(35,72),(35,-72)]:
 shot(sc,U9/('seam%dA%d.webp'%(f,angle)),f,angle,(0,-60,1270),770,(848,654),5)

