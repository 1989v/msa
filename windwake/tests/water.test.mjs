import test from 'node:test';
import assert from 'node:assert/strict';
import {WORLD,heightAt} from '../world.mjs';
import {WATER,bakeWaterTile,waterTileOrigin,waterDrift,rippleTexture} from '../water.mjs';

const RANGE=WATER.maxDepth-WATER.minDepth,STEP=WORLD.chunkSize/WATER.texels;
const read=(tile,i,j)=>{const at=(j*WATER.texels+i)*4;return {depth:tile[at]/255*RANGE+WATER.minDepth,drift:[tile[at+1]/255*2-1,tile[at+2]/255*2-1]};};

test('baked depth matches the ground the player stands on, including negative chunks',()=>{
  let wet=0;
  for(const [cx,cz] of [[0,-1],[-5,-4],[5,-3],[-2,-14]]){
    const tile=bakeWaterTile(cx,cz,WORLD.chunkSize,WORLD.waterLevel,heightAt);
    for(let j=0;j<WATER.texels;j++)for(let i=0;i<WATER.texels;i++){
      const depth=WORLD.waterLevel-heightAt(cx*WORLD.chunkSize+(i+.5)*STEP,cz*WORLD.chunkSize+(j+.5)*STEP);
      const expected=Math.max(WATER.minDepth,Math.min(WATER.maxDepth,depth));
      assert.ok(Math.abs(read(tile,i,j).depth-expected)<=RANGE/255,`${cx},${cz} ${i},${j}`);if(depth>0)wet++;
    }
  }
  assert.ok(wet>500,`only ${wet} wet texels sampled`);
});

test('drift follows the wind offshore and never pushes into the bank',()=>{
  const speed=Math.hypot(...WATER.wind);
  assert.deepEqual(waterDrift(20,1,0),[...WATER.wind]);
  for(let a=0;a<Math.PI*2;a+=.2){
    const n=[Math.cos(a),Math.sin(a)],d=waterDrift(0,...n);
    assert.ok(Math.abs(d[0]*n[0]+d[1]*n[1])<1e-9,'at the waterline drift runs along the bank');
    assert.ok(Math.hypot(...d)<=speed+1e-9);
  }
});

test('streamed neighbourhood never shares a texture tile and wraps at negative chunks',()=>{
  for(const [px,pz] of [[0,0],[-3,-8],[12,-16]]){
    const seen=new Set();for(let x=-3;x<=3;x++)for(let z=-3;z<=3;z++)seen.add(waterTileOrigin(px+x,pz+z).join());
    assert.equal(seen.size,49);
  }
  assert.deepEqual(waterTileOrigin(-1,-9),waterTileOrigin(7,-1));
});

test('ripple texture tiles without a seam and has no overall tilt',()=>{
  const n=WATER.rippleSize,t=rippleTexture(),at=(i,j,c)=>t[((j%n)*n+i%n)*4+c];
  let inner=0,seam=0,sum=0;
  for(let j=0;j<n;j++){for(let i=0;i<n-1;i++)inner=Math.max(inner,Math.abs(at(i+1,j,0)-at(i,j,0)));seam=Math.max(seam,Math.abs(at(n,j,0)-at(n-1,j,0)));}
  for(let i=0;i<n*n;i++)sum+=t[i*4]-127.5;
  assert.ok(seam<=inner,`seam ${seam} inner ${inner}`);assert.ok(Math.abs(sum/(n*n))<1.5);
});
