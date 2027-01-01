// 화면 위 표시. 조준점, 체력·가드, 남은 시간, 상대 이름표, 맞은 방향, 안내 문구, 결과.
// 오른쪽 위(120×46px)와 오른쪽 아래(58×58px)는 게임 사이트의 단추 자리라 비워 둔다.
import type { Player, RankEntry } from '@amp/shared';

const STYLE = `
.hud { position: fixed; inset: 0; pointer-events: none; font: 600 14px/1.3 system-ui, -apple-system, 'Apple SD Gothic Neo', sans-serif; color: #f4f1ea; text-shadow: 0 1px 2px rgba(0,0,0,.7); user-select: none; }
.hud .dot { position: absolute; left: 50%; top: 50%; width: 6px; height: 6px; margin: -3px; border-radius: 50%; background: rgba(255,255,255,.85); box-shadow: 0 0 0 1px rgba(0,0,0,.45); }
.hud .vitals { position: absolute; left: 28px; bottom: 26px; width: 300px; }
.hud .bar { position: relative; height: 14px; margin-top: 6px; background: rgba(12,14,18,.55); border: 1px solid rgba(255,255,255,.22); }
.hud .bar i { position: absolute; left: 0; top: 0; bottom: 0; transform-origin: left; }
.hud .hp i { background: #7ccf5a; }
.hud .hp.low i { background: #e0a23a; }
.hud .guard { height: 7px; }
.hud .guard i { background: #6fb7e8; }
.hud .label { display: flex; justify-content: space-between; font-size: 12px; letter-spacing: .04em; opacity: .9; }
.hud .clock { position: absolute; left: 50%; top: 18px; transform: translateX(-50%); font-size: 22px; font-variant-numeric: tabular-nums; }
.hud .seek { position: absolute; left: 50%; top: 50px; transform: translateX(-50%); display: none; align-items: center; gap: 7px; font-size: 14px; font-variant-numeric: tabular-nums; color: #ffd98a; }
.hud .seek i { font-style: normal; font-size: 17px; line-height: 1; }
.hud .feed { position: absolute; right: 24px; top: 64px; text-align: right; font-size: 13px; }
.hud .feed div { margin-bottom: 3px; transition: opacity .6s; }
.hud .plate { position: absolute; transform: translate(-50%, -100%); text-align: center; font-size: 12px; white-space: nowrap; }
.hud .plate b { display: block; width: 64px; height: 5px; margin: 3px auto 0; background: rgba(12,14,18,.6); }
.hud .plate b i { display: block; height: 100%; background: #e9e4d8; transform-origin: left; }
.hud .from { position: absolute; left: 50%; top: 50%; width: 0; height: 0; opacity: 0; transition: opacity .5s; }
.hud .from::after { content: ''; position: absolute; left: -46px; top: -168px; width: 92px; height: 20px; border-top: 5px solid #ffcf6b; border-radius: 50% 50% 0 0 / 100% 100% 0 0; filter: drop-shadow(0 0 6px rgba(255,190,90,.8)); }
.hud .flash { position: absolute; inset: 0; opacity: 0; transition: opacity .35s; box-shadow: inset 0 0 160px 40px rgba(255,236,200,.5); }
.hud .center { position: absolute; left: 0; right: 0; top: 30%; text-align: center; font-size: 54px; font-weight: 800; letter-spacing: .02em; }
.hud .center small { display: block; margin-top: 10px; font-size: 16px; font-weight: 600; }
.hud .panel { position: absolute; inset: 0; z-index: 5; display: none; place-content: center; text-align: center; background: rgba(8,9,12,.6); pointer-events: auto; }
.hud .panel.on { display: grid; }
.hud .panel h1 { margin: 0 0 6px; font-size: 40px; }
.hud .panel p { margin: 0 0 18px; font-size: 16px; opacity: .92; }
.hud .panel ol { margin: 0 auto 22px; padding: 0; list-style: none; width: 320px; text-align: left; font-size: 15px; }
.hud .panel li { display: flex; justify-content: space-between; padding: 5px 2px; border-bottom: 1px solid rgba(255,255,255,.14); }
.hud .panel li.me { color: #ffd98a; }
.hud .panel button { font: inherit; font-size: 17px; min-width: 200px; min-height: 48px; padding: 10px 26px; color: #14161b; background: #f1e3c0; border: 0; cursor: pointer; }
.hud .keys { margin-top: 18px; font-size: 13px; opacity: .85; }
.hud .gear { position: absolute; right: 72px; bottom: 26px; width: 240px; text-align: right; }
.hud .gear .name { font-size: 15px; }
.hud .skill i { background: #f0c24b; }
.hud .skill.ready i { background: #ffe08a; }
.hud .finisher { height: 11px; }
.hud .finisher i { background: linear-gradient(90deg, #b8542c, #f08a3a); }
.hud .finisher.ready { border-color: #ffcf6b; animation: ready .7s ease-in-out infinite alternate; }
.hud .finisher.ready i { background: linear-gradient(90deg, #ff9d3c, #ffe9a8); }
.hud .label b.key { padding: 0 6px; color: #14161b; background: #ffcf6b; text-shadow: none; }
@keyframes ready { from { box-shadow: 0 0 4px rgba(255,190,90,.5); } to { box-shadow: 0 0 16px 3px rgba(255,200,110,.95); } }
.hud .banner { position: absolute; left: 0; right: 0; top: 13%; text-align: center; opacity: 0; font-size: 40px; font-weight: 800; font-style: italic; color: #ffe2a0; text-shadow: 0 2px 0 rgba(0,0,0,.65), 0 0 22px rgba(255,160,60,.75); }
.hud .prompt { position: absolute; left: 0; right: 0; bottom: 174px; text-align: center; font-size: 17px; }
.hud .hint { position: absolute; left: 50%; bottom: 128px; width: min(700px, 92vw); transform: translateX(-50%); text-align: center; font-size: 13px; opacity: .9; transition: opacity .8s; }
.hud .mark { position: absolute; left: 50%; top: 50%; width: 30px; height: 30px; margin: -15px; opacity: 0; }
.hud .mark::before, .hud .mark::after { content: ''; position: absolute; left: 0; top: 13px; width: 30px; height: 3px; background: linear-gradient(90deg, #fff 0 30%, transparent 30% 70%, #fff 70%); }
.hud .mark::before { transform: rotate(45deg); }
.hud .mark::after { transform: rotate(-45deg); }
.hud .mark.heavy::before, .hud .mark.heavy::after { height: 5px; top: 12px; background: linear-gradient(90deg, #ffd27a 0 32%, transparent 32% 68%, #ffd27a 68%); }
.hud .combo { position: absolute; right: 13%; top: 30%; text-align: right; opacity: 0; transition: opacity .35s; transform-origin: right center; color: #ffd98a; text-shadow: 0 2px 0 rgba(0,0,0,.6), 0 0 14px rgba(0,0,0,.65); }
.hud .combo b { font-size: 60px; font-weight: 800; line-height: 1; font-style: italic; }
.hud .combo span { margin-left: 6px; font-size: 22px; font-weight: 800; font-style: italic; }
.hud .combo small { display: block; margin-top: 2px; font-size: 14px; opacity: .9; }
.hud .roster { position: absolute; left: 50%; bottom: 24px; transform: translateX(-50%); display: flex; justify-content: center; gap: 6px; width: calc(100vw - 668px); }
.hud .who { flex: 0 1 82px; min-width: 0; padding: 5px 7px 6px; box-sizing: border-box; background: rgba(12,14,18,.52); border: 1px solid rgba(255,255,255,.16); font-size: 12px; line-height: 1.25; }
.hud .who div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hud .who .g { font-size: 11px; opacity: .75; }
.hud .who b { display: block; height: 5px; margin-top: 4px; background: rgba(255,255,255,.14); }
.hud .who b i { display: block; height: 100%; background: #7ccf5a; transform-origin: left; }
.hud .who.low b i { background: #e0a23a; }
.hud .who.out { opacity: .4; }
.hud .who.struck { border-color: #ffd98a; }
.hud.noaim .dot, .hud.noaim .mark, .hud.noaim .from { display: none; }
.hud .plate.me { color: #ffd98a; }
.hud .plate.me b i { background: #7ccf5a; }
.hud .blind { position: absolute; inset: 0; background: #fff; opacity: 0; pointer-events: none; }
.hud .near { position: absolute; padding: 4px 9px; font-size: 14px; font-variant-numeric: tabular-nums; color: #f4f1ea; background: rgba(12,14,18,.5); border: 1px solid rgba(255,255,255,.25); opacity: 0; transition: opacity .18s; }
.hud .near.l { left: 18px; top: 46%; }
.hud .near.r { right: 18px; top: 46%; }
.hud .near.b { left: 50%; bottom: 204px; transform: translateX(-50%); }
.hud .near.hot { color: #14161b; background: #ffcf6b; border-color: #ffcf6b; }
.hud .card { display: flex; gap: 14px; justify-content: center; margin: 0 auto 6px; }
.hud .card div { width: 118px; text-align: left; font-size: 12px; opacity: .92; }
.hud .card b { display: block; height: 6px; margin-top: 4px; background: rgba(255,255,255,.16); }
.hud .card b i { display: block; height: 100%; background: #f1e3c0; transform-origin: left; }
.hud .panel .traits { min-height: 20px; margin: 0 auto 14px; font-size: 13px; color: #ffd98a; }
.hud .pick { display: flex; gap: 10px; justify-content: center; margin: 6px 0 8px; opacity: .55; }
.hud .pick.on { opacity: 1; }
.hud .pick span { min-width: 108px; min-height: 44px; padding: 10px 12px; font-size: 16px; box-sizing: border-box; border: 2px solid rgba(255,255,255,.25); background: rgba(12,14,18,.5); cursor: pointer; }
.hud .pick span.sel { border-color: #f1e3c0; color: #14161b; background: #f1e3c0; }
.hud .panel .what { max-width: 620px; min-height: 44px; margin: 0 auto 14px; font-size: 14px; opacity: .92; }
`;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, className: string, parent: HTMLElement): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  node.className = className;
  parent.appendChild(node);
  return node;
}

