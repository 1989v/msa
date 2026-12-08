package com.kgd.ranking.domain.cafe.model

/** Only exact, officially verified substitutions qualify; native recipes and low-fat do not. */
object CafeAlternativeMilk {
    val types = setOf("lactose-free", "soy", "almond", "oat")

    fun nativeQualifies(status: String?, nativeMilk: String?, selected: String? = null): Boolean =
        status == "native" && nativeMilk in types && (selected == null || nativeMilk == selected)

    fun qualifies(status: String?, options: List<String>, selected: String? = null): Boolean =
        status == "verified" && options.any { it in types && (selected == null || it == selected) }
}
