from pathlib import Path
r=Path('Temp')
s=(r/'cuts5310.json').read_text('utf8')
j=Path('Tools/cuts5310.js').read_text('utf8')
tpl='''<!doctype html><meta charset="utf-8"><main></main><script>'''+j+'\n'+'const dat='+s+''';cuts5310(document.querySelector("main"),dat);
const dom=document.querySelector("main").firstChild.shadowRoot;
function go(k,v){
 const sel=dom.querySelector("select[data-prop="+k+"]");
 if(sel){sel.value=v;sel.dispatchEvent(new Event('change',{bubbles:true}))}
 else dom.querySelector("button[data-prop="+k+"][data-value='"+v+"']").click()
}
'''
for f,a in [('p',''),('t',"go('axis','z');go('slice','1323')"),('k',"go('frame','160');go('view','knee')"),('z',"go('frame','160');go('view','knee');go('axis','z')")]:
 (r/('cuts'+f+'.html')).write_text(tpl+a+'</script>','utf8')
