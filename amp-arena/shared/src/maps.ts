// 맵 정의 — 기획서 §9. 단위 m, 아레나 중심 (0,0), y 는 높이.
import type { ItemKind } from './items.ts';
export interface Box { minX: number; maxX: number; minY: number; maxY: number; minZ: number; maxZ: number; room?: number; part?: 'wall' | 'roof' }
/** 들어갈 수 있는 방: 벽 4면(문 하나) + 지붕. 시뮬은 벽·지붕을 보통 상자로 보고, 화면은 안에 있을 때 벽·지붕을 비친다. */
export interface Room { minX: number; maxX: number; minZ: number; maxZ: number; floor: number; height: number; door: { side: 'n' | 's' | 'e' | 'w'; center: number; width: number } }
export interface Cylinder { x: number; z: number; r: number; h: number }
export interface Spawn { x: number; z: number; y: number; team: number } // team 0 = 레드/무팀, 1 = 블루
export interface CrateSpot { x: number; z: number; y: number } // 상자·드럼통 자리
/** 점프대: 밟으면 위로 튕긴다 (power = 상승 m/s). 2026-09-11 2차 소감 「번지 가능한 맵」 */
export interface Pad { x: number; z: number; y: number; r: number; power: number }
/** 정해진 간격으로 물건이 놓이는 자리. 놓인 것이 그대로 있으면 새로 놓지 않는다. */
export interface PickupSpot { /** 놓을 물건. 여럿이면 놓을 때마다 그중 하나를 고른다. */ kind: ItemKind | ItemKind[]; x: number; y: number; z: number; everySec: number; /** 첫 번째를 놓는 시각(초). 적지 않으면 everySec. */ firstSec?: number }

export type MapId = 'colosseum' | 'skydock' | 'rooftop' | 'icelake' | 'downtown';
export type MapTheme = 'colosseum' | 'sky' | 'rooftop' | 'ice';

export interface MapDef {
  id: MapId;
  name: string;
  theme: MapTheme;
  desc: string;
  groundRadius: number;   // 0 이면 바닥 평면 없음 (발판만)
  wallRadius: number;     // 0 이면 원형 벽 없음
  wallHeight: number;
  ice: boolean;           // 미끄러운 바닥 — 가속·감속이 느리다
  boxes: Box[];           // 발판·단상 (위에 설 수 있고 옆은 막힌다)
  cylinders: Cylinder[];  // 기둥·바위
  spawns: Spawn[];
  crates: CrateSpot[];
  barrels: CrateSpot[];   // 드럼통 자리 — 맞거나 던져지면 터지는 오브젝트
  pads: Pad[];            // 점프대
  rooms: Room[];          // 들어갈 수 있는 방 (벽·지붕 상자는 boxes 에 이미 펼쳐져 있다)
  pickups?: PickupSpot[]; // 정해진 간격으로 물건이 놓이는 자리
  /** 봇이 길을 찾아 다닌다 (nav.ts). 끄면 상대 쪽으로 곧장 간다. */
  nav?: boolean;
  fallY: number;
}

const box = (cx: number, cz: number, w: number, d: number, bottom: number, top: number): Box => ({
  minX: cx - w / 2, maxX: cx + w / 2, minY: bottom, maxY: top, minZ: cz - d / 2, maxZ: cz + d / 2,
});

/** 방 → 벽·지붕 상자. 문이 있는 벽은 둘로 쪼갠다. 벽 두께 0.3, 지붕 두께 0.3(위에 올라설 수 있다). */
export function roomBoxes(r: Room, index: number): Box[] {
  const T = 0.3, top = r.floor + r.height;
  const out: Box[] = [];
  const wall = (minX: number, maxX: number, minZ: number, maxZ: number): Box => ({ minX, maxX, minY: r.floor, maxY: top, minZ, maxZ, room: index, part: 'wall' });
  const split = (side: 'n' | 's' | 'e' | 'w', lo: number, hi: number): [number, number][] => {
    if (r.door.side !== side) return [[lo, hi]];
    const a = r.door.center - r.door.width / 2, b = r.door.center + r.door.width / 2;
    return [[lo, a], [b, hi]].filter(([x, y]) => y - x > 0.05) as [number, number][];
  };
  for (const [a, b] of split('n', r.minX, r.maxX)) out.push(wall(a, b, r.maxZ - T, r.maxZ));
  for (const [a, b] of split('s', r.minX, r.maxX)) out.push(wall(a, b, r.minZ, r.minZ + T));
  for (const [a, b] of split('e', r.minZ, r.maxZ)) out.push(wall(r.maxX - T, r.maxX, a, b));
  for (const [a, b] of split('w', r.minZ, r.maxZ)) out.push(wall(r.minX, r.minX + T, a, b));
  out.push({ minX: r.minX, maxX: r.maxX, minY: top, maxY: top + T, minZ: r.minZ, maxZ: r.maxZ, room: index, part: 'roof' });
  return out;
}

