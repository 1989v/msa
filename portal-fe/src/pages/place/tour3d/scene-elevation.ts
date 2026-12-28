import * as T from 'three'
import elevation from './seoul-elevation.json'
import { palette } from './scene-geometry'
import type { Site } from './types'
import { isNamsan, namsanOffset, namsanScale } from './namsan'
import { hasTerrainElevation } from './elevation-sites'

type Grid = { extent:number; spacing:number; size:number; metres:number[]; landMask?:string }
const grids:Record<string,Grid> = elevation.grids
// Terrarium is a land DEM, not bathymetry. Negative ocean interpolation
// artefacts are clamped to sea level only in these coastal crops.
const coastalSites=new Set(['tour-126435','tour-126848','tour-125773','tour-126438','tour-126437','tour-128022','tour-126081','tour-127515','tour-753306','tour-879086'])
const clamp=(v:number,a:number,b:number)=>Math.max(a,Math.min(b,v))
const smooth=(v:number)=>{const t=clamp(v,0,1);return t*t*(3-2*t)}

/** OSM coastline mask is independent of elevation: low land stays land. */
export function isOcean(id:string,x:number,z:number):boolean {
  const g=grids[id]
  if(!g?.landMask)return false
  const i=Math.round(clamp((x+g.extent)/g.spacing,0,g.size-1))
  const j=Math.round(clamp((z+g.extent)/g.spacing,0,g.size-1))
  return g.landMask[j*g.size+i]==='0'
}

/** Bilinear source DEM in metres above its inherited vertical datum. */
export function sampleElevation(id:string,x:number,z:number):number {
  const offset=namsanOffset(id)
  if(id==='tour-126485'){x=(x-offset.x)/namsanScale(id);z-=offset.z}
  const g=grids[id==='tour-126485'?'tour-126535':id]
  if(!g||!Number.isFinite(x+z)||isOcean(id,x,z))return 0
  const u=clamp((x+g.extent)/g.spacing,0,g.size-1),v=clamp((z+g.extent)/g.spacing,0,g.size-1)
  const i=Math.min(g.size-2,Math.floor(u)),j=Math.min(g.size-2,Math.floor(v)),a=u-i,b=v-j
  const h=(dx:number,dz:number)=>g.metres[(j+dz)*g.size+i+dx]
  const metres=(h(0,0)*(1-a)+h(1,0)*a)*(1-b)+(h(0,1)*(1-a)+h(1,1)*a)*b
  return coastalSites.has(id)?Math.max(0,metres):metres
}

/** Local datum keeps the landmark and camera at their existing relative height.
 * Palace crop is intentionally flat: 50 m DEM cannot resolve courtyard terraces.
 * The 60 m Namsan summit plaza is protected, blending into source relief by 100 m.
 * Outside those protected areas all relief is sampled, with no invented peaks.
 */