export interface Choice { name: string; desc: string }
export interface Gear { style: string; acc: string; /** 기술을 다시 쓸 수 있기까지 0(바로 가능)~1. */ cooldown: number; ammo: string; /** 필살기 이름과 모인 정도 0~1. */ finisher: string; power: number }

/** 맨 아래 줄에 보이는 다른 사람 하나. hp 는 0~1. */
export interface Rival { id: number; name: string; gear: string; hp: number; out: boolean; struck: boolean }

export interface Plate { id: number; name: string; x: number; y: number; visible: boolean; hp: number }

export class Hud {
  private readonly root: HTMLElement;
  private readonly hp: HTMLElement;
  private readonly hpFill: HTMLElement;
  private readonly hpText: HTMLElement;
  private readonly guardFill: HTMLElement;
  private readonly clock: HTMLElement;
  private readonly feed: HTMLElement;
  private readonly from: HTMLElement;
  private readonly flash: HTMLElement;
  private readonly white: HTMLElement;
  private readonly center: HTMLElement;
  private readonly panel: HTMLElement;
  private readonly gearName: HTMLElement;
  private readonly skill: HTMLElement;
  private readonly skillFill: HTMLElement;
  private readonly skillText: HTMLElement;
  private readonly promptLine: HTMLElement;
  private readonly hintLine: HTMLElement;
  private readonly mark: HTMLElement;
  private readonly comboBox: HTMLElement;
  private readonly comboCount: HTMLElement;
  private readonly comboDamage: HTMLElement;
  private readonly rosterRow: HTMLElement;
  private readonly seekMark: { node: HTMLElement; arrow: HTMLElement; text: HTMLElement };
  private readonly nearMarks: Record<'l' | 'r' | 'b', { node: HTMLElement; shown: string }>;
  private readonly finisher: HTMLElement;
  private readonly finisherFill: HTMLElement;
  private readonly finisherName: HTMLElement;
  private readonly finisherText: HTMLElement;
  private finisherShown = '';
  private readonly bannerLine: HTMLElement;
  private readonly rivals = new Map<number, { node: HTMLElement; gear: HTMLElement; fill: HTMLElement; shown: string }>();
  private readonly plates = new Map<number, { node: HTMLElement; fill: HTMLElement }>();
  private centerUntil = 0;

