// KFW1. Restore per-ribbon coordinates and put all 10 translucent bundles into a single draw.
// Call once after all groups have been defined, then invoke the result after pose + deformation.
export function installWings(geo,metadata,buffer) {
    const requireOK=(ok,why)=>{if(!ok)throw Error('KFW1 wing map: '+why)}
    const data=new DataView(buffer),src=geo.attributes.src.array,st=geo.attributes.st.array
    const delta=geo.attributes.delta.array,w=geo.attributes.weights.array,ids=geo.attributes.ids.array
    const u16=i=>data.getUint16(i,true),u32=i=>data.getUint32(i,true)
    requireOK(u32(0)===0x3157464b && u32(4)===metadata.n,'header')
    const slots=[30,38,32],draws=slots.map(k=>metadata.draw.findIndex(d=>d.slot===k))
    const groups=draws.map(i=>geo.groups.find(g=>g.materialIndex===i))
    const at=geo.groups.indexOf(groups[0]),index=geo.index.array
    requireOK(at>=0 && groups.every((g,j)=>g && geo.groups[at+j]===g && (!j||g.start===groups[j-1].start+groups[j-1].count)),'index ranges')
    const start=groups[0].start,total=groups.reduce((v,g)=>v+g.count,0)
    let uvAt=8+12*50,n=0
    const order=[],written=[0,0,0]
    for(let b=0;b<10;b++){
        let first=0,nv=0
        const pieces=[]
        for(let k=0;k<5;k++){
            const a=8+12*(b*5+k),v=u32(a),count=u16(a+4),off=u16(a+6)*3,len=u16(a+8)*3
            const slot=u16(a+10),s=Math.min(k,2),group=groups[s]
            requireOK(slot===slots[s] && off===written[s] && off+len<=group.count && v+count<=metadata.n,'part '+b+'/'+k)
            written[s]+=len
            const i=group.start+off,idx=index.subarray(i,i+len)
            for(const id of idx)requireOK(id>=v && id<v+count,'topology')
            pieces.push(idx)
            if(k===0){first=v;nv=count}
            for(let j=v;j<v+count;j++){
                st[j*2]=u16(uvAt)/65535
                st[j*2+1]=2*k+u16(uvAt+2)/65535
                uvAt+=4
            }
        }
        const indices=new Uint32Array(pieces.reduce((v,g)=>v+g.length,0))
        let p=0
        for(const part of pieces){indices.set(part,p);p+=part.length}
        // Interleaving may change midway between root and tip. Keep all five
        // veneer passes in authored order inside each longitudinal cell.
        const bins=Array.from({length:12},()=>[])
        for(let i=0;i<indices.length;i+=3){
            const a=indices[i],d=indices[i+1],e=indices[i+2]
            const u=(st[2*a]+st[2*d]+st[2*e])/3
            bins[Math.min(11,Math.floor(12*u))].push(a,d,e)
        }
        for(const group of bins)if(group.length){
            const unique=Array.from(new Set(group)),num=Math.min(7,unique.length)
            const samples=Uint32Array.from({length:num},(_,k)=>unique[Math.floor((k+.5)*unique.length/num)])
            order.push({b,indices:new Uint32Array(group),samples,depth:0})
        }
        n+=p
    }
    requireOK(n===total && uvAt===buffer.byteLength,'payload')
    geo.groups.splice(at,3,{start,count:total,materialIndex:draws[0]})
    geo.index.setUsage(35048) // DynamicDrawUsage
    geo.attributes.st.needsUpdate=true
    let initial=true
    function sort(M,c,m){
        const cp=Math.cos(c.pitch),ax=Math.sin(c.yaw)*cp,ay=-Math.cos(c.yaw)*cp,az=Math.sin(c.pitch)
        const shiftX=m.balance[0]
        for(const part of order){
            let sum=0
            for(const i of part.samples){
                const v=i*3,x=src[v]+delta[v],y=src[v+1]+delta[v+1],z=src[v+2]+delta[v+2]
                let X=0,Y=0,Z=0
                for(let j=i*4;j<i*4+4;j++){
                    if(!w[j])continue
                    const o=16*ids[j],weight=w[j]/65535
                    X+=weight*(M[o]*x+M[o+4]*y+M[o+8]*z+M[o+12])
                    Y+=weight*(M[o+1]*x+M[o+5]*y+M[o+9]*z+M[o+13])
                    Z+=weight*(M[o+2]*x+M[o+6]*y+M[o+10]*z+M[o+14])
                }
                const u=Math.min(1,Math.max(0,(Z-.65)/.6))
                sum+=ax*(X+shiftX*u*u*(3-2*u))+ay*Y+az*Z
            }
            part.depth=sum/part.samples.length
        }
        // Stable far-to-near order. Keep previous ordering within a 0.35 mm tie.
        let changed=initial
        for(let j=1;j<order.length;j++){
            const item=order[j]
            let i=j
            while(i && item.depth<order[i-1].depth-.00035){order[i]=order[i-1];i--;changed=true}
            order[i]=item
        }
        if(!changed)return 0
        let p=start
        for(const part of order){index.set(part.indices,p);p+=part.indices.length}
        geo.index.clearUpdateRanges();geo.index.addUpdateRange(start,total)
        geo.index.needsUpdate=true
        initial=false
        return total*index.BYTES_PER_ELEMENT
    }
    return sort
}
