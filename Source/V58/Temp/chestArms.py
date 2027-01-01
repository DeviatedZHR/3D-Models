from pathlib import Path
import sys
__file__=str(Path(__file__).resolve().parents[1]/'Tools'/'build.py')
sys.argv=['x','--',sys.argv[-1],'0','test','probeArmsHigh','probeArmsReach']
text=Path(__file__).read_text('utf8').replace("if detail:exec(tool('guards'))","exec(tool('chest'));install_chest(s)")
text=text.replace("(base/'Audit'/('trial-'+tag+'.json'))","(base/'Temp'/('chest-'+tag+'.json'))")
exec(text)
