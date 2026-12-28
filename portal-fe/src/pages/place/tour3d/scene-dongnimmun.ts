import * as T from 'three'
import glyphs from './dongnimmun-glyphs.json'
import { SceneGeometry, type MaterialKey } from './scene-geometry'
type Building={ring:number[]}
/** Photographic constraints: AKS E0015980 photos 0,1,3,4. Official envelope
 * archives.seoul.go.kr/contents/dongnimmun2: 11.48 × 14.28m.
 * Depth 5.4m and intermediate heights are photograph estimates, not a survey.
 * No photograph is bundled, redistributed or used as a texture. */
export function dongnimmunFrame(b:Building){
 const xs=b.ring.filter((_,i)=>i%2===0),zs=b.ring.filter((_,i)=>i%2===1)
 // Gate width NE/SW; local +Z faces SE, toward the Yeongeunmun plinths.
 return {x:(Math.min(...xs)+Math.max(...xs))/2,z:(Math.min(...zs)+Math.max(...zs))/2,angle:Math.atan2(.65,.76)}
}
export function addDongnimmun(g:SceneGeometry,b:Building){
 const o=dongnimmunFrame(b),previous=g.frame;g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
 const half=5.45,depth=5.4,r=2.85,spring=7.3,wallTop=11.78
 const materials:MaterialKey[]=['gateGranite','gateGraniteCool','gateGraniteWarm','gateGraniteLight']
 const stone=(i:number)=>materials[((i*17+Math.floor(i/7)*3)%materials.length+materials.length)%materials.length]
 // Joint recesses remain solid masonry; each face receives its own bonded courses.
 for(const side of [-1,1])g.box(side*(half+r)/2,spring/2,0,half-r,spring,depth,'gateMortar')
 const cap=new T.Shape();cap.moveTo(-r,spring)
 for(let i=0;i<=48;i++){const a=Math.PI-Math.PI*i/48;cap.lineTo(r*Math.cos(a),spring+r*Math.sin(a))}
 cap.lineTo(r,wallTop);cap.lineTo(-r,wallTop);cap.closePath()
 const vault=new T.ExtrudeGeometry(cap,{depth,bevelEnabled:false});vault.translate(0,0,-depth/2);g.add(vault,'gateMortar')
 for(const side of [-1,1])g.box(side*(half+r)/2,(spring+wallTop)/2,0,half-r,wallTop-spring,depth,'gateMortar')
 let n=0
 for(let row=0,y=0;y<wallTop;row++){
  const h=row<3?.61:.37,top=Math.min(wallTop,y+h)
  for(let x=-half;x<half;){
   const w=Math.min(half-x,row<3?1.2:(row%2===0&&x===-half?.48:.9)),cx=x+w/2
   const inner=top<=spring?r:top<spring+r?Math.sqrt(Math.max(0,r*r-(y-spring)**2)):0
   // Never cover the arch or its stone voussoirs with a rectangular face block.
   if(Math.abs(cx)-w/2>=inner+.025 || y>spring+r+.03)for(const face of [-1,1])g.box(cx,(y+top)/2,face*(depth/2+.018),w-.019,top-y-.018,.055,stone(n++))
   x+=w
  }
  for(const side of [-1,1])for(let z=-depth/2;z<depth/2;z+=.87)g.box(side*(half+.018),(y+top)/2,Math.min(z+.425,depth/2-.08),.055,top-y-.018,Math.min(.85,depth/2-z),stone(n++))
  // Arch jamb interior courses: visible when walking through the opening.
  if(top<spring)for(const side of [-1,1])for(let z=-depth/2;z<depth/2;z+=.87)g.box(side*(r+.006),(y+top)/2,z+.425,.04,top-y-.018,.85,stone(n++))
  y=top
 }
 // Full-depth radial voussoirs make a smooth tunnel and genuine open intrados.
 for(let i=0;i<25;i++){
  const a=i*Math.PI/25+.003,b=(i+1)*Math.PI/25-.003,outer=r+.58,s=new T.Shape()
  s.moveTo(r*Math.cos(a),spring+r*Math.sin(a));s.absarc(0,spring,r,a,b,false);s.lineTo(outer*Math.cos(b),spring+outer*Math.sin(b));s.absarc(0,spring,outer,b,a,true);s.closePath()
  const wedge=new T.ExtrudeGeometry(s,{depth:depth+.14,bevelEnabled:false,curveSegments:4});wedge.translate(0,0,-depth/2-.07);g.add(wedge,stone(i))
 }
 // A continuous stone path follows the passage, independent of guide face ownership.
 g.box(0,.105,0,5.5,.09,10.8,'paving')
 for(const side of [-1,1])g.box(side*4.15,.045,0,2.65,.09,5.6,'paving')
 for(const face of [-1,1]){
  // Four recessed round pilasters, each sitting on a projecting plinth.
  for(const side of [-1,1]){
   const x=side*(r+.11),z=face*(depth/2+.12)
   g.box(x,1.85,z,.65,.2,.65,'gateGraniteLight');g.box(x,2.05,z,.54,.2,.56,'gateGraniteLight')
   g.cylinder(x,4.2,z,.225,4.1,'gateGraniteLight',16)
   for(const y of [2.23,4.35,6.2])g.cylinder(x,y,z,.265,.11,'gateGraniteCool',16)
   for(let k=0;k<5;k++)g.box(x,6.35+k*.2,z,.55+k*.14,.16,.55+k*.14,'gateGraniteLight')
  }
  // Keystone projects below the crown and upward over the surrounding ring.
  const s=new T.Shape();s.moveTo(-.28,9.92);s.lineTo(.28,9.92);s.lineTo(.4,11.05);s.lineTo(0,11.35);s.lineTo(-.4,11.05);s.closePath();const k=new T.ExtrudeGeometry(s,{depth:.16,bevelEnabled:false});k.translate(0,0,face>0?depth/2+.08:-depth/2-.24);g.add(k,'gateGraniteLight')
  g.box(0,11.4,face*(depth/2+.075),4.3,.65,.17,'gateGraniteLight')
  // Monochrome relief motifs from AKS close-up 4; no invented trigrams.
  for(const x of [-1.66,1.66]){
   const z=face*(depth/2+.175),ring=new T.TorusGeometry(.19,.018,5,24);ring.translate(x,11.46,z);g.add(ring,'gateMortar')
   const points:T.Vector3[]=[]
   for(let i=0;i<=24;i++){const t=i/24;points.push(new T.Vector3(x+.095*Math.sin(t*Math.PI*2),11.46+.18*(1-2*t),z))}
   g.add(new T.TubeGeometry(new T.CatmullRomCurve3(points),24,.017,5,false),'gateMortar')
  }
  for(let i=0;i<5;i++){
   const a=i*Math.PI*2/5,petal=new T.SphereGeometry(1,10,6);petal.scale(.075,.13,.012);petal.rotateZ(-a);petal.translate(Math.sin(a)*.13,10.65+Math.cos(a)*.13,face*(depth/2+.255));g.add(petal,'gateMortar')
  }
  // South Korean / north Hanja; right-to-left as the photographed historic plaques.
  for(const [i,ch] of [...(face>0?'문립독':'門立獨')].entries()){
   const path=new T.ShapePath()
   for(const cmd of glyphs[ch as keyof typeof glyphs]){const [op,a,b,c,d,e,f]=cmd;if(op===0)path.moveTo(a,b);else if(op===1)path.lineTo(a,b);else if(op===2)path.quadraticCurveTo(a,b,c,d);else if(op===3)path.bezierCurveTo(a,b,c,d,e,f);else path.currentPath?.closePath()}
   for(const shape of path.toShapes(false)){const letter=new T.ExtrudeGeometry(shape,{depth:.009,bevelEnabled:false,curveSegments:3});letter.scale(.61,.61,1);if(face<0)letter.rotateY(Math.PI);letter.translate(face*(i-1)*.79,11.16,face*(depth/2+.168));g.add(letter,'gateMortar')}
  }
 }
 // Alternating corner quoins, strong stepped cornice, open balustrade.
 for(let y=.3,i=0;y<11.7;y+=.37,i++)for(const x of [-1,1])for(const z of [-1,1])g.box(x*(half-.3),y,z*(depth/2+.06),i%2?.65:.9,.3,.2,'gateGraniteLight')
 for(const [y,w,h,d] of [[11.89,11.12,.22,5.64],[12.08,11.48,.16,5.92],[12.23,11.3,.14,5.76]] as number[][])g.box(0,y,0,w,h,d,'gateGraniteLight')
 for(const face of [-1,1]){
  g.box(0,13.18,face*2.65,10.5,.16,.25,'gateGraniteLight')
  for(let i=0;i<19;i++){
   const profile=[[.0,.11],[.1,.14],[.18,.14],[.27,.1],[.4,.085],[.53,.13],[.67,.14],[.77,.09],[.83,.105]].map(([y,r])=>new T.Vector2(r,y))
   const baluster=new T.LatheGeometry(profile,10);baluster.translate(-4.5+i*.5,12.3,face*2.65);g.add(baluster,'gateGraniteLight')
  }
 }
 for(const x of [-4.87,4.87])for(const z of [-2.37,2.37]){
  g.box(x,12.86,z,1.1,1.18,1.05,'gateGranite');g.box(x,13.52,z,1.35,.16,1.3,'gateGraniteLight');g.box(x,13.69,z,1.18,.18,1.13,'gateGraniteLight');g.box(x,13.85,z,.98,.14,.95,'gateGraniteLight')
  const ball=new T.SphereGeometry(.21,12,8);ball.translate(x,14.07,z);g.add(ball,'gateGraniteCool')
 }
 g.frame=previous
}
export function addYeongeunmun(g:SceneGeometry,b:Building){
 const xs=b.ring.filter((_,i)=>i%2===0),zs=b.ring.filter((_,i)=>i%2===1),previous=g.frame
 g.frame=new T.Matrix4().makeRotationY(Math.atan2(.65,.76));g.frame.setPosition((Math.min(...xs)+Math.max(...xs))/2,0,(Math.min(...zs)+Math.max(...zs))/2)
 g.box(0,.12,0,1.85,.24,1.85,'gateGraniteCool');g.box(0,.58,0,1.42,.7,1.42,'gateGranite');g.box(0,.97,0,1.5,.12,1.5,'gateGraniteLight')
 const shaft=new T.CylinderGeometry(.57*Math.SQRT2,.64*Math.SQRT2,3.65,4);shaft.rotateY(Math.PI/4);shaft.translate(0,2.84,0);g.add(shaft,'gateGranite')
 for(const side of [-1,1])for(const y of [.38,.68,.9])g.box(0,y,side*.718,1.35,.025,.025,'gateGraniteCool')
 g.frame=previous
}
