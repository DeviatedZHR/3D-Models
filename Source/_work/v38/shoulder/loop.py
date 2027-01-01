from pathlib import Path
for nm in ['v1.py','v3.py','v4.py','v5.py']:
 print('MODE',nm)
 exec((Path(__file__).parent/'one0.py').read_text('utf8'))
