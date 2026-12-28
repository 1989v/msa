import * as T from 'three'
import { addHeritageGate, addIndividualHeritage, supersededHeritagePart } from './scene-heritage'
import { applySceneElevation } from './scene-elevation'
import { addSeoulLandmark, fullJeongjeon } from './scene-seoul-landmarks'
import { addLotteTower } from './scene-lotte'
import { addTowerBuilding } from './scene-tower'
import { isNamsan, namsanOffset, namsanTower } from './namsan'
import { hasTerrainElevation } from './elevation-sites'
import { addNamsanForest } from './scene-forest'
import { addMappedSight, addNamgyewon } from './scene-sights'
import { guidedGeometryOwner } from './guide-picking'
import type { Site } from './types'
import { SceneGeometry, palaceRoof, pointInRing } from './scene-geometry'
import type { MaterialKey } from './scene-geometry'

type Building={ring:number[];holes?:number[][];name?:string;height?:number;levels?:number;roof?:string;kind?:string;osm?:string}
type Area={ring:number[];kind:string;holes?:number[][]}
type Path={line:number[];kind:string;width?:number}
type TourData={buildings?:Building[];areas?:Area[];paths?:Path[];trees?:number[]}
const finiteRing=(r:unknown):r is number[]=>Array.isArray(r)&&r.length>=6&&r.length%2===0&&r.every(Number.isFinite)
function bounds(r:number[]) {
  const xs=r.filter((_,i)=>i%2===0),zs=r.filter((_,i)=>i%2===1)
  return {x:(Math.min(...xs)+Math.max(...xs))/2,z:(Math.min(...zs)+Math.max(...zs))/2,w:Math.max(...xs)-Math.min(...xs),d:Math.max(...zs)-Math.min(...zs)}
}
function oriented(r:number[],eastWest=true) {
  let length=0,angle=0
  for(let i=2;i<r.length;i+=2){const dx=r[i]-r[i-2],dz=r[i+1]-r[i-1],l=dx*dx+dz*dz;if(l>length){length=l;angle=Math.atan2(-dz,dx)}}
  if(Math.abs(angle)>Math.PI/2)angle+=angle>0?-Math.PI:Math.PI
  // Palace roofs run east-west: choose the footprint axis closest to that direction.
  if(eastWest&&Math.abs(angle)>Math.PI/4)angle+=angle>0?-Math.PI/2:Math.PI/2
  const c=Math.cos(angle),s=Math.sin(angle),local:number[]=[]
  for(let i=0;i<r.length;i+=2)local.push(c*r[i]-s*r[i+1],s*r[i]+c*r[i+1])
  const b=bounds(local)
  const centre={x:c*b.x+s*b.z,z:-s*b.x+c*b.z}
  // Collinear OSM edges may be split into several short segments. Resolve the
  // actual long footprint axis instead of mistaking its longest single edge.
  if(!eastWest&&b.d>b.w)return {...centre,w:b.d,d:b.w,angle:angle+Math.PI/2}
  return {...b,...centre,angle}
}
function rail(g:SceneGeometry,w:number,d:number,y:number,opening=0) {
  for(const side of [-1,1]){
    if(opening){for(const direction of [-1,1])g.box(direction*(w+opening)/4,y+.85,side*d/2,(w-opening)/2,.17,.16,'stone')}
    else g.box(0,y+.85,side*d/2,w,.17,.16,'stone')
    for(let x=-w/2;x<=w/2+.1;x+=2)if(Math.abs(x)>opening/2)g.box(x,y+.5,side*d/2,.21,1,.21,'stone')
    g.box(side*w/2,y+.85,0,.16,.17,d,'stone')
    for(let z=-d/2;z<=d/2+.1;z+=2)g.box(side*w/2,y+.5,z,.21,1,.21,'stone')
  }
}
function storey(g:SceneGeometry,w:number,d:number,base:number,h:number,nx:number,nz:number,open:boolean,timber=false,panel:MaterialKey='timber'){
  if(!open)g.box(0,base+h*.47,0,w*.97,h*.9,d*.97,'plaster')
  for(let ix=0;ix<=nx;ix++)for(let iz=0;iz<=nz;iz++){
    if(!open&&ix>0&&ix<nx&&iz>0&&iz<nz)continue
    const x=-w/2+w*ix/nx,z=-d/2+d*iz/nz
    g.cylinder(x,base+.18,z,.43,.36,'stone')
    g.cylinder(x,base+h/2,z,open?.3:.26,h,open&&!timber?'stone':'timber')
    g.box(x,base+h-.25,z,.9,.35,.8,'green')
    g.box(x,base+h+.05,z,1.25,.18,1.15,'green')
  }
  for(const side of [-1,1]){
    g.box(0,base+h-.38,side*d/2,w,.3,.22,'blue')
    g.box(0,base+h-.7,side*d/2,w,.16,.24,'gold')
    if(!open)for(let i=0;i<nx;i++){
      const x=-w/2+w*(i+.5)/nx
      g.box(x,base+h*.48,side*(d/2+.03),w/nx*.77,h*.66,.09,panel)
      for(let row=0;row<3;row++)g.box(x,base+h*(.27+row*.2),side*(d/2+.12),w/nx*.74,.06,.045,'green')
      for(let k=0;k<5;k++)g.box(x+(k-2)*w/nx*.12,base+h*.49,side*(d/2+.09),.035,h*.63,.035,'green')
    }
    if(!open)for(let i=0;i<nz;i++){
      const z=-d/2+d*(i+.5)/nz
      g.box(side*(w/2+.03),base+h*.48,z,.09,h*.66,d/nz*.77,panel)
      for(let row=0;row<3;row++)g.box(side*(w/2+.12),base+h*(.27+row*.2),z,.045,.06,d/nz*.74,'green')
      for(let k=0;k<5;k++)g.box(side*(w/2+.09),base+h*.49,z+(k-2)*d/nz*.12,.035,h*.63,.035,'green')
    }
  }
}
/** Horizontal dimensions come from OSM; heights remain estimates.
 * KTO Type1 photographs inspected 2026-12-28 as form/colour references only:
 * resource_photo/08/3511908 (Injeongjeon), resource/97/3536797 (Changgyeonggung),
 * resource_photo/39/3584639 (Deoksugung aerial), resource_photo/33/3482233
 * (Gyeonghuigung), resource/07/3577707 (Unhyeongung). No photograph textures.
 */
