from pathlib import Path
import hashlib,zipfile
p=Path(__file__).resolve().parent
w=p.parents[1];root=w.parent
def files(base,items): return [base/f for f in items.split()]
primary=files(p,"""README.md verify.py drive.py holdtest.py hold.npz left.npz sit.npz H.npz J.npz wrist.npz shuffle40.json shuffle40.npz hold_shoes.json left_shoes.json reset.json hold_contact.json contact_hold.json contact_fresh.json score_J.json xpbd.json section.html buildsection.py support.py systems.py surface.py align.py load_seat.py project_final.py recheck.py replay.py fixtures.py""")
primary+=sorted(p.glob('recalc_*.png'))+sorted(p.glob('lap*.png'))
primary+=files(w/'v385',"""bvh385.py retarget.py compose.py rig.json shoe.npz data/hold/shuffle_turn_in_place.bvh data/hold/LICENSE.txt data/SOURCES.md data/cmu/READMEFIRST.txt data/bandai/LICENSE_1.txt data/bandai/LICENSE_2.txt""")
primary+=files(w/'v396',"""collect.py apply.py cloth.py xpbd.py palm/final.py palm/solve.py palm/sample.py palm/rescue.py palm/zone_ref.npy palm/seat32.json held/measure.py""")
secondary=files(p,"""seat_fixture.blend turn_fixture.blend replay.log""")
for file,items in [('independent',primary),('test_input',secondary)]:
 assert all(f.is_file() for f in items)
 z=p/(file+'.zip')
 with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as out:
  sums=[]
  for f in items:
   t=f.relative_to(root).as_posix()
   out.write(f,t);sums.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+t)
  out.writestr(file+'.sha256','\n'.join(sums))
 with zipfile.ZipFile(z)as src:assert src.testzip()is None
 print(z.name,z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest(),flush=True)

