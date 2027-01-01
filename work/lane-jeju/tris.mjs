import {readFileSync,existsSync} from 'fs';import {brotliDecompressSync as br} from 'zlib';import {homedir} from 'os';
const P=JSON.parse(readFileSync('../../src/pages/place/tour3d/diorama/packs.json')),D=['../../public/dioramas/packs/',homedir()+'/IdeaProjects/msa-diorama/portal-fe/public/dioramas/packs/'];
for(const k of process.argv.slice(2)){const f=D.map(d=>d+P[k]).find(existsSync);if(!f){console.log(k,'none');continue}
 const c=br(readFileSync(f)),i=c.indexOf('{"');let d=0,j=i,s=false;for(;j<c.length;j++){const h=c[j];if(s){if(h===92)j++;else if(h===34)s=false}else if(h===34)s=true;else if(h===123)d++;else if(h===125&&!--d)break}
 const H=JSON.parse(c.subarray(i,j+1).toString()),T=H.meshes.filter(m=>m.i).map(m=>[m.i/3*(m.inst?.n??1),m.name,m.i/3,m.inst?.n??1]).sort((a,b)=>b[0]-a[0]);
 console.log(k,(T.reduce((a,t)=>a+t[0],0)/1e6).toFixed(2)+'M',T.slice(0,7).map(t=>t[1]+':'+Math.round(t[0]/1e3)+'k='+t[2]+'x'+t[3]).join(' '))}
