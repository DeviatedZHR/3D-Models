from bundle import *
for pet in [True,False]:
 src=(site/('mascot.html' if pet else 'index.html')).read_text()
 for shot in [True,False]:
  out=('mini' if pet else 'lab')+('ss' if shot else 'tt')
  hook=(p/'hook.js').read_text()
  go="""async function go(app,p){await new Promise(r=>setTimeout(r,1450))}""" if shot else (p/'ui-check.js').read_text()
  h=src.replace('<head>','<head><base href="../Site/"><script>let seed=4321;Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>').replace('</body>',f'<script>{hook}\n{go}</script></body>')
  h=h.replace('href="#work"',f'href="../Work/{out}.html?probe=1#work"')
  (p/(out+'.html')).write_text(h,'utf-8')
