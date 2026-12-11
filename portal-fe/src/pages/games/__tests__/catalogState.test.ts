import { afterEach, expect, it } from 'vitest';
import { CATALOG_FRESH_MS, catalogCache, readCatalogCache, type ListResult } from '../catalogState';
afterEach(()=>catalogCache.clear());
it('retains multi-page results and scroll briefly, then expires without extending freshness on reads', () => {
 const result={ key:'new', content:[], number:2, totalPages:3, totalElements:120, error:false } as ListResult;
 catalogCache.set('new',{result,scroll:900,fetchedAt:1000});
 expect(readCatalogCache('new',1001)).toEqual({result,scroll:900,fetchedAt:1000});
 expect(readCatalogCache('new',1000+CATALOG_FRESH_MS-1)?.result.number).toBe(2);
 expect(readCatalogCache('new',1000+CATALOG_FRESH_MS)).toBeUndefined();
 expect(catalogCache.has('new')).toBe(false);
});
