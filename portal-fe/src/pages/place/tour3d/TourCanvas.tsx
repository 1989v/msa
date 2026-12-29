import { tourMapUrl } from './map-version';
import { createGuideFraming, focusGuideCamera, guideCameraDirection, openingGuide, projectedEnvelope, overviewEnvelope } from './guide-framing';
import { namsanTower } from './namsan';
import { focusNamsanCamera, isNamsan, isNamsanTower, towerScreenStrip, avoidTowerLabel, overlaps } from './namsan-camera';
import { createGateLighting } from './guide-lighting';
import { focusGateCamera, isGateCloseView } from './guide-camera';
import { guideFromFace, tapGesture } from './guide-picking';
import { guideFootprints } from './guide-mapping';
import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { fittedSites, fitSubjectCamera, subjectCorners } from './scene-camera-fit';
import { pointTitle } from './heading';
import { buildTourScene } from './scene';
import type { Site } from './types';
import { insideMap, localMeters, type LocationFix } from './location';
export default function TourCanvas({
  site,
  selected,
  recommended,
  onSelect,
  fix,
  reset,
  season,
  hour,
  english,
  onBuildingGuides,
}: {
  site: Site;
  selected: string;
  recommended?: string;
  onSelect: (id: string) => void;
  fix: LocationFix | null;
  reset: number;
  season: number;
  hour: number;
  english: boolean;
  onBuildingGuides?: (available: boolean) => void;
}) {
  const latest = useRef({ fix, season, hour, selected, recommended });
  useEffect(() => {
    latest.current = { fix, season, hour, selected, recommended };
  }, [fix, season, hour, selected, recommended]);
  const labels = useRef(new Map<string, HTMLButtonElement>());
  const relabel = useRef<() => void>(() => {});
  const host = useRef<HTMLDivElement>(null);
  const focus = useRef<(id: string) => void>(() => {});
  const locate = useRef<(value: LocationFix | null) => void>(() => {});
  const settings = useRef<(season: number, hour: number) => void>(() => {});
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const element = host.current!;
    let disposed = false;
    let frame = 0;
    const abort = new AbortController();
    let cleanup = () => {};
    async function mount() {
      let renderer: THREE.WebGLRenderer | undefined;
      try {
        const response = await fetch(tourMapUrl(site.id), {
          signal: abort.signal,
        });
        if (!response.ok) throw new Error('Scene unavailable');
        const data: unknown = await response.json();
        if (disposed) return;
        renderer = new THREE.WebGLRenderer({ antialias: window.devicePixelRatio < 2, alpha: true });
        const scene = new THREE.Scene();
        const accent = getComputedStyle(element).getPropertyValue('--ko-accent-text').trim();
        const markerColor = new THREE.Color(accent || 'royalblue');
        const model = buildTourScene(site, data);
        scene.add(model.root);
        const footprints = guideFootprints(site, data);
        const envelope = createGuideFraming(model.root);
        const overview = overviewEnvelope(site, model.root);
        const legacyFraming = isNamsan(site.id) || fittedSites.includes(site.id) || site.id === 'tour-128622';
        const towerDatum = isNamsan(site.id) ? namsanTower(site.id) : undefined;
        const namsanBase = towerDatum ? new THREE.Vector3(towerDatum.x, towerDatum.y, towerDatum.z) : undefined;
        const selection = new THREE.Group();
        scene.add(selection);
        const selectionMaterial = new THREE.LineBasicMaterial({ color: markerColor });
        const selectionLines = new Map<string, THREE.LineLoop>();
        onBuildingGuides?.(footprints.size > 0);
        const camera = new THREE.PerspectiveCamera(45, 1, 0.5, Math.max(20000, site.radius * 30));
        camera.position.fromArray(model.camera.eye);
        const controls = new OrbitControls(camera, renderer.domElement);
        controls.target.fromArray(model.camera.target);
        controls.enableDamping = true;
        controls.minDistance = 10;
        controls.maxDistance = Math.max(2000, site.radius * 8);
        controls.maxPolarAngle = Math.PI * 0.48;
        const ambient = new THREE.HemisphereLight('white', 'dimgray', 2.2);
        const sun = new THREE.DirectionalLight('white', 2.5);
        scene.add(ambient, sun);
        const gateFootprint = site.id === 'tour-128622' ? footprints.get('relation-10776430') : undefined;
        const gateLighting = gateFootprint
          ? createGateLighting(renderer, scene, sun, model.root, gateFootprint, getComputedStyle(element).backgroundColor)
          : undefined;
        const draw = () => {
          frame = 0;
          if (disposed || document.hidden) return;
          controls.update();
          // Raise the near plane at distant views to improve coplanar ground depth
          // precision, while keeping it below 15% of clearance and 2% of range.
          const distance = camera.position.distanceTo(controls.target);
          const clearance = Math.max(0, camera.position.y);
          const near = THREE.MathUtils.clamp(Math.min(distance * 0.02, clearance * 0.15), 0.5, 12);
          if (Math.abs(camera.near - near) > 0.01) {
            camera.near = near;
            camera.updateProjectionMatrix();
          }
          camera.updateMatrixWorld(true);
          relabel.current();
          renderer!.render(scene, camera);
        };
        const invalidate = () => {
          if (!disposed && !frame) frame = requestAnimationFrame(draw);
        };
        controls.addEventListener('change', invalidate);
        const visible = () => {
          if (!document.hidden) invalidate();
        };
        document.addEventListener('visibilitychange', visible);
        const pinGroup = new THREE.Group();
        scene.add(pinGroup);
        const pins = site.points.map((point) => {
          const p = localMeters(point, site);
          const mesh = new THREE.Mesh(
            new THREE.SphereGeometry(Math.max(0.8, site.radius / 700), 8, 6),
            new THREE.MeshBasicMaterial({ color: markerColor }),
          );
          mesh.position.set(p.x, model.heightAt(p.x, p.z) + 9, p.z);
          mesh.userData.id = point.id;
          mesh.userData.radius = Math.max(0.8, site.radius / 700);
          pinGroup.add(mesh);
          return mesh;
        });
        let viewportWidth = element.clientWidth;
        let viewportHeight = element.clientHeight;
        const labelSizes = new Map<string, { w: number; h: number }>();
        // ResizeObserver delivers sizes after layout. No write/read layout cycle
        // occurs inside the animation loop, even when a label is out of view.
        const labelResize = new ResizeObserver((entries) => {
          for (const entry of entries) {
            const label = entry.target as HTMLButtonElement;
            const box = entry.borderBoxSize[0];
            labelSizes.set(label.dataset.pointId!, {
              w: box?.inlineSize || entry.contentRect.width,
              h: box?.blockSize || entry.contentRect.height,
            });
          }
          invalidate();
        });
        for (const label of labels.current.values()) labelResize.observe(label);
        let activeFocus = latest.current.selected;
        relabel.current = () => {
          const occupied: { x: number; y: number; w: number; h: number }[] = [];
          const strip = namsanBase ? towerScreenStrip(camera, namsanBase, viewportWidth, viewportHeight) : projectedEnvelope(camera, envelope(activeFocus), viewportWidth, viewportHeight);
          const ordered = [...pins].sort((a, b) => (b.userData.id === latest.current.selected ? 2 : Number(b.userData.id === latest.current.recommended)) - (a.userData.id === latest.current.selected ? 2 : Number(a.userData.id === latest.current.recommended)));
          if (namsanBase) ordered.sort((a, b) => Number(isNamsanTower(b.userData.id)) - Number(isNamsanTower(a.userData.id)));
          for (const pin of ordered) {
            // Keep the visible marker small at every zoom level. Label buttons and
            // the place list provide the full touch/keyboard target.
            const depth = -pin.position.clone().applyMatrix4(camera.matrixWorldInverse).z;
            const pixelRadius = pin.userData.id === activeFocus ? 3.5 : 2.5;
            const worldRadius = 2 * Math.max(camera.near, depth) * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) * pixelRadius / Math.max(1, viewportHeight);
            pin.scale.setScalar(worldRadius / pin.userData.radius);
            const label = labels.current.get(pin.userData.id);
            if (!label) continue;
            const labelAnchor = namsanBase && isNamsanTower(pin.userData.id) ? namsanBase.clone().add(new THREE.Vector3(0, 118.5, 0)) : pin.position;
            const inFront = labelAnchor.clone().applyMatrix4(camera.matrixWorldInverse).z < 0;
            const projected = labelAnchor.clone().project(camera);
            const { w, h } = labelSizes.get(pin.userData.id) || { w: 100, h: 44 };
            let x = (projected.x + 1) * viewportWidth / 2 - w / 2;
            let y = (1 - projected.y) * viewportHeight / 2 - h;
            if (pin.userData.id === latest.current.selected) {
              x = THREE.MathUtils.clamp(x, 4, Math.max(4, viewportWidth - w - 4));
              y = THREE.MathUtils.clamp(y, 4, Math.max(4, viewportHeight - h - 4));
            }
            const coversSubject = strip && overlaps({ x, y, w, h }, strip);
            const safe = coversSubject && activeFocus && pin.userData.id !== activeFocus ? undefined : avoidTowerLabel({ x, y, w, h }, strip, viewportWidth, viewportHeight);
            if (safe) { x = safe.x; y = safe.y; }
            const px = (projected.x + 1) * viewportWidth / 2, py = (1 - projected.y) * viewportHeight / 2;
            if (strip) pin.visible = inFront && !(strip && overlaps({ x: px - 8, y: py - 8, w: 16, h: 16 }, strip));
            const visible = inFront && Boolean(safe) && !(isGateCloseView(site.id, activeFocus) && pin.userData.id === activeFocus) && projected.z >= -1 && projected.z <= 1 && x >= 4 && y >= 4 && x + w <= viewportWidth - 4 && y + h <= viewportHeight - 4 && !occupied.some((box) => x < box.x + box.w + 4 && x + w + 4 > box.x && y < box.y + box.h + 4 && y + h + 4 > box.y);
            label.style.visibility = visible ? 'visible' : 'hidden';
            label.style.pointerEvents = visible ? 'auto' : 'none';
            label.tabIndex = visible ? 0 : -1;
            label.setAttribute('aria-hidden', String(!visible));
            if (visible) {
              label.style.transform = `translate(${x}px, ${y}px)`;
              occupied.push({ x, y, w, h });
            }
          }
        };
        const user = new THREE.Group();
        scene.add(user);
        const dot = new THREE.Mesh(
          new THREE.SphereGeometry(Math.max(5, site.radius / 120), 12, 8),
          new THREE.MeshBasicMaterial({ color: markerColor }),
        );
        const accuracy = new THREE.Mesh(
          new THREE.RingGeometry(0.98, 1, 64),
          new THREE.MeshBasicMaterial({
            color: markerColor,
            transparent: true,
            opacity: 0.65,
            side: THREE.DoubleSide,
          }),
        );
        accuracy.rotation.x = -Math.PI / 2;
        user.add(dot, accuracy);
        user.visible = false;
        locate.current = (value) => {
          invalidate();
          user.visible = false;
          if (!value) return;
          const p = localMeters(value, site);
          if (!insideMap(value, site)) return;
          user.position.set(p.x, model.heightAt(p.x, p.z) + 3, p.z);
          accuracy.scale.setScalar(Math.max(0.1, value.accuracy));
          dot.position.y = 8;
          user.visible = true;
        };
        focus.current = (id) => {
          activeFocus = id;
          const gate = isGateCloseView(site.id, id) ? footprints.get(id) : undefined;
          const renderedSubject = envelope(id);
          const subject = !namsanBase && !gate && !subjectCorners(site.id, data, id).length ? renderedSubject : undefined;
          gateLighting?.setActive(Boolean(gate));
          if (!renderedSubject && !gate && !namsanBase && footprints.has(id) && !selectionLines.has(id)) {
            const b = footprints.get(id)!;
            const point = site.points.find(p => p.id === id)!;
            const centre = localMeters(point, site);
            const y = model.heightAt(centre.x, centre.z) + 0.6;
            const vertices = [];
            for (let i = 0; i < b.ring.length; i += 2) vertices.push(new THREE.Vector3(b.ring[i], y, b.ring[i + 1]));
            const line = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(vertices), selectionMaterial);
            selection.add(line);
            selectionLines.set(id, line);
          }
          for (const [key, line] of selectionLines) line.visible = !renderedSubject && !gate && !namsanBase && key === id;
          for (const pin of pins) {
            pin.visible = !(gate && pin.userData.id === id);
            pin.scale.setScalar(1);
          }
          const pin = pins.find((item) => item.userData.id === id);
          if (namsanBase && (!pin || isNamsanTower(id))) {
            focusNamsanCamera(camera, controls.target, namsanBase, model.camera, isNamsanTower(id));
          } else if (subject) {
            const direction = guideCameraDirection(site.id, model.camera);
            focusGuideCamera(camera, controls.target, subject, direction);
          } else if (pin) {
            const lotte = ['tour-2492348','tour-126498'].includes(site.id) && (id === 'way-914963586' || /롯데월드타워|서울스카이|Lotte World Tower|Seoul Sky/i.test(site.points.find(p=>p.id===id)?.title??''));
            const tower = lotte;
            const towerHeight = 555;
            const verticalFov = THREE.MathUtils.degToRad(camera.fov);
            const horizontalFov = 2 * Math.atan(Math.tan(verticalFov / 2) * camera.aspect);
            const distance = tower && !lotte
              ? Math.max(360, (towerHeight * 0.65) / Math.sin(Math.min(verticalFov, horizontalFov) / 2))
              : Math.max(95, Math.min(180, site.radius * 0.22));
            const offset = camera.position.clone().sub(controls.target).normalize().multiplyScalar(distance);
            controls.target.set(pin.position.x, model.heightAt(pin.position.x, pin.position.z), pin.position.z);
            if (tower) controls.target.y = towerHeight / 2;
            camera.position.copy(controls.target).add(offset);
          } else {
            camera.position.fromArray(model.camera.eye);
            controls.target.fromArray(model.camera.target);
          }
          if (gate) {
            // This gate is built from the flat park datum (y=0). heightAt
            // samples the topmost mesh, including its roof, rather than terrain.
            focusGateCamera(camera, controls.target, gate, 0);
          } else fitSubjectCamera(camera, controls.target, !pin && overview ? overview.corners : subjectCorners(site.id, data, id), !pin && overview ? .9 : .95);
          controls.update();
          invalidate();
        };
        settings.current = (nextSeason, nextHour) => {
          invalidate();
          model.root.userData.setSeason?.(nextSeason);
          const angle = ((nextHour - 6) / 12) * Math.PI;
          sun.position.set(
            Math.cos(angle) * site.radius,
            Math.max(0.1, Math.sin(angle)) * site.radius,
            site.radius * 0.3,
          );
          gateLighting?.lightChanged();
          sun.intensity = nextHour < 6 || nextHour > 19 ? 0.65 : 2.5;
          ambient.intensity = nextHour < 6 || nextHour > 19 ? 1.35 : 2.2;
        };
        renderer.domElement.tabIndex = 0;
        renderer.domElement.setAttribute(
          'aria-label',
          english
            ? '3D map: arrow keys rotate, plus and minus zoom'
            : '3D 지도: 방향키로 회전, 더하기와 빼기로 확대 축소',
        );
        const keyboard = (event: KeyboardEvent) => {
          if (
            !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '-', '='].includes(event.key)
          )
            return;
          event.preventDefault();
          const offset = camera.position.clone().sub(controls.target);
          if (event.key === '+' || event.key === '=') offset.multiplyScalar(0.85);
          else if (event.key === '-') offset.multiplyScalar(1.15);
          else if (event.key === 'ArrowLeft' || event.key === 'ArrowRight')
            offset.applyAxisAngle(
              new THREE.Vector3(0, 1, 0),
              event.key === 'ArrowLeft' ? -0.15 : 0.15,
            );
          else offset.y = Math.max(10, offset.y + (event.key === 'ArrowUp' ? 20 : -20));
          camera.position.copy(controls.target).add(offset);
          controls.update();
        };
        renderer.domElement.addEventListener('keydown', keyboard);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
        element.appendChild(renderer.domElement);
        const resize = new ResizeObserver(() => {
          const width = element.clientWidth,
            height = element.clientHeight;
          viewportWidth = width;
          viewportHeight = height;
          renderer!.setSize(width, height);
          camera.aspect = width / Math.max(height, 1);
          camera.updateProjectionMatrix();
          if ((!activeFocus && overview) || envelope(activeFocus) || isGateCloseView(site.id, activeFocus) || isNamsan(site.id) || fittedSites.includes(site.id)) {
            focus.current(activeFocus);
          }
          invalidate();
        });
        resize.observe(element);
        const ray = new THREE.Raycaster();
        const gesture = tapGesture();
        const down = (event: PointerEvent) => gesture.down(event);
        const move = (event: PointerEvent) => gesture.move(event);
        const cancel = () => gesture.cancel();
        const click = (event: PointerEvent) => {
          if (!gesture.up(event)) return;
          const box = renderer!.domElement.getBoundingClientRect();
          ray.setFromCamera(
            new THREE.Vector2(
              ((event.clientX - box.left) / box.width) * 2 - 1,
              (-(event.clientY - box.top) / box.height) * 2 + 1,
            ),
            camera,
          );
          // Only the closest scene surface can select: never pick through another building.
          const surface = ray.intersectObject(model.root, true)[0];
          const pin = ray.intersectObjects(pins.filter(pin => pin.visible))[0];
          if (pin && (!surface || pin.distance < surface.distance)) { onSelect(pin.object.userData.id); return; }
          if (!surface) return;
          const id = guideFromFace(surface.faceIndex, surface.object.userData.guideFaceRanges ?? [], site.points.map(p => p.id));
          if (id) onSelect(id);
        };
        renderer.domElement.addEventListener('pointerdown', down);
        renderer.domElement.addEventListener('pointerup', click);
        renderer.domElement.addEventListener('pointermove', move);
        renderer.domElement.addEventListener('pointercancel', cancel);
        invalidate();
        cleanup = () => {
          controls.removeEventListener('change', invalidate);
          document.removeEventListener('visibilitychange', visible);
          resize.disconnect();
          labelResize.disconnect();
          controls.dispose();
          renderer!.domElement.removeEventListener('keydown', keyboard);
          renderer!.domElement.removeEventListener('pointerdown', down);
          renderer!.domElement.removeEventListener('pointerup', click);
          renderer!.domElement.removeEventListener('pointermove', move);
          renderer!.domElement.removeEventListener('pointercancel', cancel);
          selectionLines.forEach(line => line.geometry.dispose());
          selectionMaterial.dispose();
          gateLighting?.dispose();
          model.dispose();
          [...pins, dot, accuracy].forEach((mesh) => {
            mesh.geometry.dispose();
            (mesh.material as THREE.Material).dispose();
          });
          renderer!.dispose();
          renderer!.forceContextLoss();
          renderer!.domElement.remove();
        };
        settings.current(latest.current.season, latest.current.hour);
        locate.current(latest.current.fix);
        focus.current(latest.current.selected || (!legacyFraming || site.id === 'tour-128622' ? openingGuide(site, envelope) : '') || '');
      } catch (error) {
        renderer?.dispose();
        if (!disposed && !(error instanceof DOMException && error.name === 'AbortError'))
          setFailed(true);
      }
    }
    void mount();
    return () => {
      disposed = true;
      abort.abort();
      cancelAnimationFrame(frame);
      cleanup();
      focus.current = () => {};
      locate.current = () => {};
      settings.current = () => {};
      relabel.current = () => {};
    };
    // Initial values are followed by the effects below without rebuilding WebGL.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [site, onSelect]);
  useEffect(() => focus.current(selected), [selected]);
  useEffect(() => {
    relabel.current();
    host.current?.querySelector('canvas')?.setAttribute('aria-label', english ? '3D map: arrow keys rotate, plus and minus zoom' : '3D 지도: 방향키로 회전, 더하기와 빼기로 확대 축소');
  }, [english, recommended]);
  useEffect(() => focus.current(''), [reset]);
  useEffect(() => locate.current(fix), [fix]);
  useEffect(() => settings.current(season, hour), [season, hour]);
  return (
    <div className="tour3d-canvas" ref={host}>
      <div className="tour3d-labels" aria-label={english ? 'Places on the map' : '지도 위 장소'}>
        {!failed && site.points.map((point) => <button
          key={point.id}
          type="button"
          className="tour3d-label"
          style={{ visibility: 'hidden' }}
          tabIndex={-1}
          data-point-id={point.id}
          ref={(node) => { if (node) labels.current.set(point.id, node); else labels.current.delete(point.id); }}
          aria-pressed={selected === point.id}
          data-recommended={recommended === point.id || undefined}
          onClick={() => onSelect(point.id)}
        >{pointTitle(point, english)}</button>)}
      </div>
      {failed && (
        <p role="status">
          {english
            ? '3D is unavailable on this device. Place descriptions and sources are below.'
            : '이 기기에서 3D 지도를 열 수 없습니다. 아래에서 장소 설명과 출처를 볼 수 있습니다.'}
        </p>
      )}
    </div>
  );
}
