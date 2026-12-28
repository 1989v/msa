import {addTraditionalArchitecture,heritageFootprintPieces,type Profile} from './scene-heritage-halls'
import {type SceneGeometry} from './scene-geometry'
type Building={osm?:string;ring:number[];holes?:number[][]}
type Frame={x:number;z:number;angle:number;w:number;d:number}
/** Exact OSM members only. KTO reference photographs inspected locally:
 * 98-ref0 aerial and 98-ref1..5 ground views (sources-extra.json): three
 * reconstructed open halls, single hipped-and-gabled roofs on stone terraces.
 * 83-0 shows Gyeongpodae open column rows and broad single-tier hip roof.
 * 92-2 shows the long open Cheongyeonru roof over the existing bridge deck.
 * KTO overviews 8553/7182/4454 identify sites; photo dates/camera positions
 * unknown. Roof plans are mapped; heights/hidden framing estimated. Images
 * are inspected reference only and never included as textures or billboards.
 */
export const regionalHeritageProfiles:Record<string,Profile>={
 'way/477417217':{bays:3,h:4.3,roof:'hip',open:true,foundation:1.1},
 'way/477417218':{bays:5,h:4.8,roof:'hip',open:true,foundation:1.2},
 'way/477417219':{bays:3,h:4.1,roof:'hip',open:true,foundation:1.1},
 'way/1521351851':{bays:5,h:3.8,roof:'hip',open:true,raised:.8},
 // Uam 73-more-244-2/3: teaching hall and paired courtyard dormitories.
 'way/788718685':{bays:5,h:3.5,roof:'hip',plain:true,foundation:1},
 'way/788718683':{bays:3,h:2.8,roof:'gable',plain:true},
 'way/788718684':{bays:3,h:2.8,roof:'gable',plain:true},
 'way/1420912958':{bays:10,h:3.3,roof:'hip',open:true,foundation:.25},
}
export function addRegionalHeritage(g:SceneGeometry,b:Building,o:Frame){
 if(b.osm==='way/116910966'){
  // AKS E0069100 / KHS 1123515780000: 3x3-bay gabled shrine,
  // projecting one-bay ritual porch and lower side corridors. The exact
  // mapped concavities remain empty; side roofs do not span the court.
  if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
  const pieces=heritageFootprintPieces(b,o),maxArea=Math.max(...pieces.map(p=>p.w*p.d))
  const c=Math.cos(o.angle),sn=Math.sin(o.angle)
  for(const p of pieces){
   const ring:number[]=[]
   for(const [x,z] of [[p.x-p.w/2,p.z-p.d/2],[p.x+p.w/2,p.z-p.d/2],[p.x+p.w/2,p.z+p.d/2],[p.x-p.w/2,p.z+p.d/2],[p.x-p.w/2,p.z-p.d/2]])ring.push(o.x+c*x+sn*z,o.z-sn*x+c*z)
   const main=p.w*p.d>maxArea*.75
   addTraditionalArchitecture(g,{...b,ring},{...o,x:o.x+c*p.x+sn*p.z,z:o.z-sn*p.x+c*p.z,w:p.w,d:p.d},{bays:main?3:2,h:main?4.8:2.7,roof:'gable',foundation:main?1.2:.65})
  }
  return true
 }
 const p=regionalHeritageProfiles[b.osm??'']
 return p?addTraditionalArchitecture(g,b,o,p):false
}