  constructor() {
    const style = document.createElement('style');
    style.textContent = STYLE;
    document.head.appendChild(style);
    this.root = el('div', 'hud', document.body);
    el('div', 'dot', this.root);
    this.mark = el('div', 'mark', this.root);
    this.flash = el('div', 'flash', this.root);
    this.white = el('div', 'blind', this.root);
    this.comboBox = el('div', 'combo', this.root);
    this.comboCount = el('b', '', this.comboBox);
    el('span', '', this.comboBox).textContent = '연타';
    this.comboDamage = el('small', '', this.comboBox);
    this.from = el('div', 'from', this.root);
    const vitals = el('div', 'vitals', this.root);
    const hpLabel = el('div', 'label', vitals);
    el('span', '', hpLabel).textContent = '체력';
    this.hpText = el('span', '', hpLabel);
    this.hp = el('div', 'bar hp', vitals);
    this.hpFill = el('i', '', this.hp);
    const guardLabel = el('div', 'label', vitals);
    guardLabel.style.marginTop = '8px';
    el('span', '', guardLabel).textContent = '가드';
    this.guardFill = el('i', '', el('div', 'bar guard', vitals));
    const gear = el('div', 'gear', this.root);
    this.gearName = el('div', 'name', gear);
    const skillLabel = el('div', 'label', gear);
    skillLabel.style.marginTop = '6px';
    el('span', '', skillLabel).textContent = '기술 Z+X+C';
    this.skillText = el('span', '', skillLabel);
    this.skill = el('div', 'bar guard skill', gear);
    this.skillFill = el('i', '', this.skill);
    const finisherLabel = el('div', 'label', gear);
    finisherLabel.style.marginTop = '8px';
    this.finisherName = el('span', '', finisherLabel);
    this.finisherText = el('span', '', finisherLabel);
    this.finisher = el('div', 'bar finisher', gear);
    this.finisherFill = el('i', '', this.finisher);
    this.finisherFill.style.right = '0';
    this.bannerLine = el('div', 'banner', this.root);
    this.rosterRow = el('div', 'roster', this.root);
    const seek = el('div', 'seek', this.root);
    this.seekMark = { node: seek, arrow: el('i', '', seek), text: el('span', '', seek) };
    this.seekMark.arrow.textContent = '▲';
    this.nearMarks = { l: { node: el('div', 'near l', this.root), shown: '' }, r: { node: el('div', 'near r', this.root), shown: '' }, b: { node: el('div', 'near b', this.root), shown: '' } };
    this.promptLine = el('div', 'prompt', this.root);
    this.hintLine = el('div', 'hint', this.root);
    this.clock = el('div', 'clock', this.root);
    this.feed = el('div', 'feed', this.root);
    this.center = el('div', 'center', this.root);
    this.panel = el('div', 'panel', this.root);
  }

