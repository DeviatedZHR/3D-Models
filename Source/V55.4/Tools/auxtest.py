from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((Path(__file__).parent/'move.py').read_text('utf8'))
exec((Path(__file__).parent/'follow.py').read_text('utf8'))
animate554()
follow554(s,ks,first,last)
for t in [0,73,85,171,180,210,224,253,285,312,340,last]:
 s.frame_set(t)
 print(t,obj('0937').data.shape_keys.key_blocks['V523_RelaxFit'].value)
