<!-- source: portal-fe/src/pages/rank/cafeTemperatureCards.ts, portal-fe/src/pages/rank/CafeCompactRows.tsx, portal-fe/src/pages/rank/CafeQuickCompare.tsx, portal-fe/src/pages/rank/CafeNearby.tsx -->
# Equivalent HOT/ICE result cards

Only the unified national and searched-nearby presentations opt in. Backend source rows, actual drink keys,
source URLs, nutrition and legacy/named comparison behavior remain separate and unchanged.

The complete sorted result scope is grouped before card pagination. A candidate bucket is the same brand,
temperature-independent menu name, declared size (both absent is allowed) and caffeine status. Only one HOT
and one ICE row may exist; duplicate temperatures or a third row make the bucket ambiguous. No menu aliases
or ingredient words are collapsed. Explicit standalone temperature prefixes/suffixes may be removed; a size
prefix such as `(L) HOT` is recognized only when it agrees with the declared size. `아이스크림` is retained.

Both rows require identical positive original ml equal to the verified cup volume, with `ROW` or
`ADMIN_VERIFIED` volume provenance. Inferred volume, unknown primary nutrition, undisclosed caffeine and
numerically different raw kcal/sugar/caffeine values cannot group. Numeric zero is valid; display rounding is
never used to prove equivalence. Other published nutrients require identical values and missingness. Optional
metadata need not be published, but conflicting English/category/serving facts, prices, ingredients/allergens,
notes or milk-option facts cannot be merged. Matching raw metadata short-circuits normalization, especially a
serving-basis text containing both temperatures. Search match type/reason/concept must also agree.

A grouped card stays at its first sorted position. Counts and extrema use comparable cards; the summary
separately shows underlying temperature-option counts. National results with a nonblank keyword place exact
menu-name cards into brand rails after global sorting and paginate whole brands, retaining each brand at its
first sorted match. Size and nutrition variants of the same exact menu remain selectable inside its card.
Other national comparisons and searched-nearby results retain their existing card pagination. A lone pair is one comparable card and cannot create a
joint minimum. Each button selects a real recipe, so name, actual detail URL, source, favorite and comparison
selection follow its actual key. Choices persist across pages and national/nearby mode in the current search;
the existing detail-return context carries them back. A single-temperature filter leaves only that recipe.

Local temperature choice does not alter semantic nearby requests. Canonical candidates and selection objects
are stable by content, so choosing HOT/ICE cannot trigger an extra nearby POST. Location, menu, serving or
filter changes still invalidate requests. Nearby cards retain the real nearest-branch/map action.

## Screen copy evidence

| Location | Confirmed action or branch | Copy |
|---|---|---|
| Paired-card option | Selects the actual source recipe with that temperature | HOT / ICE |
| Paired-card note | All three exact raw primary nutrition values are equal | 칼로리·당류·카페인이 같습니다. |
| Summary option count | Counts distinct underlying source recipes rather than comparable cards | 온도 옵션 N개 |

Focused regression: `cafeTemperatureCards.test.ts`, `CafeTemperatureCards.test.tsx`, `CafePage.test.tsx`,
`CafeNearby.test.tsx` and existing comparison-scope/search tests. Coverage includes ambiguous/excluded pairs,
non-adjacent counterparts before paging, source/action identity, zero, strict optional nutrient differences,
100ml, single-temperature results, active selection across pages, truthful ties and no extra nearby request.
