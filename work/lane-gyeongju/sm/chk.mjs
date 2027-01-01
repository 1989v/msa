import fs from 'fs'; import z from 'zlib';
const F='public/dioramas/packs/',P=JSON.parse(fs.readFileSync('src/pages/place/tour3d/diorama/packs.json')),T=JSON.parse(fs.readFileSync('src/pages/place/tour3d/diorama/parts.json'));
const head=f=>{const r=z.brotliDecompressSync(fs.readFileSync(F+f)); return JSON.parse(r.subarray(8,8+r.readUInt32LE(4)).toString('utf8'))};
const miss={}, wanted=new Set; let n=0, W=0;
for(const [id,f] of Object.entries(P)){ if(!fs.existsSync(F+f)){console.log('absent',id,f); continue} const h=head(f); n++; wanted.add(f).add(h.ground); Object.values(h.near??{}).forEach(x=>wanted.add(x)); for(const nd of h.nodes??[]) for(const [t] of nd.parts) if(!T[t]?.[0]) (miss[t]??=[]).push(id+':'+nd.name);
 if(id==='tour-132532') console.log('market nodes',h.nodes.length,'parts',h.nodes.flatMap(x=>x.parts.map(p=>p[0])),'mats',h.mats.length,'seen',h.seen)}
console.log('bases',n,'nameless parts',miss); const all=fs.readdirSync(F); console.log('files',all.length,'wanted',wanted.size,'left over',all.filter(f=>!wanted.has(f)).length,'absent',[...wanted].filter(f=>!all.includes(f)).length,'left over of the market',all.filter(f=>!wanted.has(f)&&/sm-|132532/.test(f)));
console.log('wanted MB',[...wanted].reduce((s,f)=>s+(fs.existsSync(F+f)?fs.statSync(F+f).size:0),0)/1048576);
