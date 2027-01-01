// Only a static idle sample admits extra offsets. An animated take always owns its own response.
export class SecondaryMotion{
 constructor(meta){
   this.chains={}
   for(const [k,r]of Object.entries({hair:/^Hair_/,skirt:/Drape_|clothes_yifu/,fabric:/Silk_|Scarf|Ribbon|Wing/,sleeve:/Sleeve|Cuff/i}))
    this.chains[k]=meta.rig.filter(b=>r.test(b.name)).map(b=>b.name)
   this.mode='idle'
 }
 step(m,calm){
   const idle=m.take[0]===719&&m.take[1]===719
   m.disableSecondary=calm||!idle||m.raw||this.mode==='off'
   if(!m.disableSecondary&&m.action){m.flow*=1-m.action;m.balance[1]*=1-m.action}
   if(m.disableSecondary){m.flow=0;m.balance[1]=0}
 }
}
