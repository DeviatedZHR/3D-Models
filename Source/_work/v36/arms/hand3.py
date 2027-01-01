exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
for a in [0,10,30,46,54,58,60,62,64,66,68,70,72,74]:
 args=(a,52,51,1) if a>=46 else (a,0,0,0)
 pose(*args)
 print(args, test(objs[0],True),test(objs[1]),flush=True)
for delta in [-10,-6,-4,-2,2,4,6,10]:
 pose(68,52,51,1,(0,0,delta,0))
 print('delta',delta,test(objs[0],True),test(objs[1]),flush=True)
