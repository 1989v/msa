import * as T from 'three'
import {SceneGeometry,palaceRoof,pointInRing} from './scene-geometry'
type Building={osm?:string;ring:number[];holes?:number[][]}
type Frame={x:number;z:number;angle:number;w:number;d:number}
type Profile={bays:number;h:number;roof:'hip'|'gable'|'pyramid';open?:boolean;tiers?:number;plain?:boolean;partition?:boolean;gate?:boolean}
/** Exact OSM objects, never proximity classification. Heights are estimates.
 * KTO 58-0 aerial: Sungkyunkwan teaching courtyard, dormitories and shrine.
 * KTO 86-2: Beopjusa Daeungbojeon two-storey silhouette, 86-1 Palsangjeon context.
 * Bulguksa operator's shrine-hall photographs and descriptions inspected:
 * https://eng.bulguksa.or.kr/bbs/content.php?co_id=palace (images 14,17,23,26,34,43).
 * No photographic textures or source photographs enter the application bundle.
 */
export const traditionalProfiles:Record<string,Profile>={
 // AKS E0023985 exterior photograph (f9288b74): three-bay gabled Panjeon.
 'way/338324442':{bays:3,h:4.1,roof:'gable'},
 // KHS digital record 1121103830000: five front bays, two side bays,
 // two-storey tower, closed outer chambers and three central passages.
 'way/170199455':{bays:5,h:5.1,roof:'hip',open:true,gate:true,tiers:2},
 'way/415700718':{bays:5,h:5.3,roof:'hip'}, // Daeseongjeon
 'way/415700719':{bays:3,h:4.3,roof:'gable',partition:true}, // Myeongnyundang central hall + wings
 'way/430188011':{bays:12,h:2.8,roof:'gable',plain:true},
 'way/430188338':{bays:12,h:2.8,roof:'gable',plain:true},
 'way/430188193':{bays:7,h:3.1,roof:'gable',plain:true},
 'way/58411110':{bays:5,h:5.6,roof:'hip',tiers:2},
 'way/244539247':{bays:5,h:5.4,roof:'hip'},
 'way/244539246':{bays:8,h:4.4,roof:'gable'},
 'way/244539242':{bays:3,h:4.1,roof:'pyramid'},
 'way/244539241':{bays:3,h:4.2,roof:'hip'},
 'way/244539240':{bays:3,h:4.3,roof:'hip'},
 'way/382655136':{bays:3,h:4.2,roof:'gable',open:true,gate:true},
}
/** Grid partition follows mapped concave boundaries and holes. Coalesce cells
 * before adding roofs; no rectangle spans an unoccupied courtyard. */
