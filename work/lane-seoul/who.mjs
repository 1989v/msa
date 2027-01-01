import {brotliDecompressSync as d} from 'node:zlib'; import {readFileSync as r,readdirSync,statSync} from 'node:fs';
const P='public/dioramas/packs/',m=JSON.parse(r('src/pages/place/tour3d/diorama/packs.json','utf8')); const q=process.argv.slice(2);
for(const [id,f] of Object.entries(m)){ let b; try{b=d(r(P+f))}catch(e){console.log(id,f,'missing');continue} const t=b.subarray(0,400000).toString('latin1'); for(const x of q) if(t.includes(x)) console.log(id,f,x,Math.round(statSync(P+f).size/1024)+'KB') }
