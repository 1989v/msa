import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
type Building={osm?:string;ring:number[];holes?:number[][]}
const ids=new Set(['way/196064790','way/196064796','way/196064800','way/196064787','way/196064788','way/196064794','way/607879740','way/777882486'])
/** Present-day museum. Exact OSM placement and outlines in both overlapping tours.
 * KTO photos 36-0/36-1 inspected: brick, barred paired window tiers, grey gables,
 * ridge ventilation monitors and raised end parapets. Reference only, no textures.
 * https://tong.visitkorea.or.kr/cms/resource/56/3509056_image2_1.jpg
 * https://tong.visitkorea.or.kr/cms/resource/57/3509057_image2_1.jpg
 * KTO Type3 photographs viewed as references only; no image redistribution.
 * https://sdm.go.kr/en/eng/03_cultural/cultural_02_02.jsp
 * Heights, concealed faces and window spacing estimated; not a measured reconstruction.
 */
export function addModernPrison(g:SceneGeometry,b:Building){
 if(!b.osm||!ids.has(b.osm))return false
 const execution=b.osm==='way/607879740',central=b.osm==='way/196064787'||b.osm==='way/196064790',height=execution?3.4:7.8
 let angle=0,longest=0
 for(let i=2;i<b.ring.length;i+=2){const dx=b.ring[i]-b.ring[i-2],dz=b.ring[i+1]-b.ring[i-1],l=dx*dx+dz*dz;if(l>longest){longest=l;angle=Math.atan2(-dz,dx)}}
 const c=Math.cos(angle),s=Math.sin(angle),xs:number[]=[],zs:number[]=[]
 for(let i=0;i<b.ring.length;i+=2){xs.push(c*b.ring[i]-s*b.ring[i+1]);zs.push(s*b.ring[i]+c*b.ring[i+1])}
 const cx=(Math.min(...xs)+Math.max(...xs))/2,cz=(Math.min(...zs)+Math.max(...zs))/2,w=Math.max(...xs)-Math.min(...xs),d=Math.max(...zs)-Math.min(...zs)
 g.polygon(b.ring,height,execution?'bark':'timber',0,b.holes)
 const previous=g.frame;g.frame=new T.Matrix4().makeRotationY(angle);g.frame.setPosition(c*cx+s*cz,0,-s*cx+c*cz)
 const profile=new T.Shape([new T.Vector2(-d/2-.2,height),new T.Vector2(0,height+1.8),new T.Vector2(d/2+.2,height)])
 const roof=new T.ExtrudeGeometry(profile,{depth:w+.4,bevelEnabled:false});roof.rotateY(Math.PI/2);roof.translate(-w/2-.2,0,0);g.add(roof,'tile')
 if(!execution){
  for(const side of [-1,1]){
   const end=new T.ExtrudeGeometry(profile,{depth:.23,bevelEnabled:false});end.rotateY(Math.PI/2);end.translate(side*w/2-.115,.35,0);g.add(end,'timber')
   g.box(side*(w/2+.03),1.4,0,.18,2.8,1.7,'towerMetal')
   for(const y of [.45,height-.18])g.box(0,y,side*(d/2+.015),w,.13,.08,'stone')
   const count=Math.max(3,Math.round(w/2.6)),pitch=(w-2)/count
   for(let i=0;i<count;i++)for(const y of [2.1,5.7]){
    const x=-w/2+1+pitch*(i+.5),z=side*(d/2+.025)
    g.box(x,y,z,.98,1.45,.09,'towerMetal');g.box(x,y,z+side*.055,.79,1.28,.06,'towerGlass')
    for(const offset of [-.25,0,.25])g.box(x+offset,y,z+side*.1,.035,1.28,.04,'towerMetal')
    g.box(x,y-.77,z,1.12,.12,.19,'stone')
   }
  }
  if(!central)for(let x=-w/2+5;x<w/2-2;x+=11){
   g.box(x,height+1.75,0,3.6,.7,1.5,'tileEdge')
   for(let i=-1;i<=1;i++)for(const side of [-1,1])g.box(x+i*.9,height+1.8,side*.76,.65,.35,.04,'towerGlass')
   g.box(x,height+2.16,0,4,.14,1.9,'tile')
  }
 }else for(const side of [-1,1])for(let x=-w/2+.25;x<w/2;x+=.65)g.box(x,height/2,side*(d/2+.035),.09,height,.08,'timber')
 g.frame=previous;return true
}
