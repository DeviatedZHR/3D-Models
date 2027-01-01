from pathlib import Path
p=Path('Temp/model.html');doc=p.read_text('utf8')
code="""
try{
window.onhashchange=null
function goTab(tab){location.hash=tab;show();if(!out.innerHTML.length)throw Error(tab)}
for(const tag of ['seat','fit']){
 group=1;goTab(tag);for(let i=0;i<details[tag].length;i++)pick(i)
}
goTab('round');for(mode of ['w','c','g','b'])for(let j=0;j<(mode==='b'?9:8);j++)pick(j)
goTab('audit');for(let i=0;i<6;i++)pick(i)
goTab('rig');for(let i=0;i<13;i++)pick(i)
goTab('film');for (cast of [0,1,2])for(let m of ['m','k','h']){
 reset(m==='m'?0:6,m)
 for(let i of [144,150,157,160,163,170])seek(i)
}
goTab('cover');focusFrame=17;ang=22;show();focusFrame=160;ang=84;show()
goTab('cut');if(!out.firstElementChild.shadowRoot.querySelector('svg'))throw Error('cuts svg')
out.innerHTML='<h1>PASS • All controls</h1>'
}catch(e){document.body.innerText=e.message+' / '+e.stack}
"""
Path('Temp/testpage.html').write_text(doc.replace('</script></body>',code+'</script></body>'),'utf8')

