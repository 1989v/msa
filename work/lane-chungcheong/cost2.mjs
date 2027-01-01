// argv: port outdir siteId jobs...   job = name=ex,ey,ez,tx,ty,tz[:season[:hour]]   or   name=@hall[/side degrees[/distance factor[/rise]]][:season[:hour]]
import {writeFileSync} from 'fs'; const [,,port,out,site,...jobs]=process.argv,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const t=await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(),ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
let n=0; const wait=new Map(); ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id){wait.get(m.id)?.(m.result??m.error); wait.delete(m.id)} else if(m.method==='Runtime.exceptionThrown') console.log('EXC',m.params.exceptionDetails.exception?.description?.slice(0,300))};
const c=(method,params={})=>new Promise(r=>{wait.set(++n,r); ws.send(JSON.stringify({id:n,method,params}))}),ev=async x=>{const r=await c('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true}); if(r.exceptionDetails) console.log('ERR',r.exceptionDetails.exception?.description?.slice(0,400)); return r.result?.value};
const W=+(process.env.W??1500),H=+(process.env.H??900);
await c('Runtime.enable'); await c('Page.enable'); await c('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false}); await c('Page.navigate',{url:`http://localhost:${process.env.VPORT}/dioramas/tours/LICENSE.txt`}); await sleep(1500);
console.log(await ev(`(async()=>{document.body.innerHTML='<div id=h style="position:fixed;inset:0"></div>'; const {Stage}=await import('/src/pages/place/tour3d/diorama/stage.ts'),{dioramaUrls}=await import('/src/pages/place/tour3d/diorama/urls.ts'); window.S=await Stage.open(document.getElementById('h'),{urls:dioramaUrls('${site}'),small:${process.env.SMALL==='1'},signal:new AbortController().signal,onFrame(){},onTap(){},onLost(){window.lost=1}}); return S.diorama.nodes.length+' nodes'})()`));
if(!await ev('!!window.S')){console.log('scene did not open'); process.exit(1)}
await sleep(6000);
for(const j of jobs){ const [name,spec]=j.split('='); const m=await ev(`(async()=>{ const gl=S.renderer.getContext(),px=new Uint8Array(4),sleep=ms=>new Promise(r=>setTimeout(r,ms)); S.setTime(1,10); S.flight=null; const v=${JSON.stringify(spec)}; if(v==='home'){S.camera.position.copy(S.diorama.view.eye); S.controls.target.copy(S.diorama.view.target)} else {const [a,b,h,x,y,z]=v.split(',').map(Number); S.camera.position.set(a,h,-b); S.controls.target.set(x,z,-y)} S.controls.update(); await sleep(6000);
 const run=(n)=>{ const T=[]; for(let i=0;i<n;i++){ S.camera.position.x+=Math.sin(i*.2)*.3; const a=performance.now(); S.draw(a); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); T.push(performance.now()-a); S.last=performance.now(); S.slow=0;} T.sort((x,y)=>x-y); return [T[n>>1],T[Math.floor(n*.95)]].map(v=>+v.toFixed(2)) };
 run(10); const L={}; S.scene.traverse(o=>{ if(o.isMesh&&o.visible){ const n=o.name||o.parent?.name||'?'; (L[n.replace(/[0-9]+$/,'')]??=[]).push(o) } });
 const tri=o=>{const g=o.geometry,k=(g.index?g.index.count:g.attributes.position.count)/3; return k*(o.isInstancedMesh?o.count:1)};
 const mix=(f)=>{ const D=[],A=[]; for(let k=0;k<14;k++){ const x=run(7)[0]; f(false); const y=run(7)[0]; f(true); A.push(x); D.push(x-y) } const m=q=>q.sort((x,y)=>x-y)[q.length>>1]; return [m(A).toFixed(1),m(D).toFixed(1)] };
 const out=[]; for(const [n,q] of Object.entries(L)) if(q.reduce((s,o)=>s+tri(o),0)>9000) out.push([n,q.length,Math.round(q.reduce((s,o)=>s+tri(o),0)/1000)+'k',...mix(v=>q.forEach(o=>{o.visible=v}))]);
 const all=Object.values(L).flat(); out.push(['ALL',all.length,'',...mix(v=>all.forEach(o=>{o.visible=v}))]);
 const sh=S.renderer.shadowMap; out.push(['(shadow refresh off)',sh.autoUpdate,sh.needsUpdate,...mix(v=>{sh.enabled=v})]);
 return out.map(r=>r.join('  ')).join('\\n')})()`); console.log(site,name,m); }
ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${t.id}`);
