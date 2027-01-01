from pathlib import Path
for nm in ['v10.py','v11.py','v12.py','v13.py']:
 print('MODE',nm)
 exec((Path(__file__).parent/'one0.py').read_text('utf8'))
