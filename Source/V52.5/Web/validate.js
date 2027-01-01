(async()=>{
try{
 if(Object.keys(ASSETS).length!==104)throw 'inventory';
 for(const [k,u] of Object.entries(ASSETS)){
  let i=new Image();await new Promise((ok,bad)=>{i.onload=ok;i.onerror=()=>bad(k);i.src=u});if(!i.naturalWidth||i.naturalWidth<400)throw k
  document.createElement('canvas').getContext('2d').drawImage(i,0,0,1,1)
 }
 let count=0;
 for(let v of [0,3]){
  document.querySelectorAll('#tabs button')[v].click()
  for(let p of [0,1,2]){
   document.querySelectorAll('#view .row')[0].querySelectorAll('button')[p].click()
   let n=document.querySelectorAll('#view .row')[1].querySelectorAll('button').length;
   for(let a=0;a<n;a++){
    document.querySelectorAll('#view .row')[1].querySelectorAll('button')[a].click()
    if(pages.length!==3)throw 'images'
    for(let i=0;i<3;i++){
     let t=document.querySelectorAll('#view .photo')[i];t.click()
     if($('zoom').src!==t.src||!$('dialog').open)throw 'zoom'
     $('next').click();$('prev').click();$('size').click();$('close').click();count++
    }
   }
  }
 }
 if(count!==99)throw count
 change(1);for(let i of [0,1,2]){setVersion(i);blend(50);$('lineSwitch').click();if($('over').style.opacity!='0.5')throw 'alpha'}
 for(let x of [2,4]){change(x);show(0);$('dialog').close()}
 document.body.innerHTML='PASS 99 104'
}catch(e){document.body.innerHTML='FAIL '+e+' '+e.stack}
})();
