import * as T from 'three'
import { SceneGeometry, pointInRing } from './scene-geometry'
type Polygon = { ring: number[]; holes?: number[][] }
type Woodland = Polygon & { kind: string }
type Route = { line: number[]; width?: number }
const inside = (x:number,z:number,a:Polygon) => pointInRing(x,z,a.ring) && !a.holes?.some(h=>pointInRing(x,z,h))
/** Schematic vegetation only: OSM woodland extent constrains deterministic clusters.
 * This does not describe surveyed tree positions, species or terrain elevation. */
export function addNamsanForest(g:SceneGeometry,areas:Woodland[],buildings:Polygon[],paths:Route[],mapped:number[]) {
  let seed=126535
  const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const water=areas.filter(a=>a.kind==='water'),accepted:{x:number;z:number}[]=[]
  const routeClear=(x:number,z:number)=>!paths.some(p=>{
    const limit=(p.width??3)/2+3.5
    for(let i=2;i<p.line.length;i+=2){
      const ax=p.line[i-2],az=p.line[i-1],dx=p.line[i]-ax,dz=p.line[i+1]-az
      const t=Math.max(0,Math.min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1)))
      if(Math.hypot(x-ax-t*dx,z-az-t*dz)<limit)return true
    }
    return false
  })
  const plant=(x:number,z:number,forest?:Woodland)=>{
    const h=4+random()*7,r=h*(.24+random()*.13)
    if(!Number.isFinite(x+z)||Math.hypot(x+19.9,z+67.3)<26||!routeClear(x,z))return
    // Keep crowns, not only trunks, inside mapped woodland and outside obstacles.
    const offsets=[[0,0],[r,0],[-r,0],[0,r],[0,-r]]
    if(offsets.some(([dx,dz])=>(forest&&!inside(x+dx,z+dz,forest))||water.some(a=>inside(x+dx,z+dz,a))||buildings.some(a=>inside(x+dx,z+dz,a))))return
    if(accepted.some(p=>Math.hypot(p.x-x,p.z-z)<5))return
    accepted.push({x,z})
    const near=Math.hypot(x-36.5,z+23.7)<120,conifer=random()<.24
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
    for(let i=0;i<Math.min(900,Math.ceil(w*d/1150));i++){
      const cx=minX+random()*w,cz=minZ+random()*d
      if(!inside(cx,cz,a)||random()<.2)continue
      const count=2+Math.floor(random()*4),spread=7+random()*13
      for(let j=0;j<count;j++){
        const angle=random()*Math.PI*2,radius=Math.sqrt(random())*spread
        plant(cx+Math.cos(angle)*radius,cz+Math.sin(angle)*radius,a)
      }
    }
  }
  return accepted.length
}
