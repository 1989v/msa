package com.kgd.place.infrastructure.cache

import com.kgd.place.application.market.port.MarketPageCachePort
import com.kgd.place.application.market.service.MarketCaches
import org.springframework.cache.CacheManager
import org.springframework.stereotype.Component
import org.springframework.transaction.support.TransactionSynchronization
import org.springframework.transaction.support.TransactionSynchronizationManager

@Component
class MarketPageCacheAdapter(private val caches: CacheManager) : MarketPageCachePort {
    override fun evictPage(marketId: Long) =
        afterCommit { MarketCaches.LANGUAGES.forEach { evict(MarketCaches.PAGE, "$marketId:$it") } }

    override fun evictIds() = afterCommit { evict(MarketCaches.IDS, MarketCaches.IDS_KEY) }

    private fun afterCommit(action: () -> Unit) {
        if (!TransactionSynchronizationManager.isSynchronizationActive()) return action()
        TransactionSynchronizationManager.registerSynchronization(object : TransactionSynchronization {
            override fun afterCommit() = action()
        })
    }

    /** 저장은 이미 끝났으므로 레디스 오류로 요청을 실패시키지 않는다. */
    private fun evict(name: String, key: String) {
        val cache = requireNotNull(caches.getCache(name)) { "캐시 이름이 등록되지 않았다: $name" }
        try {
            cache.evictIfPresent(key)
        } catch (exception: RuntimeException) {
            FallThroughCacheErrorHandler.handleCacheEvictError(exception, cache, key)
        }
    }
}
