import * as T from 'three';
import { SceneGeometry } from './scene-geometry';
type Footprint = { osm?: string; ring: number[] };

function gable(g: SceneGeometry, x: number, z: number, width: number, depth: number, eaves: number, ridge: number) {
  const shape = new T.Shape([new T.Vector2(-width/2,eaves),new T.Vector2(width/2,eaves),new T.Vector2(0,ridge)]);
  const roof = new T.ExtrudeGeometry(shape,{depth,bevelEnabled:false});
  roof.translate(x,0,z-depth/2);g.add(roof,'tile');
}
/** A pointed window inset with a pale stone surround. All details are geometry;
 * dimensions below the published envelope are estimates from inspected AKS photo. */
function lancet(g: SceneGeometry, x: number, y: number, z: number, w: number, h: number, angle=0) {
  const shape = (width:number,height:number) => new T.Shape([
    new T.Vector2(-width/2,0),new T.Vector2(width/2,0),new T.Vector2(width/2,height*.72),
    new T.Vector2(width*.3,height*.88),new T.Vector2(0,height),new T.Vector2(-width*.3,height*.88),new T.Vector2(-width/2,height*.72),
  ]);
  const matrix = new T.Matrix4().makeRotationY(angle);matrix.setPosition(x,y,z);
  for(const [width,height,depth,material] of [[w+.38,h+.25,.12,'stone'],[w,h,.18,'towerGlass']] as const){
    const geo=new T.ExtrudeGeometry(shape(width,height),{depth,bevelEnabled:false});g.add(geo,material,matrix);
  }
  const bar=new T.BoxGeometry(.10,h*.73,.24);bar.translate(0,h*.365,.05);g.add(bar,'stone',matrix);
}
/** Myeongdong Cathedral: AKS Article E0018240, inspected 19-aks3.jpg.
 * Published nave 23m / tower 47m; plan alignment from way/210335697.
 * Red brick, cruciform nave, stepped aisles, front single steeple and pinnacles.
 * Concealed surfaces and intermediate subdivisions are estimated, no photo textures. */
export function addMappedStructure(g: SceneGeometry,b:Footprint) {
  if(b.osm==='way/643248046'){greenhouse(g,b);return true;}
  if(b.osm==='way/860922356'){jeongnim(g,b);return true;}
  if(b.osm!=='way/210335697')return false;
  const previous=g.frame;
  // Mapped northwest entrance and southeast apse; do not use polygon centroid
  // for the front tower or the longest transept edge for the nave direction.
  g.frame=new T.Matrix4().makeRotationY(Math.PI/6);g.frame.setPosition(199,0,-150);
  g.box(0,.35,26,29,.7,66,'stone');
  g.box(0,9,27,11,18,54,'timber');gable(g,0,27,12,55,18,23);
  for(const side of [-1,1]){
    g.box(side*8.2,5.3,26,5.4,10.6,50,'timber');
    // Sloped aisle roofs, rising to the clerestory.
    const shape=new T.Shape([new T.Vector2(side*5.5,13),new T.Vector2(side*11.2,10.4),new T.Vector2(side*5.5,10.4)]);
    const roof=new T.ExtrudeGeometry(shape,{depth:51,bevelEnabled:false});roof.translate(0,0,.5);g.add(roof,'tile');
    for(let z=8;z<49;z+=7){
      lancet(g,side*11,2,z,1.7,6.5,side*Math.PI/2);
      lancet(g,side*5.55,12,z,1.7,5,side*Math.PI/2);
      g.box(side*11.3,5,z+2.6,.65,10,1,'stone');
    }
  }
  // Tall transept projects beyond the aisles, with its own gables.
  g.box(0,9,39,29,18,11,'timber');
  const saved=g.frame;g.frame=saved.clone().multiply(new T.Matrix4().makeRotationY(Math.PI/2));gable(g,-39,0,12,30,18,23);g.frame=saved;
  for(const side of [-1,1])lancet(g,side*14.55,3,39,3.7,12,side*Math.PI/2);
  const apse = new T.CylinderGeometry(5.5,5.5,17.8,8,1,false,0,Math.PI*2);apse.translate(0,9,53);g.add(apse,'timber');
  const apseRoof=new T.ConeGeometry(6.2,4.6,8);apseRoof.translate(0,20.1,53);g.add(apseRoof,'tile');
  // Front belfry, pale vertical corner quoins and the single tapered spire.
  g.box(0,15.5,0,8.8,31,8.8,'timber');
  for(const x of [-4.2,4.2])for(const z of [-4.2,4.2])g.box(x,15.5,z,.5,31,.5,'stone');
  for(const y of [1,13,21,30.7])g.box(0,y,0,9.2,.35,9.2,'stone');
  // Clock is a pale ring and simple hands, not invented lettering.
  const clock=new T.TorusGeometry(1,.15,6,24);clock.translate(0,18,-4.63);g.add(clock,'stone');
  g.box(0,18.35,-4.67,.10,.8,.09,'stone');g.box(.3,18,-4.67,.7,.10,.09,'stone');
  lancet(g,0,.8,-4.55,3.4,5.8,Math.PI);lancet(g,0,7,-4.55,2.7,7.4,Math.PI);
  for(const side of [-1,1]){
    for(const x of [-1.5,1.5])lancet(g,x,23,side*4.5,1.7,6.5,side<0?Math.PI:0);
    for(const z of [-1.5,1.5])lancet(g,side*4.5,23,z,1.7,6.5,side*Math.PI/2);
  }
  const spire=new T.ConeGeometry(5.1,14.8,4);spire.rotateY(Math.PI/4);spire.translate(0,38.5,0);g.add(spire,'tile');
  for(const x of [-4.1,4.1])for(const z of [-4.1,4.1]){
    g.cylinder(x,32,z,.58,3,'stone',8);
    const pinnacle=new T.ConeGeometry(.85,5.2,4);pinnacle.rotateY(Math.PI/4);pinnacle.translate(x,36.1,z);g.add(pinnacle,'tile');
  }
  g.box(0,46.1,0,.13,1.8,.13,'gold');g.box(0,46.4,0,.8,.12,.13,'gold');
  g.frame=previous;return true;
}