const ringSpawns = (r: number, count: number, y = 0): Spawn[] => {
  const out: Spawn[] = [];
  for (let i = 0; i < count; i++) {
    const a = (i * (360 / count) * Math.PI) / 180;
    const x = r * Math.cos(a), z = r * Math.sin(a);
    // 동쪽 절반 레드(0), 서쪽 절반 블루(1); 정남북은 번갈아
    const team = Math.cos(a) > 0.01 ? 0 : Math.cos(a) < -0.01 ? 1 : i % 4 === 2 ? 0 : 1;
    out.push({ x, z, y, team });
  }
  return out;
};

/** 콜로세움 동·서 문루: 5×5 방, 높이 2.4, 아레나 중심 쪽 벽에 문. 안에 드럼통이 하나씩 있다 (2026-09-12 「건물 내부」를 모든 맵에). */
const COLOSSEUM_ROOMS: Room[] = [
  { minX: 12.5, maxX: 17.5, minZ: 3.5, maxZ: 8.5, floor: 0, height: 2.4, door: { side: 'w', center: 6, width: 1.8 } },
  { minX: -17.5, maxX: -12.5, minZ: -8.5, maxZ: -3.5, floor: 0, height: 2.4, door: { side: 'e', center: -6, width: 1.8 } },
];

export const COLOSSEUM: MapDef = {
  id: 'colosseum', name: '콜로세움', theme: 'colosseum', desc: '벽 있음 · 낙사 없음 · 40m · 동서 문루',
  groundRadius: 20, wallRadius: 20, wallHeight: 3, ice: false,
  boxes: [box(0, 12, 4, 4, 0, 1.5), box(0, -12, 4, 4, 0, 1.5), ...COLOSSEUM_ROOMS.flatMap((r, i) => roomBoxes(r, i))],
  cylinders: [
    { x: -8.5, z: 8.5, r: 0.8, h: 6 }, { x: 8.5, z: 8.5, r: 0.8, h: 6 },
    { x: -8.5, z: -8.5, r: 0.8, h: 6 }, { x: 8.5, z: -8.5, r: 0.8, h: 6 },
  ],
  spawns: ringSpawns(15, 8),
  crates: [0, 1, 2, 3, 4, 5].map((i) => {
    const a = ((i * 60 + 30) * Math.PI) / 180;
    return { x: 9 * Math.cos(a), z: 9 * Math.sin(a), y: 0 };
  }),
  barrels: [{ x: 15, z: 6, y: 0 }, { x: -15, z: -6, y: 0 }],
  pads: [{ x: 5, z: 12, y: 0, r: 0.9, power: 11 }, { x: -5, z: -12, y: 0, r: 0.9, power: 11 }],
  rooms: COLOSSEUM_ROOMS,
  fallY: -8,
};

/** 스카이독 컨테이너: 중앙 발판 남쪽에 8×4 방, 높이 2.3, 북쪽(중앙 쪽) 문. 안에 드럼통. */
const SKYDOCK_ROOM: Room = { minX: -4, maxX: 4, minZ: -7.5, maxZ: -3.5, floor: 0, height: 2.3, door: { side: 'n', center: 0, width: 1.8 } };

