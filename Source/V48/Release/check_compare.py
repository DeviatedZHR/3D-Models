from pathlib import Path
import subprocess,json
root=Path(__file__).resolve().parents[1]
p=root/'WebDev';t=p/'Scratch';t.mkdir(exist_ok=True)
src=next(root.glob('*V48-三端复核.html')).read_text('utf8')
tst=t/'cycles48.html'
tst.write_text(src.replace('</html>',"""<script>
let results=[];
function check(){
 let k=keys[results.length],b=document.querySelector('[data-i="'+results.length+'"]');
 if(!b.classList.contains('on'))b.click();
 let pics=[...document.querySelectorAll('figure img')];
 if(!pics.every((x,i)=>x.src===data[k][i]))throw Error('src');
 if(!rows.every(a=>a.naturalWidth==720&&a.naturalHeight==870)||!$('note').textContent.includes(k))throw Error(k)
 $('z').click();$('l').click();results.push(k);
 if(results.length<5)check();else document.body.textContent='MATCH:'+JSON.stringify(results);
}
const rows=[];for(let src of Object.values(data).flat()){let a=document.createElement('img');a.hidden=true;rows.push(a);a.src=src;document.body.append(a)}onload=check;
</script></html>"""),'utf8')
subprocess.run(['pwsh','-NoProfile','-File','edge.ps1',str(tst),'compare48','custom','0','60'],check=True,cwd=p)
s=(t/'compare48.out').read_text('utf8')
assert 'MATCH:["016","064","107","117","125"]' in s
print('15 frames and 5 switches, resolution OK')