  update(me: Player | undefined, timeLeft: number, plates: Plate[], now: number, gear: Gear | null): void {
    if (gear) {
      this.gearName.textContent = `${gear.style} · ${gear.acc}`;
      this.skillFill.style.transform = `scaleX(${1 - gear.cooldown})`;
      this.skillFill.style.right = '0';
      this.skill.classList.toggle('ready', gear.cooldown <= 0);
      this.skillText.textContent = gear.ammo;
      // 값이 바뀔 때만 화면을 건드린다
      const percent = Math.min(100, Math.floor(gear.power * 100)), shown = `${gear.finisher}|${percent}`;
      if (shown !== this.finisherShown) {
        this.finisherShown = shown;
        this.finisherName.textContent = `필살기 ${gear.finisher}`;
        this.finisherText.innerHTML = '';
        if (percent >= 100) el('b', 'key', this.finisherText).textContent = 'Z+X+C'; else this.finisherText.textContent = `${percent}%`;
        this.finisherFill.style.transform = `scaleX(${percent / 100})`;
        this.finisher.classList.toggle('ready', percent >= 100);
      }
    }
    if (me) {
      const ratio = Math.max(0, me.hp / me.maxHp);
      this.hpFill.style.transform = `scaleX(${ratio})`;
      this.hpFill.style.right = '0';
      this.hp.classList.toggle('low', ratio < 0.35);
      this.hpText.textContent = String(Math.max(0, Math.ceil(me.hp)));
      this.guardFill.style.transform = `scaleX(${Math.max(0, Math.min(1, me.guard / 100))})`;
      this.guardFill.style.right = '0';
    }
    const seconds = Math.max(0, Math.ceil(timeLeft));
    this.clock.textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
    const seen = new Set<number>();
    for (const plate of plates) {
      seen.add(plate.id);
      let entry = this.plates.get(plate.id);
      if (!entry) {
        const node = el('div', plate.id === 0 ? 'plate me' : 'plate', this.root);
        el('span', '', node).textContent = plate.name;
        entry = { node, fill: el('i', '', el('b', '', node)) };
        this.plates.set(plate.id, entry);
      }
      entry.node.style.display = plate.visible ? '' : 'none';
      entry.node.style.left = `${plate.x}px`;
      entry.node.style.top = `${plate.y}px`;
      entry.fill.style.transform = `scaleX(${Math.max(0, plate.hp)})`;
    }
    for (const [id, entry] of this.plates) if (!seen.has(id)) entry.node.style.display = 'none';
    if (this.centerUntil && now > this.centerUntil) { this.center.textContent = ''; this.centerUntil = 0; }
  }

