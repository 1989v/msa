// 효과에 쓰는 그림들. 한 장에 모아 그려 두고 조각마다 어느 칸을 쓸지만 정한다 (재질이 하나라 판 도중에 새로 만들 것이 없다).
// 길쭉한 것(줄기·베인 자국·총구 불)은 오른쪽이 앞이다.
import * as THREE from 'three/webgpu';

export const TILES = [
  'soft', 'smoke1', 'smoke2', 'smoke3', 'ring', 'shock', 'star', 'streak', 'flame1', 'flame2',
  'flame3', 'crack', 'slash', 'claws', 'muzzle', 'chunk', 'arc', 'chain', 'ember', 'wind',
  'crescent', 'burst', 'bolt', 'shard', 'target',
] as const;
export type Tile = (typeof TILES)[number];
export const COLS = 5, ROWS = 5;
const CELL = 256, HALF = CELL / 2;

type Draw = (g: CanvasRenderingContext2D) => void;
const radial = (g: CanvasRenderingContext2D, x: number, y: number, r: number, stops: [number, string][]): void => {
  const fill = g.createRadialGradient(x, y, 0, x, y, r);
  for (const [at, color] of stops) fill.addColorStop(at, color);
  g.fillStyle = fill;
  g.fillRect(x - r, y - r, r * 2, r * 2);
};
const rand = (from: number, to: number): number => from + Math.random() * (to - from);

/** 연기 한 덩이: 밝기가 조금씩 다른 뭉치를 겹친다. 위쪽이 밝고 아래쪽이 어둡다. */
const smoke: Draw = (g) => {
  for (let i = 0; i < 46; i++) {
    const a = rand(0, Math.PI * 2), away = Math.sqrt(Math.random()) * 66, r = rand(22, 50);
    const x = HALF + Math.cos(a) * away, y = HALF + Math.sin(a) * away;
    const lit = Math.round(205 + (HALF - y) * 0.42 + rand(-26, 26));
    radial(g, x, y, r, [[0, `rgba(${lit},${lit},${lit},0.2)`], [0.6, `rgba(${lit},${lit},${lit},0.1)`], [1, `rgba(${lit},${lit},${lit},0)`]]);
  }
};

/** 불꽃 한 포기. 밑동이 밝고 끝으로 갈수록 붉다. lean 은 끝이 휘는 쪽. */
const flame = (lean: number): Draw => (g) => {
  const base = 206;
  const tongues = [[78, -18, 96, 26], [178, 20, 108, 26], [112, lean, 186, 34], [146, -lean * 0.6, 150, 28], [128, 0, 128, 38]] as const;
  g.filter = 'blur(3px)';
  for (const [shrink, color] of [[1, 'rgba(178,44,8,0.55)'], [0.78, 'rgba(255,104,18,0.8)'], [0.52, 'rgba(255,186,64,0.95)'], [0.27, 'rgba(255,244,206,1)']] as const) {
    g.fillStyle = color;
    for (const [x, tip, height, half] of tongues) {
      const h = height * shrink, w = half * (0.35 + 0.65 * shrink), end = x + tip * shrink;
      g.beginPath();
      g.moveTo(x - w, base);
      g.bezierCurveTo(x - w * 1.2, base - h * 0.45, end - w * 0.1, base - h * 0.55, end, base - h);
      g.bezierCurveTo(end + w * 0.5, base - h * 0.6, x + w * 1.25, base - h * 0.4, x + w, base);
      g.bezierCurveTo(x + w * 0.8, base + 26, HALF + w * 0.4, 238, HALF, 238);
      g.bezierCurveTo(HALF - w * 0.4, 238, x - w * 0.8, base + 26, x - w, base);
      g.fill();
    }
  }
  g.filter = 'none';
};

