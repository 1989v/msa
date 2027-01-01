// 혼자 하는 판: 규칙(shared)을 이 탭에서 돌리고 상대는 봇이다. 서버가 없다.
import { BARREL_HIT, BOMB_HIT, CRATE_HIT, EMPTY_INPUT, MOVES, World, botInput, navOf, newBotMemory, randomLoadout, tuneMoves, tuneRules, tuneShots } from '@amp/shared';
import type { AccessoryId, BotMemory, Input, MapId, ModeId, RankEntry, StyleId, WorldEvent } from '@amp/shared';

import { BLAST, FP_RULES, SHOTS, movePatch } from './tuning.ts';

// 1인칭판의 수치 조정을 규칙의 표에 덮어쓴다. 판을 만들기 전에 한 번만 한다
tuneMoves(movePatch(MOVES));
tuneShots(SHOTS);
tuneRules(FP_RULES);
Object.assign(BARREL_HIT, BLAST.barrel);
Object.assign(BOMB_HIT, BLAST.bomb);
Object.assign(CRATE_HIT, BLAST.crate);

const BOT_NAMES = ['알파', '브라보', '찰리', '델타', '에코', '폭스', '골프'];

export interface SessionOptions { mapId: MapId; modeId: ModeId; seconds: number; bots: number; name: string; style: StyleId; acc: AccessoryId; /** 상대가 가만히 서 있다. */ still: boolean }

export class Session {
  readonly world: World;
  readonly myId = 0;
  ranking: RankEntry[] | null = null;
  private readonly memories: (BotMemory | undefined)[] = [];
  private events: WorldEvent[] = [];
  private pilot: BotMemory | undefined;
  readonly options: SessionOptions;

  constructor(options: SessionOptions) {
    this.options = options;
    this.world = new World({ mapId: options.mapId, modeId: options.modeId, seconds: options.seconds, seed: (Math.random() * 0xffffffff) >>> 0 });
    navOf(this.world.map); // 봇의 길 지도는 처음 한 번 만드는 데 오래 걸려서 판이 시작되기 전에 만들어 둔다
    this.world.addPlayer(0, options.name, 0, options.acc, false, options.style);
    for (let i = 1; i <= Math.max(1, Math.min(7, options.bots)); i++) {
      const { style, acc } = randomLoadout(this.world.rng);
      this.world.addPlayer(i, BOT_NAMES[i - 1]!, 0, acc, true, style);
      this.memories[i] = newBotMemory(this.world.rng);
    }
  }

  tick(input: Input): void {
    if (this.ranking) return;
    const inputs: (Input | undefined)[] = [input];
    for (let i = 1; i < this.world.players.length; i++) {
      const p = this.world.players[i], memory = this.memories[i];
      if (p && memory) inputs[i] = this.options.still ? EMPTY_INPUT : botInput(this.world, p, memory);
    }
    for (const e of this.world.step(inputs)) {
      this.events.push(e);
      if (e.t === 'end') this.ranking = e.ranking;
    }
  }

  /** 봇이 내 몸을 몬다면 낼 입력 (검사용 자동 조종). */
  autopilot(): Input {
    this.pilot ??= newBotMemory(this.world.rng);
    return botInput(this.world, this.world.players[this.myId]!, this.pilot);
  }

  /** 지난번 뒤로 쌓인 사건을 꺼낸다. */
  drain(): WorldEvent[] {
    const out = this.events;
    this.events = [];
    return out;
  }
}