  /** 맞았다: 화면 가장자리가 밝아지고, 때린 쪽을 호로 가리킨다. angle 은 정면에서 시계 방향(rad). */
  hitFrom(angle: number): void {
    this.from.style.transition = 'none';
    this.from.style.transform = `rotate(${angle}rad)`;
    this.from.style.opacity = '1';
    this.flash.style.transition = 'none';
    this.flash.style.opacity = '1';
    requestAnimationFrame(() => {
      this.from.style.transition = '';
      this.from.style.opacity = '0';
      this.flash.style.transition = '';
      this.flash.style.opacity = '0';
    });
  }

  /** 맨 아래 줄: 다른 사람들의 체력. 탈락한 사람은 흐리게 남는다. */
  roster(rivals: Rival[]): void {
    const seen = new Set<number>();
    for (const rival of rivals) {
      seen.add(rival.id);
      let cell = this.rivals.get(rival.id);
      if (!cell) {
        const node = el('div', 'who', this.rosterRow);
        el('div', '', node).textContent = rival.name;
        const gear = el('div', 'g', node);
        cell = { node, gear, fill: el('i', '', el('b', '', node)), shown: '' };
        this.rivals.set(rival.id, cell);
      }
      // 값이 바뀔 때만 화면을 건드린다
      const hp = Math.max(0, Math.round(rival.hp * 100));
      const shown = `${rival.gear}|${hp}|${rival.out}|${rival.struck}`;
      if (shown === cell.shown) continue;
      cell.shown = shown;
      cell.gear.textContent = rival.out ? '탈락' : rival.gear;
      cell.fill.style.transform = `scaleX(${rival.out ? 0 : hp / 100})`;
      cell.node.className = `who${rival.out ? ' out' : ''}${hp < 35 ? ' low' : ''}${rival.struck ? ' struck' : ''}`;
    }
    for (const [id, cell] of this.rivals) if (!seen.has(id)) { cell.node.remove(); this.rivals.delete(id); }
  }

