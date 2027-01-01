from pathlib import Path
import html,json
p=Path(__file__).resolve().parent
q=p/'Scratch/Independent/V43/Site'
r=p.parent/'Review'
(p/'Scratch/Independent/V43/gate.js').write_bytes((p/'gate.js').read_bytes())
for name in ['index','mascot']:
 s=(q/(name+'.html')).read_text('utf8')
 seed='<script>let seed=4321; Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)</script>'
 hook=(p/'hook.js').read_text().replace('../Work/gate.js','../gate.js')
 s=s.replace('<head>','<head>'+seed).replace('</body>','<script>'+hook+(p/'ui-check.js').read_text('utf8')+'</script></body>')
 (q/(name+'test.html')).write_text(s,'utf8')