/** 가운데에서 뻗는 금. 굵기가 줄어들며 꺾이고 곁가지를 친다. */
const crack: Draw = (g) => {
  g.lineCap = 'round';
  const grow = (x: number, y: number, a: number, width: number, length: number, depth: number): void => {
    for (let gone = 0; gone < length && width > 0.5;) {
      const step = rand(9, 20), turn = a + rand(-0.42, 0.42), nx = x + Math.cos(turn) * step, ny = y + Math.sin(turn) * step;
      if (Math.hypot(nx - HALF, ny - HALF) > 118) return;
      g.strokeStyle = 'rgba(255,255,255,0.95)'; g.lineWidth = width;
      g.beginPath(); g.moveTo(x, y); g.lineTo(nx, ny); g.stroke();
      if (depth < 2 && Math.random() < 0.34) grow(nx, ny, turn + rand(0.5, 1.1) * (Math.random() < 0.5 ? 1 : -1), width * 0.6, length * 0.4, depth + 1);
      x = nx; y = ny; gone += step; width *= 0.88;
    }
  };
  radial(g, HALF, HALF, 46, [[0, 'rgba(255,255,255,0.7)'], [1, 'rgba(255,255,255,0)']]);
  const arms = 9;
  for (let i = 0; i < arms; i++) { const a = (i / arms) * Math.PI * 2 + rand(-0.2, 0.2); grow(HALF + Math.cos(a) * 8, HALF + Math.sin(a) * 8, a, rand(5, 8.5), rand(80, 130), 0); }
};

/** 양 끝이 뾰족하고 살짝 휜 베인 자국. */
const blade = (g: CanvasRenderingContext2D, y: number, half: number, thick: number, bend: number): void => {
  g.beginPath();
  g.moveTo(HALF - half, y + bend);
  g.quadraticCurveTo(HALF, y - bend - thick, HALF + half, y + bend);
  g.quadraticCurveTo(HALF, y - bend + thick, HALF - half, y + bend);
  g.fill();
};
const glowing = (g: CanvasRenderingContext2D, blur: number, draw: () => void): void => {
  g.fillStyle = 'rgba(255,255,255,0.55)'; g.filter = `blur(${blur}px)`; draw();
  g.fillStyle = '#fff'; g.filter = 'blur(0.8px)'; draw();
  g.filter = 'none';
};

