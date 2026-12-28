import { expect,it } from 'vitest'
import * as T from 'three'
import { fitSubjectCamera,subjectCorners } from './scene-camera-fit'
import { buildTourScene } from './scene'
import type { Site } from './types'
import ddp from '../../../../public/dioramas/tours/tour-2470006.json'
import museum from '../../../../public/dioramas/tours/tour-129703.json'
import shrine from '../../../../public/dioramas/tours/tour-126510.json'
import lotte from '../../../../public/dioramas/tours/tour-2492348.json'
import adventure from '../../../../public/dioramas/tours/tour-126498.json'
const cases=[['tour-2470006',ddp,'relation-10647068'],['tour-129703',museum,'way-168364800'],['tour-126510',shrine,'way-170403802'],['tour-2492348',lotte,'way-914963586'],['tour-126498',adventure,'way-914963586']] as const
for(const [width,height] of [[360,640],[360,440],[640,430]])for(const [id,data,focus] of cases)for(const selected of ['whole',focus])it(`${id} ${selected} fits actual footprint at ${width}x${height}`,()=>{
  const model=buildTourScene({id,radius:600} as Site,data),camera=new T.PerspectiveCamera(45,width/height,.5,20000),target=new T.Vector3(...model.camera.target),corners=subjectCorners(id,data,selected)
  camera.position.fromArray(model.camera.eye)
  if(selected!=='whole'){
    const box=new T.Box3().setFromPoints(corners),direction=camera.position.clone().sub(target).normalize()
    box.getCenter(target);camera.position.copy(target).addScaledVector(direction,130)
  }
  const direction=camera.position.clone().sub(target).normalize()
  expect(corners.length).toBeGreaterThanOrEqual(8)
  fitSubjectCamera(camera,target,corners);camera.lookAt(target);camera.updateMatrixWorld(true)
  expect(camera.position.clone().sub(target).normalize().dot(direction)).toBeCloseTo(1,10)
  for(const p of corners){const ndc=p.clone().project(camera);expect(Math.abs(ndc.x)).toBeLessThanOrEqual(.950001);expect(Math.abs(ndc.y)).toBeLessThanOrEqual(.950001);expect(ndc.z).toBeLessThan(1)}
  const before=camera.position.clone();expect(fitSubjectCamera(camera,target,corners,.950001)).toBe(false)
  expect(camera.position.distanceTo(before)).toBe(0);model.dispose()
})
it('keeps Adventure-only focus separate from tower overview',()=>{
  expect(subjectCorners('tour-126498',adventure,'way-26281660')).toHaveLength(0)
  expect(subjectCorners('tour-126498',adventure,'whole')).toHaveLength(16)
})
it('never changes an already fitting camera',()=>{
  const camera=new T.PerspectiveCamera(45,1,.5,20000),target=new T.Vector3();camera.position.set(0,2000,2000)
  expect(fitSubjectCamera(camera,target,[new T.Vector3(-10,0,0),new T.Vector3(10,10,0)])).toBe(false)
})
