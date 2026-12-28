import * as T from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'

/** Every coordinate is in metres; Y is up. Colours describe physical materials, not UI. */
export const palette = {
  gateGranite:'rgb(177,175,163)',gateGraniteCool:'rgb(166,169,161)',gateGraniteWarm:'rgb(184,178,161)',gateGraniteLight:'rgb(190,187,173)',gateMortar:'rgb(157,156,145)',
  towerConcrete:'rgb(211,210,194)',towerMetal:'rgb(173,180,178)',towerGlass:'rgb(60,95,114)',
  towerSoffit:'rgb(78,89,90)',towerRed:'rgb(176,55,45)',towerWhite:'rgb(233,233,219)',
  stone: 'rgb(178,172,155)', paving: 'rgb(188,179,158)', soil: 'rgb(155,148,123)',
  plaster: 'rgb(220,207,176)', timber: 'rgb(116,43,31)', green: 'rgb(38,92,75)',
  blue: 'rgb(43,77,90)', gold: 'rgb(170,127,65)', tile: 'rgb(61,66,69)', tileEdge: 'rgb(94,97,93)',
  water: 'rgb(70,110,107)', grass: 'rgb(124,143,94)', asphalt: 'rgb(116,119,114)',
  leaf: 'rgb(80,115,61)', bark: 'rgb(92,77,58)', modern: 'rgb(189,184,170)',
}
export type MaterialKey = keyof typeof palette
export class SceneGeometry {
  readonly root = new T.Group()
  frame?: T.Matrix4
  /** Set only while constructing a guide-owned object, never terrain or vegetation. */
  currentOsm?: string
  private faceCounts = new Map<MaterialKey, number>()
  private guideRanges = new Map<MaterialKey, { start: number; count: number; osm: string }[]>()
  private batches = new Map<MaterialKey, T.BufferGeometry[]>()
  readonly materials = new Map<MaterialKey, T.MeshStandardMaterial>()
  add(geometry: T.BufferGeometry, material: MaterialKey, matrix?: T.Matrix4) {
    if (matrix) geometry.applyMatrix4(matrix)
    if (this.frame) geometry.applyMatrix4(this.frame)
    if (geometry.index) { const plain = geometry.toNonIndexed(); geometry.dispose(); geometry = plain }
    geometry.deleteAttribute('uv')
    const start = this.faceCounts.get(material) ?? 0
    const count = geometry.getAttribute('position').count / 3
    this.faceCounts.set(material, start + count)
    if (this.currentOsm && Number.isInteger(count) && !['paving','grass','asphalt','soil','water'].includes(material)) {
      const ranges = this.guideRanges.get(material) ?? []
      const last = ranges[ranges.length - 1]
      if (last?.osm === this.currentOsm && last.start + last.count === start) last.count += count
      else ranges.push({ start, count, osm: this.currentOsm })
      this.guideRanges.set(material, ranges)
    }
    const list = this.batches.get(material) ?? []
    list.push(geometry); this.batches.set(material, list)
  }
  box(x:number,y:number,z:number,w:number,h:number,d:number,material:MaterialKey, angle=0) {
    const m = new T.Matrix4().makeRotationY(angle); m.setPosition(x,y,z)
    this.add(new T.BoxGeometry(w,h,d),material,m)
  }
  cylinder(x:number,y:number,z:number,r:number,h:number,material:MaterialKey, sides=8) {
    this.add(new T.CylinderGeometry(r,r,h,sides),material,new T.Matrix4().makeTranslation(x,y,z))
  }
  polygon(ring:number[], height:number, material:MaterialKey, base=0, holes:number[][]=[]) {
    if(ring.length<6)return
    const shape = new T.Shape()
    for(let i=0;i<ring.length;i+=2) { if(i===0)shape.moveTo(ring[i],-ring[i+1]); else shape.lineTo(ring[i],-ring[i+1]) }
    shape.closePath()
    for(const ring of holes){
      const hole=new T.Path()
      for(let i=0;i<ring.length;i+=2){if(i===0)hole.moveTo(ring[i],-ring[i+1]);else hole.lineTo(ring[i],-ring[i+1])}
      hole.closePath();shape.holes.push(hole)
    }
    const geo=height>0 ? new T.ExtrudeGeometry(shape,{depth:height,bevelEnabled:false,steps:1}) : new T.ShapeGeometry(shape)
    const m=new T.Matrix4().makeRotationX(-Math.PI/2);m.setPosition(0,base,0)
    this.add(geo,material,m)
  }
  finish() {
    for(const [key,list] of this.batches) {
      const geo=mergeGeometries(list,false)
      list.forEach(g=>g.dispose())
      if(!geo)continue
      const mat=new T.MeshStandardMaterial({color:palette[key],roughness:key==='water'?.28:key==='towerGlass'?.27:key==='towerMetal'?.44:.9, metalness:key==='towerMetal'?.45:0})
      this.materials.set(key,mat)
      const mesh=new T.Mesh(geo,mat);mesh.userData.guideFaceRanges=this.guideRanges.get(key)??[];mesh.name=key;mesh.castShadow=!['water','paving','asphalt','grass','soil'].includes(key);mesh.receiveShadow=true;this.root.add(mesh)
    }
    this.batches.clear();this.faceCounts.clear();this.guideRanges.clear()
    return this.root
  }
  dispose() {
    this.root.traverse(o=>{if(o instanceof T.Mesh)o.geometry.dispose()})
    this.materials.forEach(m=>m.dispose());this.materials.clear();this.root.clear()
  }
}

