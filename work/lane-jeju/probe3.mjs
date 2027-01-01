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
 const run=(n=40)=>{ const T=[]; for(let i=0;i<n;i++){ S.camera.position.x+=Math.sin(i*.2)*.1; const a=performance.now(); S.draw(a); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); T.push(performance.now()-a); S.last=performance.now(); S.slow=0;} T.sort((x,y)=>x-y); return +T[n>>2].toFixed(1) };
 const scene=S.scene??S.diorama.scene??S.diorama.root; const M=[]; scene.traverse(o=>{ if(o.isMesh) M.push(o) }); const kind=m=>(m.name||'?').replace(/[0-9]+.*/,'');
 const list=[...new Set(M.map(m=>kind(m)+':'+m.renderOrder+':'+(m.material.transparent?'T':'')+(m.isInstancedMesh?'I':'')))].slice(0,60);
 const set=(f)=>M.forEach(m=>{ m.__o??=m.renderOrder; m.renderOrder=f?f(kind(m),m):m.__o });
 const A=k=>k.startsWith('bambn')||k.startsWith('bfence')?-9:k.startsWith('bambl')?-8:k.startsWith('bambe')?-7:0;
 const B=(k,m)=>A(k)||m.__o; const C=(k,m)=>k==='far'||k==='mount'?9:B(k,m);
 const hide=(f,on)=>M.forEach(m=>{ if(f(kind(m),m)) m.visible=on });
 const out={list}; run(10); for(const k of [0,1,2]){ set(null); (out.base??=[]).push(run()); set(B); (out.bambfirst??=[]).push(run()); set(C); (out.farlast??=[]).push(run()); set(null); }
 const back=(k,m)=>{ m.geometry.boundingSphere; return k==='leafmoor'||k==='mumy'||k==='poppy'||k==='tuft' }; hide(back,false); out.noflowers=[run(),run()]; hide(back,true);
 const G=(k)=>k==='bambi'||k==='bambo'; hide(G,false); out.nocrowns=[run(),run()]; hide(G,true); out.base.push(run());
 const d=S.renderer.domElement,w=d.width,h=d.height; out.size=[w,h]; return JSON.stringify(out)})()`;
console.log(site,await ev(body));
ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${t.id}`);
