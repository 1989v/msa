import { addRegionalModern } from './scene-modern-regions'
import { addModernSight } from './scene-modern'
import { addModernPrison } from './scene-modern-prison'
import { addMappedStructure } from './scene-structures'
import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
import { addDongnimmun, addYeongeunmun } from './scene-dongnimmun'
type Building={osm?:string;ring:number[];holes?:number[][]}
/** Official 62×37×24m envelope; front and underside photographs inspected:
 * https://www.ksponco.or.kr/olympicpark/img/sub/s1_07_view1_pic01.jpg
 * https://www.ksponco.or.kr/olympicpark/img/sub/s1_07_view1_pic02.jpg
 * Pier dimensions/curvature inferred from photographs. No image textures. */
export function peaceGateFrame(b:Building){
 const r=b.holes?.[0]??b.ring;let longest=0,angle=0
 // The long edge of the central opening crosses DEPTH, perpendicular to wings.
 for(let i=2;i<r.length;i+=2){const dx=r[i]-r[i-2],dz=r[i+1]-r[i-1],l=dx*dx+dz*dz;if(l>longest){longest=l;angle=Math.atan2(-dz,dx)+Math.PI/2}}
 const c=Math.cos(angle),s=Math.sin(angle),xs:number[]=[],zs:number[]=[]
 for(let i=0;i<b.ring.length;i+=2){xs.push(c*b.ring[i]-s*b.ring[i+1]);zs.push(s*b.ring[i]+c*b.ring[i+1])}
 const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
 return {x:c*x+s*z,z:-s*x+c*z,angle}
}
export function addMappedSight(g:SceneGeometry,b:Building){
 if(addModernPrison(g,b))return true
 if(addModernSight(g,b))return true
 if(addRegionalModern(g,b))return true
 if(addMappedStructure(g,b))return true
 // Duplicate OSM roof overlaps the mapped heritage relation in both crops.
 if(b.osm==='way/777660094')return true
 if(b.osm==='relation/10776430'){addDongnimmun(g,b);return true}
 if(b.osm==='relation/14390958'){addYeongeunmun(g,b);return true}
 if(b.osm==='way/754311138'){watergate(g,b);return true}
 if(b.osm!=='relation/16563734')return false
 const o=peaceGateFrame(b),previous=g.frame;g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
 const half=18.5,shape=new T.Shape();shape.moveTo(-half,0);shape.lineTo(half,0)
 for(let i=24;i>=0;i--){const z=-half+37*i/24;shape.lineTo(z,14+9.3*(z/half)**2)}shape.closePath()
 for(const side of [-1,1]){
  const pier=new T.ExtrudeGeometry(shape,{depth:3.2,bevelEnabled:false});pier.rotateY(-Math.PI/2);pier.translate(side*6.5+1.6,0,0);g.add(pier,'plaster')
  for(let y=.45;y<23;y+=.8){const end=half*Math.sqrt(Math.max(0,(y-14)/9.3));for(const zs of [-1,1]){if(y<=14&&zs===1)continue;for(const face of [-1,1])g.box(side*6.5+face*1.62,y,y<=14?0:zs*(half+end)/2,.04,.17,y<=14?37:half-end,'stone')}}
  for(const zside of [-1,1])for(let y=.45;y<23;y+=.8)g.box(side*6.5,y,zside*18.52,3.2,.17,.04,'stone')
  const vertices:number[]=[],indices:number[]=[]
  for(let i=0;i<=24;i++){const z=-half+37*i/24,t=z/half,y=14+9.3*t*t;for(const lift of [0,.7])for(const x of [4.9,19+12*t*t])vertices.push(side*x,y+lift,z)}
  for(let i=0;i<24;i++){const a=i*4,b=a+4;for(const q of [[a,a+1,b+1,b],[a+2,b+2,b+3,a+3],[a+1,a+3,b+3,b+1],[a,b,a+2,b+2]])for(const k of side<0?[0,2,1,0,3,2]:[0,1,2,0,2,3])indices.push(q[k])}
  for(const [inner,outer,material] of [[8,12,'timber'],[12.1,15,'blue']] as const){
   const strip:number[]=[];for(let i=0;i<24;i++){const a=-half+37*i/24,b=-half+37*(i+1)/24,ya=14+9.3*(a/half)**2-.025,yb=14+9.3*(b/half)**2-.025;const q=[[side*inner,ya,a],[side*outer,ya,a],[side*outer,yb,b],[side*inner,yb,b]];for(const k of side>0?[0,1,2,0,2,3]:[0,2,1,0,3,2])strip.push(...q[k])}const accent=new T.BufferGeometry();accent.setAttribute('position',new T.Float32BufferAttribute(strip,3));accent.computeVertexNormals();g.add(accent,material)
  }
  for(const a of [0,96])indices.push(a,a+2,a+3,a,a+3,a+1)
  const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(vertices,3));roof.setIndex(indices);roof.computeVertexNormals();g.add(roof,'plaster')
 }
 g.box(0,16,0,10,2,8.5,'plaster');g.frame=previous;return true
}