  /** 화면에 상대가 한 명도 없을 때 가장 가까운 상대 쪽을 가리킨다. turn 은 정면에서 왼쪽으로 몇 rad. */
  seek(target: { turn: number; d: number } | null): void {
    this.seekMark.node.style.display = target ? 'flex' : 'none';
    if (!target) return;
    this.seekMark.arrow.style.transform = `rotate(${-target.turn}rad)`;
    this.seekMark.text.textContent = `${Math.round(target.d)}m`;
  }

  /** 내가 쓴 필살기의 이름이 위쪽에 잠깐 뜬다. */
  banner(text: string): void {
    this.bannerLine.textContent = text;
    this.bannerLine.animate([{ opacity: 0, transform: 'scale(1.6)' }, { opacity: 1, transform: 'scale(1)', offset: 0.16 }, { opacity: 1, transform: 'scale(1)', offset: 0.75 }, { opacity: 0, transform: 'scale(1.04)' }], { duration: 1200, easing: 'ease-out' });
  }

  /** 조준점. 뒤에서 보는 시점에서는 쓰지 않는다. */
  aim(on: boolean): void { this.root.classList.toggle('noaim', !on); }

  /** 화면 밖 가까운 상대를 가장자리에 알린다. 공격 중인 상대는 밝게 뜬다. */
  around(near: Record<'l' | 'r' | 'b', { d: number; striking: boolean } | null>): void {
    for (const side of ['l', 'r', 'b'] as const) {
      const mark = this.nearMarks[side], who = near[side];
      const meters = who ? `${Math.max(1, Math.round(who.d))}m` : '';
      const text = !who ? '' : side === 'l' ? `◀ ${meters}` : side === 'r' ? `${meters} ▶` : `▼ 뒤 ${meters}`;
      const shown = `${text}|${who?.striking ?? false}`;
      if (shown === mark.shown) continue;
      mark.shown = shown;
      if (who) { mark.node.textContent = text; mark.node.className = `near ${side}${who.striking ? ' hot' : ''}`; }
      mark.node.style.opacity = who ? '1' : '0';
    }
  }

  /** 내 공격이 닿았다: 조준점에 표시가 튄다. */
  /** 섬광탄에 당했다. 화면이 하얗게 됐다가 돌아온다. */
  blind(): void { this.white.animate([{ opacity: 0.94 }, { opacity: 0.86, offset: 0.35 }, { opacity: 0 }], { duration: 1100, easing: 'ease-out' }); }

  marker(heavy: boolean): void {
    this.mark.classList.toggle('heavy', heavy);
    this.mark.animate([{ opacity: 1, transform: 'scale(.7)' }, { opacity: 0, transform: `scale(${heavy ? 1.8 : 1.3})` }], { duration: heavy ? 280 : 170, easing: 'ease-out' });
  }

  /** 이어서 맞힌 횟수와 그동안 준 피해. 두 번째부터 보이고, count 0 이면 지운다. */
  combo(count: number, damage: number): void {
    if (count < 2) { this.comboBox.style.opacity = '0'; return; }
    this.comboCount.textContent = String(count);
    this.comboDamage.textContent = `피해 ${damage}`;
    this.comboBox.style.opacity = '1';
    this.comboBox.animate([{ transform: 'scale(1.35)' }, { transform: 'scale(1)' }], { duration: 150, easing: 'ease-out' });
  }

