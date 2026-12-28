import * as T from 'three'
import { SceneGeometry, palaceRoof } from './scene-geometry'
import { terrainHeight } from './scene-elevation'

type Area={kind:string;ring:number[];holes?:number[][]}
/** Coordinates from reviewed OSM nodes/river holes. Vertical dimensions and
 * obscured backs are estimates. KTO refs 87-0, 75-1, 104-0 and 105-0 inspected;
 * the last two filenames have reversed waterfall subjects. No photo textures. */
export function addRegionalNature(root:T.Group,id:string,areas:Area[]):void {
  const g=new SceneGeometry()
  if(id==='tour-128022'){
    // node/8763966769: Ganjeolgot lighthouse. Keep the tower on its mapped
    // headland, rather than moving it towards the viewpoint coordinate.
    const x=10,z=-5,y=terrainHeight(id,x,z)
    g.currentOsm='node/8763966769'
    g.cylinder(x,y+.4,z,5.4,.8,'towerWhite',24)
    const shaft=new T.CylinderGeometry(2.15,3.15,13,24)
    g.add(shaft,'towerWhite',new T.Matrix4().makeTranslation(x,y+7.3,z))
    g.cylinder(x,y+14.2,z,3.25,.7,'towerWhite',24)
    g.cylinder(x,y+15.6,z,1.8,2.1,'towerGlass',16)
    g.add(new T.ConeGeometry(2.5,1.6,24),'towerWhite',new T.Matrix4().makeTranslation(x,y+17.4,z))
    for(let i=0;i<16;i++){
      const a=i*Math.PI/8;g.cylinder(x+3*Math.cos(a),y+15,z+3*Math.sin(a),.055,1,'towerMetal',4)
    }
    g.currentOsm=undefined
  }
  if(id==='tour-125913'){
    const holes=areas.filter(a=>a.kind==='water').flatMap(a=>a.holes??[]).filter(r=>r.length>=12&&Math.max(...r.filter((_,i)=>i%2===0))<0)
    // Three mapped dry holes are the actual outcrop footprints, not scattered
    // generic rocks. Their irregular upper contours taper to separate summits.
    for(const ring of holes){
      const xs=ring.filter((_,i)=>i%2===0),zs=ring.filter((_,i)=>i%2===1),cx=(Math.min(...xs)+Math.max(...xs))/2,cz=(Math.min(...zs)+Math.max(...zs))/2
      const central=Math.max(...xs)-Math.min(...xs)>30,h=central?29:cz>40?13:17
      const n=ring.length/2-1,verts:number[]=[]
      const point=(i:number,level:number)=>{const j=(i%n)*2,s=level===0?1:level===1?.72:.27;return [cx+(ring[j]-cx)*s,level===0?.08:level===1?h*.36:h*(.75+.25*Math.sin(i*2.4)**2),cz+(ring[j+1]-cz)*s-(central?level*5:0)]}
      for(let level=0;level<2;level++)for(let i=0;i<n;i++)for(const p of [point(i,level),point(i+1,level),point(i+1,level+1),point(i,level),point(i+1,level+1),point(i,level+1)])verts.push(...p)
      for(let i=0;i<n;i++)verts.push(...point(i,2),...point(i+1,2),cx,h*.8,cz)
      const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(verts,3));geo.computeVertexNormals();g.add(geo,'stone')
      if(central){
        const px=cx+7,pz=cz+7,base=12
        g.box(px,base,pz,7,.6,6,'timber')
        for(const dx of [-2.7,2.7])for(const dz of [-2,2])g.cylinder(px+dx,base+1.7,pz+dz,.16,3,'timber')
        palaceRoof(g,px,pz,8.5,7.5,base+3.2,2)
      }
    }
  }
  const detail=g.finish()
  while(detail.children.length){
    const mesh=detail.children[0] as T.Mesh
    mesh.geometry.addEventListener('dispose',()=>{for(const m of Array.isArray(mesh.material)?mesh.material:[mesh.material])m.dispose()})
    root.add(mesh)
  }
}
export function regionalNatureCamera(id:string){
  const cameras:Record<string,{eye:[number,number,number];target:[number,number,number]}>= {
    'tour-128022':{eye:[300,100,180],target:[10,8,-5]},
    'tour-125913':{eye:[75,65,5],target:[-85,10,20]},
  }
  return cameras[id]
}
