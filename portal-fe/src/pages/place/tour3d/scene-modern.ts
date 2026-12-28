import * as T from 'three'
import { SceneGeometry,palaceRoof,type MaterialKey } from './scene-geometry'
type Building={osm?:string;ring:number[];holes?:number[][];height?:number;levels?:number}
/** References are viewed only; none are distributed as texture maps.
 * KTO originals: refs/sources-extra.json (3/4/14/16/18/24/31/45/46/49).
 * Grand Greenhouse: https://english.seoul.go.kr/grand-greenhouse-in-changgyeonggung-palace/
 * MMCA/SeMA: https://sema.seoul.go.kr/en/visit/seosomun
 * Ssamziegil photos: https://ssamzi-gil.com/
 * Seoul Forest: https://parks.seoul.go.kr/ (linked botanical garden guide)
 * Pump hall: https://mediahub.seoul.go.kr/archives/1197178
 * Jungmyeongjeon: https://mediahub.seoul.go.kr/archives/1504110
 * SeMA: https://mediahub.seoul.go.kr/archives/2017370
 * Theater: https://futureheritage.seoul.go.kr/futureHeritageMeet/futureHeritage/view.do?htNo=386
 * Yun memorial: https://commons.wikimedia.org/wiki/File:Maeheon_Yun_Bong-gil_Memorial_Hall.jpg
 * All plans/voids retain OSM geometry; vertical subdivisions are photo estimates.
 */