export function heritageFootprintPieces(b:Building,o:Frame){
 const c=Math.cos(o.angle),s=Math.sin(o.angle)
 const local=(r:number[])=>r.reduce<number[]>((a,_,i)=>{if(i%2===0){const x=r[i]-o.x,z=r[i+1]-o.z;a.push(c*x-s*z,s*x+c*z)}return a},[])
 const ring=local(b.ring),holes=(b.holes??[]).map(local)
 const cluster=(axis:number)=>{const out:number[]=[];for(const v of [...ring,...holes.flat()].filter((_,i)=>i%2===axis).sort((a,b)=>a-b))if(!out.length||v-out[out.length-1]>.65)out.push(v);return out}
 const xs=cluster(0),zs=cluster(1),pieces:{x:number;z:number;w:number;d:number}[]=[]
 for(let j=0;j<zs.length-1;j++){
  let start:number|undefined
  for(let i=0;i<xs.length;i++){
   const inside=i<xs.length-1&&pointInRing((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2,ring)&&!holes.some(h=>pointInRing((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2,h))
   if(inside&&start===undefined)start=xs[i]
   if(!inside&&start!==undefined){
    const w=xs[i]-start,d=zs[j+1]-zs[j],x=(start+xs[i])/2,z=(zs[j]+zs[j+1])/2
    const prior=pieces.find(p=>Math.abs(p.x-x)<.01&&Math.abs(p.w-w)<.01&&Math.abs(p.z+p.d/2-zs[j])<.01)
    if(prior){prior.z=(prior.z-prior.d/2+zs[j+1])/2;prior.d+=d}else if(w>.7&&d>.7)pieces.push({x,z,w,d})
    start=undefined
   }
  }
 }
 return pieces
}
function gableRoof(g:SceneGeometry,w:number,d:number,y:number,rise:number){
 const vertices:number[]=[]
 const sections=[[0,.12],[.15,0],[.5,.26],[.78,.63],[1,1]]
 for(const side of [-1,1])for(let i=0;i<sections.length-1;i++){
  const [a,ha]=sections[i],[b,hb]=sections[i+1]
  const ps=[[-w/2,y+ha*rise,side*d/2*(1-a)],[w/2,y+ha*rise,side*d/2*(1-a)],[w/2,y+hb*rise,side*d/2*(1-b)],[-w/2,y+hb*rise,side*d/2*(1-b)]]
  for(const k of side===1?[0,1,2,0,2,3]:[0,2,1,0,3,2])vertices.push(...ps[k])
 }
 const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(vertices,3));roof.computeVertexNormals();g.add(roof,'tile')
 for(const side of [-1,1]){
  const ps=[[side*(w/2-.6),y,-d*.4],[side*(w/2-.6),y,d*.4],[side*(w/2-.6),y+rise*.8,0]]
  const triangle=new T.BufferGeometry();triangle.setAttribute('position',new T.Float32BufferAttribute((side>0?[0,2,1]:[0,1,2]).flatMap(i=>ps[i]),3));triangle.computeVertexNormals();g.add(triangle,'timber')
  g.box(0,y-.12,side*d*.46,w,.22,.32,'green')
 }
 g.box(0,y+rise+.1,0,w+.2,.22,.28,'tileEdge')
}
function shell(g:SceneGeometry,w:number,d:number,base:number,h:number,bays:number,p:Profile){
 if(p.gate)for(const side of [-1,1]){g.box(side*(w/2-w/(2*bays)),base+h*.46,0,w/bays*.92,h*.9,d*.9,'plaster');g.box(side*(w/2-w/(2*bays)),base+h*.46,d*.46,w/bays*.88,h*.6,.1,'timber')}
 const trim=p.plain?'bark':'green'
 if(!p.open)g.box(0,base+h*.46,0,w*.98,h*.9,d*.96,'plaster')
 for(const side of [-1,1]){
  for(let i=0;i<=bays;i++){
   const x=-w/2+w*i/bays
   g.cylinder(x,base+.12,side*d/2,.29,.24,'stone')
   g.cylinder(x,base+h/2,side*d/2,.18,h,p.plain?'bark':'timber',8)
   if(!p.plain){g.box(x,base+h-.15,side*d/2,.65,.22,.75,'green');g.box(x,base+h+.12,side*d/2,.95,.16,1.1,'green')}
   if(i===bays||p.open)continue
   const width=w/bays*.78,cx=x+w/bays/2
   g.box(cx,base+h*.44,side*(d/2+.035),width,h*.65,.12,p.plain?'bark':'timber')
   for(let j=0;j<5;j++)g.box(cx+(j-2)*width*.17,base+h*.49,side*(d/2+.11),.045,h*.54,.035,p.plain?'plaster':'green')
  }
  g.box(0,base+h-.4,side*d/2,w,.24,.3,trim)
 }
 for(const side of [-1,1])g.box(side*w/2,base+h-.4,0,.25,.24,d,trim)
}
export function addTraditionalArchitecture(g:SceneGeometry,b:Building,o:Frame){
 const p=traditionalProfiles[b.osm??''];if(!p)return false
 if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 const frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 const pieces=p.partition?heritageFootprintPieces(b,o):[{x:0,z:0,w:o.w,d:o.d}]
 for(const piece of pieces){
  let {w,d}=piece;const turn=d>w?Math.PI/2:0;if(turn)[w,d]=[d,w]
  g.frame=frame.clone().multiply(new T.Matrix4().makeTranslation(piece.x,0,piece.z)).multiply(new T.Matrix4().makeRotationY(turn))
  w*=.88;d*=.86
  const bays=p.partition?Math.max(2,Math.round(w/3)):p.bays,base=p.open?.2:.8
  if(!p.open)g.box(0,base/2,0,w+1.8,base,d+1.8,'stone')
  shell(g,w,d,base,p.h,bays,p)
  if(!p.open)for(let i=0;i<4;i++)g.box(0,base*(i+.5)/4,d/2+1.7-i*.35,Math.min(4,w*.25),base/4,.4,'stone')
  const rise=Math.min(4,d*.28),roof=(rw:number,rd:number,y:number,r:number)=>{
   if(p.roof==='gable')gableRoof(g,rw,rd,y,r)
   else if(p.roof==='pyramid'){
    const vertices:number[]=[],corners=[[-rw/2,y,-rd/2],[rw/2,y,-rd/2],[rw/2,y,rd/2],[-rw/2,y,rd/2]]
    for(let i=0;i<4;i++)vertices.push(...corners[i],0,y+r*1.4,0,...corners[(i+1)%4])
    const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.computeVertexNormals();g.add(geo,'tile');g.cylinder(0,y+r*1.4+.25,0,.15,.5,'tileEdge')
   }else palaceRoof(g,0,0,rw,rd,y,r,p.plain?'bark':'green')
  }
  roof(w+2.8,d+2.8,base+p.h,rise)
  if(p.tiers===2){
   const upper=base+p.h+rise*.53
   shell(g,w*.85,d*.82,upper,p.h*.62,bays,{...p,open:false,gate:false})
   roof(w*.85+2.8,d*.82+2.8,upper+p.h*.62,rise*1.2)
  }
 }
 g.frame=undefined;return true
}
