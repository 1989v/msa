package com.kgd.place.domain.map.model

/**
 * 무료 구간을 넘으면 요금이 붙는 지도. 위에서부터 쓰고, 모두 상한에 닿으면 무료 지도를 쓴다.
 * 화면이 어느 지도를 띄울지는 여기서만 정한다 — 더하거나 순서를 바꾸려면 이 목록을 고친다.
 *
 * [monthlyLimit] 에 닿으면 그달의 남은 기간은 쓰지 않는다. 제공자가 「1건」을 무엇으로 세는지 문서에 적지 않아
 * 우리가 센 수와 청구되는 수가 다를 수 있으므로, 무료 구간보다 넉넉히 낮게 둔다.
 */
enum class PaidMapProvider(val monthlyFreeLoads: Long, val monthlyLimit: Long) {
    /** 네이버 Maps Web Dynamic Map — 대표 계정 월 600만 건 무료, 매월 1일 0시(KST)에 다시 센다. */
    NAVER(monthlyFreeLoads = 6_000_000, monthlyLimit = 3_000_000),
    ;

    init {
        require(monthlyLimit in 1..monthlyFreeLoads / 2) { "상한은 무료 구간의 절반을 넘을 수 없다: $name $monthlyLimit / $monthlyFreeLoads" }
    }
}
