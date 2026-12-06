package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.*
import com.kgd.ranking.application.cafe.service.CafeNearbyService
import com.kgd.ranking.application.cafe.usecase.*
import com.kgd.ranking.domain.cafe.model.CaffeineStatus
import com.kgd.ranking.domain.cafe.model.CafeGeo
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.kotest.assertions.throwables.shouldThrow
import io.mockk.*
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset
import java.math.BigDecimal

class CafeNearbyServiceTest : BehaviorSpec({
    val port = mockk<CafeStoreRepositoryPort>()
    val drinks = mockk<CafeDrinkRepositoryPort>()
    val province = CafeArea("1100000000", "서울", "PROVINCE", null, 37.5, 127.0, "https://www.data.go.kr/reference")
    val area = province.copy(code = "1168000000", name = "강남구", level = "DISTRICT", parentCode = province.code)
    val meta = CafeSnapshotMeta("v1", LocalDate.now(ZoneOffset.UTC), Instant.now(), Instant.now(), "v1")
    val store = CafeStoreRecord("public-store", "starbucks", "스타벅스", "스타벅스", "강남점", "서울 강남구", 37.5001, 127.0001, area.code, "CONFIRMED", mapOf("unknown" to "raw"))
    val row = CafeDrinkResponse.of(cafeItem("starbucks", "라떼").toDomain())
    beforeTest {
        clearMocks(port, drinks)
        every { port.metadata() } returns meta
        every { port.areas(null) } returns listOf(province)
        every { port.area(area.code) } returns area
        every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(store)
        every { drinks.search(any()) } returns CafeDrinkPage(listOf(row), 1, 0, 200)
        every { drinks.variants(any()) } returns listOf(row)
    }
    Given("validated complete local projection") {
        val service = CafeNearbyService(port, drinks, true)
        Then("explicit distance-only store discovery needs no drink lookup or invented nutrition") {
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(
                store, store.copy(storeKey = "far", latitude = 37.502),
                store.copy(storeKey = "unsupported", brandSlug = "unknown"),
                store.copy(storeKey = "review", mappingStatus = "REVIEW"),
            )
            val result = service.search(CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), browseStores = true, groupByBrand = true))
            result.locationKind shouldBe "MANUAL"
            result.brandGroups.size shouldBe 1
            result.brandGroups.single().selectedDrink shouldBe null
            result.brandGroups.single().variants shouldBe emptyList()
            result.mapStores.map { it.storeKey } shouldBe listOf("public-store", "far")
            result.comparisonDrinks shouldBe emptyList()
            result.nearbyStoresWithoutNutrition shouldBe 0
            verify { drinks wasNot Called }
            listOf(
                CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0)),
                CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), browseStores = true, sort = "sugar"),
                CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), browseStores = true, maxSugar = BigDecimal.TEN),
                CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), browseStores = true, drinkName = "라떼"),
            ).forEach { request -> shouldThrow<CafeNearbyInvalid> { service.search(request) } }
        }
        Then("manual search centers preserve source kind and the current-coordinate validation contract") {
            val current = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼"))
            val manual = service.search(CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), drinkName = "라떼"))
            manual.locationKind shouldBe "MANUAL"
            current.locationKind shouldBe "CURRENT"
            manual.items.map { it.storeKey to it.distanceM } shouldBe current.items.map { it.storeKey to it.distanceM }
            listOf(
                CafeLocation("MANUAL", null, 127.0), CafeLocation("MANUAL", 37.5, null),
                CafeLocation("MANUAL", Double.NaN, 127.0), CafeLocation("MANUAL", 37.5, Double.POSITIVE_INFINITY),
                CafeLocation("MANUAL", 91.0, 127.0), CafeLocation("MANUAL", 37.5, 181.0),
                CafeLocation("MANUAL", 37.5, 127.0, area.code), CafeLocation("UNKNOWN", 37.5, 127.0),
            ).forEach { location ->
                shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(location, drinkName = "라떼")) }
                location.toString() shouldBe "CafeLocation(redacted)"
            }
            service.search(CafeNearbyRequest(CafeLocation("AREA", areaCode = area.code), drinkName = "라떼")).locationKind shouldBe "AREA"
        }
        Then("explicit priorities sort exact and similar recipes globally before brand paging") {
            val exact = row.copy(drinkKey = "exact", sugarG = BigDecimal.TEN, caffeineMg = BigDecimal.TEN, matchType = com.kgd.ranking.domain.cafe.model.CafeMatchType.EXACT)
            val similar = row.copy(brandSlug = "mega", brandName = "메가", drinkKey = "similar", sugarG = BigDecimal.ZERO, caffeineMg = BigDecimal.TEN, matchType = com.kgd.ranking.domain.cafe.model.CafeMatchType.SIMILAR)
            val tied = row.copy(brandSlug = "ediya", drinkKey = "tied", sugarG = BigDecimal.TEN, caffeineMg = BigDecimal.ZERO)
            val unknown = row.copy(brandSlug = "paik", drinkKey = "unknown", sugarG = null)
            every { drinks.variants("라떼") } returns listOf(exact, similar, tied, unknown)
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(exact, similar, tied, unknown).mapIndexed { index, recipe -> store.copy(storeKey = recipe.drinkKey, brandSlug = recipe.brandSlug, latitude = 37.5001 + index * 0.0001) }
            val request = { page: Int -> CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sort = "sugar", priorities = listOf("sugar:asc", "caffeine:asc"), groupByBrand = true, size = 1, page = page) }
            service.search(request(0)).brandGroups.single().selectedDrink!!.drinkKey shouldBe "similar"
            service.search(request(1)).brandGroups.single().selectedDrink!!.drinkKey shouldBe "tied"
            service.search(request(3)).brandGroups.single().selectedDrink!!.drinkKey shouldBe "unknown"
            val nearest = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sort = "distance", groupByBrand = true))
            nearest.brandGroups.first().selectedDrink!!.drinkKey shouldBe "exact"
            val sugarThenDistance = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sort = "sugar", priorities = listOf("sugar:asc", "distance:asc", "caffeine:asc"), groupByBrand = true))
            sugarThenDistance.brandGroups.map { it.selectedDrink!!.drinkKey } shouldBe listOf("similar", "exact", "tied", "unknown")
            shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", priorities = listOf("sugar:asc", "sugar:desc"))) }
        }
        Then("grouped pages cover every matched brand while map and totals cover every unique branch") {
            val slugs = CafeNearbyService.BRANDS.toList()
            val recipes = slugs.mapIndexed { index, slug -> row.copy(brandSlug = slug, brandName = slug, drinkKey = "recipe-$slug", sugarG = BigDecimal(index)) }
            every { drinks.variants("라떼") } returns recipes
            val branches = slugs.flatMapIndexed { index, slug -> (0 until if (index == 0) 30 else 1).map { branch -> store.copy(storeKey = "$slug-$branch", brandSlug = slug, brandName = slug, storeName = slug, branchName = "지점$branch", latitude = 37.5001 + index * 0.00001 + branch * 0.00001) } }
            every { port.candidates(any(), any(), any(), any(), any()) } returns branches
            val first = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sort = "sugar", groupByBrand = true, size = 1))
            first.totalStores shouldBe branches.size
            first.matchedBrands shouldBe slugs.size
            first.brandGroups.size shouldBe 1
            first.brandGroups.single().branches.size shouldBe 30
            first.mapStores.size shouldBe branches.size
            first.comparisonDrinks.size shouldBe slugs.size
            first.hasNext shouldBe true
            first.items shouldBe emptyList()
            val next = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sort = "sugar", groupByBrand = true, size = 1, page = 1))
            next.brandGroups.single().brandSlug shouldBe slugs[1]
            next.mapStores shouldBe first.mapStores
        }
        Then("comparison covers every eligible recipe once before branch or brand pagination") {
            val other = row.copy(drinkKey = "other-serving", sugarG = BigDecimal("1"))
            val missing = row.copy(brandSlug = "mega", drinkKey = "no-nearby-store")
            every { drinks.variants("라떼") } returns listOf(row, other, other, missing)
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(store, store.copy(storeKey = "another-branch", latitude = 37.5002))
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT",37.5,127.0), drinkName = "라떼", groupByBrand = true, size = 1))
            result.comparisonDrinks.map { it.drinkKey }.toSet() shouldBe setOf(row.drinkKey, other.drinkKey)
            result.comparisonDrinks.size shouldBe 2
            result.comparisonScope shouldBe "ALL_ELIGIBLE_NEARBY_RECIPES"
        }
        Then("compact nutrition includes a late global minimum beyond the full recipe payload cap") {
            val recipes = (0..2005).map { n -> row.copy(drinkKey = "recipe-$n", sugarG = BigDecimal(3000 - n)) }
            every { drinks.variants("라떼") } returns recipes
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT",37.5,127.0), drinkName = "라떼", groupByBrand = true))
            result.comparisonDrinks.size shouldBe 2000
            result.comparisonMetrics.size shouldBe 2006
            result.comparisonMetrics.minBy { it.sugarG!! }.drinkKey shouldBe "recipe-2005"
            result.comparisonScope shouldBe "ALL_ELIGIBLE_NEARBY_RECIPES"
        }
        Then("cross-key physical duplicates collapse without merging distinct or distant branches") {
            val paris = row.copy(brandSlug = "parisbaguette", brandName = "파리바게뜨", drinkKey = "paris")
            every { drinks.variants("라떼") } returns listOf(row, paris)
            val original = store.copy(storeKey = "paris-original", brandSlug = "parisbaguette", brandName = "파리바게뜨", storeName = "파리바게뜨 구로항동점", branchName = "구로항동점")
            val duplicate = original.copy(storeKey = "paris-alias", storeName = "파리바게뜨구로 항동점", address = "서울  강남구", latitude = original.latitude + 0.00001)
            val distinctBranch = original.copy(storeKey = "paris-other", branchName = "항동역점", storeName = "파리바게뜨 항동역점")
            val distant = original.copy(storeKey = "paris-distant", latitude = original.latitude + 0.003)
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(original, duplicate, distinctBranch, distant, store)
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", groupByBrand = true))
            result.totalStores shouldBe 4
            result.mapStores.size shouldBe 4
            result.brandGroups.single { it.brandSlug == "parisbaguette" }.branches.size shouldBe 3
            result.matchedBrands shouldBe 2
        }
        Then("an outside-radius alias never suppresses an inside-radius physical branch") {
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(store.copy(storeKey = "a-outside", latitude = 37.5 + CafeGeo.latitudeDelta(0.501)), store.copy(storeKey = "z-inside", latitude = 37.5 + CafeGeo.latitudeDelta(0.499)))
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", radiusKm = 0.5, groupByBrand = true))
            result.totalStores shouldBe 1
            result.mapStores.single().storeKey shouldBe "z-inside"
        }
        Then("nutrition-only requests preserve the exact criterion and select an eligible recipe") {
            listOf(
                CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), maxSugar = BigDecimal.TEN),
                CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), maxCaffeine = BigDecimal("200")),
                CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), maxKcal = BigDecimal("200")),
            ).forEach { request ->
                val result = service.search(request)
                result.items.single().selectedDrink?.drinkKey shouldBe row.drinkKey
                result.items.single().selectionRequired shouldBe false
                verify { drinks.search(match { it.q == null && it.selectedGroups.isEmpty() && it.maxSugar == request.maxSugar && it.maxCaffeine == request.maxCaffeine && it.maxKcal == request.maxKcal }) }
            }
        }
        Then("filter-only temperature is a strict DB and eligibility constraint without named-menu fallback") {
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), maxSugar = BigDecimal.TEN, temperature = "HOT")).items shouldBe emptyList()
            verify { drinks.search(match { it.temperature == "HOT" && it.maxSugar == BigDecimal.TEN }) }
            val hot = row.copy(drinkKey = "hot-match", temperature = "HOT")
            every { drinks.search(any()) } returns CafeDrinkPage(listOf(row, hot), 2, 0, 200)
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), maxSugar = BigDecimal.TEN, temperature = "HOT")).items.single().selectedDrink?.drinkKey shouldBe "hot-match"
        }
        Then("broad criteria scan once and return one deterministic representative per branch") {
            val catalogue = (0 until 600).map { index -> row.copy(drinkKey = "v%04d".format(index), menuName = "메뉴$index", drinkName = "메뉴$index", sugarG = BigDecimal(index % 7)) }
            every { drinks.search(any()) } answers {
                val query = firstArg<CafeDrinkQuery>()
                CafeDrinkPage(catalogue.drop(query.page * query.size).take(query.size), catalogue.size.toLong(), query.page, query.size)
            }
            every { port.candidates(any(), any(), any(), any(), any()) } returns (0 until 50).map { store.copy(storeKey = "branch-$it", branchName = "지점$it") }
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), maxSugar = BigDecimal.TEN, sort = "sugar", size = 50))
            result.items.size shouldBe 50
            result.items.all { it.selectedDrink?.drinkKey == "v0000" && it.variants.size == 1 && !it.selectionRequired } shouldBe true
            verify(exactly = 3) { drinks.search(any()) }
            verify(exactly = 0) { drinks.find(any()) }
            verify(exactly = 0) { drinks.variants(any()) }
        }
        Then("explicit representative keys support every configured brand beyond the original nine") {
            val allBrands = CafeNearbyService.BRANDS.map { slug -> row.copy(brandSlug = slug, drinkKey = "key-$slug") }
            every { drinks.variants("라떼") } returns allBrands
            allBrands.forEach { drink -> every { drinks.find(drink.drinkKey) } returns drink }
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", selectedDrinkKeys = allBrands.map { it.drinkKey }))
            result.items.single().selectedDrink?.drinkKey shouldBe "key-starbucks"
        }
        Then("location is redacted, result includes only public store coordinates and one variant is explicit auto selection") {
            val location = CafeLocation("CURRENT", 37.5, 127.0)
            location.toString() shouldBe "CafeLocation(redacted)"
            val request = CafeNearbyRequest(location, group = "라떼")
            request.toString() shouldBe "CafeNearbyRequest(redacted)"
            val result = service.search(request)
            result.storeSourceAsOf shouldBe meta.sourceAsOf
            service.capability().sourceAsOf shouldBe meta.sourceAsOf
            result.items.single().sourceAsOf shouldBe meta.sourceAsOf
            result.items.single().displayName shouldBe "스타벅스 강남점"
            result.items.single().autoSelected shouldBe true
            result.items.single().latitude shouldBe store.latitude
            result.totalStores shouldBe 1
            result.radiusKm shouldBe 0.5
            result.items.single().menuAvailability shouldBe "UNVERIFIED"
        }
        Then("multiple source groups survive nearby search and exact-name eligibility") {
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), groups = listOf("라떼", "티"))).items.size shouldBe 1
            verify { drinks.search(match { it.selectedGroups == listOf("라떼", "티") }) }
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", groups = listOf("티", "주스"))).items shouldBe emptyList()
        }
        Then("calorie and exact-size conditions are retained by nearby name filtering") {
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", maxKcal = BigDecimal.ZERO)).items shouldBe emptyList()
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sizeLabel = "Large")).items shouldBe emptyList()
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", sizeLabel = "Tall", maxKcal = BigDecimal("12"))).items.size shouldBe 1
            shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", maxKcal = BigDecimal("-1"))) }
        }
        Then("district uses official center and never accepts user coordinates simultaneously") {
            service.search(CafeNearbyRequest(CafeLocation("AREA", areaCode = area.code), group = "라떼")).areaLabel shouldBe "강남구"
            shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(CafeLocation("AREA", 37.5, 127.0, area.code), group = "라떼")) }
        }
        Then("multiple variants stay unselected and numeric nulls follow selected before pagination") {
            val other = row.copy(drinkKey = "different", sizeLabel = "L", sugarG = BigDecimal.ONE)
            every { drinks.search(any()) } returns CafeDrinkPage(listOf(row, other), 2, 0, 200)
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼")).items.single().selectionRequired shouldBe true
            every { drinks.find(other.drinkKey) } returns other
            val selected = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼", selectedDrinkKeys = listOf(other.drinkKey)))
            selected.items.single().selectedDrink?.drinkKey shouldBe "different"
            selected.items.single().autoSelected shouldBe false
            shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼", selectedDrinkKeys = listOf(other.drinkKey, other.drinkKey))) }
        }
        Then("brand facets span all stores before brand filtering and pagination; missing nutrition sorts by distance last") {
            val missing = row.copy(brandSlug = "mega", brandName = "메가", drinkKey = "mega", sugarG = null)
            every { drinks.search(any()) } returns CafeDrinkPage(listOf(row, missing), 2, 0, 200)
            val far = store.copy(storeKey = "a-far", brandSlug = "mega", brandName = "메가", latitude = 37.503)
            val near = far.copy(storeKey = "z-near", latitude = 37.501)
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(far, near, store)
            val location = CafeLocation("CURRENT", 37.5, 127.0)
            val ordered = service.search(CafeNearbyRequest(location, group = "라떼", sort = "sugar", direction = "desc"))
            ordered.items.map { it.storeKey } shouldBe listOf("public-store", "z-near", "a-far")
            val filtered = service.search(CafeNearbyRequest(location, group = "라떼", storeBrands = listOf("mega"), size = 1))
            filtered.totalStores shouldBe 2
            filtered.items.single().storeKey shouldBe "z-near"
            filtered.hasNext shouldBe true
            filtered.brandCounts.associate { it.brandSlug to it.count } shouldBe mapOf("starbucks" to 1, "mega" to 2)
            service.search(CafeNearbyRequest(location, group = "라떼", storeBrands = listOf("ediya"))).items shouldBe emptyList()
        }
        Then("explicit temperature excludes an incompatible selected recipe while unfiltered selection remains valid") {
            val hot = row.copy(temperature = "HOT", drinkKey = "hot-only")
            every { drinks.variants("라떼") } returns listOf(hot, hot.copy(drinkKey = "decaf-ice", temperature = "ICE", caffeineStatus = CaffeineStatus.DECAF))
            every { drinks.find("hot-only") } returns hot
            shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", temperature = "ICE", selectedDrinkKeys = listOf("hot-only"))) }
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), drinkName = "라떼", selectedDrinkKeys = listOf("hot-only")))
            result.items.single().selectedDrink!!.drinkKey shouldBe "hot-only"
        }
        Then("empty group, invalid coordinates, radius and paging fail generically before repository candidate queries") {
            listOf(CafeNearbyRequest(CafeLocation("CURRENT", Double.NaN, 127.0), group = "라떼"), CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0)), CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼", radiusKm = 2.0)).forEach { invalid -> shouldThrow<CafeNearbyInvalid> { service.search(invalid) } }
            verify(exactly = 0) { port.candidates(any(), any(), any(), any(), any()) }
        }
        Then("outside coverage and genuinely empty results stay distinct") {
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 0.0, 0.0), group = "라떼")).coverage.status shouldBe "UNSUPPORTED"
            every { port.candidates(any(), any(), any(), any(), any()) } returns emptyList()
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼")).coverage.status shouldBe "SUPPORTED"
        }
        Then("physical stores without matching nutrition are distinct from no stores") {
            every { drinks.search(any()) } returns CafeDrinkPage(emptyList(), 0, 0, 200)
            val result = service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼"))
            result.totalStores shouldBe 0
            result.nearbyStoresWithoutNutrition shouldBe 1
            result.items shouldBe emptyList()
        }
        Then("45-day stale and 90-day expiry gates preserve null source date") {
            every { port.metadata() } returns meta.copy(sourceAsOf = LocalDate.now(ZoneOffset.UTC).minusDays(46))
            service.capability().reason shouldBe "STALE"
            service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼")).coverage.status shouldBe "STALE"
            every { port.metadata() } returns meta.copy(sourceAsOf = LocalDate.now(ZoneOffset.UTC).minusDays(91))
            service.capability().nearbyEnabled shouldBe false
            shouldThrow<CafeNearbyUnavailable> { service.search(CafeNearbyRequest(CafeLocation("CURRENT", 37.5, 127.0), group = "라떼")) }
            every { port.metadata() } returns meta.copy(sourceAsOf = null)
            service.capability().sourceAsOf shouldBe null
        }
        Then("unverified source and missing centers keep entry disabled") {
            CafeNearbyService(port, drinks, false).capability().nearbyEnabled shouldBe false
            every { port.areas(null) } returns emptyList()
            service.capability().nearbyEnabled shouldBe false
        }
        Then("partial and fixture snapshots never mutate") {
            val snapshot = CafeStoreSnapshot("v2", false, null, Instant.now(), "v1", listOf(store), listOf(province, area), 2, 1)
            shouldThrow<IllegalArgumentException> { service.sync(snapshot) }
            shouldThrow<IllegalArgumentException> { service.sync(snapshot.copy(complete = true, sourceTotal = 1, stores = listOf(store.copy(storeKey = "SAMPLE-1")))) }
            verify(exactly = 0) { port.replace(any()) }
        }
    }
    Given("typed milk evidence on nearby menu selection") {
        val service = CafeNearbyService(port, drinks, true)
        Then("filters recipes and branches before map/count/page and retains a qualifying exact selection") {
            val oat = row.copy(drinkKey = "oat", milkOptions = CafeMilkOptions("verified", listOf("oat"), "https://example.com/menu", "2026-12-06"))
            val lowFat = row.copy(drinkKey = "low-fat", brandSlug = "mega", milkOptions = CafeMilkOptions("verified", listOf("low-fat"), "https://example.com/other", "2026-12-06"))
            every { drinks.search(any()) } returns CafeDrinkPage(listOf(oat, lowFat), 2, 0, 200)
            every { drinks.find("oat") } returns oat
            every { drinks.find("low-fat") } returns lowFat
            every { port.candidates(any(), any(), any(), any(), any()) } returns listOf(store, store.copy(storeKey = "no-match", brandSlug = "mega"))
            val result = service.search(CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), drinkName = "라떼", milkOption = "oat", selectedDrinkKeys = listOf("oat"), groupByBrand = true))
            result.brandGroups.single().selectedDrink?.drinkKey shouldBe "oat"
            result.mapStores.map { it.storeKey } shouldBe listOf("public-store")
            result.brandGroups.single().variants.map { it.drinkKey } shouldBe listOf("oat")
            verify(exactly = 0) { drinks.variants(any()) }
            shouldThrow<CafeNearbyInvalid> { service.search(CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), milkOption = "oat", selectedDrinkKeys = listOf("low-fat"))) }
            service.search(CafeNearbyRequest(CafeLocation("MANUAL", 37.5, 127.0), milkOption = "soy", groupByBrand = true)).mapStores shouldBe emptyList()
        }
    }

})
