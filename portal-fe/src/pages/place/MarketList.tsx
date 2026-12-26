import type { MarketDish, MarketResponse } from '../../api/marketApi';
import type { MarketViewport } from './MarketNaverMap';
import { groupMarketPins, hasMarketCoordinate, matchesMarketStore, normalizeMarketName, visibleMarketStores } from './marketView';
import type { MarketStoreSearch } from './useMarketStoreSearch';
import type { MarketStoreTypeKey } from './marketStoreType';

/** `pinned` — 지도에서 핀을 눌러 고른 동안은 그 핀의 가게만 보인다. 목록에서 가게를 눌러 지도를 맞춘 경우는 목록을 그대로 둔다. */
export function marketListStores(market: MarketResponse, query: string, storeType: MarketStoreTypeKey | null, viewport: MarketViewport | null, selectedKey: string | null, includeOutside: boolean, dishes: MarketDish[] = [], search?: MarketStoreSearch, pinned = false) {
  const stores = visibleMarketStores(market.stores, includeOutside, storeType);
  const searching = normalizeMarketName(query).length > 0;
  const keys: string[] = selectedKey?.startsWith('cluster:') ? JSON.parse(selectedKey.slice(8)) : selectedKey ? [selectedKey] : [];
  const selected = new Set(groupMarketPins(stores).filter(pin => keys.includes(pin.key)).flatMap(pin => pin.stores));
  const bounds = viewport?.bounds;
  const engine = search?.status === 'engine';
  const only = pinned && !searching && selected.size > 0;
  const rows = stores.filter(store => only ? selected.has(store) : searching ? engine ? store.id != null && search.storeIds.includes(store.id) : matchesMarketStore(store, query, dishes) != null : !bounds || !hasMarketCoordinate(store) || (store.latitude >= bounds.south && store.latitude <= bounds.north && store.longitude >= bounds.west && store.longitude <= bounds.east));
  rows.sort((a, b) => engine ? search.storeIds.indexOf(a.id!) - search.storeIds.indexOf(b.id!) : Number(hasMarketCoordinate(b)) - Number(hasMarketCoordinate(a)) || Number(selected.has(b)) - Number(selected.has(a)) || (matchesMarketStore(a, query, dishes)?.rank ?? 5) - (matchesMarketStore(b, query, dishes)?.rank ?? 5) || a.name.localeCompare(b.name, 'ko') || (a.id ?? 0) - (b.id ?? 0));
  return { rows, selected, searching, pinned: only };
}
export type MarketListing = ReturnType<typeof marketListStores>;


export { default } from './MarketListView';
