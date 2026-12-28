import * as T from 'three'
import {addRegionalHeritage} from './scene-heritage-regions'
import {addTraditionalArchitecture} from './scene-heritage-halls'
import { SceneGeometry, palaceRoof } from './scene-geometry'

type Footprint={ring:number[];osm?:string;name?:string;kind?:string}
export const SUNGNYEMUN='relation/10647050'
const replacedSungnyemunParts=new Set(['relation/10647048','relation/10647049','way/767663127','way/767663128'])
export function supersededHeritagePart(b:Footprint,buildings:Footprint[]) {
  return replacedSungnyemunParts.has(b.osm??'')&&buildings.some(a=>a.osm===SUNGNYEMUN)
}
/** Local X follows the measured footprint facade; local +Z is the southwest face. */
export function cityGateFrame(ring:number[]) {
  let angle=0,longest=0
  for(let i=2;i<ring.length;i+=2){const dx=ring[i]-ring[i-2],dz=ring[i+1]-ring[i-1],l=dx*dx+dz*dz;if(l>longest){longest=l;angle=Math.atan2(-dz,dx)}}
  if(Math.abs(angle)>Math.PI/2)angle+=angle>0?-Math.PI:Math.PI
  const c=Math.cos(angle),s=Math.sin(angle),xs:number[]=[],zs:number[]=[]
  for(let i=0;i<ring.length;i+=2){xs.push(c*ring[i]-s*ring[i+1]);zs.push(s*ring[i]+c*ring[i+1])}
  const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
  return {x:c*x+s*z,z:-s*x+c*z,angle,w:Math.max(...xs)-Math.min(...xs),d:Math.max(...zs)-Math.min(...zs)}
}
function face(g:SceneGeometry,points:number[][],depth:number,material:'stone'|'gateGranite'|'gateGraniteWarm'|'gateGraniteCool') {
  const shape=new T.Shape(points.map(p=>new T.Vector2(p[0],p[1])))
  const geometry=new T.ExtrudeGeometry(shape,{depth,bevelEnabled:false,steps:1})
  geometry.translate(0,0,-depth/2);g.add(geometry,material)
}
/** The opening is real geometry throughout the full plinth depth, including the vault. */
function masonryGate(g:SceneGeometry,w:number,d:number,h:number) {
  const radius=2.45,spring=2.45,crown=spring+radius
  const opening=(y:number)=>y<=spring?radius:y<crown?Math.sqrt(radius*radius-(y-spring)**2):0
  for(let row=0;row<11;row++){
    const lo=h*row/11,hi=h*(row+1)/11,depth=d-1.5*lo/h,width=w-2*lo/h
    for(const side of [-1,1]){
      const edge=width/2,steps=8,inner:number[][]=[]
      for(let j=0;j<=steps;j++){const y=lo+(hi-lo)*j/steps;inner.push([side*opening(y),y])}
      face(g,[[side*edge,lo],[side*edge,hi],...inner.reverse()],depth,'stone')
      // Face joints are physical courses, with deterministic granite variation.
      const gap=opening(lo)+.05
      for(let x=gap;x<edge-.08;x+=1.55){const span=Math.min(1.5,edge-x);if(span<.08)continue
        for(const front of [-1,1])g.box(side*(x+span/2),(lo+hi)/2,front*(depth/2+.1),span,hi-lo-.045,.12,(row+Math.floor(x))%3===0?'gateGraniteWarm':'gateGraniteCool')
      }
    }
  }
  // Radial voussoirs reveal the curved intrados rather than a rectangular hole.
  for(let i=0;i<19;i++){
    const a=Math.PI*i/19+.009,b=Math.PI*(i+1)/19-.009,points:number[][]=[]
    for(const [r,angles] of [[radius,[a,b]],[radius+.65,[b,a]]] as const)for(const theta of angles)points.push([Math.cos(theta)*r,spring+Math.sin(theta)*r])
    face(g,points,d-.7,'gateGranite')
  }
  for(const side of [-1,1])g.box(side*(radius+.3),spring/2,0,.6,spring,d-.2,'gateGranite')
  g.box(0,h+.14,0,w-1.5,.28,d-1,'stone')
}
function gateStorey(g:SceneGeometry,w:number,d:number,base:number,height:number){
  g.box(0,base+height*.48,0,w-.4,height*.9,d-.4,'green')
  for(let ix=0;ix<=5;ix++)for(let iz=0;iz<=2;iz++){
    if(ix>0&&ix<5&&iz===1)continue
    const x=-w/2+w*ix/5,z=-d/2+d*iz/2
    g.cylinder(x,base+height/2,z,.22,height,'timber',10)
    g.cylinder(x,base+.13,z,.33,.26,'stone',8)
  }
  for(const side of [-1,1]){
    g.box(0,base+height-.35,side*d/2,w,.32,.28,'green')
    g.box(0,base+height-.65,side*d/2,w,.12,.32,'gold')
    for(let i=0;i<11;i++){
      const x=-w/2+w*i/10
      for(let j=0;j<3;j++)g.box(x,base+height-.2+j*.19,side*(d/2+j*.22),.8+j*.23,.13,.65,'green')
    }
    for(let i=0;i<5;i++){
      const x=-w/2+w*(i+.5)/5
      g.box(x,base+height*.44,side*(d/2+.03),w/5*.82,height*.59,.12,'timber')
      for(let j=0;j<7;j++)g.box(x+(j-3)*w/5*.11,base+height*.44,side*(d/2+.11),.045,height*.56,.04,'green')
    }
  }
}
/** KHS E108010000: five front bays, two side bays, two-storey hip roof and hongye.
 * OSM relation 10647050 fixes plan/orientation. Heights and concealed framing are
 * estimates. KTO 2612539/2612540 (Type3, inspected only) constrain silhouette;
 * no source images or textures are redistributed. Camera positions/time unknown.
 */