/** Seven roof stones; museum official width 3.34m and height 7.52m.
 * https://www.museum.go.kr/MUSEUM/contents/M0201110000.do?outdoorId=873&schM=view
 * Official front-oblique photo inspected; unmeasured intermediate sections estimated.
 */
export function addNamgyewon(g:SceneGeometry,x:number,z:number){
 const previous=g.frame;g.frame=new T.Matrix4().makeTranslation(x,0,z)
 g.box(0,.125,0,3.34,.25,3.34,'stone');g.box(0,.42,0,2.85,.34,2.85,'stone')
 g.box(0,1.02,0,2.27,.86,2.27,'stone');g.box(0,1.62,0,3.34,.34,3.34,'stone')
 g.box(0,2.32,0,1.74,1.06,1.74,'stone')
 for(let level=0;level<7;level++){
  const y=2.85+level*.65,w=3-level*.235,body=1.45-level*.125
  // Heavy square eaves project beyond each body and taper toward the next.
  const roof=new T.CylinderGeometry((w-.48)/Math.SQRT2,w/Math.SQRT2,.23,4);roof.rotateY(Math.PI/4);roof.translate(0,y+.115,0);g.add(roof,'stone')
  g.box(0,y+.055,0,w,.11,w,'stone')
  if(level<6)g.box(0,y+.44,0,body,.42,body,'stone')
 }
 g.box(0,7.18,0,.72,.4,.72,'stone');g.box(0,7.45,0,.84,.14,.84,'stone');g.frame=previous
}

/** Two real arch voids. Horizontal envelope follows OSM, vertical sections are
 * estimates from Seoul's ground photograph, not a surveyed reconstruction:
 * https://mediahub.seoul.go.kr/archives/1504045 (IMG_6839e.jpg).
 */
function watergate(g:SceneGeometry,b:Building){
 // Long mapped wall axis; unlike Peace Gate this footprint has no central hole.
 let longest=0,angle=0
 for(let i=2;i<b.ring.length;i+=2){const dx=b.ring[i]-b.ring[i-2],dz=b.ring[i+1]-b.ring[i-1],l=dx*dx+dz*dz;if(l>longest){longest=l;angle=Math.atan2(-dz,dx)}}
 const c=Math.cos(angle),s=Math.sin(angle),xs:number[]=[],zs:number[]=[]
 for(let i=0;i<b.ring.length;i+=2){xs.push(c*b.ring[i]-s*b.ring[i+1]);zs.push(s*b.ring[i]+c*b.ring[i+1])}
 const cx=(Math.min(...xs)+Math.max(...xs))/2,cz=(Math.min(...zs)+Math.max(...zs))/2,w=Math.max(...xs)-Math.min(...xs),d=Math.min(8,Math.max(...zs)-Math.min(...zs)),previous=g.frame
 g.frame=new T.Matrix4().makeRotationY(angle);g.frame.setPosition(c*cx+s*cz,0,-s*cx+c*cz)
 const radius=1.35,spring=.8,centres=[-2.3,2.3],height=3.9
 const intervals=[[-w/2,centres[0]-radius],[centres[0]+radius,centres[1]-radius],[centres[1]+radius,w/2]]
 for(const [left,right] of intervals)g.box((left+right)/2,height/2,0,right-left,height,d,'stone')
 for(const x of centres){
  const shape=new T.Shape();shape.moveTo(-radius,spring)
  for(let i=0;i<=18;i++){const a=Math.PI-Math.PI*i/18;shape.lineTo(Math.cos(a)*radius,spring+Math.sin(a)*radius)}
  shape.lineTo(radius,height);shape.lineTo(-radius,height);shape.closePath()
  const arch=new T.ExtrudeGeometry(shape,{depth:d,bevelEnabled:false});arch.translate(x,0,-d/2);g.add(arch,'stone')
  // Voussoirs are physical wedges surrounding each arch, leaving the void open.
  for(let i=0;i<11;i++){
   const a=Math.PI*i/11,b=Math.PI*(i+1)/11,outer=radius+.34,ring=new T.Shape()
   ring.moveTo(x+Math.cos(a)*radius,spring+Math.sin(a)*radius);ring.lineTo(x+Math.cos(b)*radius,spring+Math.sin(b)*radius);ring.lineTo(x+Math.cos(b)*outer,spring+Math.sin(b)*outer);ring.lineTo(x+Math.cos(a)*outer,spring+Math.sin(a)*outer);ring.closePath()
   for(const side of [-1,1]){const wedge=new T.ExtrudeGeometry(ring,{depth:.05,bevelEnabled:false});wedge.translate(0,0,side*d/2-.025);g.add(wedge,'plaster')}
  }
 }
 g.box(0,height+.045,0,w,.09,d,'stone');g.frame=previous
}
