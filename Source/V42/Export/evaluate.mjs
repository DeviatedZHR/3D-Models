// Called by validate.py. Use the actual animation module, not a handwritten pose generator.
import fs from 'node:fs/promises';
import {once} from 'node:events';
import {createMotion} from '../Site/src/AnimationController.js';
import {loadCharacter} from '../Site/src/CharacterLoader.js';
const base=new URL('../Site/assets/',import.meta.url);
globalThis.fetch=async url=>new Response(await fs.readFile(url));
const common=createMotion(await loadCharacter({base})),full=createMotion(await loadCharacter({base,full:true}));
for(let f=701;f<=1276;f++){
 const pv=f>=719&&f<=883?common:full;
 const m=pv.raw(f);
 const matrix=pv.poseMatrices(m),delta=pv.deform(m);
 for(const src of [matrix,delta]){
  const chunk=Buffer.from(src.buffer,src.byteOffset,src.byteLength);
  // Copy to avoid reuse by the next iteration until the pipe has drained.
  if(!process.stdout.write(Buffer.from(chunk)))await once(process.stdout,'drain');
 }
}
