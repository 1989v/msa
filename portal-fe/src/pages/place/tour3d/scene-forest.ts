import * as T from 'three'
import { SceneGeometry, pointInRing } from './scene-geometry'
type Polygon = { ring: number[]; holes?: number[][] }
type Woodland = Polygon & { kind: string }
type Route = { line: number[]; width?: number }
const inside = (x:number,z:number,a:Polygon) => pointInRing(x,z,a.ring) && !a.holes?.some(h=>pointInRing(x,z,h))
/** Schematic vegetation only: OSM woodland extent constrains deterministic clusters.
 * This does not describe surveyed tree positions, species or terrain elevation. */
export function addNamsanForest(g:SceneGeometry,areas:Woodland[],buildings:Polygon[],paths:Route[],mapped:number[],offset={x:0,z:0}) {
  let seed=126535
  const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const bounds=(r:number[])=>({x0:Math.min(...r.filter((_,i)=>i%2===0)),x1:Math.max(...r.filter((_,i)=>i%2===0)),z0:Math.min(...r.filter((_,i)=>i%2===1)),z1:Math.max(...r.filter((_,i)=>i%2===1))})
  const boxes=new Map(buildings.map(b=>[b,bounds(b.ring)]))
  const blocked=(x:number,z:number)=>buildings.some(b=>{const q=boxes.get(b)!;return x>=q.x0&&x<=q.x1&&z>=q.z0&&z<=q.z1&&inside(x,z,b)})
  const water=areas.filter(a=>a.kind==='water'),accepted=new Map<string,{x:number;z:number}[]>()
  let count=0
  const cell=(x:number,z:number)=>`${Math.floor(x/8)},${Math.floor(z/8)}`
  const routeClear=(x:number,z:number)=>!paths.some(p=>{
    const limit=(p.width??3)/2+3.5
    for(let i=2;i<p.line.length;i+=2){
      const ax=p.line[i-2],az=p.line[i-1],bx=p.line[i],bz=p.line[i+1]
      if(x<Math.min(ax,bx)-limit||x>Math.max(ax,bx)+limit||z<Math.min(az,bz)-limit||z>Math.max(az,bz)+limit)continue
      const dx=bx-ax,dz=bz-az
      const t=Math.max(0,Math.min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1)))
      if(Math.hypot(x-ax-t*dx,z-az-t*dz)<limit)return true
    }
    return false
  })
  const plant=(x:number,z:number,forest?:Woodland)=>{
    const h=8+random()*6,r=h*(.38+random()*.12)
    if(!Number.isFinite(x+z)||Math.hypot(x-offset.x+19.9,z-offset.z+67.3)<26||!routeClear(x,z))return
    // Keep crowns, not only trunks, inside mapped woodland and outside obstacles.
    const offsets=[[0,0],[r,0],[-r,0],[0,r],[0,-r]]
    if(offsets.some(([dx,dz])=>(forest&&!inside(x+dx,z+dz,forest))||water.some(a=>inside(x+dx,z+dz,a))||blocked(x+dx,z+dz)))return
    for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++)
      if(accepted.get(cell(x+dx*8,z+dz*8))?.some(p=>Math.hypot(p.x-x,p.z-z)<7))return
    const key=cell(x,z);accepted.set(key,[...(accepted.get(key)??[]),{x,z}]);count++
    const near=Math.hypot(x-offset.x-36.5,z-offset.z+23.7)<120,conifer=random()<.08
    if(near)g.cylinder(x,h*.3,z,.12,h*.6,'bark',4)
    const crown=conifer?new T.ConeGeometry(r,h*.85,near?7:5):new T.IcosahedronGeometry(r,near?1:0)
    if(!conifer)crown.scale(.8+random()*.5,1.05+random()*.65,.65+random()*.5)
    crown.rotateY(random()*Math.PI)
    g.add(crown,'leaf',new T.Matrix4().makeTranslation(x,h*(conifer?.58:.68),z))
  }
  for(let i=0;i<mapped.length;i+=2)plant(mapped[i],mapped[i+1])
  for(const a of areas.filter(a=>a.kind==='forest')){
    const xs=a.ring.filter((_,i)=>i%2===0),zs=a.ring.filter((_,i)=>i%2===1)
    const minX=Math.min(...xs),minZ=Math.min(...zs),w=Math.max(...xs)-minX,d=Math.max(...zs)-minZ
    // Random centres leave clearings; small off-axis clusters avoid lattice rows.
    for(let i=0;i<Math.min(1800,Math.ceil(w*d/350));i++){
      const cx=minX+random()*w,cz=minZ+random()*d
      if(!inside(cx,cz,a)||random()<.04)continue
      const count=2+Math.floor(random()*4),spread=7+random()*13
      for(let j=0;j<count;j++){
        const angle=random()*Math.PI*2,radius=Math.sqrt(random())*spread
        plant(cx+Math.cos(angle)*radius,cz+Math.sin(angle)*radius,a)
      }
    }
  }
  return count
}

