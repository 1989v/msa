import {execFileSync} from 'child_process'; import {readFileSync} from 'fs'; import {brotliDecompressSync} from 'zlib';
const [,,a,b]=process.argv, f=execFileSync('git',['diff','--name-only','--diff-filter=A',a,b,'--','portal-fe/public/dioramas/packs']).toString().trim().split('\n'); let ok=0;
for(const x of f){const r=Buffer.from(await (await fetch('https://place.1989v.com/dioramas/packs/'+x.split('/').pop(),{headers:{'User-Agent':'Mozilla/5.0 diorama-survey'}})).arrayBuffer()),raw=readFileSync(x); let y=raw; if(x.endsWith('.bin')) y=brotliDecompressSync(raw); if(r.equals(y)||r.equals(raw)) ok++; else console.log('differs',x,r.length,y.length)}
console.log(`served and identical ${ok} of ${f.length}`);
