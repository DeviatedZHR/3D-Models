from pathlib import Path
for nm in ['v14.py','v15.py','v16.py','v17.py']:
 print('MODE',nm)
 exec((Path(__file__).parent/'one0.py').read_text('utf8'))