function hall(g:SceneGeometry,b:Building,eastWest=true) {
  const name=b.name??'',o=oriented(b.ring,eastWest),main=/근정전|Geunjeongjeon/i.test(name),pavilion=/경회루|Gyeonghoeru/i.test(name),gate=/^(광화문|Gwanghwamun)$/i.test(name),innerGate=/^(근정문|흥례문)$/.test(name)
  g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
  const w=main?30:Math.max(5,o.w*.82),d=main?21:Math.max(4,o.d*.78)
  if(gate){
    // Three separate traversable openings, no photo facade.
    const bw=o.w,bd=o.d*.65,opening=bw*.13,base=6.8,pier=(bw-opening*3)/4
    let x=-bw/2
    for(let i=0;i<4;i++){g.box(x+pier/2,base/2,0,pier,base,bd,'stone');x+=pier+opening}
    g.box(0,base-.55,0,bw,1.1,bd,'stone')
    storey(g,w,d,7,3.7,7,3,false);palaceRoof(g,0,0,w+4,d+4,10.6,3)
    storey(g,w*.83,d*.81,12,3,7,3,false);palaceRoof(g,0,0,w*.87+4,d*.84+4,15,3.6)
  }else if(innerGate){
    // The axial courtyard gates have two roof tiers and an open ground passage.
    const gw=name==='흥례문'?27:24,gd=11
    g.box(0,.45,0,gw+3,.9,gd+3,'stone')
    storey(g,gw,gd,.9,4.8,5,2,true,true);palaceRoof(g,0,0,gw+4,gd+4,5.7,2.6)
    storey(g,gw*.84,gd*.8,7.1,3,5,2,false);palaceRoof(g,0,0,gw*.84+4,gd*.8+4,10.1,3.2)
  }else if(/^(인정전|명정전|중화전|숭정전)$/.test(name)){
    const tiered=name==='인정전',gold=name==='인정전'||name==='중화전'
    const base=tiered?1.9:1.3,h=tiered?6:5.7
    g.box(0,base/2,0,w+6,base,d+6,'stone')
    for(let i=0;i<5;i++)g.box(0,.13+i*base/5,d/2+5-i*.7,5,base/5,.8,'stone')
    storey(g,w,d,base,h,5,3,false,false,gold?'gold':'green')
    palaceRoof(g,0,0,w+4.5,d+4.5,base+h,tiered?3:4)
    if(tiered){
      storey(g,w*.83,d*.8,10.1,3.3,5,3,false,false,'gold')
      palaceRoof(g,0,0,w*.83+4.5,d*.8+4.5,13.4,4)
    }
  }else if(main){
    // Split terraces at the axial stairs: the treads replace stone rather than
    // disappearing beneath a solid box, and balustrades leave the approach open.
    for(const [width,depth,base,height,run] of [[50,38,0,1.6,3.2],[43,31,1.6,1.1,2.2]]){
      g.box(0,base+height/2,0,width,height,depth-run*2,'stone')
      for(const side of [-1,1]){
        for(const direction of [-1,1])g.box(direction*(width+8)/4,base+height/2,side*(depth-run)/2,(width-8)/2,height,run,'stone')
        const steps=Math.ceil(height/.2)
        for(let i=0;i<steps;i++)g.box(0,base+height*(i+.5)/steps,side*(depth/2-run*(i+.5)/steps),8,height/steps,run/steps+.015,'stone')
      }
    }
    rail(g,49,37,1.6,8.5);rail(g,42,30,2.7,8.5)
    storey(g,w,d,2.7,6.3,5,5,false);palaceRoof(g,0,0,w+5,d+5,9,3.4)
    storey(g,w*.88,d*.82,11,4.4,5,5,false);palaceRoof(g,0,0,w*.88+5,d*.82+5,15.4,4.6)
  }else if(pavilion){
    g.box(0,.7,0,w+5,1.4,d+5,'stone')
    // Eight by six column intersections = 48 columns, seven by five bays.
    storey(g,w,d,1.4,5.3,7,5,true)
    g.box(0,6.9,0,w+1,.65,d+1,'timber');rail(g,w,d,7.3)
    storey(g,w*.95,d*.95,7.3,4.8,7,5,true,true);palaceRoof(g,0,0,w+7,d+7,12.1,6.1)
  }else{
    const corridor=/행각|회랑|월랑|월량|corridor|^(인정문|명정문|중화문|숭정문|흥화문|자정문|태령문)$/i.test(name)||Math.max(o.w,o.d)/Math.min(o.w,o.d)>4
    const h=Math.min(5.5,Math.max(2.7,b.height?b.height*.65:3.4))
    g.box(0,.28,0,w+1,.56,d+1,'stone')
    storey(g,w,d,.56,h,Math.min(60,Math.max(2,Math.round(w/3.6))),2,corridor,true)
    palaceRoof(g,0,0,w+2.5,d+2.5,h+.56,Math.min(3,Math.max(1.3,d*.2)))
  }
  g.frame=undefined
}

