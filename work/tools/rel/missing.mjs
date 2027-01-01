import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'
const D='public/dioramas/packs', J=JSON.parse(fs.readFileSync('src/pages/place/tour3d/diorama/packs.json')), files=new Set(fs.readdirSync(D)), out={}
for(const [id,v] of Object.entries(J)){ const f=typeof v==='string'?v:(v.base??v.file??v[0]); const p=path.join(D,f); if(!fs.existsSync(p)){ out[id]='no base '+f; continue } let b=fs.readFileSync(p); try{ b=zlib.brotliDecompressSync(b) }catch{} const s=b.toString('latin1'); const w=[...new Set(s.match(/hall-[A-Za-z0-9-]+\.[0-9a-f]{12}(\.dio\.bin)?/g)??[])].map(x=>x.endsWith('.bin')?x:x+'.dio.bin'); const m=w.filter(x=>!files.has(x)); if(m.length) out[id]=m.length }
console.log(out)
