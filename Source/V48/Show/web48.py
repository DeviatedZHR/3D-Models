"""Acquire WebGL pixels for the projection in Studio/render48.py."""
from pathlib import Path
import sys,subprocess,shutil,struct
root=Path(__file__).resolve().parents[1]
dest=root/'Release'/'Cycles';dest.mkdir(exist_ok=True,parents=True)
subprocess.run([sys.executable,'-B','WebDev/test.py','gameweb'],cwd=root,check=True)
for f in [16,64,107,117,125]:
    raw=root/'WebDev'/'Scratch'/('httpgameweb-%03d.png'%f)
    assert struct.unpack('>II',raw.read_bytes()[16:24])==(720,870)
    shutil.copyfile(raw,dest/('web-%03d.png'%f))

