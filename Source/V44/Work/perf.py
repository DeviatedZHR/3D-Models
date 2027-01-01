from pathlib import Path
p=Path(__file__).resolve().parent
for ver in [43,44]:
 for pet,mode in enumerate(['full','half','face','pet']):
  site=p.parents[1]/('V'+str(ver))/'Site'
  src=(site/('mascot.html'if pet==3 else 'index.html')).read_text()
  hook=(p/'hook.js').read_text().replace('../Work/gate.js','../../V44/Work/gate.js')
  code=(p/'perf.js').read_text().replace("pet?['pet']:['full','half','face']",repr([mode])).replace('it<2','it<6')
  src=src.replace('<head>',f'<head><base href="../../V{ver}/Site/"><script>let seed=4321; Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>',f'<script>{hook}\n{code}</script></body>')
  (p/('perf'+str(ver)+str(pet)+'.html')).write_text(src,'utf8')
