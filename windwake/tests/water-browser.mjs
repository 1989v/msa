// Judges the water by the pixels the real renderer draws, not by shader text.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdir} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {connect} from './cdp.mjs';
const root=fileURLToPath(new URL('../../',import.meta.url)),target=new URL(process.argv[2]||'http://127.0.0.1:8791/');
const env={...process.env,CLAUDE_SCRATCHPAD:process.env.CLAUDE_SCRATCHPAD||`/private/tmp/windwake-water-browser-${process.pid}`};
const profile=`water-${process.pid}`,chrome=(...args)=>execFileSync('scripts/cdp-chrome.sh',args,{cwd:root,env,encoding:'utf8'}).trim();
await mkdir(env.CLAUDE_SCRATCHPAD,{recursive:true});
const probe=async()=>{
  const {Renderer}=await import(new URL('render.mjs',location.href)),{WORLD,heightAt}=await import(new URL('world.mjs',location.href)),{WATER}=await import(new URL('water.mjs',location.href));
  const canvas=document.createElement('canvas');canvas.style.cssText='position:fixed;inset:0;width:900px;height:600px';document.body.append(canvas);
  const r=new Renderer(canvas),gl=r.gl,W=WORLD.waterLevel,base=WINDWAKE.state();
  Object.assign(base,{enemies:[],effects:[],items:[],drops:[],projectiles:[],blocks:[]});base.village.clock=90;
  let frame=10;
  const settle=(x,y,z,camera)=>{base.player={...base.player,x,y,z};r.eyeInitialized=false;for(let i=0;i<40;i++)draw(1,camera);};
  const draw=(time,camera)=>{base.time=time;base.frame=++frame;r.render(base,{foliageFade:false,...camera},1/60);};
  const grab=()=>{const p=new Uint8Array(canvas.width*canvas.height*4);gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,p);return p;};
  const pixel=(p,x,y,z)=>{const s=r.project(x,y,z),i=Math.round(s.x/r.cssWidth*canvas.width),j=canvas.height-1-Math.round(s.y/r.cssHeight*canvas.height);
    if(!s.visible||i<0||j<0||i>=canvas.width||j>=canvas.height)return null;const k=(j*canvas.width+i)*4;return [p[k],p[k+1],p[k+2]];};
  const average=(points,camera)=>{const sum=[0,0,0];let n=0;for(let t=0;t<10;t++){draw(20+t*.7,camera);const p=grab();for(const q of points){const c=pixel(p,q[0],W,q[1]);if(c){n++;for(let i=0;i<3;i++)sum[i]+=c[i];}}}return {n,rgb:sum.map(v=>+(v/n).toFixed(1))};};
  const out={gpuError:0};

  // Depth: several points of each depth around one lake, seen from the same spot.
  const near=[],deep=[];
  for(let x=20;x<62;x+=.5)for(let z=-70;z<-18;z+=.5){const d=W-heightAt(x,z);if(Math.hypot(x-30,z+28)>14)continue;if(Math.abs(d-.3)<.03)near.push([x,z]);if(Math.abs(d-3)<.12)deep.push([x,z]);}
  const above={yaw:2.4,pitch:1.1,distance:16};settle(28,W+4,-26,above);
  out.shallow=average(near,above);out.deep=average(deep,above);

  // Angle: one deep patch from above and from near the surface.
  const open=[-290,-170],patch=[];for(let a=-3;a<=3;a+=.5)for(let b=-3;b<=3;b+=.5)patch.push([open[0]+a,open[1]+b]);
  out.openDepth=W-heightAt(...open);
  const high={yaw:0,pitch:1.15,distance:14},low={yaw:0,pitch:.08,distance:8};
  settle(open[0]-4,W+3,open[1]-6,high);out.above=average(patch,high);
  settle(open[0]-4,W+.6,open[1]-16,low);out.grazing=average(patch,low);

  // Drift: find the shift that best maps one frame onto a later one.
  settle(open[0]-6,W+2,open[1]-3,high);
  const side=44,gap=.14,field=t=>{draw(t,high);const p=grab(),v=new Float64Array(side*side);let m=0;
    for(let j=0;j<side;j++)for(let i=0;i<side;i++){const c=pixel(p,open[0]+(i-side/2)*gap,W,open[1]+(j-side/2)*gap);if(!c)throw new Error('patch left the screen');m+=v[j*side+i]=c[0]+c[1]+c[2];}
    m/=v.length;return v.map(x=>x-m);};
  const score=(a,b,dx,dz)=>{let ab=0,aa=0,bb=0;for(let j=6;j<side-6;j++)for(let i=6;i<side-6;i++){const u=a[j*side+i],w=b[(j+dz)*side+i+dx];ab+=u*w;aa+=u*u;bb+=w*w;}return ab/Math.sqrt(aa*bb);};
  const later=.8,total=[0,0];let trials=0;
  for(let k=0;k<8;k++){const t=40+k*1.37,a=field(t),b=field(t+later);let best=[-2,0,0];for(let dz=-6;dz<=6;dz++)for(let dx=-6;dx<=6;dx++){const s=score(a,b,dx,dz);if(s>best[0])best=[s,dx,dz];}
    total[0]+=best[1]*gap/later;total[1]+=best[2]*gap/later;trials++;}
  out.drift=total.map(v=>+(v/trials).toFixed(3));out.expectedDrift=WATER.wind.map(v=>+(v*WATER.speed).toFixed(3));

  // Loop: no frame step inside a full ripple cycle may stand out.
  const steps=[];let last=field(100);for(let i=1;i<=WATER.cycle*30;i++){const next=field(100+i/30);let d=0;for(let k=0;k<next.length;k++)d+=Math.abs(next[k]-last[k]);steps.push(d/next.length);last=next;}
  const sorted=[...steps].sort((a,b)=>a-b);out.step={median:+sorted[sorted.length>>1].toFixed(3),max:+sorted.at(-1).toFixed(3)};
  out.gpuError=gl.getError();r.dispose();canvas.remove();return out;
};
let c;
try{
  c=await connect(Number(chrome('start',profile,'--gl').split('\n').at(-1)));
  await c.send('Emulation.setDeviceMetricsOverride',{width:900,height:600,deviceScaleFactor:1,mobile:false});await c.send('Page.navigate',{url:target.href});
  for(let i=0;i<150;i++){await c.sleep(100);if(await c.evaluate('!!window.WINDWAKE&&document.readyState==="complete"'))break;}
  await c.evaluate(`window.waterProbe=null;window.waterFailure=null;(${probe})().then(r=>window.waterProbe=r,e=>window.waterFailure=String(e.stack||e));0`);
  let report=null;for(let i=0;i<600&&!report;i++){await c.sleep(200);const f=await c.evaluate('window.waterFailure');if(f)throw new Error(f);report=await c.evaluate('window.waterProbe');}
  assert.ok(report,'probe finished');console.log(JSON.stringify(report));
  const distance=(a,b)=>Math.hypot(...a.rgb.map((v,i)=>v-b.rgb[i]));
  const checks={
    depth:[report.shallow.n>30&&report.deep.n>30&&distance(report.shallow,report.deep)>25,`0.3m vs 3m colour distance ${distance(report.shallow,report.deep).toFixed(1)}`],
    angle:[report.above.n>30&&report.grazing.n>30&&distance(report.above,report.grazing)>25,`above vs grazing colour distance ${distance(report.above,report.grazing).toFixed(1)}`],
    drift:[Math.hypot(report.drift[0]-report.expectedDrift[0],report.drift[1]-report.expectedDrift[1])<.15,`moved ${report.drift} expected ${report.expectedDrift} m/s`],
    loop:[report.step.max<report.step.median*2,`largest frame step ${report.step.max} median ${report.step.median}`],
    gl:[report.gpuError===0,`gl error ${report.gpuError}`],
  };
  for(const [name,[ok,text]] of Object.entries(checks))console.log(ok?'PASS':'FAIL',name,text);
  const errors=c.events.filter(e=>e.method==='Runtime.exceptionThrown'||(e.method==='Log.entryAdded'&&e.params.entry.level==='error'));
  assert.equal(errors.length,0,JSON.stringify(errors).slice(0,400));
  assert.ok(Object.values(checks).every(([ok])=>ok),'water checks failed');console.log('WATER BROWSER PASS');
}finally{try{c?.close();}catch{}try{chrome('stop',profile);}catch{}}