export function addHeritageGate(g:SceneGeometry,b:Footprint){
  // KHS/KOGL1 Commons Yeongchumun rear photograph, inspected 2026-12-28.
  // Date unknown: single hip roof on pale vaulted platform.
  if(b.osm==='way/458955696'){
   const o=cityGateFrame(b.ring);if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
   g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
   masonryGate(g,o.w+6,o.d+3,7);gateStorey(g,o.w*.92,o.d*.86,7.3,3.4);palaceRoof(g,0,0,o.w+3.5,o.d+3,10.7,2.3)
   gateStorey(g,o.w*.79,o.d*.7,11.9,2.6);palaceRoof(g,0,0,o.w*.79+4,o.d*.7+4,14.5,3);g.frame=undefined;return true
  }
  if(b.osm==='relation/18542359'){
   const o=cityGateFrame(b.ring);if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
   g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
   masonryGate(g,o.w+4,o.d+2,6);gateStorey(g,o.w*.9,o.d*.8,6.2,2.8);palaceRoof(g,0,0,o.w+3,o.d+2.5,9,2.8);g.frame=undefined;return true
  }
  if(addHwaseong(g,b))return true
  if(b.osm==='relation/15611203'){addJanganmun(g,b);return true}
  if(b.osm==='way/320783808'){addHeunginjimun(g,b);return true}
  if(b.osm!==SUNGNYEMUN)return false
  const o=cityGateFrame(b.ring)
  g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
  masonryGate(g,33,17,7)
  // Restored wall wings seen in KTO contemporary oblique photo; lengths estimated.
  for(const side of [-1,1]){
    face(g,[[side*16,0],[side*29,0],[side*29,3],[side*16,7]],3,'stone')
    for(let i=0;i<9;i++){
      const x=16+(i+.5)*13/9,y=7-(x-16)*4/13
      g.box(side*x,y+.42,0,1.38,.84,3.15,'stone')
      if(i%2===0)g.box(side*x,y+1,0,1.1,.35,3.15,'stone')
    }
  }
  gateStorey(g,24.5,10.5,7.3,3.5)
  palaceRoof(g,0,0,29,15,10.8,2.6)
  gateStorey(g,21.5,8.8,12.1,2.7)
  palaceRoof(g,0,0,26,13.2,14.8,3.5)
  // The vertically hung plaque is a narrow board, not invented letterforms.
  g.box(0,13.65,4.6,.7,1.65,.16,'tile')
  g.frame=undefined
  return true
}

