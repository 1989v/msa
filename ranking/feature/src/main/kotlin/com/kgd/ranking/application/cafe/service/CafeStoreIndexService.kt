package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.port.CafeStoreIndexPort
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.application.cafe.usecase.IndexCafeStoresUseCase
import org.springframework.stereotype.Service

@Service
class CafeStoreIndexService(
    private val stores: CafeStoreRepositoryPort,
    private val index: CafeStoreIndexPort,
) : IndexCafeStoresUseCase {
    /** 트랜잭션을 열지 않는다. 색인을 쓰는 동안 DB 연결을 잡아 두지 않으려고 페이지마다 따로 읽는다. */
    override fun index(): Int = index.rebuild(
        generateSequence(stores.visibleAfter("", PAGE_SIZE)) { page -> stores.visibleAfter(page.last().storeKey, PAGE_SIZE) }
            .takeWhile { it.isNotEmpty() },
    )

    private companion object {
        const val PAGE_SIZE = 2000
    }
}