/** Piecewise curved hip-and-gable roof, including rising eave corners. No flat photo planes. */
export function palaceRoof(g:SceneGeometry,x:number,z:number,w:number,d:number,y:number,rise:number,trim:MaterialKey='green') {
  const vertices:number[]=[]
  // Vertical section rises steeply near ridge; eave tips curl upward at corners.
  const sections = [[0,.06],[.12,0],[.3,.08],[.5,.25],[.7,.51],[.86,.77],[1,1]]
  const ring=(t:number,lift:number)=> {
    const dx=w/2-(d/2)*t*.83, dz=d/2*(1-t)
    return [[x-dx,y+rise*lift,z-dz],[x+dx,y+rise*lift,z-dz],[x+dx,y+rise*lift,z+dz],[x-dx,y+rise*lift,z+dz]]
  }
  for(let i=0;i<sections.length-1;i++) {
    const a=ring(...sections[i] as [number,number]),b=ring(...sections[i+1] as [number,number])
    for(let side=0;side<4;side++) {
      const n=(side+1)%4
      const p=[a[side],a[n],b[n],b[side]]
      if(i===0) {p[0]=[...p[0]];p[1]=[...p[1]];p[0][1]+=.32;p[1][1]+=.32}
      for(const k of [0,2,1,0,3,2])vertices.push(...p[k])
    }
  }
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.computeVertexNormals();g.add(geo,'tile')
  // Raised tile courses follow the pitch with physical clearance from its surface.
  if(w>20&&d>12)for(const side of [-1,1])for(let offset=-w*.34;offset<=w*.34;offset+=.85){
    for(let i=0;i<sections.length-1;i++){
      const [ta,ha]=sections[i],[tb,hb]=sections[i+1]
      const a=new T.Vector3(x+offset*(1-ta*.15),y+rise*ha+.07,z+side*d/2*(1-ta))
      const b=new T.Vector3(x+offset*(1-tb*.15),y+rise*hb+.07,z+side*d/2*(1-tb))
      const axis=b.clone().sub(a),m=new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.clone().normalize()),new T.Vector3(1,1,1))
      g.add(new T.CylinderGeometry(.055,.055,axis.length(),4),'tileEdge',m)
    }
  }
  // Exposed rafters and continuous stone-grey ridge.
  g.box(x,y+rise+.13,z,Math.max(1,w-d*.83)+.6,.28,.34,'tileEdge')
  for(let side=-1;side<=1;side+=2) {
    g.box(x,y-.12,z+side*d*.48,w*.96,.22,.32,trim)
    for(let a=-w/2+.45;a<w/2;a+=.9)g.box(x+a,y-.22,z+side*d*.46,.18,.3,.7,trim==='bark'?'bark':'timber')
  }
}

export function pointInRing(x:number,z:number,ring:number[]) {
  let inside=false
  for(let i=0,j=ring.length-2;i<ring.length;j=i,i+=2) {
    const a=ring[i],b=ring[i+1],c=ring[j],d=ring[j+1]
    if((b>z)!==(d>z)&&x<(c-a)*(z-b)/(d-b)+a)inside=!inside
  }
  return inside
}
