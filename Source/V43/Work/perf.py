from pathlib import Path
p=Path(__file__).resolve().parent
for ver in [42,43]:
 for pet in [0,1]:
  site=p.parents[1]/('V'+str(ver))/'Site'
  src=(site/('mascot.html'if pet else 'index.html')).read_text()
  hook=(p/'hook.js').read_text().replace('../Work/gate.js','../../V43/Work/gate.js')
  code=(p/'perf.js').read_text()
  src=src.replace('<head>',f'<head><base href="../../V{ver}/Site/"><script>let seed=4321; Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>',f'<script>{hook}\n{code}</script></body>')
  (p/('perf'+str(ver)+str(pet)+'.html')).write_text(src,'utf8')