export const SKYDOCK: MapDef = {
  id: 'skydock', name: '스카이독', theme: 'sky', desc: '발판 5 · 점프대 3 · 컨테이너 · 낙사 · 던지기로 링아웃',
  groundRadius: 0, wallRadius: 0, wallHeight: 0, ice: false,
  boxes: [
    box(0, 0, 24, 16, -3, 0),      // 중앙
    box(-19, 0, 8, 8, -3, 2),      // 서
    box(19, 0, 8, 8, -3, 2),       // 동
    box(0, 16, 6, 10, -3, 0),      // 북
    box(0, -16, 6, 10, -3, 0),     // 남
    ...roomBoxes(SKYDOCK_ROOM, 0),
  ],
  cylinders: [],
  spawns: [
    { x: -10, z: 6, y: 0, team: 0 }, { x: -10, z: -6, y: 0, team: 0 }, { x: 10, z: 6, y: 0, team: 1 }, { x: 10, z: -6, y: 0, team: 1 },
    { x: -17, z: 0, y: 2, team: 0 }, { x: 17, z: 0, y: 2, team: 1 }, { x: 0, z: 19, y: 0, team: 0 }, { x: 0, z: -19, y: 0, team: 1 },
  ],
  crates: [{ x: -21.5, z: 2.5, y: 2 }, { x: 21.5, z: 2.5, y: 2 }, { x: -21.5, z: -2.5, y: 2 }, { x: 21.5, z: -2.5, y: 2 }],
  barrels: [{ x: 0, z: -5.5, y: 0 }, { x: -19, z: 3, y: 2 }, { x: 19, z: -3, y: 2 }],
  pads: [{ x: -10.5, z: 0, y: 0, r: 0.9, power: 12 }, { x: 10.5, z: 0, y: 0, r: 0.9, power: 12 }, { x: 0, z: 0, y: 0, r: 1.0, power: 13 }],
  rooms: [SKYDOCK_ROOM],
  fallY: -8,
};

/** 기계실: 8×6 방, 높이 2.3, 동쪽 벽 가운데 1.8m 문. 안에 상자가 하나 있다. */
const ROOFTOP_ROOM: Room = { minX: -14, maxX: -6, minZ: 2, maxZ: 8, floor: 0, height: 2.3, door: { side: 'e', center: 5, width: 1.8 } };

/** 옥상: 30×20 지붕, 기계실(들어갈 수 있는 방, 지붕 2.3m)과 계단 턱(+1m), 실외기 3개. 난간 없음 — 가장자리가 곧 낙사. */
export const ROOFTOP: MapDef = {
  id: 'rooftop', name: '옥상', theme: 'rooftop', desc: '30×20 · 난간 없음 · 들어갈 수 있는 기계실',
  groundRadius: 0, wallRadius: 0, wallHeight: 0, ice: false,
  boxes: [
    box(0, 0, 30, 20, -3, 0),       // 지붕
    box(-10, 0.5, 8, 3, 0, 1.0),    // 턱 (기계실 지붕 2.3m 는 점프대나 턱→점프로 오른다)
    box(8, 6, 2, 2, 0, 1.2),        // 실외기
    box(8, -6, 2, 2, 0, 1.2),
    box(0, -8, 3, 1.5, 0, 1.0),
    ...roomBoxes(ROOFTOP_ROOM, 0),  // 기계실: 동쪽 문으로 들어간다 (2026-09-12 소감 「건물 내부 진입」)
  ],
  rooms: [ROOFTOP_ROOM],
  cylinders: [],
  spawns: [
    { x: -13, z: -8, y: 0, team: 0 }, { x: -13, z: 8, y: 0, team: 0 }, { x: -5, z: -8.5, y: 0, team: 0 }, { x: -10, z: 5, y: 2, team: 0 },
    { x: 13, z: -8, y: 0, team: 1 }, { x: 13, z: 8, y: 0, team: 1 }, { x: 5, z: 8.5, y: 0, team: 1 }, { x: 12, z: 0, y: 0, team: 1 },
  ],
  crates: [{ x: -13.5, z: -6, y: 0 }, { x: 13.5, z: -8.5, y: 0 }, { x: 3, z: 8.5, y: 0 }, { x: -3, z: -8.5, y: 0 }, { x: -12, z: 6.5, y: 0 }],
  barrels: [{ x: -8, z: 6.5, y: 0 }, { x: 5, z: -3, y: 0 }], // 기계실 안 하나, 밖 하나
  pads: [{ x: -4.5, z: 3.2, y: 0, r: 0.9, power: 11 }, { x: 11, z: 0, y: 0, r: 0.9, power: 11 }],
  fallY: -8,
};

