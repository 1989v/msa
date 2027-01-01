// 필살기. 때리고 맞는 동안 게이지가 차고, 가득 차면 기술 키로 악세서리마다 하나씩 있는 큰 기술을 쓴다.
// 게이지가 얼마나 빨리 차는지는 규칙(rules.ts 의 power)이 정한다. 비어 있으면 게이지가 차지 않아 아무도 쓰지 못한다.
import type { AccessoryId } from './accessories.ts';
import type { MoveId } from './moves.ts';

export const POWER_MAX = 100;

export const SUPERS: Record<AccessoryId, MoveId> = {
  none: 'ultBare',
  rocket: 'ultRocket', knuckle: 'ultKnuckle', chain: 'ultChain',
  shield: 'ultShield', claw: 'ultClaw', anchor: 'ultAnchor',
  pistols: 'ultPistols', dagger: 'ultDagger', chakram: 'ultChakram',
  greatsword: 'ultGreatsword', hammer: 'ultHammer', cannon: 'ultCannon',
  spear: 'ultSpear', staff: 'ultStaff', nunchaku: 'ultNunchaku',
};

const IDS: ReadonlySet<string> = new Set<string>(Object.values(SUPERS));
export const isSuper = (move: string | null): boolean => move !== null && IDS.has(move);
