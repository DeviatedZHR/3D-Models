exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().replace('tree=BVHTree','W=np.array(e.matrix_world);pp=(pp@W[:3,:3].T+W[:3,3])*1000;tree=BVHTree').split("if __name__")[0])
s.frame_set(1);data.clear();test(objs[0]);test(objs[1]);s.frame_set(149);print('old frame1',test(objs[0]),test(objs[1]),flush=True);runpy.run_path(str(v/'grip.py'))['apply'](s);s.frame_set(149);print('new frame1',test(objs[0]),test(objs[1]),flush=True)
for fr in [149]+[i for i in range(137,162) if i!=149]:
 s.frame_set(fr);data.clear()
 print(fr,test(objs[0],True),test(objs[1]),flush=True)


