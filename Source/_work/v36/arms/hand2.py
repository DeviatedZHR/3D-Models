exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
for b in [55,50,48,45,42,40,38,35,30,20,0]:report(72,b,65)
for a in [85,90,95]:
 for c in [58,65,70,75,80]:report(a,38,c)
