from kit535 import *
s=(U/'model.html').read_text('utf8')
smoke="""<script>
function testScene(){
 const check=(x,n)=>{if(!x)throw Error(n)};
 const expect=(id)=>check($('iT1').getAttribute('src')===A['T1-'+id],id)
 function tick(t){document.querySelectorAll('#nav button')[t].click()}
 tick(0);document.querySelectorAll('.picks button')[5].click();expect('w225')
 tick(1);expect('g225');check($('iX1'),'gray');tick(2);document.querySelectorAll('.tools button')[9].click();expect('l0');document.querySelectorAll('.tools button')[6].click();expect('l6')
 tick(3);document.querySelectorAll('.tools button')[4].click();expect('d4');tick(4);document.querySelectorAll('.tools button')[1].click();expect('a37')
 $('scrub').value=160;$('scrub').dispatchEvent(new Event('input'));expect('a160');check($('iX1').getAttribute('src')===A['X1-a160'],'x');$('play').click();check(timer,'play')
 setTimeout(()=>{stop();check(f!==160,'advance');tick(5);document.querySelector('table button').click();expect('a163');document.querySelectorAll('.tools button')[0].click();expect('m163');$('iT1').click();check($('zoom').className==='open','zoom');$('zoom').click();document.querySelector('h1').textContent='TEST OK  ·  F163'},480)
}
window.onerror=(m)=>{document.querySelector('h1').textContent='ERROR '+m}
testScene()
</script>"""
(U/'smoke.html').write_text(s+smoke,'utf8')

