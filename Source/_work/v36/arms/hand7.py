exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
for i in [0,2,4,6,8,10,12,14]:
 pose(68+i,52,51+i,1,thumb=(-8,5,30,0,42))
 print(i,test(objs[0],True),flush=True)
for i in [0,2,4,6]:
 pose(68,52+i,51,1,thumb=(-8,5,30,0,42))
 print(i,test(objs[0],True),flush=True)
