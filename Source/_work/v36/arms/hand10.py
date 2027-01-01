exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().replace('tree=BVHTree','W=np.array(e.matrix_world);pp=(pp@W[:3,:3].T+W[:3,3])*1000;tree=BVHTree').split("if __name__")[0])
runpy.run_path(str(v/'grip.py'))['apply'](s)
for fr in [149]+[i for i in range(137,162) if i!=149]:
 s.frame_set(fr)
 print(fr,test(objs[0],True),test(objs[1]),flush=True)

