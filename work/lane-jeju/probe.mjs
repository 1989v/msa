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

const body=`(async()=>{ const gl=S.renderer.getContext(),px=new Uint8Array(4),sleep=ms=>new Promise(r=>setTimeout(r,ms)); S.setTime(1,10); S.flight=null; S.camera.position.copy(S.diorama.view.eye); S.controls.target.copy(S.diorama.view.target); S.controls.update(); await sleep(6000);
 const run=(n=50)=>{ const T=[]; for(let i=0;i<n;i++){ S.camera.position.x+=Math.sin(i*.2)*.1; const a=performance.now(); S.draw(a); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); T.push(performance.now()-a); S.last=performance.now(); S.slow=0;} T.sort((x,y)=>x-y); return +T[n>>1].toFixed(1) };
 const out={}; run(10); out.all=run(); out.tris=S.renderer.info.render.triangles; out.calls=S.renderer.info.render.calls;
 const scene=S.scene??S.diorama.scene??S.diorama.root; const M=[]; scene.traverse(o=>{ if(o.isMesh) M.push(o) });
 const vis=o=>{ for(let p=o;p;p=p.parent) if(!p.visible) return false; return true };
 const groups={}; for(const m of M){ if(!vis(m)) continue; const g=m.geometry, t=(g.index?g.index.count:g.attributes.position.count)/3*(m.isInstancedMesh?m.count:1); const k=(m.name||'?').replace(/[0-9]+.*/,''); (groups[k]??={t:0,n:0,m:[]}); groups[k].t+=t; groups[k].n++; groups[k].m.push(m); }
 out.groups={}; for(const [k,g] of Object.entries(groups).sort((a,b)=>b[1].t-a[1].t).slice(0,9)){ g.m.forEach(m=>m.visible=false); out.groups[k]=[Math.round(g.t/1000)+'k',g.n,run(30)]; g.m.forEach(m=>m.visible=true); }
 out.combo={}; for(const ks of [['bambn','bambl'],['bambe','bambi','bplumes'],['bambn','bambl','bambe','bambi','bplumes'],Object.keys(groups)]){ ks.forEach(k=>groups[k]?.m.forEach(m=>m.visible=false)); out.combo[ks.slice(0,5).join('+')+ks.length]=run(30); ks.forEach(k=>groups[k]?.m.forEach(m=>m.visible=true)); } const d=S.renderer.domElement,w=d.width,h=d.height; S.renderer.setSize(w/4,h/4,false); out.sixteenth=run(); return JSON.stringify(out)})()`;
console.log(site,await ev(body));
ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${t.id}`);
