import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
type Building={ring:number[];name?:string;osm?:string;height?:number}
export const fullJeongjeon=[-146.36,-446.72,-142.47,-455.94,-133.49,-452.22,-132.57,-454.41,-64.62,-426.2,-65.54,-424,-57.78,-420.78,-61.66,-411.55,-62.57,-409.39,-147.27,-444.55,-146.36,-446.72]
export function landmarkFrame(ring:number[]){
  let longest=0,angle=0
  for(let i=2;i<ring.length;i+=2){const dx=ring[i]-ring[i-2],dz=ring[i+1]-ring[i-1],l=dx*dx+dz*dz;if(l>longest){longest=l;angle=Math.atan2(-dz,dx)}}
  // Keep the southern facade on positive local Z across reversed OSM rings.
  if(Math.cos(angle)<0)angle+=angle>0?-Math.PI:Math.PI
  const c=Math.cos(angle),s=Math.sin(angle),local=ring.map((_,i)=>i%2? s*ring[i-1]+c*ring[i]:c*ring[i]-s*ring[i+1]),xs=local.filter((_,i)=>i%2===0),zs=local.filter((_,i)=>i%2===1)
  const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
  return {ring:local.map((v,i)=>v-(i%2?z:x)),w:Math.max(...xs)-Math.min(...xs),d:Math.max(...zs)-Math.min(...zs),x:c*x+s*z,z:-s*x+c*z,angle}
}
function clip(r:number[],limit:number,less:boolean){
  const out:number[]=[]
  for(let i=0;i<r.length;i+=2){const j=(i+2)%r.length,a=r[i],b=r[j],za=r[i+1],zb=r[j+1],inside=less?a<=limit:a>=limit,next=less?b<=limit:b>=limit
    if(inside)out.push(a,za)
    if(inside!==next)out.push(limit,za+(zb-za)*(limit-a)/(b-a))
  }return out
}
function ddp(g:SceneGeometry,b:Building){
  const o=landmarkFrame(b.ring);g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
  const r=o.ring.slice(0,-2),n=r.length/2,sections=[[6,.9],[9,1],[17,1.015],[24,.98],[28,.69],[30,.3],[31,.02]],vertices:number[]=[],indices:number[]=[]
  // Retain the mapped asymmetric contour and its open recesses; only vertical
  // sections are inferred from the inspected KTO street photograph.
  g.polygon(r,6,'towerGlass')
  for(const [y,scale] of sections)for(let i=0;i<n;i++)vertices.push(r[i*2]*scale,y,r[i*2+1]*scale)
  for(let j=0;j<sections.length-1;j++)for(let i=0;i<n;i++){const a=j*n+i,b=j*n+(i+1)%n,c=b+n,d=a+n;indices.push(a,c,b,a,d,c)}
  let area=0;for(let i=0;i<n;i++){const j=(i+1)%n;area+=r[i*2]*r[j*2+1]-r[j*2]*r[i*2+1]}
  if(area<0)for(let i=0;i<indices.length;i+=3)[indices[i+1],indices[i+2]]=[indices[i+2],indices[i+1]]
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setIndex(indices);geo.computeVertexNormals();g.add(geo,'towerMetal')
  g.polygon(r.map(v=>v*.02),0,'towerMetal',31)
  // Thin silver courses read as panel joints, with clearance from the shell.
  for(const [y,scale] of sections.slice(2,-1))for(let i=0;i<n;i++){
    const j=(i+1)%n,dx=(r[j*2]-r[i*2])*scale,dz=(r[j*2+1]-r[i*2+1])*scale
    g.box((r[j*2]+r[i*2])*scale/2,y+.06,(r[j*2+1]+r[i*2+1])*scale/2,Math.hypot(dx,dz),.07,.1,'stone',Math.atan2(-dz,dx))
  }
  g.frame=undefined
}
function museum(g:SceneGeometry,b:Building){
  const o=landmarkFrame(b.ring);g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
  // Main block envelope is mapped; official maximum height is 43.08m.
  const gap=68,centre=-o.w*.16,left=clip(o.ring,centre-gap/2,true),right=clip(o.ring,centre+gap/2,false)
  g.polygon(left,43.08,'plaster');g.polygon(right,43.08,'plaster')
  for(const [ring,h] of [[left,43.08],[right,43.08]] as [number[],number][]){
    for(let y=4;y<h;y+=4)g.polygon(ring.map(v=>v*1.002),.13,'stone',y)
  }
  // High bridge leaves an actual tall open central passage, never a painted door.
  g.box(centre,37.5,0,gap+4,11.16,o.d*.85,'plaster')
  for(const ring of [left,right])for(let x=-o.w/2+2;x<o.w/2-2;x+=5){
    const zs:number[]=[]
    for(let i=0;i<ring.length;i+=2){const j=(i+2)%ring.length,a=ring[i],b=ring[j];if((a<=x&&b>x)||(b<=x&&a>x))zs.push(ring[i+1]+(ring[j+1]-ring[i+1])*(x-a)/(b-a))}
    if(zs.length<2)continue
    const front=Math.max(...zs)
    g.box(x,13,front+.12,4.6,6,.3,'towerGlass')
    g.box(x,13,front+.31,.16,6.3,.2,'stone')
  }
  g.cylinder(o.w*.1,44.5,-o.d*.05,12,2.8,'towerMetal',24)
  g.frame=undefined
}
function shrine(g:SceneGeometry,b:Building){
  const main=b.name==='정전',o=landmarkFrame(main?fullJeongjeon:b.ring),w=o.w,d=o.d
  g.frame=new T.Matrix4().makeRotationY(o.angle);g.frame.setPosition(o.x,0,o.z)
  g.box(0,.65,0,w+5,1.3,d+7,'stone')
  g.box(0,3.9,0,w*.98,5.2,d*.7,'timber')
  const bays=main?19:Math.max(3,Math.round(w/4)),depth=d*.38
  for(const side of [-1,1])for(let i=0;i<=bays;i++){
    const x=-w/2+w*i/bays
    g.cylinder(x,3.9,side*depth,.22,5.2,'timber')
    if(i<bays){const door=x+w/bays/2;g.box(door,3.7,side*(depth+.08),w/bays*.82,3.8,.16,'timber');g.box(door,4,side*(depth+.18),w/bays*.79,.1,.1,'bark')}
  }
  // Jongmyo uses a simple long pitched roof, with no palace hip or second tier.
  const shape=new T.Shape();shape.moveTo(-d*.58,0);shape.lineTo(-d*.3,.65);shape.lineTo(0,3);shape.lineTo(d*.3,.65);shape.lineTo(d*.58,0);shape.lineTo(d*.58,-.2);shape.lineTo(-d*.58,-.2);shape.closePath()
  const roof=new T.ExtrudeGeometry(shape,{depth:w+3,bevelEnabled:false});roof.rotateY(Math.PI/2);roof.translate(-(w+3)/2,6.5,0);g.add(roof,'tile')
  g.box(0,9.55,0,w+3,.2,.3,'tileEdge')
  for(let x=-w/2;x<w/2;x+=.65)for(const side of [-1,1]){const a=new T.Vector3(x,9.55,0),b=new T.Vector3(x,6.6,side*d*.58),axis=b.clone().sub(a),m=new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.clone().normalize()),new T.Vector3(1,1,1));g.add(new T.CylinderGeometry(.045,.045,axis.length(),4),'tileEdge',m)}
  for(let i=0;i<6;i++)g.box(0,(i+.5)*1.3/6,d/2+3.3-i*.45,5,1.3/6,.5,'stone')
  g.frame=undefined
}
export function addSeoulLandmark(g:SceneGeometry,b:Building,siteId:string){
  if(b.osm==='relation/10647068'){ddp(g,b);return true}
  if(b.osm==='way/168364800'){museum(g,b);return true}
  if(siteId==='tour-126510'&&/^(정전|전사청|향대청|재궁|영녕전|공신당|칠사당|공민왕신당|외대문|남신문)$/.test(b.name??'')){shrine(g,b);return true}
  return false
}
