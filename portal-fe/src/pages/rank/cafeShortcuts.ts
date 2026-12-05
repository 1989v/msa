import type { CafeShortcutEntry } from '../../api/rankingApi';
import { recordCafeShortcut } from '../../api/rankingApi';

/** Cold recommendations, never presented as observed popularity. Keys mirror the fixed server allowlist. */
export const cafeShortcutFallback: CafeShortcutEntry[] = [
  ['americano','아메리카노','아메리카노',['아메리카노','americano']],
  ['latte','카페라떼','카페라떼',['카페라떼','카페라테','cafe latte','café latte']],
  ['vanilla','바닐라라떼','바닐라라떼',['바닐라라떼','바닐라라테','vanilla latte']],
  ['green-tea','말차·녹차','녹차',['녹차','말차','녹차라떼','말차라떼','matcha','green tea','matcha latte','green tea latte']],
  ['cold-brew','콜드브루','콜드브루',['콜드브루','cold brew']],
  ['chocolate','초콜릿','초콜릿',['초콜릿','초코','chocolate']],
  ['strawberry','딸기','딸기',['딸기']], ['lemon','레몬','레몬',['레몬']],
].map(([key,label,query,aliases]) => ({ key:key as string,label:label as string,query:query as string,aliases:aliases as string[],searchCount:null,shortcutCount:null }));
// Same boundary presentation tokens as DrinkNames.normalize; raw text never enters the counter request.
const tokens='HOT|ICED|ICE|핫|아이스|S|R|M|L|XL|EX|K|Tall|Grande|Venti|Short|Regular|Large|스몰|레귤러|미디엄|라지|점보';
const prefix=new RegExp(`^(?:[HI]-|\\((?:${tokens})\\)\\s*|(?:HOT|ICED|ICE|핫|아이스)\\s+|디카페인\\s*(?=\\S))`,'i');
const suffix=new RegExp(`(?:\\s*\\((?:${tokens})(?:/(?:${tokens}))*\\)|\\s+(?:${tokens}))$`,'i');
const compact = (query:string) => {
  let name=query.normalize('NFKC').trim().replace(/\s+/g,' ');let previous='';
  while(previous!==name){previous=name;name=name.replace(prefix,'').replace(suffix,'').trim();}
  return name.replace(/\s+/g,'').toLowerCase().replace(/라테/g,'라떼').replace(/마키아또|마끼야또|마키아토|마끼아토/g,'마끼아또');
};
export const resolveCafeShortcut = (query: string, entries: CafeShortcutEntry[]) => entries.find(term => term.aliases.some(alias => compact(alias) === compact(query)));
let seenDay = '';
const seen = new Set<string>();
/** Request/render retries cannot count twice. This bounded memory is dedup only; ordering always comes from shared Redis. */
export function countCommittedCafeShortcut(term: CafeShortcutEntry, action: 'SEARCH' | 'SHORTCUT', now = new Date()): void {
  const day = new Date(now.getTime() + 9*60*60*1000).toISOString().slice(0,10);
  if (seenDay !== day) { seenDay = day; seen.clear(); }
  const key = `${term.key}:${action}`;
  if (seen.has(key)) return;
  seen.add(key);
  void recordCafeShortcut(term.key,action).catch(() => { /* No automatic retry; counting must never block search. */ });
}

export function millisecondsUntilNextCafeDay(now=Date.now()):number { return 86_400_000-((now+9*3_600_000)%86_400_000)+50; }