/** AKS E0028089 front/side photos: curved ongseong and two-tier gate tower.
 * Wall footprint is mapped; platform and pavilion heights are estimates. */
function addHeunginjimun(g:SceneGeometry,b:Footprint){
  // Extract only the mapped curved C-wall; the straight west strip is replaced
  // by a vaulted platform so the opening is never blocked by an extrusion.
  g.polygon(b.ring.slice(20,96),4.3,'stone')
  for(let i=52;i<94;i+=2){
    const ax=b.ring[i],az=b.ring[i+1],bx=b.ring[i+2],bz=b.ring[i+3],length=Math.hypot(bx-ax,bz-az)
    const angle=Math.atan2(-(bz-az),bx-ax)
    g.box((ax+bx)/2,4.85,(az+bz)/2,length,1.1,.8,'stone',angle)
    const count=Math.max(1,Math.ceil(length/2))
    for(let j=0;j<count;j++)g.box(ax+(bx-ax)*(j+.5)/count,5.6,az+(bz-az)*(j+.5)/count,length/count*.65,.4,.9,'stone',angle)
  }
  const x=b.ring[0]-3.5,z=b.ring[1]+26.3,angle=-Math.atan2(51.01,8.48)
  g.frame=new T.Matrix4().makeRotationY(angle);g.frame.setPosition(x,0,z)
  masonryGate(g,40,12,7.5)
  gateStorey(g,26,9.5,7.8,3.7);palaceRoof(g,0,0,31,14,11.5,2.7)
  gateStorey(g,23.5,8.5,12.8,2.8);palaceRoof(g,0,0,29,13,15.6,3.8)
  g.frame=undefined
}

/** Exact mapped objects only. KTO refs: Jogyesa 42-0 (painted single-tier hall),
 * Beopjusa 86-1 (five-tier Palsangjeon), Haeinsa 102-1 (unpainted archive wings).
 * Sources: KTO 3533404, 4077370, 4092519 (Type1), inspected 2026-12-28.
 * Visible envelope proportions constrain these estimates; no unseen interiors. */
const archiveIds=new Set(['way/1512014366','way/1512014367','way/1512014368','way/1512014369'])
export function addIndividualHeritage(g:SceneGeometry,b:Footprint){
  if(addRegionalHeritage(g,b,cityGateFrame(b.ring)))return true
  const pagoda=b.osm==='way/786450290',jogye=b.osm==='way/432721256',archive=archiveIds.has(b.osm??'')
  if(!pagoda&&!jogye&&!archive)return addTraditionalArchitecture(g,b,cityGateFrame(b.ring))
  const o=cityGateFrame(b.ring)
  // Select the long side even where the OSM polyline subdivides that side.
  if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
  g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
  const w=o.w*.94,d=o.d*.92
  g.box(0,.4,0,w+1,.8,d+1,'stone')
  if(pagoda){
    for(let tier=0;tier<5;tier++){
      const scale=1-tier*.13,base=.8+tier*4.1
      gateStorey(g,w*scale,d*scale,base,3.3)
      palaceRoof(g,0,0,w*scale+2.2,d*scale+2.2,base+3.3,tier===4?3.3:1.7)
    }
    g.cylinder(0,25.5,0,.12,4,'tileEdge',8)
    for(let i=0;i<6;i++)g.cylinder(0,24+i*.5,0,.48-i*.055,.15,'tileEdge',8)
  }else if(jogye){
    const h=7.4
    gateStorey(g,w,d,.8,h);palaceRoof(g,0,0,w+4,d+4,h+.8,4)
    for(let i=0;i<6;i++)g.box(0,.12+i*.8/6,d/2+1.7-i*.3,5,.8/6,.4,'stone')
  }else{
    // Archive galleries have two rows of ventilation openings and restrained
    // unpainted timber, not the decorated palace facade used for worship halls.
    g.box(0,2.65,0,w,3.7,d,'plaster')
    const bays=Math.max(3,Math.round(w/2.8))
    for(const side of [-1,1])for(let i=0;i<=bays;i++){
      const x=-w/2+w*i/bays
      g.box(x,2.7,side*(d/2+.03),.18,3.8,.18,'bark')
      if(i===bays)continue
      for(const y of [1.5,3.6]){
        g.box(x+w/bays/2,y,side*(d/2+.06),w/bays*.65,.65,.12,'bark')
        for(let j=0;j<5;j++)g.box(x+w/bays*(.25+j*.12),y,side*(d/2+.14),.055,.64,.04,'plaster')
      }
    }
    // Simple gabled roof; no invented hips or palace corner brackets.
    const vertices:number[]=[]
    for(const side of [-1,1])for(const p of [[-w/2-1,4.6,side*(d/2+1)],[w/2+1,4.6,side*(d/2+1)],[w/2+1,7,0],[-w/2-1,4.6,side*(d/2+1)],[w/2+1,7,0],[-w/2-1,7,0]])vertices.push(...p)
    // Reverse the negative-Z slope so both roof slopes face upward.
    for(let i=0;i<18;i+=9)for(let axis=0;axis<3;axis++){
      const value=vertices[i+3+axis];vertices[i+3+axis]=vertices[i+6+axis];vertices[i+6+axis]=value
    }
    const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(vertices,3));roof.computeVertexNormals();g.add(roof,'tile')
    for(const side of [-1,1])g.box(0,4.5,side*(d/2+.9),w+2,.2,.25,'bark')
    g.box(0,7.1,0,w+2,.2,.25,'tileEdge')
  }
  g.frame=undefined
  return true
}

