from pathlib import Path
base=Path(__file__).resolve().parents[1]
source=(base/'Tools/build.py').read_text('utf8')
source=source.replace("(Path(__file__).parent/'base.py')","(base/'Tools/base.py')")
source=source.replace('for module in','oldtool=tool\ndef tool(k):return oldtool(k).replace("base/\'Tools\'/(kind+\'.npz\')","base/\'Temp/armsscan7.npz\'") if k=="takes"else oldtool(k)\nfor module in')
source=source.replace("base/'Tools'/(k+'.npz')","base/'Temp/armsscan7.npz'")
exec(source)
