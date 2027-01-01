// 맞아서 날아가는 동작, 누웠다 일어나는 동작, 구르는 동작을 뽑아 src/actors/reacts.ts 를 만든다.
//   node fp/tools/reacts.mjs [받은 GLB 를 둘 폴더]
// 원본은 Mesh2Motion 의 사람 동작(CC0). 적는 방식은 gait.mjs 와 같고, 몸이 눕기 때문에 골반이 기운 각을 더 적는다.
import { writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { ANKLE, ARM, LEG, PELVIS, load, r3 } from './mesh2motion.mjs';

/**
 * [이름, 원본, 시작(초), 끝(초), 칸 수, 골반을 제자리에 두는가].
 * 날아가는 동안의 높이와 거리는 규칙이 정하므로 fly 에서는 골반이 옮겨 간 만큼을 뺀다.
 */
const CLIPS = [['fly', 'hit-knockback', 0, 0.33, 9, true], ['rise', 'laytoidle', 0, 1.54, 20, false], ['roll', 'roll', 0, Infinity, 22, false]];

const pitch = (v) => THREE.MathUtils.radToDeg(Math.atan2(v.z, v.y));
const trunk = (c) => c.at('spine_01').sub(c.at('thigh_l').lerp(c.at('thigh_r'), 0.5));
const rest = await load('rest-pose');
rest.pose(0);
const upright = pitch(trunk(rest));

const out = {};
for (const [name, source, from, to, steps, pinned] of CLIPS) {
  const clip = await load(source), frames = [], end = Math.min(to, clip.length);
  let last = 0, start = null;
  for (let i = 0; i < steps; i++) {
    clip.pose(from + ((end - from) * i) / (steps - 1));
    const pelvis = clip.at('pelvis'), neck = clip.at('neck_01');
    // 일어난 뒤의 자리가 원점이다. 날아가는 동작은 칸마다 골반을 원점에 둔다
    const origin = pinned ? new THREE.Vector3(pelvis.x, pelvis.y - PELVIS, pelvis.z) : new THREE.Vector3();
    const leg = (s) => {
      const hip = clip.at(`thigh_${s}`), knee = clip.at(`calf_${s}`), ankle = clip.at(`foot_${s}`);
      return [
        r3(ankle.clone().sub(origin).setY(ankle.y - origin.y - ANKLE).divideScalar(LEG)),
        r3(knee.clone().sub(hip.clone().lerp(ankle, 0.5)).normalize()),
        r3(clip.at(`ball_${s}`).sub(ankle).normalize()),
      ];
    };
    const arm = (s) => {
      const shoulder = clip.at(`upperarm_${s}`), hand = clip.at(`hand_${s}`);
      return [r3(hand.clone().sub(neck).divideScalar(ARM)), r3(clip.at(`lowerarm_${s}`).sub(shoulder.clone().lerp(hand, 0.5)).normalize())];
    };
    // 한 바퀴를 넘어 도는 각이 끊기지 않게 앞 칸에 가까운 쪽으로 잇는다
    let tilt = pitch(trunk(clip)) - upright;
    if (start !== null) tilt += 360 * Math.round((last - tilt) / 360);
    start ??= tilt; last = tilt;
    frames.push({
      pelvis: r3(pelvis.clone().sub(origin).setY(pelvis.y - origin.y - PELVIS).divideScalar(LEG)),
      hips: 0, chest: 0, spine: r3(neck.clone().sub(pelvis).normalize()), tilt: Math.round(tilt * 10) / 10,
      legs: { l: leg('l'), r: leg('r') }, arms: { l: arm('l'), r: arm('r') },
    });
  }
  if (!pinned) {
    // 다 일어섰을 때 발이 원점 위에 오게 옮긴다
    const stood = frames.at(-1), mid = (stood.legs.l[0][2] + stood.legs.r[0][2]) / 2;
    const back = (v) => { v[2] = Math.round((v[2] - mid) * 1000) / 1000; };
    for (const f of frames) { back(f.pelvis); back(f.legs.l[0]); back(f.legs.r[0]); }
  }
  out[name] = frames;
  console.log(`${name}: ${steps}칸, 골반 기울기 ${frames[0].tilt}도 → ${frames.at(-1).tilt}도, 골반 높이 ${(PELVIS + frames[0].pelvis[1] * LEG).toFixed(2)} → ${(PELVIS + frames.at(-1).pelvis[1] * LEG).toFixed(2)}m`);
}

const file = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'src', 'actors', 'reacts.ts');
writeFileSync(file, `// tools/reacts.mjs 가 만든 파일. 손으로 고치지 않는다. 원본은 Mesh2Motion 의 사람 동작(CC0).
import type { GaitFrame } from './gaits.ts';

/** tilt 는 골반이 앞으로 기운 각(도). 뒤로 누우면 -90 쯤이다. */
export interface ReactFrame extends GaitFrame { tilt: number }
/** fly 는 맞고 뒤로 날아가 눕기 직전까지, rise 는 누운 자세에서 일어설 때까지, roll 은 앞으로 한 바퀴 구르는 동작이다. */
export const REACTS: Record<${CLIPS.map(([n]) => `'${n}'`).join(' | ')}, readonly ReactFrame[]> = {
${CLIPS.map(([n]) => `  ${n}: [\n${out[n].map((f) => `    ${JSON.stringify(f)},`).join('\n')}\n  ],`).join('\n')}
};
`);
console.log(`씀: ${file}`);
