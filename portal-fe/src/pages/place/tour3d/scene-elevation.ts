import * as T from 'three'
import elevation from './seoul-elevation.json'
import { palette } from './scene-geometry'
import type { Site } from './types'

type Grid = { extent:number; spacing:number; size:number; metres:number[] }
const grids:Record<string,Grid> = elevation.grids
const clamp=(v:number,a:number,b:number)=>Math.max(a,Math.min(b,v))
const smooth=(v:number)=>{const t=clamp(v,0,1);return t*t*(3-2*t)}

/** Bilinear source DEM in metres above its inherited vertical datum. */
export function sampleElevation(id:string,x:number,z:number):number {
  const g=grids[id]
  if(!g||!Number.isFinite(x+z))return 0
  const u=clamp((x+g.extent)/g.spacing,0,g.size-1),v=clamp((z+g.extent)/g.spacing,0,g.size-1)
  const i=Math.min(g.size-2,Math.floor(u)),j=Math.min(g.size-2,Math.floor(v)),a=u-i,b=v-j
  const h=(dx:number,dz:number)=>g.metres[(j+dz)*g.size+i+dx]
  return (h(0,0)*(1-a)+h(1,0)*a)*(1-b)+(h(0,1)*(1-a)+h(1,1)*a)*b
}

/** Local datum keeps the landmark and camera at their existing relative height.
 * Palace crop is intentionally flat: 50 m DEM cannot resolve courtyard terraces.
 * The Namsan summit platform is also flat; its 160–300 m transition is schematic.
 * Outside those protected areas all relief is sampled, with no invented peaks.
 */
export function terrainHeight(id:string,x:number,z:number):number {
  if(!grids[id])return 0
  const weight=id==='gyeongbokgung'
    ? smooth((Math.max(Math.abs(x),Math.abs(z))-715)/180)
    : id==='tour-126535' ? smooth((Math.hypot(x,z)-160)/140) : 1
  if(weight===0)return 0
  return (sampleElevation(id,x,z)-sampleElevation(id,0,0))*weight
}

// Split long surface triangles before deformation: long roads and broad mapped
// lawns otherwise bridge over the DEM. Above-ground building geometry stays intact.
function conformSurface(mesh:T.Mesh,id:string) {
  const old=mesh.geometry,p=old.getAttribute('position'),out:number[]=[]
  const triangle=(a:T.Vector3,b:T.Vector3,c:T.Vector3,depth=0)=>{
    const ab=a.distanceToSquared(b),bc=b.distanceToSquared(c),ca=c.distanceToSquared(a)
    if(Math.max(ab,bc,ca)>2500&&depth<8){
      if(ab>=bc&&ab>=ca){const m=a.clone().add(b).multiplyScalar(.5);triangle(a,m,c,depth+1);triangle(m,b,c,depth+1)}
      else if(bc>=ca){const m=b.clone().add(c).multiplyScalar(.5);triangle(a,b,m,depth+1);triangle(a,m,c,depth+1)}
      else {const m=c.clone().add(a).multiplyScalar(.5);triangle(a,b,m,depth+1);triangle(m,b,c,depth+1)}
    }else for(const v of [a,b,c])out.push(v.x,v.y+terrainHeight(id,v.x,v.z),v.z)
  }
  for(let i=0;i<p.count;i+=3)triangle(new T.Vector3().fromBufferAttribute(p,i),new T.Vector3().fromBufferAttribute(p,i+1),new T.Vector3().fromBufferAttribute(p,i+2))
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(out,3));geo.computeVertexNormals()
  mesh.geometry=geo;old.dispose()
}

/** Invoke before collecting heightAt surfaces. Coordinates use OSM extraction's
 * local equirectangular projection; source zoom12 is ~30 m/pixel at Seoul.
 */
export function applySceneElevation(root:T.Group,site:Site):void {
  const grid=grids[site.id]
  if(!grid)return
  for(const object of root.children){
    if(!(object instanceof T.Mesh))continue
    if(['paving','grass','asphalt','soil','water'].includes(object.name)){conformSurface(object,site.id);continue}
    const p=object.geometry.getAttribute('position')
    // Translate each connected solid rigidly, never bend vertical structures.
    // Projected coordinates join top/bottom faces of walls and tree trunks.
    const parent=Array.from({length:p.count/3},(_,i)=>i),seen=new Map<string,number>()
    const find=(n:number):number=>{while(parent[n]!==n){parent[n]=parent[parent[n]];n=parent[n]}return n}
    for(let i=0;i<p.count;i++){
      const key=`${p.getX(i).toFixed(3)},${p.getZ(i).toFixed(3)}`,tri=Math.floor(i/3),other=seen.get(key)
      if(other!==undefined)parent[find(tri)]=find(other);else seen.set(key,tri)
    }
    const boxes=new Map<number,{x0:number;x1:number;z0:number;z1:number}>()
    for(let i=0;i<p.count;i++){
      const key=find(Math.floor(i/3)),x=p.getX(i),z=p.getZ(i),b=boxes.get(key)
      if(b){b.x0=Math.min(b.x0,x);b.x1=Math.max(b.x1,x);b.z0=Math.min(b.z0,z);b.z1=Math.max(b.z1,z)}
      else boxes.set(key,{x0:x,x1:x,z0:z,z1:z})
    }
    for(let i=0;i<p.count;i++){
      const b=boxes.get(find(Math.floor(i/3)))!
      p.setY(i,p.getY(i)+terrainHeight(site.id,(b.x0+b.x1)/2,(b.z0+b.z1)/2))
    }
    p.needsUpdate=true;object.geometry.computeBoundingBox()

  }
  const vertices:number[]=[],colors:number[]=[],step=grid.spacing
  const soil=new T.Color(palette.soil),wood=new T.Color(palette.leaf),grass=new T.Color(palette.grass),rock=new T.Color(palette.stone)
  for(let z=-grid.extent;z<grid.extent;z+=step)for(let x=-grid.extent;x<grid.extent;x+=step){
    // Winding faces up, matching the downward surface query in scene.ts.
    for(const [px,pz] of [[x,z],[x,z+step],[x+step,z],[x+step,z],[x,z+step],[x+step,z+step]]){
      const h=terrainHeight(site.id,px,pz)
      vertices.push(px,h,pz)
      const slope=Math.hypot(terrainHeight(site.id,px+25,pz)-terrainHeight(site.id,px-25,pz),terrainHeight(site.id,px,pz+25)-terrainHeight(site.id,px,pz-25))/50
      const isPalace=site.id==='gyeongbokgung',distance=Math.max(Math.abs(px),Math.abs(pz))
      const color=grass.clone().lerp(wood,smooth((sampleElevation(site.id,px,pz)-70)/180)*.75).lerp(rock,smooth((slope-.35)/.8)*.6)
      if(isPalace)color.lerp(soil,1-smooth((distance-715)/180))
      // Distant slopes share the muted material family; no fabricated texture.
      color.lerp(soil,smooth((distance/grid.extent-.65)/.35)*.25)
      colors.push(color.r,color.g,color.b)
    }
  }
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals()
  const material=new T.MeshStandardMaterial({vertexColors:true,roughness:1})
  geo.addEventListener('dispose',()=>material.dispose())
  const mesh=new T.Mesh(geo,material);mesh.name='surveyed-relief';mesh.receiveShadow=true;root.add(mesh)
  root.userData.elevation={source:elevation.source,credit:elevation.credit,attribution:elevation.attribution,zoom:elevation.zoom,spacingMetres:grid.spacing,vertical:'Source DEM, relative to site centre; protected landmark platforms flattened'}
}
