<!-- source: portal-fe/src/pages/rank/CafeQuickCompare.tsx, portal-fe/src/pages/rank/CafeNearby.tsx, portal-fe/src/pages/rank/cafeNearbyRecipes.ts -->
# Nearby recipe presentation

Searched nearby results use the same canonical distinct recipe rows and `CafeCompactRows` card renderer as
national results. National nonblank keyword searches arrange these cards into complete brand rails with
brand pagination; nearby retains its existing recipe, branch and map presentation.
The full `comparisonMetrics` key set is intersected with those canonical rows, and the recipe's brand must also
have an actual `mapStores` branch in the current result. This avoids using capped `comparisonDrinks` or the
single default recipe returned for broad filter-only brand groups as a complete menu catalogue.

National relevance and nutrient order remain intact unless distance is explicitly included. Distance at any
priority position uses the brand's nearest returned branch; nutrient comparisons retain exact cross-product
and null-last rules. Remaining ties preserve the canonical order. Full scoped eligible rows feed summary and
minimum calculations, while URL-backed recipe pages slice only the visible cards. Branch paging is separate.

Cards precede the map and store-only list. On desktop they occupy the whole results region beside the same
15rem filter rail as national search, so nutrition columns cannot be squeezed into the old branch sidebar.
At compact desktop widths the secondary map and branch list stack below recipes. Every card retains its actual detail URL, serving basis, milk
evidence, favorite and comparison actions, plus a visible nearest-branch map action. Map and list controls focus
and scroll their destinations explicitly; existing pin-to-branch selection remains available. No-query branch
browsing and source/stock limitations remain unchanged.

The same single search field and nearby switch stay visible on mobile deep links and submitted national results.
The query heading's edit action focuses that field. Switching result modes preserves the query and explicit sort.
Scope derives from the canonical URL; rapid filter writes compose against the latest intended URL before the
router render commits. Temperature and serving-basis controls remain available nearby, while national match
counts stay hidden in scoped results.

Regression evidence is in `cafeNearbyRecipes.test.ts`, `CafeNearby.test.tsx`, `CafePage.test.tsx` and existing
sort, milk visibility and search tests. These include full metrics beyond the capped payload, exact recipe keys,
second/third distance priorities, full-scope minima across recipe pages, visible map actions with real styles at
390/1440, and map/list/branch focus. Real responsive geometry and map marker pointer behavior require browser QA.
