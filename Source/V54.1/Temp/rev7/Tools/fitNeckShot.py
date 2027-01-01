from pathlib import Path
import subprocess
T=Path('Temp').resolve()
for n,wh in [('Final','1440,3580'),('Small','620,1550')]:
 p=T/f'fitNeck{n}'
 r=subprocess.run(['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','--headless=new','--disable-gpu','--disable-crash-reporter','--disable-crashpad','--disable-breakpad','--disable-crashpad-for-testing','--disable-background-networking','--no-first-run','--no-default-browser-check','--hide-scrollbars','--force-device-scale-factor=1','--window-size='+wh,'--user-data-dir='+str(T/'fitNeckChrome2'),'--screenshot='+str(p.with_suffix('.png')),p.with_suffix('.html').as_uri()],capture_output=True,timeout=17,creationflags=subprocess.CREATE_NO_WINDOW)
 print(r.returncode,r.stderr[-500:],r.stdout[-300:]);print(p.with_suffix('.png').stat().st_size)
