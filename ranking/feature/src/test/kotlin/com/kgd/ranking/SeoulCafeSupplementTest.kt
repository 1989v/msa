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
    val now = Instant.parse("2026-12-27T15:00:00Z")
    val index = PackedSeoulCafeIndex.read(bytes, mapper, now)
    fun display(s:CafeStoreRecord)=CafeNearbyItem(s.storeKey,s.brandSlug!!,s.brandName!!,s.storeName,s.branchName,s.address,s.latitude,s.longitude,0,s.mappingStatus,null,emptyList(),true,false,null).displayName
    fun nearby() = index.candidates(37.47,37.49,126.81,126.84,5001,now).filter { CafeGeo.distanceM(37.48,126.824,it.latitude,it.longitude)<=1000 }
    Given("the complete official Seoul projection") {
        Then("retains bounded primitive storage and verified control-point/provenance") {
            index.recordCount shouldBe 4817
            (index.retainedPrimitiveBytes < 2*1024*1024) shouldBe true
            println("SEOUL_INDEX primitiveBytes=${index.retainedPrimitiveBytes} cells=${index.cellCount} gzipBytes=${bytes.size}")
            val target = nearby().single { it.sourceRecordKey == "3160000-104-2026-00105" }
            target.latitude shouldBe 37.4812699
            target.longitude shouldBe 126.824717
            target.supplementSource!!.sourceAsOf.toString() shouldBe "2026-12-27"
            nearby().size shouldBe 10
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
            val expired = Instant.parse("2027-04-01T12:00:00Z")
            index.source(expired).state shouldBe "EXPIRED"
            index.candidates(37.4,37.72,126.75,127.2,5001,expired) shouldBe emptyList()
            PackedSeoulCafeIndex.read(bytes,mapper,now,previous=true).source(expired).state shouldBe "EXPIRED"
        }
        Then("rejects corruption and oversized compressed input") {
            shouldThrow<Exception> { PackedSeoulCafeIndex.read(bytes.copyOf(bytes.size/2),mapper,now) }
            shouldThrow<IllegalArgumentException> { PackedSeoulCafeIndex.read(ByteArray(2*1024*1024+1),mapper,now) }
        }
        Then("merges the actual twelve-store SOHO neighborhood into sixteen stores across ten brands") {
            val tree=mapper.readTree(javaClass.getResourceAsStream("/cafe/hangdong-soho.json")!!)
            val baseline=(0 until tree.size()).map { i ->
                val r=tree[i]
                CafeStoreRecord(r["storeKey"].asText(),r["brandSlug"].asText(),r["brandName"].asText(),r["displayName"].asText(),null,r["address"].asText(),r["latitude"].asDouble(),r["longitude"].asDouble(),"1153000000","CONFIRMED",emptyMap())
            }
            val merged=CafeStoreIdentity.deduplicate(baseline+nearby()) { display(it) }
            merged.size shouldBe 16
            merged.map { it.brandSlug }.distinct().size shouldBe 10
            merged.count { it.supplementSource!=null } shouldBe 4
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
            result.totalStores shouldBe 16
            result.matchedBrands shouldBe 10
            result.mapStores.size shouldBe 16
            result.mapStores.count { it.supplementSource!=null } shouldBe 4
            result.brandGroups.flatMap { it.branches }.count { it.supplementSource!=null } shouldBe 4
            result.supplementSources.single().sourceRecords shouldBe 149556
            val flat=service.search(CafeNearbyRequest(CafeLocation("CURRENT",37.48,126.824),drinkName="카페라떼",radiusKm=1.0))
            flat.items.count { it.supplementSource!=null } shouldBe 4
            flat.items.single { it.sourceRecordKey=="3160000-104-2026-00105" }.sourceAsOf.toString() shouldBe "2026-12-27"
        }
        Then("merges one store per source at the same building despite different names and coordinates") {
            val license=nearby().single { it.sourceRecordKey=="3160000-104-2026-00105" }
            val base=license.copy(storeKey="soho",supplementSource=null,sourceRecordKey=null)
            fun count(vararg others:CafeStoreRecord)=CafeStoreIdentity.deduplicate(listOf(base)+others) { display(it) }.size
            count(license) shouldBe 1
            count(license.copy(storeName="우지커피 다른점")) shouldBe 1
            count(license.copy(latitude=license.latitude+0.002)) shouldBe 1
            count(license.copy(latitude=license.latitude+0.02)) shouldBe 2
            count(license.copy(address=license.address.replace("105호","106호"))) shouldBe 2
            count(license.copy(brandSlug="mega")) shouldBe 2
        }
        Then("merges the reported Gangnam pairs whose names and addresses are spelled differently") {
            val license=nearby().first()
            fun pair(slug:String,brand:String,soho:Triple<String,String,String>,licensed:Pair<String,String>):List<CafeStoreRecord> {
                val store=license.copy(storeKey="soho-$slug",brandSlug=slug,brandName=brand,storeName=soho.first,branchName=soho.second,address=soho.third,latitude=37.4880,longitude=127.0290,supplementSource=null,sourceRecordKey=null)
                return listOf(store,store.copy(storeKey="license-$slug",storeName=licensed.first,branchName=null,address=licensed.second,latitude=37.48802,supplementSource=license.supplementSource,sourceRecordKey=slug))
            }
            val rows=pair("theventi","더벤티",Triple("더벤티코리아뱅뱅","사거리점","서울특별시 강남구 강남대로62길 22"),"더벤티 뱅뱅사거리점" to "서울특별시 강남구 강남대로62길 22 (역삼동,황산빌딩101호)") +
                pair("starbucks","스타벅스",Triple("스타벅스","서초태우빌딩","서울특별시 서초구 강남대로 285"),"스타벅스 서초태우빌딩점" to "서울특별시 서초구 강남대로 285, 1층 (서초동)")
            CafeStoreIdentity.deduplicate(rows) { display(it) }.map { it.storeKey } shouldBe listOf("soho-starbucks","soho-theventi")
        }
        Then("shows a renamed or twice-registered store once and keeps differently named neighbours") {
            val base=nearby().first().copy(brandSlug="starbucks",brandName="스타벅스",storeName="스타벅스",address="서울특별시 서초구 서초대로73길 7",supplementSource=null,sourceRecordKey=null)
            fun store(key:String,branch:String,missing:Int=0)=base.copy(storeKey=key,branchName=branch,missingRounds=missing)
            fun kept(vararg rows:CafeStoreRecord)=CafeStoreIdentity.deduplicate(rows.toList()) { display(it) }.map { it.storeKey }
            kept(store("a","옛이름빌딩",1),store("b","새이름타워")) shouldBe listOf("b")
            kept(store("a","우송빌딩"),store("b","강남역우송빌딩")) shouldBe listOf("a")
            kept(store("a","코엑스몰"),store("b","별마당")) shouldBe listOf("a","b")
        }
        Then("folds a row without a branch name into the only named store of the building") {
            val base=nearby().first().copy(brandSlug="compose",brandName="컴포즈커피",branchName=null,supplementSource=null,sourceRecordKey=null)
            fun store(key:String,name:String,address:String="서울특별시 강서구 공항대로 247")=base.copy(storeKey=key,storeName=name,address=address)
            fun kept(vararg rows:CafeStoreRecord)=CafeStoreIdentity.deduplicate(rows.toList()) { display(it) }.map { it.storeKey }
            kept(store("a","컴포즈커피"),store("b","컴포즈커피 마곡퀸즈파크나인점")) shouldBe listOf("b")
            kept(store("a","컴포즈커피","부산광역시 부산진구 개금온정로 6"),store("b","컴포즈커피 개금점","부산광역시 부산진구 개금온정로 6")) shouldBe listOf("b")
            kept(store("a","컴포즈커피","서울특별시 서초구 강남대로 489 (반포동,1층)"),store("b","컴포즈커피 강남1호점","서울특별시 서초구 강남대로 489, 2층 (반포동)")) shouldBe listOf("b")
            kept(store("a","컴포즈커피"),store("b","컴포즈커피 동관점"),store("c","컴포즈커피 서관점")) shouldBe listOf("a","b","c")
            kept(store("a","컴포즈커피"),store("b","컴포즈커피 옆건물점","서울특별시 강서구 공항대로 249")) shouldBe listOf("a","b")
            kept(store("a","컴포즈커피","서울특별시 강서구 공항대로 247, 101호"),store("b","컴포즈커피 후문점","서울특별시 강서구 공항대로 247, 205호")) shouldBe listOf("a","b")
        }
        Then("keeps several stores of one brand in a building and matches them by branch name") {
            val license=nearby().single { it.sourceRecordKey=="3160000-104-2026-00105" }
            fun licensed(key:String,name:String)=license.copy(storeKey=key,storeName=name,address="서울특별시 강남구 영동대로 513",sourceRecordKey=key)
            fun soho(key:String,name:String)=licensed(key,name).copy(supplementSource=null,sourceRecordKey=null)
            val mall=listOf(soho("a","우지커피 코엑스몰"),soho("b","우지커피 별마당점"),licensed("c","우지커피 코엑스몰점"),licensed("d","우지커피 아셈타워점"))
            CafeStoreIdentity.deduplicate(mall) { display(it) }.map { it.storeKey } shouldBe listOf("a","b","d")
        }
    }
})
