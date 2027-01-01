// Exercise the web decoder on the actual files, then dump the decoded VBO and morph packets for independent numerical validation.
import fs from 'node:fs/promises';
const mod=await import('data:text/javascript;base64,'+Buffer.from(await fs.readFile(new URL('../Site/src/CharacterLoader.js',import.meta.url))).toString('base64'));
const base=new URL('../Site/assets/',import.meta.url);
const folder=new URL('intermediate/',import.meta.url);
globalThis.fetch=async url=>new Response(await fs.readFile(url));
for(const [name,opt]of [['old',{legacy:true}],['common',{}],['full',{full:true}]]){
 const asset=await mod.loadCharacter({...opt,base});
 console.log(name, JSON.stringify(asset.stats));
 const data={V:asset.V,I:asset.I,...asset.rigData};
 for(let tag of ['V','I','anim','ids','del','weights'])await fs.writeFile(new URL(name+'_'+tag+'.bin',folder),data[tag]);
}
