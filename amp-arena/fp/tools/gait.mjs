// 걷기·조깅·전력질주 동작에서 골반·발·무릎·손의 궤적을 뽑아 src/actors/gaits.ts 를 만든다.
//   node fp/tools/gait.mjs [받은 GLB 를 둘 폴더]
// 원본은 Mesh2Motion 의 사람 동작(CC0). 뼈대가 달라도 쓸 수 있게 위치를 다리·팔 길이로 나눠 적고,
// 게임에서는 그 위치에 우리 인물의 손발을 맞춘다. 0번째 칸은 왼발이 바닥에 닿는 순간이다.
import { writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { ANKLE, ARM, LEG, PELVIS, load, r3, yawOf } from './mesh2motion.mjs';

/** 한 바퀴(두 걸음)를 나누는 칸 수. */
const STEPS = 24;
const CLIPS = ['walk', 'jog', 'sprint'];

const out = {};
for (const name of CLIPS) {
  const clip = await load(name), fine = 240;
  // 왼발이 닿는 순간을 찾고, 디딘 발이 뒤로 가는 속도에서 한 바퀴에 나아가는 거리를 구한다
  const track = Array.from({ length: fine }, (_, i) => { clip.pose((clip.length * i) / fine); return { ball: clip.at('ball_l'), pelvis: clip.at('pelvis') }; });
  const low = Math.min(...track.map((x) => x.ball.y)), down = (i) => track[(i + fine) % fine].ball.y < low + 0.03;
  let start = 0, longest = 0;
  for (let i = 0; i < fine; i++) if (down(i) && !down(i - 1)) { let n = 0; while (down(i + n) && n < fine) n++; if (n > longest) { longest = n; start = i; } }
  const travel = ((track[start].ball.z - track[(start + longest - 1) % fine].ball.z) / (longest - 1)) * fine;
  const middle = track.reduce((s, x) => s + x.pelvis.z, 0) / fine;
  const frames = [];
  for (let i = 0; i < STEPS; i++) {
    clip.pose((clip.length * ((start / fine + i / STEPS) % 1)));
    const p = Object.fromEntries(['pelvis', 'neck_01', ...['thigh', 'calf', 'foot', 'ball', 'upperarm', 'lowerarm', 'hand'].flatMap((b) => [`${b}_l`, `${b}_r`])].map((b) => [b, clip.at(b)]));
    const leg = (s) => {
      const hip = p[`thigh_${s}`], knee = p[`calf_${s}`], ankle = p[`foot_${s}`];
      return [
        r3(new THREE.Vector3(ankle.x, ankle.y - ANKLE, ankle.z - middle).divideScalar(LEG)),
        r3(knee.clone().sub(hip.clone().lerp(ankle, 0.5)).normalize()),
        r3(p[`ball_${s}`].clone().sub(ankle).normalize()),
      ];
    };
    const arm = (s) => {
      const shoulder = p[`upperarm_${s}`], hand = p[`hand_${s}`];
      return [r3(hand.clone().sub(p.neck_01).divideScalar(ARM)), r3(p[`lowerarm_${s}`].clone().sub(shoulder.clone().lerp(hand, 0.5)).normalize())];
    };
    frames.push({
      pelvis: r3(new THREE.Vector3(p.pelvis.x, p.pelvis.y - PELVIS, p.pelvis.z - middle).divideScalar(LEG)),
      hips: yawOf(p.thigh_l, p.thigh_r), chest: yawOf(p.upperarm_l, p.upperarm_r), spine: r3(p.neck_01.clone().sub(p.pelvis).normalize()),
      legs: { l: leg('l'), r: leg('r') }, arms: { l: arm('l'), r: arm('r') },
    });
  }
  out[name] = { travel: Math.round((travel / LEG) * 1000) / 1000, frames };
  console.log(`${name}: 한 바퀴 ${clip.length.toFixed(2)}초, ${travel.toFixed(2)}m (다리 길이의 ${(travel / LEG).toFixed(2)}배), 디딤 ${Math.round((longest / fine) * 100)}%`);
}

const file = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'src', 'actors', 'gaits.ts');
writeFileSync(file, `// tools/gait.mjs 가 만든 파일. 손으로 고치지 않는다. 원본은 Mesh2Motion 의 사람 동작(CC0).
type Vec = readonly [number, number, number];
export interface GaitFrame {
  /** 골반이 선 자세에서 옮겨 간 거리 ÷ 다리 길이. x 왼쪽, y 위, z 앞. */
  pelvis: Vec;
  /** 골반과 어깨가 돌아간 각(도, + 가 왼쪽). */
  hips: number;
  chest: number;
  /** 골반에서 목으로 가는 방향. */
  spine: Vec;
  /** [발목 자리 ÷ 다리 길이 (높이는 선 자세 발목에서), 무릎이 나가는 쪽, 발끝 방향]. */
  legs: Record<'l' | 'r', readonly [Vec, Vec, Vec]>;
  /** [목에서 본 손목 자리 ÷ 팔 길이, 팔꿈치가 나가는 쪽]. */
  arms: Record<'l' | 'r', readonly [Vec, Vec]>;
}
/** travel 은 한 바퀴(두 걸음)에 나아가는 거리 ÷ 다리 길이. frames[0] 은 왼발이 닿는 순간이다. */
export interface Gait { travel: number; frames: readonly GaitFrame[] }
export const GAITS: Record<${CLIPS.map((c) => `'${c}'`).join(' | ')}, Gait> = {
${CLIPS.map((c) => `  ${c}: { travel: ${out[c].travel}, frames: [\n${out[c].frames.map((f) => `    ${JSON.stringify(f)},`).join('\n')}\n  ] },`).join('\n')}
};
`);
console.log(`씀: ${file}`);
