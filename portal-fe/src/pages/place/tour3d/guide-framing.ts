import * as T from 'three';
import { osmKey } from './guide-mapping';
import type { GuideFaceRange } from './guide-picking';
import { fitSubjectCamera } from './scene-camera-fit';
import type { Site } from './types';

export interface GuideEnvelope { box: T.Box3; corners: T.Vector3[] }
/** Read only owned triangle intervals, once per requested guide. No roof raycasts,
 * proximity guesses, or per-frame geometry traversal. Supports indexed meshes. */
export function createGuideFraming(root: T.Object3D) {
  const cache = new Map<string, GuideEnvelope | undefined>();
  return (id: string): GuideEnvelope | undefined => {
    const key = osmKey(id);
    if (cache.has(key)) return cache.get(key);
    root.updateWorldMatrix(true, true);
    const box = new T.Box3(), vertex = new T.Vector3();
    root.traverse(object => {
      if (!(object instanceof T.Mesh)) return;
      const ranges = (object.userData.guideFaceRanges ?? []) as GuideFaceRange[];
      const position = object.geometry.getAttribute('position'), index = object.geometry.index;
      if (!position) return;
      for (const range of ranges) if (range.osm === key) {
        for (let i = range.start * 3; i < (range.start + range.count) * 3; i++) {
          vertex.fromBufferAttribute(position, index ? index.getX(i) : i).applyMatrix4(object.matrixWorld);
          box.expandByPoint(vertex);
        }
      }
    });
    const corners: T.Vector3[] = [];
    if (!box.isEmpty()) for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) corners.push(new T.Vector3(x,y,z));
    const result = corners.length ? { box, corners } : undefined;
    cache.set(key, result);
    return result;
  };
}
/** Preserve curated azimuths except the independently checked gate facade. */
export function guideCameraDirection(siteId: string, pose: { eye: readonly number[]; target: readonly number[] }) {
  if (['gyeongbokgung','tour-127642','tour-126509','tour-126517','tour-125906','tour-126166'].includes(siteId)) return new T.Vector3(20, 29, 68);
  if (siteId === 'tour-126511') return new T.Vector3(68, 32, 20);
  if (siteId === 'tour-2589349') return new T.Vector3(60, 28, 95);
  if (siteId === 'tour-126650') return new T.Vector3(10, 4, 16);
  if (siteId === 'tour-264311') return new T.Vector3(-42, 30, -90);
  if (siteId === 'tour-126514') return new T.Vector3(85, 35, 20);
  if (siteId === 'tour-128162') return new T.Vector3(19, 8, 56);
  return new T.Vector3(...pose.eye).sub(new T.Vector3(...pose.target));
}
/** Deterministic close composition from the actual rendered subject. */
export function focusGuideCamera(camera: T.PerspectiveCamera, target: T.Vector3, envelope: GuideEnvelope, direction: T.Vector3) {
  envelope.box.getCenter(target);
  camera.position.copy(target).add(direction.clone().normalize());
  fitSubjectCamera(camera, target, envelope.corners, .76);
  camera.lookAt(target); camera.updateMatrixWorld(true);
}
/** Explicit hero IDs only; same-name generic blocks never trigger close openings. */
export function openingGuide(site: Site, envelope: (id: string) => GuideEnvelope | undefined) {
  const primary: Record<string, string> = {
    'tour-128622': 'relation-10776430',
    'tour-126532': 'relation-16563734', // World Peace Gate in the park
    'tour-264311': 'way-210335697', // cathedral, not a generic street marker
    'tour-2589349': 'way-643248046', 'tour-128144': 'way-432721256',
    'tour-128162': 'relation-10647050', 'tour-126514': 'way-320783808',
    'tour-126650': 'way-860922356',
    'gyeongbokgung': 'way-170199428', 'tour-127642': 'way-380863259',
    'tour-126509': 'way-181574577', 'tour-126517': 'way-415700718',
    'tour-125906': 'way-58411110', 'tour-126166': 'way-244539247',
    'tour-126484': 'way-196072052', 'tour-126175': 'way-1512014366',
    'tour-126511': 'way-380863260',
    'tour-130152': 'way-196064787', // Seodaemun central building
    'tour-125555': 'relation-15611203', // Janganmun tower and its mapped court
    'tour-126397': 'way-666037082', // Gwanghallu raised gallery

  };
  const id = primary[site.id];
  if (id && site.points.some(p => p.id === id) && envelope(id)) return id;
  return undefined;
}

export function projectedEnvelope(camera: T.Camera, envelope: GuideEnvelope | undefined, width: number, height: number) {
  if (!envelope) return undefined;
  const points = envelope.corners.map(p => p.clone().project(camera));
  if (points.some(p => p.z < -1 || p.z > 1)) return undefined;
  const xs = points.map(p => (p.x+1)*width/2), ys = points.map(p => (1-p.y)*height/2);
  return { x: Math.min(...xs)-8, y: Math.min(...ys)-8, w: Math.max(...xs)-Math.min(...xs)+16, h: Math.max(...ys)-Math.min(...ys)+16 };
}

/** Actual coastal crop envelope, scanned once at mount, excluding the remote DEM
 * skirt. The scene's sea azimuth and datum are preserved during aspect fitting. */
export function overviewEnvelope(site: Site, root: T.Object3D): GuideEnvelope | undefined {
  if (site.id !== 'tour-126435' && site.id !== 'tour-128526') return undefined;
  // Wolji: exact pond extent (-213..-40, -47..135) plus the three
  // reconstructed hall plans on the west bank. Include water and foreground
  // around that group rather than fitting the entrance-centred whole crop.
  const wolji=site.id==='tour-128526';
  const box = new T.Box3(), vertex = new T.Vector3();
  root.updateWorldMatrix(true, true);
  root.traverse(object => {
    if (!(object instanceof T.Mesh)) return;
    const position = object.geometry.getAttribute('position');
    if (!position) return;
    for (let i=0;i<position.count;i++) {
      vertex.fromBufferAttribute(position,i).applyMatrix4(object.matrixWorld);
      if (wolji ? vertex.x>=-236 && vertex.x<=-25 && vertex.z>=-62 && vertex.z<=150 : Math.abs(vertex.x)<=site.radius && Math.abs(vertex.z)<=site.radius) box.expandByPoint(vertex);
    }
  });
  if (box.isEmpty()) return undefined;
  const corners:T.Vector3[]=[];
  for (const x of [box.min.x,box.max.x]) for (const y of [box.min.y,box.max.y]) for (const z of [box.min.z,box.max.z]) corners.push(new T.Vector3(x,y,z));
  return {box,corners};
}
