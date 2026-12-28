import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
/** KPF: 555m taper and split crown; sections between measured endpoints are schematic. */
export function addLotteTower(g:SceneGeometry,ring:number[],height=555){
  const xs=ring.filter((_,i)=>i%2===0),zs=ring.filter((_,i)=>i%2===1)
  const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
  const radius=Math.min(43,Math.max(28,Math.min(Math.max(...xs)-Math.min(...xs),Math.max(...zs)-Math.min(...zs))*.48))
  const sections=[[0,1],[.15,.98],[.4,.85],[.65,.68],[.82,.5],[.94,.32],[1,.18]],vertices:number[]=[],n=32
  const point=(i:number,t:number,r:number):[number,number,number]=>{const a=i/n*Math.PI*2,c=Math.cos(a),s=Math.sin(a);return [x+Math.sign(c)*Math.pow(Math.abs(c),.65)*radius*r,height*t,z+Math.sign(s)*Math.pow(Math.abs(s),.65)*radius*r]}
  for(let j=0;j<sections.length-1;j++)for(let i=0;i<n;i++){
    if(j===sections.length-2&&(i===7||i===8||i===23||i===24))continue
    const [a,r]=sections[j],[b,q]=sections[j+1],p=[point(i,a,r),point(i+1,a,r),point(i+1,b,q),point(i,b,q)]
    for(const k of [0,2,1,0,3,2])vertices.push(...p[k])
  }
  const mesh=new T.BufferGeometry();mesh.setAttribute('position',new T.Float32BufferAttribute(vertices,3));mesh.computeVertexNormals();g.add(mesh,'towerGlass')
  for(let i=0;i<n;i+=2)for(let j=0;j<sections.length-1;j++){
    const a=new T.Vector3(...point(i,sections[j][0],sections[j][1])),b=new T.Vector3(...point(i,sections[j+1][0],sections[j+1][1])),axis=b.clone().sub(a)
    const m=new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.clone().normalize()),new T.Vector3(1,1,1))
    g.add(new T.CylinderGeometry(.18,.18,axis.length(),4),'towerMetal',m)
  }
  g.box(x,height*541/555,z,radius*.48,1.3,2,'towerMetal')
}