export const modernProfiles:Record<string,{height:number;material:MaterialKey;form:string}>={
 'way/304260844':{height:6,material:'towerConcrete',form:'cable'},
 'way/626112515':{height:12,material:'timber',form:'sema'},
 'way/355626334':{height:15,material:'plaster',form:'theater'},
 'way/646147127':{height:8,material:'timber',form:'jung'},
 'way/369503543':{height:8,material:'stone',form:'yun'},
 'relation/14280713':{height:13,material:'modern',form:'ramp'},
 'way/856378840':{height:5,material:'towerGlass',form:'filterhouse'},
 'way/856378841':{height:3,material:'towerGlass',form:'butterfly'},
 'way/304321894':{height:7,material:'timber',form:'pump'},
 'way/170403825':{height:3.5,material:'towerGlass',form:'crystal'},
 'relation/19357693':{height:16,material:'plaster',form:'palace'},
 'way/381755268':{height:4,material:'plaster',form:'veranda'},
 'relation/14956894':{height:10,material:'modern',form:'courtyard'},
 'way/229891120':{height:24,material:'stone',form:'memorial'},
 'way/26281660':{height:17,material:'modern',form:'adventure'},
 'way/307148952':{height:5,material:'modern',form:'arcade'},
 'relation/16613430':{height:5,material:'modern',form:'amsa'},
 'relation/8757407':{height:6,material:'stone',form:'botanic'},
 'relation/2270998':{height:12,material:'stone',form:'royal'},
}
function localFrame(b:Building){
 let a=0,len=0;for(let i=2;i<b.ring.length;i+=2){const dx=b.ring[i]-b.ring[i-2],dz=b.ring[i+1]-b.ring[i-1],l=dx*dx+dz*dz;if(l>len){len=l;a=Math.atan2(-dz,dx)}}
 const c=Math.cos(a),s=Math.sin(a),xs:number[]=[],zs:number[]=[]
 for(let i=0;i<b.ring.length;i+=2){xs.push(c*b.ring[i]-s*b.ring[i+1]);zs.push(s*b.ring[i]+c*b.ring[i+1])}
 const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2,m=new T.Matrix4().makeRotationY(a);m.setPosition(c*x+s*z,0,-s*x+c*z)
 return {m,w:Math.max(...xs)-Math.min(...xs),d:Math.max(...zs)-Math.min(...zs)}
}
function beam(g:SceneGeometry,a:T.Vector3,b:T.Vector3,r:number,mat:MaterialKey){const axis=b.clone().sub(a),m=new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.clone().normalize()),new T.Vector3(1,1,1));g.add(new T.CylinderGeometry(r,r,axis.length(),5),mat,m)}
/** Facade follows EACH mapped edge, so courtyard windows never fill the court. */
function windows(g:SceneGeometry,ring:number[],h:number,pitch:number,mat:MaterialKey,wide=false){
 for(let i=2;i<ring.length;i+=2){const x=ring[i-2],z=ring[i-1],dx=ring[i]-x,dz=ring[i+1]-z,l=Math.hypot(dx,dz);if(l<3)continue
  const count=Math.floor(l/pitch),a=Math.atan2(-dz,dx)
  for(let k=0;k<count;k++)for(let y=2;y<h-1;y+=3.5){const t=(k+.5)/count;g.box(x+dx*t,y,z+dz*t,wide?Math.max(1,pitch-.4):1.25,1.8,.13,mat,a)}
 }
}
function gable(g:SceneGeometry,w:number,d:number,h:number,rise:number,mat:MaterialKey){const s=new T.Shape([new T.Vector2(-d/2,h),new T.Vector2(0,h+rise),new T.Vector2(d/2,h)]),roof=new T.ExtrudeGeometry(s,{depth:w,bevelEnabled:false});roof.rotateY(Math.PI/2);roof.translate(-w/2,0,0);g.add(roof,mat)}
function archWindow(g:SceneGeometry,x:number,y:number,z:number,w:number,h:number){const r=w/2,shape=new T.Shape();shape.moveTo(-r,0);shape.lineTo(r,0);shape.lineTo(r,h-r);for(let i=0;i<=12;i++){const a=Math.PI*i/12;shape.lineTo(Math.cos(a)*r,h-r+Math.sin(a)*r)}shape.closePath();const geo=new T.ExtrudeGeometry(shape,{depth:.1,bevelEnabled:false});geo.translate(x,y,z);g.add(geo,'towerGlass')}
function archSpandrel(g:SceneGeometry,x:number,y:number,z:number,w:number,h:number){const r=w/2,s=new T.Shape();s.moveTo(-r,h);s.lineTo(r,h);s.lineTo(r,h-r);for(let i=0;i<=12;i++){const a=Math.PI*i/12;s.lineTo(Math.cos(a)*r,h-r+Math.sin(a)*r)}s.closePath();const geo=new T.ExtrudeGeometry(s,{depth:.4,bevelEnabled:false});geo.translate(x,y,z-.2);g.add(geo,'timber')}
/** Clip each triangulated roof slope to the real contour; never bridge notches. */
function contourRoof(g:SceneGeometry,b:Building,frame:T.Matrix4,d:number,h:number,rise:number,mat:MaterialKey){
 const inverse=frame.clone().invert(),outer=b.ring.slice(0,-2).reduce<T.Vector2[]>((a,_,i)=>{if(i%2===0){const v=new T.Vector3(b.ring[i],0,b.ring[i+1]).applyMatrix4(inverse);a.push(new T.Vector2(v.x,v.z))}return a},[])
 const holes=(b.holes??[]).map(r=>r.slice(0,-2).reduce<T.Vector2[]>((a,_,i)=>{if(i%2===0){const v=new T.Vector3(r[i],0,r[i+1]).applyMatrix4(inverse);a.push(new T.Vector2(v.x,v.z))}return a},[])),all=[...outer,...holes.flat()],triangles=T.ShapeUtils.triangulateShape(outer,holes),verts:number[]=[]
 for(const triangle of triangles)for(const side of [-1,1]){
  const poly=triangle.map(i=>all[i]),clipped:T.Vector2[]=[]
  for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],ia=side*a.y>=0,ib=side*b.y>=0;if(ia)clipped.push(a);if(ia!==ib)clipped.push(a.clone().lerp(b,-a.y/(b.y-a.y)))}
  for(let i=1;i<clipped.length-1;i++)for(const q of [clipped[0],clipped[i+1],clipped[i]])verts.push(q.x,h+rise*Math.max(0,1-Math.abs(q.y)/(d/2)),q.y)
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(verts,3));geo.computeVertexNormals();g.add(geo,mat)
}
export function addModernSight(g:SceneGeometry,b:Building){
 const p=b.osm?modernProfiles[b.osm]:undefined;if(!p)return false
 const h=p.height,frame=localFrame(b),previous=g.frame,{w,d}=frame
 // Exact shell and every OSM void are retained. Roof base follows same outline.
 g.polygon(b.ring,['veranda','jung'].includes(p.form)?.7:h,p.material,0,b.holes)
 if(p.form!=='veranda')windows(g,b.ring,h,p.form==='memorial'?7:4,p.form==='crystal'?'towerWhite':'towerGlass',p.form==='courtyard')
 for(const hole of b.holes??[])windows(g,hole,h,4,'towerGlass',true)
 g.frame=frame.m
 switch(p.form){
 case 'cable':{
  // Dedicated station photo (10-more): pale pavilion and open elevated machinery hood.
  g.box(0,h+.4,0,w,.8,d,'towerMetal');g.box(w*.15,h+2.5,0,w*.45,4,d*.75,'towerSoffit')
  const canopy=new T.BoxGeometry(w*.6,.25,d*.9);canopy.rotateZ(-.16);canopy.translate(w*.14,h+4.6,0);g.add(canopy,'towerMetal')
  for(const side of [-1,1])g.box(w*.35,h+2.1,side*d*.36,.25,4.2,.25,'towerMetal');break}
 case 'sema':
  // Preserved 1928 courthouse facade: 3 stone arches and 5 upper arched bays.
  for(const side of [-1,1]){g.box(0,1.9,side*d*.49,w,3.8,.5,'stone');for(const y of [4.1,11.8])g.box(0,y,side*d*.49,w,.3,.6,'stone')
   for(let i=-1;i<=1;i++)archWindow(g,i*4,0,side*d*.51,3.3,3.8)
   for(let i=-2;i<=2;i++)archWindow(g,i*2.1,8,side*d*.51,1.7,2.4)}break
 case 'theater':{
  // Preserved pale baroque skin + clearly separate contemporary glass bowl.
  g.box(0,15.4,0,w,.7,d,'stone')
  for(const side of [-1,1])for(let x=-w*.43;x<w*.44;x+=3){archWindow(g,x,7,side*d*.5,1.5,3.2);archWindow(g,x,11.2,side*d*.5,1.3,2.5);g.box(x+1.1,9.3,side*d*.51,.18,10,.24,'stone')}
  const bowl=new T.CylinderGeometry(1,.72,5,40,1,true);bowl.scale(w*.38,1,d*.35);bowl.translate(0,18,0);g.add(bowl,'towerGlass')
  const rim=new T.TorusGeometry(1,.045,5,40);rim.rotateX(Math.PI/2);rim.scale(w*.38,1,d*.35);rim.translate(0,20.5,0);g.add(rim,'towerMetal');break}
 case 'jung':{
  // 2 storey brick arcades open in front of the smaller enclosed rooms.
  g.box(0,4,0,w*.73,8,d*.72,'timber');contourRoof(g,b,frame.m,d,8.15,1,'tile')
  for(const side of [-1,1])for(const base of [.7,4.5]){const n=Math.max(3,Math.round(w/3.4)),pitch=w/n;for(let i=0;i<n;i++){const x=-w/2+pitch*(i+.5);g.box(x-pitch/2,base+1.7,side*d*.48,.35,3.4,.45,'timber');archSpandrel(g,x,base,side*d*.48,pitch-.35,3.4);for(let j=-1;j<=1;j++)g.box(x+j*.65,base+.5,side*d*.48,.09,.9,.1,'plaster')}g.box(0,base+.06,side*d*.48,w,.2,.8,'stone')}
  break}
 case 'yun':
  // Central tall tiled roof, two lower flanking roofs and 3 arched front doors.
  palaceRoof(g,0,0,w*.64,d,8,5,'stone');for(const side of [-1,1])palaceRoof(g,side*w*.4,0,w*.2,d*.8,7,3,'stone')
  for(let i=-1;i<=1;i++)archWindow(g,i*3.5,0,-d*.5,i===0?3.2:2.3,i===0?5:4);break
 case 'ramp':{
  // The actual central courtyard is open; its circulation rises continuously.
  g.frame=previous
  for(const ring of b.holes??[]){const total=ring.reduce((v,_,i)=>i>=2&&i%2===0?v+Math.hypot(ring[i]-ring[i-2],ring[i+1]-ring[i-1]):v,0);let travelled=0
   for(let level=0;level<3;level++){travelled=0;for(let i=2;i<ring.length;i+=2){const dx=ring[i]-ring[i-2],dz=ring[i+1]-ring[i-1],length=Math.hypot(dx,dz),n=Math.max(1,Math.ceil(length/1.5));for(let j=0;j<n;j++){const t=(j+.5)/n,y=.8+level*3.8+(travelled+length*t)/total*3.8;g.box(ring[i-2]+dx*t,y,ring[i-1]+dz*t,length/n+.02,.2,1.4,'stone',Math.atan2(-dz,dx));g.box(ring[i-2]+dx*t,y+.8,ring[i-1]+dz*t,length/n,.07,.08,'towerMetal',Math.atan2(-dz,dx))}travelled+=length}}}
  g.frame=frame.m;break}
 case 'filterhouse':case 'butterfly':
  // Reused waterworks glasshouses, two adjacent mapped structures, distinct heights.
  contourRoof(g,b,frame.m,d,h,p.form==='filterhouse'?3.7:1.7,'towerGlass')
  for(let x=-w*.47;x<=w*.47;x+=1.3)for(const side of [-1,1])beam(g,new T.Vector3(x,h,side*d*.48),new T.Vector3(x,h+(p.form==='filterhouse'?3.7:1.7),0),.05,'towerMetal')
  break
 case 'pump':
  // Red brick former pumping hall: flat parapet and narrow high horizontal glazing.
  g.box(0,h+.1,0,w,.2,d,'stone');
  for(const side of [-1,1]){g.box(0,h-1,side*d*.5,w*.85,.75,.15,'towerGlass');g.box(0,1.8,side*d*.5,1.6,3.6,.18,'towerGlass')}
  break
 case 'palace':{
  // Tall Ionic portico, central pediment, rooftop balustrade and chimneys.
  g.box(0,3,0,w+1,6,d+1,'stone')
  for(const side of [-1,1]){
   for(let x=-w*.45;x<=w*.45;x+=3.6){g.cylinder(x,10.8,side*d*.47,.38,10.4,'plaster',12);g.box(x,16.1,side*d*.47,1,.4,1,'plaster')}
   g.box(0,16.6,side*d*.47,w,.8,1,'plaster')
   for(let x=-w*.48;x<w*.49;x+=1.25)g.box(x,17.9,side*d*.47,.16,1,.18,'plaster')
   g.box(0,18.5,side*d*.47,w,.18,.35,'plaster')
  }
  const s=new T.Shape([new T.Vector2(-w*.15,16.9),new T.Vector2(0,20),new T.Vector2(w*.15,16.9)]),ped=new T.ExtrudeGeometry(s,{depth:1,bevelEnabled:false});ped.translate(0,0,-d/2);g.add(ped,'plaster')
  for(const x of [-w*.35,w*.35])for(const z of [-d*.28,d*.28])g.box(x,18.4,z,1.3,3,1.3,'plaster')
  break}
 case 'veranda':
  // Korean roof above western verandah columns; inner core leaves open edges.
  // Remove no mapped plan: the low platform represents the outside veranda.
  g.box(0,2.6,0,w*.72,3.8,d*.63,'timber');gable(g,w+1,d+1,4.7,2,'tile')
  for(const side of [-1,1])for(let x=-w*.46;x<w*.49;x+=2.4){g.cylinder(x,2.4,side*d*.46,.13,4.2,'green',8);g.box(x,1,side*d*.46,2,.08,.08,'gold')}
  break
 case 'crystal':{
  contourRoof(g,b,frame.m,d,h,2.8,'towerGlass')
  // White iron framing follows the actual facades, not the bounding rectangle.
  g.frame=previous
  for(let i=2;i<b.ring.length;i+=2){const a=new T.Vector3(b.ring[i-2],h,b.ring[i-1]),z=new T.Vector3(b.ring[i],h,b.ring[i+1]);beam(g,a,z,.06,'towerWhite');const n=Math.ceil(a.distanceTo(z));for(let j=0;j<n;j++){const q=a.clone().lerp(z,j/n);beam(g,new T.Vector3(q.x,0,q.z),q,.04,'towerWhite')}}
  g.frame=frame.m;break}
 case 'courtyard':
  // Low pale gallery cluster: openings are OSM courtyard holes, flat roofs.
  g.frame=previous;g.polygon(b.ring,.25,'towerMetal',h,b.holes);g.frame=frame.m;break
 case 'memorial':
  // Monumental stone cornice, tall portal and recessed colonnaded galleries.
  g.frame=previous;g.polygon(b.ring,.5,'stone',h-.25,b.holes);g.frame=frame.m
  for(const side of [-1,1])for(let x=-w*.42;x<=w*.42;x+=6)g.box(x,h*.5,side*d*.47,1.4,h*.88,1.4,'plaster')
  g.box(0,h*.58,-d*.49,w*.12,h*.75,.35,'tile');g.box(0,h*.97,-d*.48,w*.2,1.2,1,'stone');break
 case 'adventure':{
  // Distinctive glass barrel vault, steel ribs. The mapped podium is much wider.
  const rw=w*.64,rd=d*.68,vertices:number[]=[]
  for(let i=0;i<32;i++){const a=Math.PI*i/32,b=Math.PI*(i+1)/32;const q=[[-rw/2,h+Math.sin(a)*rd*.4,Math.cos(a)*rd/2],[rw/2,h+Math.sin(a)*rd*.4,Math.cos(a)*rd/2],[rw/2,h+Math.sin(b)*rd*.4,Math.cos(b)*rd/2],[-rw/2,h+Math.sin(b)*rd*.4,Math.cos(b)*rd/2]];for(const k of [0,2,1,0,3,2])vertices.push(...q[k])}
  const roof=new T.BufferGeometry();roof.setAttribute('position',new T.Float32BufferAttribute(vertices,3));roof.computeVertexNormals();g.add(roof,'towerGlass')
  for(let x=-rw/2;x<=rw/2;x+=8)for(let i=0;i<24;i++){const a=Math.PI*i/24,b=Math.PI*(i+1)/24;beam(g,new T.Vector3(x,h+Math.sin(a)*rd*.4,Math.cos(a)*rd/2),new T.Vector3(x,h+Math.sin(b)*rd*.4,Math.cos(b)*rd/2),.22,'towerWhite')}
  break}
 case 'arcade':
  // Covered market aisle: translucent peaked canopy and repeated steel frames.
  gable(g,w,d*.65,h,2,'towerGlass');for(let x=-w/2;x<=w/2;x+=2.5)for(const side of [-1,1])beam(g,new T.Vector3(x,h,side*d*.325),new T.Vector3(x,h+2,0),.07,'towerMetal');break
 case 'amsa':
  palaceRoof(g,0,0,w,d,h,3,'bark');g.box(0,2,-d/2,w*.6,3.4,.12,'towerGlass');break
 case 'botanic':
  // Two storey masonry entrance range with glazed tropical pavilion behind.
  gable(g,w,d*.46,h,2.5,'towerGlass');
  for(let x=-w/2;x<=w/2;x+=2)for(const side of [-1,1])beam(g,new T.Vector3(x,h,side*d*.23),new T.Vector3(x,h+2.5,0),.06,'towerMetal')
  g.box(w*.27,h+4,0,w*.2,8,d*.35,'towerGlass');for(let x=w*.18;x<w*.38;x+=1.4)g.box(x,h+4,-d*.18,.1,8,.1,'towerWhite');break
 case 'royal':
  // Korean tiled eaves on the grey masonry exhibition building.
  palaceRoof(g,0,0,w,d,h,3,'stone');for(const side of [-1,1])for(let x=-w*.45;x<=w*.45;x+=4)g.box(x,h-1.5,side*d*.49,.25,3,.25,'plaster');break
 }
 g.frame=previous;return true
}
