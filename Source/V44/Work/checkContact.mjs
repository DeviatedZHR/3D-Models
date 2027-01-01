import fs from 'node:fs'
import assert from 'node:assert/strict'
import T from '../Site/vendor/three.js'
import {contactLayers} from '../Site/src/Contact.js'
import {gunzipSync} from 'node:zlib'
const file=s=>new URL(s,import.meta.url),data=s=>fs.readFileSync(file(s))
const m=JSON.parse(data('../Site/assets/model.json'))
function boot(list){
 const geo=new T.BufferGeometry()
 const bits=list.map(f=>new Uint8Array(gunzipSync(data('../Site/assets/'+f+'.gz'))).buffer)
 return {apply:contactLayers(T,geo,m.n,bits),geo}
}
const options={neck:true,lapel:true,skirt:true,sleeve:true}
const all=boot(['full-contact','turn-contact']),short=boot(['contacts']),full=boot(['full-contact'])
const sample=(o,f,s=options)=>{
 o.apply([Math.floor(f),Math.ceil(f),f%1],s)
 return o.geo.attributes.response.array.subarray(3*84000,3*104000)
}
const fd=fs.openSync(file('Scratch/decoded.bin'),'w')
for(let f=701;f<=1397;f++){
 if(f>=1277&&f<1301)continue
 const b=sample(all,f)
 if(f<=1276)assert.deepEqual(b,sample(full,f))
 if(f>=719&&f<=883)assert.deepEqual(b,sample(short,f))
 fs.writeSync(fd,b)
}
fs.closeSync(fd)
for(const f of [1344,750,893,1344,1065,794]){
 const p=sample(all,f).slice(),q=sample(all,f+1).slice(),r=sample(all,f+.5)
 for(let j=0;j<p.length;j++)assert.ok(Math.abs(.5*(p[j]+q[j])-r[j])<1e-7)
 assert.ok(sample(all,f,{}).every(x=>x===0));assert.deepEqual(sample(all,f),p)
}
console.log('673 OK, packed full and idle match. All-off, restore and interpolation OK.')
