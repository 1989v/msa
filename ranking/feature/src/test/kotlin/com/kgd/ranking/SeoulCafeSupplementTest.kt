package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.service.CafeStoreIdentity
import com.kgd.ranking.application.cafe.service.CafeNearbyService
import com.kgd.ranking.application.cafe.port.*
import com.kgd.ranking.application.cafe.usecase.*
import io.mockk.*
import java.time.LocalDate
import com.kgd.ranking.domain.cafe.model.CafeGeo
import com.kgd.ranking.infrastructure.supplement.PackedSeoulCafeIndex
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.kotest.assertions.throwables.shouldThrow
import tools.jackson.databind.json.JsonMapper
import java.time.Instant

class SeoulCafeSupplementTest : BehaviorSpec({
    val mapper = JsonMapper.builder().build()
    val bytes = javaClass.getResourceAsStream("/ranking/cafe/seoul-licenses.jsonl.gz")!!.use { it.readBytes() }
    val now = Instant.parse("2026-11-29T12:00:00Z")
    val index = PackedSeoulCafeIndex.read(bytes, mapper, now)
    fun display(s:CafeStoreRecord)=CafeNearbyItem(s.storeKey,s.brandSlug!!,s.brandName!!,s.storeName,s.branchName,s.address,s.latitude,s.longitude,0,s.mappingStatus,null,emptyList(),true,false,null).displayName
    fun nearby() = index.candidates(37.47,37.49,126.81,126.84,5001,now).filter { CafeGeo.distanceM(37.48,126.824,it.latitude,it.longitude)<=1000 }
    Given("the complete official Seoul projection") {
        Then("retains bounded primitive storage and verified control-point/provenance") {
            index.recordCount shouldBe 3973
            (index.retainedPrimitiveBytes < 1024*1024) shouldBe true
            println("SEOUL_INDEX primitiveBytes=${index.retainedPrimitiveBytes} cells=${index.cellCount} gzipBytes=${bytes.size}")
            val target = nearby().single { it.sourceRecordKey == "3160000-104-2026-00105" }
            target.latitude shouldBe 37.4812699
            target.longitude shouldBe 126.824717
            target.supplementSource!!.sourceAsOf.toString() shouldBe "2026-11-29"
            nearby().size shouldBe 9
        }
        Then("measures incremental retained index heap without per-branch DTO retention") {
            val runtime=Runtime.getRuntime()
            fun used():Long { System.gc(); Thread.sleep(100); return runtime.totalMemory()-runtime.freeMemory() }
            val before=used()
            val copies=List(3) { PackedSeoulCafeIndex.read(bytes,mapper,now) }
            val delta=(used()-before).coerceAtLeast(0)/copies.size
            println("SEOUL_INDEX measuredHeapBytesPerIndex=$delta records=${copies.sumOf { it.recordCount }}")
            (delta<8*1024*1024) shouldBe true
        }
        Then("expires old licenses even when using the previous-good artifact") {
            val expired = Instant.parse("2027-03-01T12:00:00Z")
            index.source(expired).state shouldBe "EXPIRED"
            index.candidates(37.4,37.72,126.75,127.2,5001,expired) shouldBe emptyList()
            PackedSeoulCafeIndex.read(bytes,mapper,now,previous=true).source(expired).state shouldBe "EXPIRED"
        }
        Then("rejects corruption and oversized compressed input") {
            shouldThrow<Exception> { PackedSeoulCafeIndex.read(bytes.copyOf(bytes.size/2),mapper,now) }
            shouldThrow<IllegalArgumentException> { PackedSeoulCafeIndex.read(ByteArray(2*1024*1024+1),mapper,now) }
        }
        Then("merges the actual twelve-store SOHO neighborhood into fifteen stores across nine brands") {
            val tree=mapper.readTree(javaClass.getResourceAsStream("/cafe/hangdong-soho.json")!!)
            val baseline=(0 until tree.size()).map { i ->
                val r=tree[i]
                CafeStoreRecord(r["storeKey"].asText(),r["brandSlug"].asText(),r["brandName"].asText(),r["displayName"].asText(),null,r["address"].asText(),r["latitude"].asDouble(),r["longitude"].asDouble(),"1153000000","CONFIRMED",emptyMap())
            }
            val merged=CafeStoreIdentity.deduplicate(baseline+nearby()) { display(it) }
            merged.size shouldBe 15
            merged.map { it.brandSlug }.distinct().size shouldBe 9
            merged.count { it.supplementSource!=null } shouldBe 3
            merged.count { it.address.startsWith("경기") } shouldBe baseline.count { it.address.startsWith("경기") }
            merged.any { it.sourceRecordKey=="3160000-104-2026-00105" } shouldBe true
            val stores=mockk<CafeStoreRepositoryPort>()
            val drinks=mockk<CafeDrinkRepositoryPort>()
            val province=CafeArea("1100000000","서울","PROVINCE",null,37.5,127.0,"https://www.data.go.kr")
            every { stores.metadata() } returns CafeSnapshotMeta("v1",LocalDate.now(),Instant.now(),Instant.now(),"v1")
            every { stores.areas(null) } returns listOf(province)
            every { stores.candidates(any(),any(),any(),any(),any()) } returns baseline
            every { drinks.variants("카페라떼") } returns merged.distinctBy { it.brandSlug }.map { CafeDrinkResponse.of(cafeItem(it.brandSlug!!,"카페라떼").toDomain()) }
            val overlay=object:CafeStoreSupplementPort {
                override fun source()=index.source(now)
                override fun candidates(minLat:Double,maxLat:Double,minLng:Double,maxLng:Double,limit:Int)=index.candidates(minLat,maxLat,minLng,maxLng,limit,now)
            }
            val service=CafeNearbyService(stores,drinks,true,overlay)
            val request=CafeNearbyRequest(CafeLocation("CURRENT",37.48,126.824),drinkName="카페라떼",radiusKm=1.0,groupByBrand=true)
            val result=service.search(request)
            result.totalStores shouldBe 15
            result.matchedBrands shouldBe 9
            result.mapStores.size shouldBe 15
            result.mapStores.count { it.supplementSource!=null } shouldBe 3
            result.brandGroups.flatMap { it.branches }.count { it.supplementSource!=null } shouldBe 3
            result.supplementSources.single().sourceRecords shouldBe 149015
            val flat=service.search(CafeNearbyRequest(CafeLocation("CURRENT",37.48,126.824),drinkName="카페라떼",radiusKm=1.0))
            flat.items.count { it.supplementSource!=null } shouldBe 3
            flat.items.single { it.sourceRecordKey=="3160000-104-2026-00105" }.sourceAsOf.toString() shouldBe "2026-11-29"
        }
        Then("preserves different suites, branches, and distant same-name shops") {
            val license=nearby().single { it.sourceRecordKey=="3160000-104-2026-00105" }
            val base=license.copy(storeKey="soho",supplementSource=null,sourceRecordKey=null)
            fun count(other:CafeStoreRecord)=CafeStoreIdentity.deduplicate(listOf(base,other)) { display(it) }.size
            count(license) shouldBe 1
            count(license.copy(address=license.address.replace("105호","106호"))) shouldBe 2
            count(license.copy(storeName="우지커피 다른점")) shouldBe 2
            count(license.copy(latitude=license.latitude+0.002)) shouldBe 2
        }
    }
})
