import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
import type { MaterialKey } from './scene-geometry'
type Building={osm?:string;ring:number[];name?:string}
/** Total tower + antenna height is 237m (https://www.seoultower.co.kr/intro/brand).
 * Other proportions estimated from KTO Type1 photographs 8-1/2/5, pavilion 8-7
 * in the review manifest. No image textures. Heights are local above the plaza; scene.ts applies summit elevation. */
export function addTowerBuilding(g:SceneGeometry,b:Building,offset={x:0,z:0}):boolean {
  const cylinder=(x:number,y:number,z:number,top:number,bottom:number,h:number,mat:MaterialKey,n=32)=>
    g.add(new T.CylinderGeometry(top,bottom,h,n),mat,new T.Matrix4().makeTranslation(x,y,z))
    const beam=(a:T.Vector3,b:T.Vector3,r:number,mat:MaterialKey)=>{
      const v=b.clone().sub(a),m=new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),v.clone().normalize()),new T.Vector3(1,1,1))
      g.add(new T.CylinderGeometry(r,r,v.length(),5),mat,m)
    }
  if(b.osm==='way/238866254'){
    // OSM: 60m communication tower, lattice construction, pyramidal profile.
    const xs=b.ring.filter((_,i)=>i%2===0),zs=b.ring.filter((_,i)=>i%2===1),x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
    const w=(Math.max(...xs)-Math.min(...xs))/2,d=(Math.max(...zs)-Math.min(...zs))/2
    const corner=(i:number,y:number)=>{const t=1-y/66;return new T.Vector3(x+(i===0||i===3?-1:1)*w*t,y,z+(i<2?-1:1)*d*t)}
    for(let y=0;y<60;y+=6)for(let i=0;i<4;i++){
      const n=(i+1)%4
      beam(corner(i,y),corner(i,y+6),.18,'towerMetal')
      beam(corner(i,y),corner(n,y+6),.1,'towerMetal')
      beam(corner(n,y),corner(i,y+6),.1,'towerMetal')
      beam(corner(i,y+6),corner(n,y+6),.14,'towerMetal')
    }
    return true
  }
  if(b.osm==='relation/16474080'){
    // OSM relation is the whole plaza building, not the circular tower's centre.
    const x=36.5+offset.x,z=-23.7+offset.z
    g.polygon(b.ring,7.5,'modern')
    cylinder(x,1.1,z,7.2,8.2,2.2,'towerConcrete')
    cylinder(x,64,z,4.4,5.1,128,'towerConcrete')
    cylinder(x,125.5,z,14.6,4.4,7,'towerSoffit')
    cylinder(x,135,z,14.6,14.6,12,'towerGlass')
    cylinder(x,145,z,12.6,12.6,8,'towerGlass')
    cylinder(x,152,z,12.6,12.6,6,'towerGlass')
    for(const [y,r] of [[129,14.8],[133,14.8],[137,14.8],[141,14.8],[145,12.8],[149,12.8],[155,12.8]])cylinder(x,y,z,r,r,.65,'towerMetal')
    for(let i=0;i<32;i++){
      const a=i*Math.PI/16
      g.box(x+Math.cos(a)*14.65,135,z+Math.sin(a)*14.65,.34,12,.34,'towerMetal')
      g.box(x+Math.cos(a)*12.65,148,z+Math.sin(a)*12.65,.29,14,.29,'towerMetal')
    }
    cylinder(x,157,z,5.5,12.8,4,'towerConcrete')
    cylinder(x,160,z,3.4,5.5,2,'towerMetal')
    // KTO 8-1/2/5: red/white antenna mass within an open three-leg truss.
    // Solid broadcast core remains visible when lattice bars become subpixel.
    for(let y=161;y<213;y+=4){
      const radius=(h:number)=>2.7-(h-161)*.035
      const material:MaterialKey=Math.floor((y-161)/8)%2?'towerWhite':'towerRed'
      cylinder(x,y+2,z,Math.max(.65,radius(y+4)*.62),radius(y)*.62,4,material,12)
      for(let i=0;i<3;i++){
        const a=i*Math.PI*2/3,na=(i+1)*Math.PI*2/3
        const p=new T.Vector3(x+Math.cos(a)*radius(y),y,z+Math.sin(a)*radius(y)),q=new T.Vector3(x+Math.cos(a)*radius(y+4),y+4,z+Math.sin(a)*radius(y+4)),r=new T.Vector3(x+Math.cos(na)*radius(y+4),y+4,z+Math.sin(na)*radius(y+4))
        beam(p,q,.22,material);beam(p,r,.13,material)
      }
    }
    for(let y=213;y<237;y+=3){
      const r=.65-(y-213)*.018
      cylinder(x,y+1.5,z,r-.054,r,3,Math.floor((y-213)/6)%2?'towerWhite':'towerRed',12)
    }
    for(const [y,r] of [[164,3.5],[184,2.9],[202,2.3],[218,1.3]])cylinder(x,y,z,r,r,.55,y===202?'towerWhite':'towerRed')
    return true
  }
  if(b.osm==='way/1555991263'){
    const xs=b.ring.filter((_,i)=>i%2===0),zs=b.ring.filter((_,i)=>i%2===1),x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
    const ring=(r:number)=>Array.from({length:8},(_,i)=>[x+Math.cos(i*Math.PI/4+Math.PI/8)*r,z+Math.sin(i*Math.PI/4+Math.PI/8)*r]).flat()
    for(let i=0;i<4;i++)g.polygon(ring(5.8-i*.4),.3,'stone',i*.3)
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4+Math.PI/8,na=a+Math.PI/4,r=3.8
      g.cylinder(x+Math.cos(a)*r,3.35,z+Math.sin(a)*r,.22,4.3,'timber',10)
      g.box(x+Math.cos(a)*r,4.95,z+Math.sin(a)*r,.85,.45,.85,'green')
      g.box(x+Math.cos(a)*r,4.65,z+Math.sin(a)*r,.6,.15,.6,'gold')
      const ax=x+Math.cos(a)*r,az=z+Math.sin(a)*r,bx=x+Math.cos(na)*r,bz=z+Math.sin(na)*r
      g.box((ax+bx)/2,4.95,(az+bz)/2,Math.hypot(bx-ax,bz-az),.6,.35,'green',Math.atan2(-(bz-az),bx-ax))
    }
    const sections=[[5.5,5.5],[4.9,5.25],[3.8,5.65],[2.3,6.6],[.6,7.6],[0,7.9]],vertices:number[]=[]
    for(let j=0;j<sections.length-1;j++)for(let i=0;i<8;i++){
      const v=(row:number,n:number)=>[x+Math.cos(n*Math.PI/4+Math.PI/8)*sections[row][0],sections[row][1],z+Math.sin(n*Math.PI/4+Math.PI/8)*sections[row][0]]
      const a=v(j,i),b=v(j,i+1),c=v(j+1,i+1),d=v(j+1,i)
      for(const p of [a,c,b,a,d,c])vertices.push(...p)
    }
    const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(vertices,3));roof.computeVertexNormals();g.add(roof,'tile')
    cylinder(x,8.2,z,.14,.28,.6,'gold',8)
    return true
  }
  return false
}
