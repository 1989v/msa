import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { buildTourScene } from './scene';
import type { Site } from './types';
import { localMeters, type LocationFix } from './location';
export default function TourCanvas({
  site,
  selected,
  onSelect,
  fix,
  reset,
  season,
  hour,
  english,
}: {
  site: Site;
  selected: string;
  onSelect: (id: string) => void;
  fix: LocationFix | null;
  reset: number;
  season: number;
  hour: number;
  english: boolean;
}) {
  const latest = useRef({ fix, season, hour, selected });
  useEffect(() => {
    latest.current = { fix, season, hour, selected };
  }, [fix, season, hour, selected]);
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
        const response = await fetch(`/dioramas/tours/${encodeURIComponent(site.id)}.json`, {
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
        const draw = () => {
          frame = 0;
          if (disposed || document.hidden) return;
          controls.update();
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
            new THREE.SphereGeometry(Math.max(4, site.radius / 100), 10, 8),
            new THREE.MeshBasicMaterial({ color: markerColor }),
          );
          mesh.position.set(p.x, model.heightAt(p.x, p.z) + Math.max(12, site.radius / 40), p.z);
          mesh.userData.id = point.id;
          pinGroup.add(mesh);
          return mesh;
        });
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
          if (Math.hypot(p.x, p.z) > site.radius) return;
          user.position.set(p.x, model.heightAt(p.x, p.z) + 3, p.z);
          accuracy.scale.setScalar(Math.max(0.1, value.accuracy));
          dot.position.y = 8;
          user.visible = true;
        };
        focus.current = (id) => {
          const pin = pins.find((item) => item.userData.id === id);
          if (pin) {
            const offset = camera.position.clone().sub(controls.target);
            controls.target.copy(pin.position);
            camera.position.copy(pin.position).add(offset);
          } else {
            camera.position.fromArray(model.camera.eye);
            controls.target.fromArray(model.camera.target);
          }
          controls.update();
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
          sun.intensity = nextHour < 6 || nextHour > 19 ? 0.25 : 2.5;
          ambient.intensity = nextHour < 6 || nextHour > 19 ? 0.7 : 2.2;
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
          renderer!.setSize(width, height);
          camera.aspect = width / Math.max(height, 1);
          camera.updateProjectionMatrix();
          invalidate();
        });
        resize.observe(element);
        const ray = new THREE.Raycaster();
        const start = { x: 0, y: 0 };
        const down = (event: PointerEvent) => {
          start.x = event.clientX;
          start.y = event.clientY;
        };
        const click = (event: PointerEvent) => {
          if (Math.hypot(event.clientX - start.x, event.clientY - start.y) > 8) return;
          const box = renderer!.domElement.getBoundingClientRect();
          ray.setFromCamera(
            new THREE.Vector2(
              ((event.clientX - box.left) / box.width) * 2 - 1,
              (-(event.clientY - box.top) / box.height) * 2 + 1,
            ),
            camera,
          );
          const hit = ray.intersectObjects(pins)[0];
          if (hit) onSelect(hit.object.userData.id);
        };
        renderer.domElement.addEventListener('pointerdown', down);
        renderer.domElement.addEventListener('pointerup', click);
        invalidate();
        cleanup = () => {
          controls.removeEventListener('change', invalidate);
          document.removeEventListener('visibilitychange', visible);
          resize.disconnect();
          controls.dispose();
          renderer!.domElement.removeEventListener('keydown', keyboard);
          renderer!.domElement.removeEventListener('pointerdown', down);
          renderer!.domElement.removeEventListener('pointerup', click);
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
        focus.current(latest.current.selected);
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
    };
    // Initial values are followed by the effects below without rebuilding WebGL.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [site, onSelect]);
  useEffect(() => focus.current(selected), [selected]);
  useEffect(() => focus.current(''), [reset]);
  useEffect(() => locate.current(fix), [fix]);
  useEffect(() => settings.current(season, hour), [season, hour]);
  return (
    <div className="tour3d-canvas" ref={host}>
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