function centre(b:Footprint){
 const xs=b.ring.filter((_,i)=>i%2===0),zs=b.ring.filter((_,i)=>i%2===1);
 return {x:(Math.min(...xs)+Math.max(...xs))/2,z:(Math.min(...zs)+Math.max(...zs))/2};
}
function beam(g:SceneGeometry,a:T.Vector3,b:T.Vector3,r:number){
 const axis=b.clone().sub(a),m=new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.clone().normalize()),new T.Vector3(1,1,1));
 g.add(new T.CylinderGeometry(r,r,axis.length(),5),'stone',m);
}
/** KTO 32-1 exterior inspected: sweeping white posts, triangular glazed wall.
 * THE_SYSTEMLAB work/seoul-botanic-park: 100m concave dish, not a dome.
 * Seoul Botanic Park official English Guide 2024: maximum height 25m.
 * Intermediate truss arrangement is a visual estimate, not structural drawings. */
function greenhouse(g:SceneGeometry,b:Footprint){
 const previous=g.frame,c=centre(b);g.frame=new T.Matrix4().makeTranslation(c.x,0,c.z);
 const segments=48,rows=5,R=50,roof=(r:number)=>14+7*(r/R)**2;
 const point=(r:number,a:number,y:number)=>new T.Vector3(Math.cos(a)*r,y,Math.sin(a)*r);
 // The roof sags into a central well; it never becomes a convex dome.
 const verts:number[]=[];
 for(let row=0;row<8;row++)for(let i=0;i<segments;i++){
  const a=i*Math.PI*2/segments,b=(i+1)*Math.PI*2/segments,r=row*R/8,s=(row+1)*R/8;
  const q=[point(r,a,roof(r)),point(s,a,roof(s)),point(s,b,roof(s)),point(r,b,roof(r))];
  for(const k of [0,2,1,0,3,2])verts.push(...q[k].toArray());
  if(row>0)beam(g,q[0],q[3],.11);
  if(i%2===0)beam(g,q[0],q[1],.12);
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(verts,3));geo.computeVertexNormals();g.add(geo,'towerGlass');
 for(let row=0;row<rows;row++)for(let i=0;i<segments;i++){
  const a=i*2*Math.PI/segments,b=(i+1)*2*Math.PI/segments;
  const y=row*21/rows,h=(row+1)*21/rows;
  const q=[point(R,a,y),point(R,b,y),point(R,b,h),point(R,a,h)];
  const glass=new T.BufferGeometry();glass.setAttribute('position',new T.Float32BufferAttribute([0,2,1,0,3,2].flatMap(k=>q[k].toArray()),3));glass.computeVertexNormals();g.add(glass,'towerGlass');
  beam(g,q[0],q[2],.10);beam(g,q[1],q[3],.10);beam(g,q[2],q[3],.12);
 }
 // Broad scalloped arches connect neighbouring perimeter supports.
 for(let i=0;i<10;i++){
  const a=i*2*Math.PI/10,b=(i+1)*2*Math.PI/10,d=b-a;
  const points=[point(52,a,0),point(55,a+.025,11),point(55,a+d*.20,22),point(54,a+d*.5,25),point(55,b-d*.20,22),point(55,b-.025,11),point(52,b,0)];
  g.add(new T.TubeGeometry(new T.CatmullRomCurve3(points),28,.95,6,false),'stone');
 }
 g.frame=previous;
}
/** KHS digital ctptNo=1113400090000 / AKS E0024447: height 8.33m.
 * Five stone roofs, shallow one-stage base, tapering first-storey corner piers.
 * KTO 90-0 inspected; no painted tiles, spire, or invented inscription. */