const DRAW: Record<Tile, Draw> = {
  soft: (g) => radial(g, HALF, HALF, 122, [[0, 'rgba(255,255,255,1)'], [0.25, 'rgba(255,255,255,0.62)'], [0.6, 'rgba(255,255,255,0.16)'], [1, 'rgba(255,255,255,0)']]),
  smoke1: smoke, smoke2: smoke, smoke3: smoke,
  // 얇은 고리: 막았을 때, 사람 둘레로 퍼질 때. 군데군데 끊겨 있어야 그린 동그라미로 보이지 않는다
  ring: (g) => {
    for (const [width, alpha, blur] of [[16, 0.4, 6], [5, 1, 1]] as const) { g.strokeStyle = `rgba(255,255,255,${alpha})`; g.lineWidth = width; g.filter = `blur(${blur}px)`; g.beginPath(); g.arc(HALF, HALF, 104, 0, Math.PI * 2); g.stroke(); }
    g.filter = 'none';
    g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 26; i++) { const a = rand(0, Math.PI * 2); radial(g, HALF + Math.cos(a) * 104, HALF + Math.sin(a) * 104, rand(10, 30), [[0, 'rgba(0,0,0,0.85)'], [1, 'rgba(0,0,0,0)']]); }
    g.globalCompositeOperation = 'source-over';
  },
  // 바닥을 타고 퍼지는 충격: 바깥이 밝고 안으로 갈수록 옅다
  shock: (g) => {
    radial(g, HALF, HALF, 122, [[0, 'rgba(255,255,255,0)'], [0.5, 'rgba(255,255,255,0.03)'], [0.8, 'rgba(255,255,255,0.28)'], [0.91, 'rgba(255,255,255,1)'], [0.95, 'rgba(255,255,255,0.5)'], [1, 'rgba(255,255,255,0)']]);
    g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 170; i++) { const a = rand(0, Math.PI * 2), r = rand(60, 118); radial(g, HALF + Math.cos(a) * r, HALF + Math.sin(a) * r, rand(5, 15), [[0, 'rgba(0,0,0,0.5)'], [1, 'rgba(0,0,0,0)']]); }
    g.globalCompositeOperation = 'source-over';
  },
  // 네 갈래로 번쩍이는 빛
  star: (g) => {
    radial(g, HALF, HALF, 70, [[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(255,255,255,0.45)'], [1, 'rgba(255,255,255,0)']]);
    glowing(g, 5, () => {
      for (const [turn, half, thick] of [[0, 120, 13], [Math.PI / 2, 120, 13], [Math.PI / 4, 62, 10], [-Math.PI / 4, 62, 10]] as const) {
        g.save(); g.translate(HALF, HALF); g.rotate(turn); g.translate(-HALF, -HALF); blade(g, HALF, half, thick, 0); g.restore();
      }
    });
  },
  // 튀는 불똥 줄기: 앞이 밝고 뒤로 가늘어진다
  streak: (g) => {
    const fill = g.createLinearGradient(6, 0, 250, 0);
    fill.addColorStop(0, 'rgba(255,255,255,0)'); fill.addColorStop(0.7, 'rgba(255,255,255,0.75)'); fill.addColorStop(0.95, '#fff'); fill.addColorStop(1, 'rgba(255,255,255,0.4)');
    g.fillStyle = fill; g.filter = 'blur(3px)';
    g.beginPath(); g.moveTo(4, HALF); g.quadraticCurveTo(190, HALF - 46, 250, HALF); g.quadraticCurveTo(190, HALF + 46, 4, HALF); g.fill();
    g.filter = 'none';
  },
  flame1: flame(-26), flame2: flame(24), flame3: flame(6),
  crack,
  slash: (g) => glowing(g, 7, () => blade(g, HALF, 122, 30, 20)),
  claws: (g) => glowing(g, 5, () => { for (const [y, half] of [[74, 98], [HALF, 120], [182, 98]] as const) blade(g, y, half, 11, 12); }),
  // 총구에서 오른쪽으로 뿜는 불
  muzzle: (g) => {
    glowing(g, 9, () => {
      for (const [turn, length, half] of [[0, 236, 34], [0.34, 150, 20], [-0.34, 150, 20], [0.8, 84, 15], [-0.8, 84, 15]] as const) {
        g.save(); g.translate(10, HALF); g.rotate(turn);
        g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(length * 0.42, -half, length, 0); g.quadraticCurveTo(length * 0.42, half, 0, 0); g.fill();
        g.restore();
      }
    });
  },
  // 깨져 튀는 콘크리트 조각
  chunk: (g) => {
    const points = Array.from({ length: 7 }, (_, i) => { const a = (i / 7) * Math.PI * 2, r = rand(56, 104); return [HALF + Math.cos(a) * r, HALF + Math.sin(a) * r] as const; });
    g.fillStyle = '#b9b6b0'; g.beginPath(); for (const [x, y] of points) g.lineTo(x, y); g.fill();
    g.fillStyle = '#6f6c68'; g.beginPath(); g.moveTo(HALF, HALF); for (const [x, y] of points.slice(0, 4)) g.lineTo(x, y); g.fill();
  },
  // 몸 둘레를 도는 바람: 한쪽 끝으로 갈수록 옅어지는 호
  arc: (g) => {
    const turn = (alpha: number): CanvasGradient => {
      const fill = g.createConicGradient(0, HALF, HALF);
      fill.addColorStop(0, 'rgba(255,255,255,0)'); fill.addColorStop(0.1, 'rgba(255,255,255,0)'); fill.addColorStop(0.66, `rgba(255,255,255,${alpha})`); fill.addColorStop(0.7, 'rgba(255,255,255,0)'); fill.addColorStop(1, 'rgba(255,255,255,0)');
      return fill;
    };
    for (const [radius, width, alpha, blur] of [[92, 42, 0.3, 7], [102, 14, 0.6, 2], [111, 4, 1, 0.5], [84, 3, 0.6, 1], [72, 2, 0.4, 1]] as const) {
      g.strokeStyle = turn(alpha); g.lineWidth = width; g.filter = `blur(${blur}px)`;
      g.beginPath(); g.arc(HALF, HALF, radius, 0, Math.PI * 2); g.stroke();
    }
    g.filter = 'none';
  },
  // 발목을 두른 사슬
  chain: (g) => {
    const count = 20;
    for (let i = 0; i < count; i++) {
      g.save(); g.translate(HALF, HALF); g.rotate((i / count) * Math.PI * 2); g.translate(100, 0);
      g.strokeStyle = i % 2 ? '#8f959c' : '#d9dde2'; g.lineWidth = i % 2 ? 9 : 6;
      g.beginPath(); g.ellipse(0, 0, i % 2 ? 3 : 10, 18, 0, 0, Math.PI * 2); g.stroke();
      g.restore();
    }
  },
  ember: (g) => radial(g, HALF, HALF, 100, [[0, '#fff'], [0.35, 'rgba(255,255,255,0.95)'], [0.5, 'rgba(255,255,255,0.3)'], [1, 'rgba(255,255,255,0)']]),
  // 크게 휘두른 자국: 앞쪽 반 바퀴를 도는 초승달. 바깥 가장자리가 날이 지나간 곳이라 가장 밝고, 오른쪽(앞)으로 갈수록 진하다
  crescent: (g) => {
    const along = (alpha: number): CanvasGradient => {
      const fill = g.createConicGradient(-Math.PI * 0.62, HALF, HALF);
      for (const [at, a] of [[0, 0], [0.04, 0.1], [0.3, 0.55], [0.5, 1], [0.58, 0.9], [0.62, 0], [1, 0]] as const) fill.addColorStop(at, `rgba(255,255,255,${a * alpha})`);
      return fill;
    };
    for (let r = 58; r < 116; r += 1.5) {
      const k = (r - 58) / 58, grain = 0.45 + Math.random() * 0.55;
      g.strokeStyle = along(k * k * k * 0.5 * grain * grain); g.lineWidth = 2.2;
      g.beginPath(); g.arc(HALF, HALF, r, 0, Math.PI * 2); g.stroke();
    }
    g.filter = 'blur(3px)'; g.strokeStyle = along(0.7); g.lineWidth = 9; g.beginPath(); g.arc(HALF, HALF, 114, 0, Math.PI * 2); g.stroke();
    g.filter = 'none'; g.strokeStyle = along(1); g.lineWidth = 3; g.beginPath(); g.arc(HALF, HALF, 117, 0, Math.PI * 2); g.stroke();
  },
  // 부딪힌 순간 사방으로 뻗는 굵기가 다른 줄기
  burst: (g) => {
    radial(g, HALF, HALF, 54, [[0, 'rgba(255,255,255,1)'], [0.4, 'rgba(255,255,255,0.4)'], [1, 'rgba(255,255,255,0)']]);
    glowing(g, 4, () => {
      for (let i = 0; i < 17; i++) {
        const a = (i / 17) * Math.PI * 2 + rand(-0.16, 0.16), far = rand(58, 122), near = rand(12, 30), half = rand(2.5, 7);
        const x = Math.cos(a), y = Math.sin(a);
        g.beginPath(); g.moveTo(HALF + x * near - y * half, HALF + y * near + x * half); g.lineTo(HALF + x * far, HALF + y * far); g.lineTo(HALF + x * near + y * half, HALF + y * near - x * half); g.fill();
      }
    });
  },
  // 번개 한 줄기: 왼쪽에서 오른쪽으로 꺾이며 가고 곁가지를 친다
  bolt: (g) => {
    const path = (x: number, y: number, end: number, sway: number): [number, number][] => {
      const points: [number, number][] = [[x, y]];
      while (x < end) { x += rand(13, 27); y = HALF + (y - HALF) * 0.55 + rand(-sway, sway); points.push([Math.min(x, end), x >= end ? HALF + (y - HALF) * 0.3 : y]); }
      return points;
    };
    const main = path(8, HALF, 248, 38), twigs = [2, 4, 6].map((i) => main[Math.min(i, main.length - 2)]!).map(([x, y]) => path(x, y, x + rand(44, 76), 46));
    const line = (points: [number, number][], width: number) => { g.lineWidth = width; g.beginPath(); points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); };
    g.lineJoin = 'round'; g.lineCap = 'round';
    for (const [width, alpha, blur] of [[26, 0.22, 10], [10, 0.5, 4], [4, 1, 0.6]] as const) {
      g.strokeStyle = `rgba(255,255,255,${alpha})`; g.filter = `blur(${blur}px)`;
      line(main, width);
      for (const twig of twigs) line(twig, width * 0.45);
    }
    g.filter = 'none';
  },
  // 얼음 조각: 오른쪽이 뾰족한 결정. 면마다 밝기가 다르다
  shard: (g) => {
    const top = [[10, 128], [74, 84], [176, 92], [248, 128]] as const, low = [[10, 128], [84, 176], [184, 160], [248, 128]] as const, ridge = [[10, 128], [90, 122], [180, 124], [248, 128]] as const;
    const face = (a: readonly (readonly [number, number])[], b: readonly (readonly [number, number])[], color: string) => { g.fillStyle = color; g.beginPath(); a.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); [...b].reverse().forEach(([x, y]) => g.lineTo(x, y)); g.fill(); };
    face(top, ridge, 'rgba(255,255,255,0.95)'); face(ridge, low, 'rgba(150,170,190,0.9)');
    g.strokeStyle = '#fff'; g.lineWidth = 3;
    for (const edge of [top, ridge, low]) { g.beginPath(); edge.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }
  },
  // 떨어질 자리를 알리는 바닥 표시: 겹친 원과 눈금
  target: (g) => {
    const circle = (r: number, width: number, alpha: number, dash: number[] = []) => { g.strokeStyle = `rgba(255,255,255,${alpha})`; g.lineWidth = width; g.setLineDash(dash); g.beginPath(); g.arc(HALF, HALF, r, 0, Math.PI * 2); g.stroke(); g.setLineDash([]); };
    radial(g, HALF, HALF, 120, [[0, 'rgba(255,255,255,0)'], [0.6, 'rgba(255,255,255,0.05)'], [0.94, 'rgba(255,255,255,0.3)'], [1, 'rgba(255,255,255,0)']]);
    circle(117, 5, 1); circle(104, 2, 0.8); circle(62, 2.5, 0.7, [18, 13]);
    for (let i = 0; i < 24; i++) { g.save(); g.translate(HALF, HALF); g.rotate((i / 24) * Math.PI * 2); g.fillStyle = `rgba(255,255,255,${i % 6 ? 0.6 : 1})`; g.fillRect(i % 6 ? 92 : 78, -1.5, i % 6 ? 10 : 24, i % 6 ? 2 : 4); g.restore(); }
  },
  // 달려 나갈 때 스치는 바람결: 가는 줄 여럿
  wind: (g) => {
    g.filter = 'blur(1.6px)';
    for (let i = 0; i < 9; i++) {
      const y = 34 + i * 21 + rand(-7, 7), from = rand(6, 90), to = rand(150, 250);
      const fill = g.createLinearGradient(from, 0, to, 0);
      fill.addColorStop(0, 'rgba(255,255,255,0)'); fill.addColorStop(0.6, `rgba(255,255,255,${rand(0.35, 0.9)})`); fill.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = fill; g.fillRect(from, y, to - from, rand(4, 9));
    }
    g.filter = 'none';
  },
};

export function paintTiles(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = CELL * COLS; canvas.height = CELL * ROWS;
  const g = canvas.getContext('2d')!;
  TILES.forEach((tile, i) => {
    g.save();
    g.translate((i % COLS) * CELL, Math.floor(i / COLS) * CELL);
    // 옆 칸으로 번지지 않게 칸 안에서만 그린다
    g.beginPath(); g.rect(2, 2, CELL - 4, CELL - 4); g.clip();
    DRAW[tile](g);
    g.restore();
  });
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.generateMipmaps = false;
  map.minFilter = THREE.LinearFilter;
  return map;
}
