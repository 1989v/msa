// 손맛 조절판 (?tune=1). 느낌으로 고르는 값을 직접 움직여 보고, 고른 값을 복사해 넘길 수 있다.
// 값은 이 브라우저에 저장돼 다시 열어도 남는다.
import { feel } from './feel.ts';
import type { Feel } from './feel.ts';

// 기본값을 다시 잡으면 이름을 바꿔, 저장돼 있던 옛 값이 새 기본값을 덮지 않게 한다
const KEY = 'amp.fp.feel.2';
const SLIDERS: [keyof Feel, string, number, number, number][] = [
  ['pace', '게임 빠르기', 0.8, 1.6, 0.01],
  ['fov', '시야각', 55, 100, 1],
  ['fovRun', '달릴 때 넓어지는 시야각', 0, 20, 0.5],
  ['fovKick', '강타에 넓어지는 시야각', 0, 20, 0.5],
  ['bob', '걸음 출렁임', 0, 0.08, 0.002],
  ['roll', '옆걸음 기울임', 0, 4, 0.1],
  ['shake', '타격 흔들림', 0, 3, 0.05],
  ['landDip', '착지 내려앉기', 0, 0.2, 0.005],
  ['turn', '도는 빠르기', 90, 360, 5],
  ['track', '붙은 상대를 따라 도는 빠르기', 0, 14, 0.5],
  ['hitStop', '맞힐 때 멈칫하는 시간', 0, 120, 5],
  ['hitZoom', '맞힐 때 조여지는 시야각', 0, 10, 0.5],
];

/** 저장해 둔 값이 있으면 불러온다. 조절판을 띄우지 않아도 적용된다. */
export function loadFeel(): void {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Feel>;
    for (const [key] of SLIDERS) if (typeof saved[key] === 'number') feel[key] = saved[key];
  } catch { /* 저장소를 못 쓰면 기본값으로 한다 */ }
}

export function showTuner(): void {
  const panel = document.createElement('div');
  panel.style.cssText = 'position:fixed;right:12px;top:56px;width:270px;padding:12px 14px;background:rgba(12,14,18,.82);color:#f4f1ea;font:13px/1.4 system-ui,sans-serif;z-index:10';
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(feel)); } catch { /* 저장 없이 계속 */ } };
  for (const [key, label, min, max, step] of SLIDERS) {
    const row = document.createElement('label');
    row.style.cssText = 'display:block;margin-bottom:8px';
    const text = document.createElement('div');
    const input = document.createElement('input');
    input.type = 'range';
    input.min = String(min); input.max = String(max); input.step = String(step); input.value = String(feel[key]);
    input.style.cssText = 'width:100%;min-height:24px';
    const show = () => { text.textContent = `${label}  ${Number(feel[key]).toFixed(step < 0.01 ? 4 : step < 1 ? 2 : 0)}`; };
    input.addEventListener('input', () => { feel[key] = Number(input.value); show(); save(); });
    show();
    row.append(text, input);
    panel.appendChild(row);
  }
  const copy = document.createElement('button');
  copy.textContent = '값 복사';
  copy.style.cssText = 'font:inherit;min-height:44px;width:100%;color:#14161b;background:#f1e3c0;border:0;cursor:pointer';
  copy.addEventListener('click', () => {
    void navigator.clipboard.writeText(JSON.stringify(feel, null, 2)).then(() => { copy.textContent = '복사했습니다'; setTimeout(() => { copy.textContent = '값 복사'; }, 1500); });
  });
  // 끊김을 수로 본다: 25ms 를 넘긴 프레임 수와 가장 길었던 간격
  const pace = document.createElement('div');
  pace.style.cssText = 'margin-top:8px;font-variant-numeric:tabular-nums';
  setInterval(() => { const p = window.__fp.pace; pace.textContent = `긴 프레임 ${p.over25}번 · 가장 긴 간격 ${p.worst}ms`; }, 500);
  panel.appendChild(pace);
  const hint = document.createElement('div');
  hint.textContent = 'Esc 로 멈춘 뒤 값을 바꾸고 이어서 하세요';
  hint.style.cssText = 'margin-top:8px;opacity:.8;font-size:12px';
  panel.append(copy, hint);
  document.body.appendChild(panel);
}