/** 얼음 호수: 반지름 18 얼음판, 가장자리 밖은 물(낙사). 미끄러워 멈추기 어렵고, 바위가 엄폐. */
export const ICELAKE: MapDef = {
  id: 'icelake', name: '얼음 호수', theme: 'ice', desc: '미끄러움 · 가장자리 낙사 · 바위 엄폐',
  groundRadius: 18, wallRadius: 0, wallHeight: 0, ice: true,
  boxes: [],
  cylinders: [
    { x: 0, z: 0, r: 1.6, h: 2.2 },
    { x: 9, z: 9, r: 0.9, h: 1.4 }, { x: -9, z: 9, r: 0.9, h: 1.4 }, { x: 9, z: -9, r: 0.9, h: 1.4 }, { x: -9, z: -9, r: 0.9, h: 1.4 },
  ],
  spawns: ringSpawns(12, 8),
  crates: [0, 1, 2, 3].map((i) => { const a = ((i * 90 + 45) * Math.PI) / 180; return { x: 6 * Math.cos(a), z: 6 * Math.sin(a), y: 0 }; }),
  barrels: [{ x: 0, z: 4.5, y: 0 }, { x: 0, z: -4.5, y: 0 }],
  pads: [],
  rooms: [],
  fallY: -8,
};

/**
 * 도심 옥상: 가운데의 낮은 옥상을 2.4m 틈을 두고 건물 넷이 둘러싼다. 가운데를 기준으로 반 바퀴 돌린 대칭이다.
 *   가운데(16×18) 싸우는 곳. 비스듬히 마주 보는 엄폐물 두 벌과, 좋은 물건이 놓이는 한 단 높은 무대
 *   양옆(8×18)    틈 쪽 발코니 → 문 하나짜리 방(체력약) → 방 지붕(폭탄 셋). 지붕에서 가운데로 폭탄을 던질 수 있다
 *   앞뒤(26×14)   주차 옥상과 공사 중인 건물. 컨테이너 둘레를 도는 넓은 바닥과, 기둥으로 받친 2층
 * 틈은 뛰어 건너거나, 건물마다 하나뿐인 널빤지로 걸어서 건넌다. 지붕과 2층은 계단으로 걸어 오르거나 환풍구를 밟아 튀어 오르고,
 * 둘 사이는 공중 통로로 이어져 있어 위층으로만 다닐 수도 있다.
 * 바깥 변은 난간이 막는다. 걸어서는 못 넘고 뛰면 넘으며, 맞아서 날아갈 때는 가장자리로 몰렸을 때만 넘어간다. 떨어지는 곳은 건물 사이의 틈이다.
 */