export function terrainHeight(id:string,x:number,z:number):number {
  if(isNamsan(id)){
    const offset=namsanOffset(id),sx=(x-offset.x)/namsanScale(id),sz=z-offset.z
    // Only the surveyed summit plaza is protected. Beyond it keep measured ridges.
    const weight=smooth((Math.hypot(sx-15,sz+30)-60)/40)
    return (sampleElevation(id,x,z)-sampleElevation('tour-126535',0,0))*weight
  }
  if(!grids[id])return 0
  const weight=id==='gyeongbokgung'?smooth((Math.max(Math.abs(x),Math.abs(z))-715)/180):1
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
  const grid=grids[site.id==='tour-126485'?'tour-126535':site.id]
  const offset=namsanOffset(site.id),scale=namsanScale(site.id)
  if(!hasTerrainElevation(site.id)||!grid)return
  for(const object of root.children){
    if(!(object instanceof T.Mesh))continue
    if(site.id==='gyeongbokgung'){
      object.geometry.computeBoundingBox()
      const b=object.geometry.boundingBox!
      if(Math.max(Math.abs(b.min.x),Math.abs(b.max.x),Math.abs(b.min.z),Math.abs(b.max.z))<=715)continue
    }
    if(object.name==='water'&&coastalSites.has(site.id)){
      // Mapped coastal water retains one sea datum; do not drape it over hills.
      const p=object.geometry.getAttribute('position'),datum=sampleElevation(site.id,0,0)
      for(let i=0;i<p.count;i++)p.setY(i,p.getY(i)-datum)
      p.needsUpdate=true;object.geometry.computeBoundingBox();continue
    }
    if(['paving','grass','asphalt','soil','water'].includes(object.name)){conformSurface(object,site.id);continue}
    const p=object.geometry.getAttribute('position')
    // Translate each connected solid rigidly, never bend vertical structures.
    // Projected coordinates join top/bottom faces of walls and tree trunks.
    const parent=Array.from({length:p.count/3},(_,i)=>i),seen=new Map<number,number>()
    const find=(n:number):number=>{while(parent[n]!==n){parent[n]=parent[parent[n]];n=parent[n]}return n}
    for(let i=0;i<p.count;i++){
      const key=Math.round(p.getX(i)*1000)*20000001+Math.round(p.getZ(i)*1000),tri=Math.floor(i/3),other=seen.get(key)
      if(other!==undefined)parent[find(tri)]=find(other);else seen.set(key,tri)
    }
    const boxes=new Map<number,{x0:number;x1:number;z0:number;z1:number}>()
    for(let i=0;i<p.count;i++){
      const key=find(Math.floor(i/3)),x=p.getX(i),z=p.getZ(i),b=boxes.get(key)
      if(b){b.x0=Math.min(b.x0,x);b.x1=Math.max(b.x1,x);b.z0=Math.min(b.z0,z);b.z1=Math.max(b.z1,z)}
      else boxes.set(key,{x0:x,x1:x,z0:z,z1:z})
    }
    // One DEM sample per connected solid. Numeric projected coordinates avoid
    // allocating a string for every face of every crown in mountain vegetation.
    const offsets=new Map<number,number>()
    for(const [key,b] of boxes)offsets.set(key,terrainHeight(site.id,(b.x0+b.x1)/2,(b.z0+b.z1)/2))
    for(let i=0;i<p.count;i++)p.setY(i,p.getY(i)+offsets.get(find(Math.floor(i/3)))!)
    p.needsUpdate=true;object.geometry.computeBoundingBox()

  }
  const vertices:number[]=[],colors:number[]=[],step=grid.spacing
  // Deeper sea value separates water from muted grass under warm scene light.
  const sea=new T.Color(palette.water).multiplyScalar(.72)
  const soil=new T.Color(palette.soil),wood=new T.Color(palette.leaf),grass=new T.Color(palette.grass),rock=new T.Color(palette.stone)
  // Shade each grid vertex once rather than once for each adjacent triangle.
  const samples:{h:number;color:T.Color}[]=[]
  for(let z=-grid.extent;z<=grid.extent;z+=step)for(let x=-grid.extent;x<=grid.extent;x+=step){
    const nx=x*scale+offset.x,nz=z+offset.z
    const h=terrainHeight(site.id,nx,nz)
    const slope=Math.hypot(terrainHeight(site.id,nx+25,nz)-terrainHeight(site.id,nx-25,nz),terrainHeight(site.id,nx,nz+25)-terrainHeight(site.id,nx,nz-25))/50
    const isPalace=site.id==='gyeongbokgung',distance=Math.max(Math.abs(x),Math.abs(z))
    const color=grass.clone().lerp(wood,smooth((sampleElevation(site.id,nx,nz)-70)/180)*.75).lerp(rock,smooth((slope-.35)/.8)*.6)
    if(isNamsan(site.id))color.lerp(wood,.72)
    if(isPalace)color.lerp(soil,1-smooth((distance-715)/180))
    color.lerp(soil,smooth((distance/grid.extent-.65)/.35)*.25)
    if(isOcean(site.id,nx,nz))color.copy(sea)
    samples.push({h,color})
  }
  for(let j=0;j<grid.size-1;j++)for(let i=0;i<grid.size-1;i++){
    for(const [ix,iz] of [[i,j],[i,j+1],[i+1,j],[i+1,j],[i,j+1],[i+1,j+1]]){
      const {h,color}=samples[iz*grid.size+ix]
      vertices.push((ix*step-grid.extent)*scale+offset.x,h,iz*step-grid.extent+offset.z)
      colors.push(color.r,color.g,color.b)
    }
  }
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals()
  const material=new T.MeshStandardMaterial({vertexColors:true,roughness:1})
  geo.addEventListener('dispose',()=>material.dispose())
  const mesh=new T.Mesh(geo,material);mesh.name='surveyed-relief';mesh.receiveShadow=true;root.add(mesh)
  root.userData.elevation={source:elevation.source,credit:elevation.credit,attribution:elevation.attribution,zoom:elevation.zoom,spacingMetres:grid.spacing,vertical:'Source DEM, relative to site centre; protected landmark platforms flattened'}
}