/** Janganmun's two mapped relation members are distinct: the curved ongseong
 * and the rectangular gate tower. Keep the courtyard and both approach gaps.
 * Reference inspected: d'n'c, 2006-06-21, CC BY-SA 2.0, exterior oblique and
 * inside eaves, 800x533, camera position unknown:
 * https://commons.wikimedia.org/wiki/File:Hwaseong.Fortress-Janganmun.01.jpg
 * https://commons.wikimedia.org/wiki/File:Hwaseong.Fortress-Janganmun.03.jpg
 * Photographs constrain the arch, pale masonry platform, brick parapet and
 * two roof tiers; heights/concealed framing estimated. No photo textures.
 */
function addJanganmun(g:SceneGeometry,b:Footprint){
 if(b.ring.length>30){
  // OSM supplies the real annular wall strip, including its offset entrance.
  g.polygon(b.ring,5.8,'stone')
  for(let i=0;i<b.ring.length-2;i+=2){
   const ax=b.ring[i],az=b.ring[i+1],bx=b.ring[i+2],bz=b.ring[i+3],length=Math.hypot(bx-ax,bz-az)
   const a=Math.atan2(-(bz-az),bx-ax),n=Math.max(1,Math.ceil(length/1.8))
   g.box((ax+bx)/2,6.15,(az+bz)/2,length,.7,.3,'gateGraniteCool',a)
   for(let j=0;j<n;j++)g.box(ax+(bx-ax)*(j+.5)/n,6.7,az+(bz-az)*(j+.5)/n,length/n*.65,.4,.4,'gateGraniteCool',a)
  }
  return
 }
 const o=cityGateFrame(b.ring)
 if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
 const w=o.w*.92,d=o.d*.9,base=7.4
 masonryGate(g,o.w+5,o.d+3,base)
 // Low brick parapet runs beside the pavilion, never across the portal below.
 for(const side of [-1,1])g.box(side*(o.w/2+1.7),base+.55,0,1.1,1.1,o.d+2,'gateGraniteCool')
 gateStorey(g,w,d,base+.3,3.5)
 palaceRoof(g,0,0,w+4.4,d+4.4,base+3.8,2.5)
 gateStorey(g,w*.86,d*.82,base+5,2.6)
 palaceRoof(g,0,0,w*.86+4.4,d*.82+4.4,base+7.6,3.5)
 g.box(0,base+6.4,d*.42+.1,2.9,.85,.15,'tile')
 g.frame=undefined
}
/** ODII/KTO images service/1403,1408,1412,1415,1420,1435,1446,
 * 1451,1454,1471.jpg inspected. Ground oblique views constrain stone/brick
 * transitions, roof tiers and five beacon flues. Unknown dates/camera positions.
 * Heights estimated against mapped roof plans; no image textures. */