export type WoodlandTree={x:number;z:number;h:number;r:number;stretch:number;angle:number;mapped:boolean}
/** Deterministic schematic canopy. Original mapped trees retain their coordinates.
 * Only inferred crowns are constrained to woodland including its holes. */
export function woodlandTrees(areas:Woodland[],buildings:Polygon[],paths:Route[],mapped:number[],ocean:(x:number,z:number)=>boolean=()=>false,infer=true):WoodlandTree[]{
  let seed=1729
  const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const out:WoodlandTree[]=[],cells=new Map<string,WoodlandTree[]>()
  const key=(x:number,z:number)=>`${Math.floor(x/8)},${Math.floor(z/8)}`
  const water=areas.filter(a=>a.kind==='water')
  // Broad phase is essential on dense village crops: inferred candidates must
  // not scan thousands of footprints and route segments per crown sample.
  const spatial=<V,>()=>{
    const bins=new Map<string,V[]>()
    return {
      add:(v:V,x0:number,z0:number,x1:number,z1:number)=>{
        for(let x=Math.floor(x0/64);x<=Math.floor(x1/64);x++)for(let z=Math.floor(z0/64);z<=Math.floor(z1/64);z++){
          const k=`${x},${z}`;const bin=bins.get(k);if(bin)bin.push(v);else bins.set(k,[v])
        }
      },
      at:(x:number,z:number)=>bins.get(`${Math.floor(x/64)},${Math.floor(z/64)}`)??[],
    }
  }
  const obstacles=spatial<Polygon>()
  for(const p of [...buildings,...water]){
    const xs=p.ring.filter((_,i)=>i%2===0),zs=p.ring.filter((_,i)=>i%2===1)
    obstacles.add(p,Math.min(...xs),Math.min(...zs),Math.max(...xs),Math.max(...zs))
  }
  const blocked=(x:number,z:number)=>ocean(x,z)||obstacles.at(x,z).some(a=>inside(x,z,a))
  const routes=spatial<{ax:number;az:number;dx:number;dz:number;limit:number}>()
  for(const p of paths)for(let i=2;i<p.line.length;i+=2){
    const ax=p.line[i-2],az=p.line[i-1],bx=p.line[i],bz=p.line[i+1],limit=(p.width??3)/2+3
    routes.add({ax,az,dx:bx-ax,dz:bz-az,limit},Math.min(ax,bx)-limit,Math.min(az,bz)-limit,Math.max(ax,bx)+limit,Math.max(az,bz)+limit)
  }
  const nearRoute=(x:number,z:number)=>routes.at(x,z).some(({ax,az,dx,dz,limit})=>{
    const t=Math.max(0,Math.min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1)))
    return Math.hypot(x-ax-t*dx,z-az-t*dz)<limit
  })
  const plant=(x:number,z:number,forest?:Woodland)=>{
    const h=7+random()*9,r=h*(.35+random()*.17),stretch=.8+random()*.8,angle=random()*Math.PI
    if(!Number.isFinite(x+z)||blocked(x,z))return
    if(forest){
      if(nearRoute(x,z)||[[0,0],[r,0],[-r,0],[0,r],[0,-r]].some(([dx,dz])=>!inside(x+dx,z+dz,forest)||blocked(x+dx,z+dz)))return
      for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++)if(cells.get(key(x+dx*8,z+dz*8))?.some(t=>Math.hypot(t.x-x,t.z-z)<5))return
    }
    const tree={x,z,h,r,stretch,angle,mapped:!forest};out.push(tree)
    const k=key(x,z);cells.set(k,[...(cells.get(k)??[]),tree])
  }
  for(let i=0;i<mapped.length;i+=2)plant(mapped[i],mapped[i+1])
  if(infer)for(const a of areas.filter(a=>a.kind==='forest')){
    const xs=a.ring.filter((_,i)=>i%2===0),zs=a.ring.filter((_,i)=>i%2===1)
    const x0=Math.min(...xs),z0=Math.min(...zs),w=Math.max(...xs)-x0,d=Math.max(...zs)-z0
    // At most three low-poly crowns per former 16 m lattice candidate. Their
    // 20-face crowns cost less than the former single 80-face crown plus trunk.
    const budget=Math.ceil(w/16)*Math.ceil(d/16)*3
    for(let i=0;i<budget;i+=5){
      const cx=x0+random()*w,cz=z0+random()*d,spread=10+random()*28
      for(let j=0;j<5&&i+j<budget;j++){
        const angle=random()*Math.PI*2,r=Math.sqrt(random())*spread
        plant(cx+Math.cos(angle)*r,cz+Math.sin(angle)*r,a)
      }
    }
  }
  return out
}
export function addWoodlandForest(g:SceneGeometry,trees:WoodlandTree[]){
  for(const t of trees){
    if(t.mapped)g.cylinder(t.x,t.h*.3,t.z,.16,t.h*.6,'bark',4)
    const crown=new T.IcosahedronGeometry(t.r,0)
    crown.scale(.82,t.stretch,1);crown.rotateY(t.angle)
    g.add(crown,'leaf',new T.Matrix4().makeTranslation(t.x,t.h*.7,t.z))
  }
}