const DOWNTOWN_ROOM_W: Room = { minX: -18.4, maxX: -12.8, minZ: -3.5, maxZ: 4.5, floor: 0, height: 2.7, door: { side: 'e', center: -1, width: 1.9 } };
const DOWNTOWN_ROOM_E: Room = { minX: 12.8, maxX: 18.4, minZ: -4.5, maxZ: 3.5, floor: 0, height: 2.7, door: { side: 'w', center: 1, width: 1.9 } };
/** 방 지붕의 높이. */
const DECK = 3;
/** 양옆 건물과 가운데의 절반에 하나씩 있는 것. side 1 이 서쪽이고, -1 은 반 바퀴 돌린 것이다. */
const half = (side: 1 | -1): Box[] => {
  const at = (x: number, z: number, w: number, d: number, bottom: number, top: number): Box => box(x * side, z * side, w, d, bottom, top);
  return [
    at(-14.4, 0, 8, 18, -6, 0),             // 건물
    at(-9.2, 7.4, 3.2, 1.2, -0.12, 0),     // 틈에 걸친 널빤지
    at(-18.25, -6.25, 0.3, 5.5, 0, 0.9),   // 바깥 난간: 테라스 쪽, 계단 쪽
    at(-18.25, 6.75, 0.3, 4.5, 0, 0.9),
    at(-14.4, -8.85, 8, 0.3, 0, 0.9),
    at(-14.4, 8.85, 8, 0.3, 0, 0.9),
    at(-18.25, 0.5, 0.3, 8, DECK, DECK + 0.9), // 방 지붕의 바깥 난간
    at(6, -8.85, 4, 0.3, 0, 0.9),          // 가운데 옥상의 난간. 건너편 건물로 뛰는 쪽은 틔워 둔다
    at(-4.6, -5.6, 2.2, 1.6, 0, 1.2),      // 엄폐물: 낮은 설비함과 거기서 뛰어오르는 높은 물탱크 받침
    at(-2.3, -5.6, 2.4, 2.4, 0, 2.3),
    // 발코니에서 방 지붕으로 오르는 계단: 0.3m 씩 열 단. 끝에서 옆으로 꺾으면 지붕이다
    ...Array.from({ length: 10 }, (_, i) => at(-11.85 - 0.62 * (i + 0.5), 5.25, 0.62, 1.5, 0, 0.3 * (i + 1))),
  ];
};
/** 가운데 앞뒤의 넓은 건물과, 양옆 건물의 지붕에서 그 2층으로 가는 공중 통로. side 1 이 앞쪽(+z)이다. */
const wide = (side: 1 | -1): Box[] => {
  const at = (x: number, z: number, w: number, d: number, bottom: number, top: number): Box => box(x * side, z * side, w, d, bottom, top);
  return [
    at(-5.4, 18.4, 26, 14, -6, 0),           // 건물
    at(3, 10.2, 1.4, 3.2, -0.12, 0),         // 틈에 걸친 널빤지
    at(-7, -8.85, 2, 0.3, 0, 0.9),           // 가운데 옥상 난간의 나머지 한 토막
    at(-18.25, 18.4, 0.3, 14, 0, 0.9),       // 바깥 난간 셋
    at(-5.4, 25.25, 26, 0.3, 0, 0.9),
    at(7.45, 18.4, 0.3, 14, 0, 0.9),
    at(-11.2, 11.55, 14.4, 0.3, 0, 0.9),     // 틈 쪽 난간. 가운데에서 뛰어 건너오는 10m 는 틔워 둔다
    at(6.8, 11.55, 1.6, 0.3, 0, 0.9),
    at(-14.4, 20.4, 8, 8, DECK - 0.3, DECK), // 2층 바닥
    at(-17.4, 11.2, 2, 10.4, DECK - 0.3, DECK), // 공중 통로
    at(-18.25, 14.45, 0.3, 19.9, DECK, DECK + 0.9), // 통로와 2층의 바깥 난간. 안쪽은 트여 있어 아래로 떨어뜨릴 수 있다
    at(-10.75, 16.75, 0.5, 0.5, 0, DECK - 0.3), // 2층을 받치는 기둥
    at(-10.75, 24.05, 0.5, 0.5, 0, DECK - 0.3),
    at(-17.75, 16.75, 0.5, 0.5, 0, DECK - 0.3),
    at(-17.75, 24.05, 0.5, 0.5, 0, DECK - 0.3),
    at(1.2, 15, 6, 2.4, 0, 2.35),            // 컨테이너 둘
    at(4.9, 20.6, 2.4, 6, 0, 2.35),
    at(-6.2, 18, 1.9, 4.5, 0, 1.2),          // 낮은 엄폐물
    at(2.7, 22.4, 2, 1.6, 0, 1.2),           // 컨테이너에 오르는 디딤
    ...Array.from({ length: 10 }, (_, i) => at(-4.2 - 0.62 * (i + 0.5), 22.9, 0.62, 1.8, 0, 0.3 * (i + 1))), // 2층으로 오르는 계단
  ];
};
/** 같은 것을 반 바퀴 돌려 두 군데에 놓는다. */
const both = <T extends { x: number; z: number }>(...spots: T[]): T[] => spots.flatMap((s) => [s, { ...s, x: -s.x, z: -s.z }]);