function jeongnim(g:SceneGeometry,b:Footprint){
 const previous=g.frame,c=centre(b);g.frame=new T.Matrix4().makeTranslation(c.x,0,c.z);
 g.box(0,.13,0,5.2,.26,5.2,'stone');g.box(0,.48,0,4.65,.44,4.65,'gateGranite');g.box(0,.83,0,5,.26,5,'stone');
 const tiers=[{y:.96,h:2.05,w:2.85,roof:4.8},{y:3.5,h:.74,w:2.2,roof:4.1},{y:4.73,h:.62,w:1.83,roof:3.55},{y:5.84,h:.53,w:1.5,roof:3},{y:6.86,h:.45,w:1.24,roof:2.45}];
 for(const t of tiers){
  g.box(0,t.y+t.h/2,0,t.w,t.h,t.w,'gateGranite');
  for(const x of [-1,1])for(const z of [-1,1]){
   const column=new T.CylinderGeometry(.19,.26,t.h,4);column.rotateY(Math.PI/4);column.translate(x*(t.w/2-.08),t.y+t.h/2,z*(t.w/2-.08));g.add(column,'gateGraniteCool');
  }
  const y=t.y+t.h;g.box(0,y+.09,0,t.w+.3,.18,t.w+.3,'stone');g.box(0,y+.25,0,t.w+.6,.14,t.w+.6,'gateGranite');
  const w=t.roof,vertices:number[]=[],rings=[{w,y:y+.31},{w:w*.97,y:y+.45},{w:w*.57,y:y+.57}];
  for(let k=0;k<2;k++)for(let side=0;side<8;side++){
   // Eight-point eave rings retain dipped edge middles and lifted corners.
   const ring=(r:{w:number;y:number},outer:boolean)=>{
    const v=r.w/2,low=r.y,high=r.y+(outer ? .16 : 0);
    return [[-v,high,-v],[0,low,-v],[v,high,-v],[v,low,0],[v,high,v],[0,low,v],[-v,high,v],[-v,low,0]];
   };
   const a=ring(rings[k],k===0),b=ring(rings[k+1],false),n=(side+1)%8,q=[a[side],a[n],b[n],b[side]];
   for(const j of [0,2,1,0,3,2])vertices.push(...q[j]);
  }
  const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(vertices,3));roof.computeVertexNormals();g.add(roof,'stone');
  g.box(0,y+.56,0,w*.57,.06,w*.57,'gateGranite');
 }
 g.box(0,8.02,0,.9,.28,.9,'stone');g.box(0,8.245,0,1.05,.17,1.05,'stone');g.frame=previous;
}