  say(text: string, small = '', holdMs = 0, now = 0): void {
    this.center.textContent = text;
    if (small) el('small', '', this.center).textContent = small;
    this.centerUntil = holdMs ? now + holdMs : 0;
  }

  log(text: string): void {
    const line = el('div', '', this.feed);
    line.textContent = text;
    while (this.feed.children.length > 5) this.feed.firstElementChild!.remove();
    setTimeout(() => { line.style.opacity = '0'; }, 3500);
    setTimeout(() => line.remove(), 4200);
  }

  /** 가운데 창. button 이 있으면 누를 수 있는 버튼을 단다. */
  showPanel(title: string, note: string, ranking: RankEntry[] | null, myId: number, button: { label: string; onClick: () => void } | null, keys = ''): void {
    this.panel.replaceChildren();
    el('h1', '', this.panel).textContent = title;
    el('p', '', this.panel).textContent = note;
    if (ranking) {
      const list = el('ol', '', this.panel);
      for (const r of ranking) {
        const row = el('li', r.id === myId ? 'me' : '', list);
        el('span', '', row).textContent = `${r.rank}위  ${r.name}`;
        el('span', '', row).textContent = `쓰러뜨림 ${Math.max(0, r.kos)}`;
      }
    }
    if (button) {
      const b = el('button', '', this.panel);
      b.textContent = button.label;
      b.addEventListener('click', button.onClick);
    }
    if (keys) el('div', 'keys', this.panel).textContent = keys;
    this.panel.classList.add('on');
  }

  /** 직업과 악세서리를 고르는 창. row 0 이 직업 줄, 1 이 악세서리 줄이다. */
  showSelect(row: number, styles: Choice[], style: number, accs: Choice[], acc: number, bars: [string, number][], traits: string[], onPick: (row: number, index: number) => void, onStart: () => void): void {
    this.panel.replaceChildren();
    el('h1', '', this.panel).textContent = '직업과 악세서리';
    const line = (index: number, choices: Choice[], selected: number) => {
      const list = el('div', `pick${row === index ? ' on' : ''}`, this.panel);
      choices.forEach((choice, i) => {
        const cell = el('span', i === selected ? 'sel' : '', list);
        cell.textContent = choice.name;
        cell.addEventListener('click', () => onPick(index, i));
      });
      el('div', 'what', this.panel).textContent = choices[selected]?.desc ?? '';
    };
    line(0, styles, style);
    line(1, accs, acc);
    // 고른 조합의 성격: 막대 넷과 이 무기만의 것
    const card = el('div', 'card', this.panel);
    for (const [label, value] of bars) {
      const cell = el('div', '', card);
      cell.textContent = label;
      el('i', '', el('b', '', cell)).style.transform = `scaleX(${value})`;
    }
    el('div', 'traits', this.panel).textContent = traits.join(' · ');
    const b = el('button', '', this.panel);
    b.textContent = '시작';
    b.addEventListener('click', onStart);
    el('div', 'keys', this.panel).textContent = '← → 고르기 · ↑ ↓ 직업과 악세서리 사이 옮기기 · Enter 시작';
    this.panel.classList.add('on');
  }

  /** 화면 가운데 아래의 한 줄 안내 (지금 할 수 있는 것). 없으면 빈 문자열. */
  prompt(text: string): void { if (this.promptLine.textContent !== text) this.promptLine.textContent = text; }

  /** 맨 아래 키 안내. 빈 문자열이면 서서히 사라진다. */
  hint(text: string): void {
    if (text) { this.hintLine.textContent = text.split(' · ').map((part) => part.replaceAll(' ', '\u00a0')).join(' · '); this.hintLine.style.opacity = '0.9'; } else this.hintLine.style.opacity = '0';
  }

  hidePanel(): void { this.panel.classList.remove('on'); }

  dispose(): void { this.root.remove(); }
}
