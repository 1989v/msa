package com.kgd.ranking.domain.cafe.model

import java.math.BigDecimal

/** 공식 수치는 그대로 두고, 한 잔 기준 비교에 넣을 수 없는 값만 가려낸다. */
object CafeComparability {
    val KCAL_PER_SUGAR_GRAM: BigDecimal = BigDecimal(4)
    // 표기 값은 반올림돼 있어 이만큼 어긋나는 것은 정상으로 본다.
    val ENERGY_TOLERANCE_RATIO: BigDecimal = BigDecimal("1.1")
    val ENERGY_TOLERANCE_KCAL: BigDecimal = BigDecimal(10)

    /** 나눠 마시는 용기 이름. 한 사람이 한 번에 받는 큰 컵(1L·점보)은 넣지 않는다. */
    val multiServingWords = listOf("원액", "보틀", "버킷")

    /** 당류만으로 셈한 열량이 표기 열량을 뚜렷이 넘으면 두 값 중 하나가 틀린 것이다. */
    fun sugarContradictsEnergy(sugarG: BigDecimal?, kcal: BigDecimal?): Boolean =
        sugarG != null && kcal != null &&
            sugarG * KCAL_PER_SUGAR_GRAM > kcal * ENERGY_TOLERANCE_RATIO + ENERGY_TOLERANCE_KCAL

    fun multiServing(menuName: String): Boolean = multiServingWords.any { menuName.contains(it) }
}