export const DOWNTOWN: MapDef = {
  id: 'downtown', name: '도심 옥상', theme: 'rooftop', desc: '다섯 옥상 · 뛰어 건너는 틈 · 공중 통로 · 방 안 체력약 · 지붕 위 폭탄 · 환풍구',
  groundRadius: 0, wallRadius: 0, wallHeight: 0, ice: false, nav: true,
  boxes: [
    box(0, 0, 16, 18, -6, 0),        // 가운데 옥상
    box(0, 0, 5, 5, 0, 0.3),         // 무대
    ...half(1),
    ...half(-1),
    ...roomBoxes(DOWNTOWN_ROOM_W, 0),
    ...roomBoxes(DOWNTOWN_ROOM_E, 1),
    ...wide(1),
    ...wide(-1),
  ],
  rooms: [DOWNTOWN_ROOM_W, DOWNTOWN_ROOM_E],
  cylinders: [],
  spawns: both<Spawn>({ x: -12.4, z: -6.5, y: 0, team: 0 }, { x: -6, z: 1.5, y: 0, team: 0 }, { x: -3.2, z: 16.5, y: 0, team: 0 }, { x: -12.6, z: 20.4, y: 0, team: 0 }).map((s, i) => ({ ...s, team: i % 2 })),
  crates: both({ x: -7, z: 5, y: 0 }, { x: -11.4, z: -5.6, y: 0 }, { x: -17.4, z: 7.8, y: 0 }, { x: -3.6, z: 20.4, y: 0 }, { x: 6.6, z: 13, y: 0 }),
  barrels: both({ x: -6.8, z: -3, y: 0 }, { x: -8.6, z: 13, y: 0 }),
  pads: both<Pad>({ x: -16.6, z: -5.2, y: 0, r: 0.8, power: 11.6 }, { x: -8.7, z: 21, y: 0, r: 0.8, power: 11.6 }),
  pickups: both<PickupSpot>(
    { kind: 'heart', x: -16.6, y: 0, z: 0.5, everySec: 25, firstSec: 15 },
    { kind: 'bomb', x: -13.6, y: DECK, z: -2.3, everySec: 22, firstSec: 6 },
    { kind: 'bomb', x: -13.6, y: DECK, z: 0.5, everySec: 22, firstSec: 6 },
    { kind: 'bomb', x: -13.6, y: DECK, z: 3.3, everySec: 22, firstSec: 6 },
    { kind: ['bat', 'spray', 'drink', 'pistol'], x: -5.6, y: 0, z: 3, everySec: 16, firstSec: 2 },
    { kind: ['molotov', 'flash', 'mine', 'bat'], x: -11.6, y: 0, z: 2.6, everySec: 18, firstSec: 4 },
    { kind: ['mine', 'flash', 'molotov', 'spray'], x: -13.9, y: 0, z: -7, everySec: 20, firstSec: 8 },
    { kind: ['vest', 'drink'], x: -16.6, y: 0, z: 3, everySec: 30, firstSec: 10 },
    { kind: ['pistol', 'vest'], x: -2.3, y: 2.3, z: -5.6, everySec: 28, firstSec: 10 },
    { kind: 'heart', x: -15.4, y: 0, z: 20.4, everySec: 25, firstSec: 20 },
    { kind: ['bat', 'spray', 'drink', 'pistol'], x: -4, y: 0, z: 13.4, everySec: 16, firstSec: 3 },
    { kind: ['molotov', 'flash', 'bat', 'mine'], x: 1.2, y: 0, z: 19, everySec: 18, firstSec: 5 },
    { kind: ['sledge', 'pistol', 'vest'], x: 4.9, y: 2.35, z: 19.4, everySec: 28, firstSec: 12 },
    { kind: ['molotov', 'vest', 'drink'], x: -13.2, y: DECK, z: 19, everySec: 24, firstSec: 9 },
  ).concat({ kind: ['sledge', 'pistol', 'sledge', 'molotov'], x: 0, y: 0.3, z: 0, everySec: 24, firstSec: 12 }),
  fallY: -8,
};

export const MAPS: Record<MapId, MapDef> = { colosseum: COLOSSEUM, skydock: SKYDOCK, rooftop: ROOFTOP, icelake: ICELAKE, downtown: DOWNTOWN };
/** 기존 아레나의 맵 고르기에 나오는 목록. 도심 옥상은 1인칭판의 맵이라 여기 넣지 않는다. */
export const MAP_IDS: MapId[] = ['colosseum', 'skydock', 'rooftop', 'icelake'];
