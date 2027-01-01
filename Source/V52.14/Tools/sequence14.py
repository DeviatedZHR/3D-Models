"""Lossless intermediate for the Blender sequencer. Verify frame pixels after transcoding."""
import cv2
cv2.setNumThreads(2)
from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parents[1];d=r/'Temp/movie/full';d.mkdir(parents=True,exist_ok=True)
for k in ['A0','A1','A2','A3']:
 for i in range(1,171):
  p=r/f'Review/Film/{k}-{i}.webp';target=d/f'{k}-{i:03}.png'
  frame=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
  assert frame.shape[2]==4 and frame[:,:,3].mean()>25
  assert cv2.imwrite(str(target),frame,[cv2.IMWRITE_PNG_COMPRESSION,1])
  assert np.array_equal(frame,cv2.imread(str(target),cv2.IMREAD_UNCHANGED))
 print(k,flush=True)