/** Split mapped courtyard footprints into open roofed wings; heights are estimates. */
function courtyardWings(g:SceneGeometry,b:Building,residential=false) {
  const o=oriented(b.ring,false),c=Math.cos(o.angle),s=Math.sin(o.angle),local:number[]=[]
  for(let i=0;i<b.ring.length;i+=2){const x=b.ring[i]-o.x,z=b.ring[i+1]-o.z;local.push(c*x-s*z,s*x+c*z)}
  const cluster=(axis:number)=>{
    const result:number[]=[]
    for(const v of local.filter((_,i)=>i%2===axis).sort((a,b)=>a-b))if(!result.length||v-result[result.length-1]>1.2)result.push(v)
    return result
  }
  const holes=(b.holes??[]).filter(finiteRing).map(r=>r.reduce<number[]>((a,_,i)=>{
    if(i%2===0){const x=r[i]-o.x,z=r[i+1]-o.z;a.push(c*x-s*z,s*x+c*z)}return a
  },[]))
  // Hole boundaries participate in the partition so no roof spans a courtyard.
  for(const hole of holes)for(let i=0;i<hole.length;i++)local.push(hole[i])
  const xs=cluster(0),zs=cluster(1),outer=local.slice(0,b.ring.length),pieces:{x0:number;x1:number;z0:number;z1:number}[]=[]
  for(let j=0;j<zs.length-1;j++){
    let start:number|undefined
    for(let i=0;i<xs.length;i++){
      const occupied=i<xs.length-1&&pointInRing((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2,outer)&&!holes.some(r=>pointInRing((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2,r))
      if(occupied&&start===undefined)start=xs[i]
      if(!occupied&&start!==undefined){
        const previous=pieces.find(p=>p.x0===start&&p.x1===xs[i]&&p.z1===zs[j])
        if(previous)previous.z1=zs[j+1];else pieces.push({x0:start,x1:xs[i],z0:zs[j],z1:zs[j+1]})
        start=undefined
      }
    }
  }
  for(const p of pieces){
    let w=p.x1-p.x0,d=p.z1-p.z0
    if(Math.min(w,d)<1)continue
    const x=(p.x0+p.x1)/2,z=(p.z0+p.z1)/2,turn=d>w?Math.PI/2:0
    if(turn)[w,d]=[d,w]
    const frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
    frame.multiply(new T.Matrix4().makeTranslation(x,0,z)).multiply(new T.Matrix4().makeRotationY(turn));g.frame=frame
    g.box(0,.2,0,w,.4,d,'stone')
    if(residential){
      g.box(0,1.7,0,w*.95,2.5,d*.75,'plaster')
      for(const side of [-1,1])for(let x=-w/2+.3;x<w/2;x+=3){
        g.box(x,1.9,side*d*.4,.16,3,.16,'bark')
        g.box(x+1.2,1.8,side*d*.4,1.8,1.7,.12,'bark')
        g.box(x+1.2,1.9,side*d*.41,1.4,1.2,.08,'plaster')
      }
      for(const side of [-1,1])g.box(0,3.4,side*d*.4,w,.2,.25,'bark')
    }else storey(g,w*.93,d*.8,.4,3.2,Math.min(70,Math.max(1,Math.round(w/3.5))),1,true,true)
    palaceRoof(g,0,0,w+1,d+1.5,3.6,Math.min(2.1,d*.28),residential?'bark':'green')
  }
  g.frame=undefined
}

function hexPavilion(g:SceneGeometry,b:Building){
  const o=bounds(b.ring),cx=o.x,cz=o.z,r=Math.max(o.w,o.d)/2
  const ring=(radius:number,y:number)=>Array.from({length:6},(_,i)=>new T.Vector3(cx+Math.cos(i*Math.PI/3)*radius,y,cz+Math.sin(i*Math.PI/3)*radius))
  g.polygon(b.ring,.65,'stone')
  for(const base of [.65,3.75]){
    const ps=ring(r*.77,base)
    for(let i=0;i<6;i++){
      const p=ps[i],q=ps[(i+1)%6],mx=(p.x+q.x)/2,mz=(p.z+q.z)/2
      g.cylinder(p.x,base+1.5,p.z,.15,3,'timber')
      g.box(mx,base+1.5,mz,p.distanceTo(q)*.88,2.15,.12,'green',Math.atan2(-(q.z-p.z),q.x-p.x))
      g.box(mx,base+2.85,mz,p.distanceTo(q),.25,.28,'green',Math.atan2(-(q.z-p.z),q.x-p.x))
    }
  }
  const floor=ring(r*.9,3.65).flatMap(v=>[v.x,v.z]);g.polygon(floor,.25,'timber',3.55)
  const sections=[[r*1.13,6.75],[r*.8,7.1],[r*.42,8.1],[0,9.4]],verts:number[]=[]
  for(let j=0;j<sections.length-1;j++){
    const a=ring(sections[j][0],sections[j][1]),c=ring(sections[j+1][0],sections[j+1][1])
    for(let i=0;i<6;i++){const n=(i+1)%6;for(const v of [a[i],c[n],a[n],a[i],c[i],c[n]])verts.push(v.x,v.y,v.z)}
  }
  const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(verts,3));roof.computeVertexNormals();g.add(roof,'tile')
  g.cylinder(cx,9.65,cz,.12,.5,'tileEdge',6)
}

export function buildTourScene(site:Site, raw:unknown) {
  const data=(raw&&typeof raw==='object'?raw:{}) as TourData,g=new SceneGeometry()
  const areas=(Array.isArray(data.areas)?data.areas:[]).filter(a=>finiteRing(a.ring))
  const buildings=(Array.isArray(data.buildings)?data.buildings:[]).filter(b=>finiteRing(b.ring))
  const anchors=buildings.filter(b=>b.name==='Lotte World Tower'||b.osm==='relation/10647068'||b.osm==='way/168364800'||/^(근정전|경회루|광화문|근정문|흥례문|인정전|명정전|중화전|숭정전|운현궁)$/.test(b.name??''))
  const uniqueBuildings=buildings.filter(b=>{
    const c=bounds(b.ring)
    if(supersededHeritagePart(b,buildings))return false
    return !anchors.some(a=>a!==b&&pointInRing(c.x,c.z,a.ring)&&(!b.name||b.name===a.name)&& (bounds(a.ring).w*bounds(a.ring).d > c.w*c.d || !b.name))
  })
  const water=areas.filter(a=>a.kind==='water'),terrainSize=site.radius*2.2
  if(!hasTerrainElevation(site.id))g.box(0,-2,0,terrainSize,4,terrainSize,'soil')
  const material:Record<string,MaterialKey>={water:'water',grass:'grass',forest:'grass',sand:'paving',plaza:'paving',parking:'asphalt'}
  for(const a of areas)g.polygon(a.ring,0,material[a.kind]??'soil',a.kind==='water'?.04:.025,(a.holes??[]).filter(finiteRing))
  for(const path of Array.isArray(data.paths)?data.paths:[]){
    if(!Array.isArray(path.line))continue
    const width=path.width??(/foot|path|pedestrian/.test(path.kind)?2.4:6)
    for(let i=2;i<path.line.length;i+=2){
      const x=(path.line[i-2]+path.line[i])/2,z=(path.line[i-1]+path.line[i+1])/2
      if(water.some(a=>pointInRing(x,z,a.ring))&&!/bridge/.test(path.kind))continue
      const dx=path.line[i]-path.line[i-2],dz=path.line[i+1]-path.line[i-1]
      if(!Number.isFinite(dx+dz))continue
      g.box(x,.055,z,Math.hypot(dx,dz),.06,width,/foot|path|pedestrian/.test(path.kind)?'paving':'asphalt',Math.atan2(-dz,dx))
    }
  }
  const guidedOsms=new Set((site.points??[]).map(p=>p.id.replace(/^(way|relation|node)-/,'$1/')))
  for(const b of uniqueBuildings){
    g.currentOsm=guidedGeometryOwner(b,guidedOsms,buildings)
    try {
    if(addHeritageGate(g,b)||addIndividualHeritage(g,b))continue
    if(addMappedSight(g,b))continue
    if(addSeoulLandmark(g,b,site.id))continue
    if(isNamsan(site.id)&&addTowerBuilding(g,b,namsanOffset(site.id)))continue
    if(b.name==='Lotte World Tower'){addLotteTower(g,b.ring,b.height??555);continue}
    const extent=bounds(b.ring)
    const additionalPalace=/^tour-(127642|126511|126509|126484|127454)$/.test(site.id)&&
      (site.id!=='tour-127454'||Math.hypot(extent.x,extent.z)<120)
    const coreCorridor=site.id==='tour-126484'&&!b.name&&Math.hypot(extent.x+38,extent.z+115)<65&&b.ring.length>12
    const historic=(site.id==='gyeongbokgung'||additionalPalace)&&( /^(근정전|경회루|광화문|근정문|흥례문|Geunjeongjeon|Gyeonghoeru|Gwanghwamun)$/.test(b.name??'')||coreCorridor||b.kind==='palace'||(additionalPalace&&/^(인정전|명정전|중화전|숭정전|인정문|명정문|중화문|숭정문|흥화문|자정전|자정문|태령전|태령문|운현궁|대한문|함녕전|덕홍전|준명당|즉조당|석어당|함희당)$/.test(b.name??''))|| /^(자경전|교태전|태원전|장안당|곤녕합|함화당|집경당|옥호루|신무문|동십자각|경복궁 건춘문)$/.test(b.name??'')||b.roof==='hipped-and-gabled'||b.roof==='gabled')
    if(site.id==='gyeongbokgung'&&b.name==='향원정')hexPavilion(g,b)
    else if(additionalPalace&&b.name==='운현궁')courtyardWings(g,b,true)
    else if(historic && (b.ring.length<=12 || /^(근정전|경회루|광화문|근정문|흥례문|인정전|명정전|중화전|숭정전|운현궁)$/.test(b.name??'')))hall(g,b,!additionalPalace)
    else if(historic && (additionalPalace || bounds(b.ring).x>-80 && bounds(b.ring).x<150 && bounds(b.ring).z>-70 && bounds(b.ring).z<300))courtyardWings(g,b)
    else if(historic){g.polygon(b.ring,3.4,'plaster');g.polygon(b.ring,.6,'tile',3.4)}
    else g.polygon(b.ring,Math.max(2.5,Number.isFinite(b.height)?b.height!:Math.min(140,(b.levels??2)*3.2)),b.kind==='industrial'?'asphalt':'modern')
    } finally {g.currentOsm=undefined}
  }
  const pagoda=(site.points??[]).find(p=>p.id==='node-3852784410')
  if(pagoda&&site.id==='tour-129703'){
    const x=(pagoda.lon-site.lon)*111320*Math.cos(site.lat*Math.PI/180),z=-(pagoda.lat-site.lat)*110574
    g.currentOsm='node/3852784410'
    try {addNamgyewon(g,x,z)} finally {g.currentOsm=undefined}
  }
  const leafColors=['rgb(116,144,80)','rgb(69,111,63)','rgb(165,115,58)','rgb(100,114,87)'].map(c=>new T.Color(c))
  if(isNamsan(site.id))addNamsanForest(g,areas,buildings,Array.isArray(data.paths)?data.paths:[],Array.isArray(data.trees)?data.trees:[],namsanOffset(site.id))
  else {
  const trees=Array.isArray(data.trees)?[...data.trees]:[]
  // Only mapped wooded land receives schematic trees; courtyards remain empty.
  for(const a of areas.filter(a=>a.kind==='forest')){
    const b=bounds(a.ring)
    for(let x=b.x-b.w/2;x<b.x+b.w/2;x+=16)for(let z=b.z-b.d/2;z<b.z+b.d/2;z+=16){
      const xx=x+Math.sin(x*1.3+z)*4,zz=z+Math.cos(z*1.7+x)*4
      if(pointInRing(xx,zz,a.ring))trees.push(xx,zz)
    }
  }
  for(let i=0;i<trees.length;i+=2){
    const x=trees[i],z=trees[i+1]
    if(site.id==='tour-126535'&&Math.hypot(x+19.9,z+67.3)<20)continue
    if(!Number.isFinite(x+z)||water.some(a=>pointInRing(x,z,a.ring))||buildings.some(b=>pointInRing(x,z,b.ring)))continue
    const h=5.2+Math.abs(Math.sin(x*7+z*3))*4
    g.cylinder(x,h*.38,z,.17,h*.75,'bark',5)
    const crown=new T.IcosahedronGeometry(h*.35,1);crown.scale(1,1.15,1)
    g.add(crown,'leaf',new T.Matrix4().makeTranslation(x,h*.8,z))
  }
  }
  const root=g.finish();root.name='tour-geographic-model'
  applySceneElevation(root,site)
  root.updateMatrixWorld(true)
  // Baked, non-indexed metre coordinates permit an allocation-free vertical
  // projection. Keep the original position arrays; do not build a spatial index.
  const surfaces=root.children.filter((o):o is T.Mesh=>o instanceof T.Mesh).map(mesh=>{
    mesh.geometry.computeBoundingBox()
    return {positions:mesh.geometry.getAttribute('position').array,bounds:mesh.geometry.boundingBox!}
  })
  const heightCache=new Map<string,number>()
  const heightAt=(x:number,z:number)=>{
    if(!Number.isFinite(x+z))return 0
    const key=`${Math.round(x*4)},${Math.round(z*4)}`
    const cached=heightCache.get(key);if(cached!==undefined)return cached
    let height=-Infinity
    for(const {positions:p,bounds:b} of surfaces){
      if(x<b.min.x||x>b.max.x||z<b.min.z||z>b.max.z||b.max.y<=height)continue
      for(let i=0;i<p.length;i+=9){
        const ax=p[i],az=p[i+2],bx=p[i+3],bz=p[i+5],cx=p[i+6],cz=p[i+8]
        if((x<ax&&x<bx&&x<cx)||(x>ax&&x>bx&&x>cx)||(z<az&&z<bz&&z<cz)||(z>az&&z>bz&&z>cz))continue
        const det=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
        // Front-facing triangles only, matching a downward Three.js ray.
        if(det>=-1e-10)continue
        const u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/det,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/det
        if(u<0||v<0||u+v>1)continue
        height=Math.max(height,u*p[i+1]+v*p[i+4]+(1-u-v)*p[i+7])
      }
    }
    if(heightCache.size>=256)heightCache.clear()
    const result=Number.isFinite(height)?height+0:0
    heightCache.set(key,result);return result
  }
  root.userData.setSeason=(season:number)=>g.materials.get('leaf')?.color.copy(leafColors[Math.max(0,Math.min(3,season|0))])
  root.userData.provenance={horizontal:'OpenStreetMap footprints',vertical:'Tag values when present, otherwise schematic estimates',landmarkVertical:'Estimated; not measured'}
  const featured=uniqueBuildings.find(b=>site.id==='tour-2470006'?b.osm==='relation/10647068':site.id==='tour-129703'?b.osm==='way/168364800':site.id==='tour-126510'&&b.name==='정전')
  const featuredBounds=featured?bounds(site.id==='tour-126510'?fullJeongjeon:featured.ring):undefined
  const featuredCamera=featuredBounds?{eye:[featuredBounds.x+featuredBounds.w*.45,Math.max(130,featuredBounds.w*.7),featuredBounds.z+Math.max(230,featuredBounds.w*1.15)] as [number,number,number],target:[featuredBounds.x,8,featuredBounds.z] as [number,number,number]}:undefined
  return {root,heightAt,camera:(isNamsan(site.id)?{eye:[namsanOffset(site.id).x-310,124,namsanOffset(site.id).z-410] as [number,number,number],target:[namsanTower(site.id).x,62,namsanTower(site.id).z] as [number,number,number]}:featuredCamera)??(site.id==='gyeongbokgung'?{eye:[130,180,460] as [number,number,number],target:[-5,0,160] as [number,number,number]}:{eye:[site.radius*.6,site.radius*.7,site.radius*.85] as [number,number,number],target:[0,0,0] as [number,number,number]}),dispose:()=>g.dispose()}
}