const hwaseongKinds:Record<string,string>={
 'way/1026075987':'square','way/1026076007':'round',
 'way/1026075990':'stone','way/1026075993':'brick',
 'way/1026075996':'brick','way/1026075999':'stone',
 'way/1026076010':'stone','way/1026076002':'command',
 'way/1137849746':'beacon','relation/15618779':'gate',
}
function addHwaseong(g:SceneGeometry,b:Footprint){
 const kind=hwaseongKinds[b.osm??''];if(!kind)return false
 if(kind==='gate'&&b.ring.length>30){g.polygon(b.ring,4.6,'gateGraniteCool');return true}
 const o=cityGateFrame(b.ring);if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
 const w=o.w,d=o.d
 if(kind==='gate'){
  masonryGate(g,w+4,d+3,5.5);gateStorey(g,w*.9,d*.85,5.7,2.7);palaceRoof(g,0,0,w+3,d+3,8.4,2.5)
 }else if(kind==='round'){
  const radius=Math.max(w,d)*.88
  // Hollow circular brick shell and real small +Z entry vault.
  for(let i=0;i<40;i++){
   if(i===9||i===10)continue
   const a=i*Math.PI/20,b=(i+1)*Math.PI/20
   g.polygon([Math.cos(a)*radius,Math.sin(a)*radius,Math.cos(b)*radius,Math.sin(b)*radius,Math.cos(b)*(radius-1.1),Math.sin(b)*(radius-1.1),Math.cos(a)*(radius-1.1),Math.sin(a)*(radius-1.1)],7.6,'gateGraniteCool')
  }
  const towerFrame=g.frame.clone()
  g.frame=towerFrame.clone().multiply(new T.Matrix4().makeTranslation(0,0,radius-.6)).multiply(new T.Matrix4().makeScale(.5,.5,.5))
  masonryGate(g,8,2.2,15.2)
  g.frame=towerFrame
  for(let i=0;i<24;i++){const a=i*Math.PI/12,r=Math.max(w,d)*.85;g.box(Math.cos(a)*r,8.05,Math.sin(a)*r,.9,.9,.5,'gateGraniteCool',Math.PI/2-a)}
  for(let row=0;row<3;row++)for(let i=0;i<16;i++){
   const a=i*Math.PI/8,r=Math.max(w,d)*.885
   g.box(Math.cos(a)*r,1.4+row*2.1,Math.sin(a)*r,.18,.3,.08,'tile',Math.PI/2-a)
  }
  for(const side of [-1,1])for(let i=0;i<3;i++)g.cylinder((i-1)*w*.36,8.8,side*d*.4,.16,2.4,'timber',8)
  palaceRoof(g,0,0,w+2.2,d+2.2,10,2.1)
 }else if(kind==='beacon'){
  g.box(0,2,0,w,4,d,'gateGraniteCool')
  for(let i=0;i<5;i++){
   const x=(i-2)*w*.17,y=4+i*.45
   g.cylinder(x,y+1.2,0,Math.min(d*.26,w*.068),2.4,'gateGraniteCool',16)
   g.cylinder(x,y+2.42,0,Math.min(d*.2,w*.05),.05,'tile',16)
  }
 }else{
  const command=kind==='command',square=kind==='square',base=command?1.3:square?10:5.4
  g.box(0,base/2,0,w+(square?3:1),base,d+(square?3:1),kind==='brick'||square?'gateGraniteCool':'stone')
  if(!command)for(const side of [-1,1])for(let row=0;row<(square?3:2);row++)for(let i=0;i<4;i++)g.box((i-1.5)*w/5,1.2+row*2.2,side*(d/2+(square?1.52:.52)),.23,.3,.05,'tile')
  const h=square?2.4:command?4:2.8
  for(const side of [-1,1])for(let i=0;i<=(command?5:2);i++)g.cylinder(-w*.43+w*.86*i/(command?5:2),base+h/2,side*d*.4,.18,h,'timber',8)
  if(square)g.box(0,base+h*.45,0,w*.9,h*.8,d*.8,'green')
  palaceRoof(g,0,0,w+2.5,d+2.5,base+h,Math.min(3,d*.35))
  if(command)for(let i=0;i<5;i++)g.box(0,(i+.5)*base/5,d/2+1.8-i*.3,w*.22,base/5,.4,'stone')
 }
 g.frame=undefined;return true
}
