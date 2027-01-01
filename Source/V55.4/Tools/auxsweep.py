from pathlib import Path
src=(Path(__file__).parent/'auxcompare.py').read_text('utf8')
exec(src.split('for t in [180')[0].replace('for blend in [0., .4, .7]','for blend in [0.,.07,.15,.24]').replace('0941\',\'0942','0941\',\'0942').replace('keys=obj(k).data.shape_keys.key_blocks',"if k in ('0938','0941'):continue\n   keys=obj(k).data.shape_keys.key_blocks").replace("r[.4]","r[.15]"))
for t in [194,198,204,208,212,216,220,224,228,232,236,240,244,248]:test(t)
