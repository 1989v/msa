package com.kgd.ranking.domain.cafe.model

/** Small bounded identity dictionary; menu and source identities are never rewritten. */
object CafeBrandSearch {
    val aliases = mapOf(
        "starbucks" to listOf("스타벅스", "스벅", "starbucks"),
        "mega" to listOf("메가MGC커피", "메가엠지씨커피", "메가커피", "메가", "megacoffee", "mega"),
        "compose" to listOf("컴포즈커피", "컴포즈", "compose"),
        "paik" to listOf("빽다방", "paik"), "ediya" to listOf("이디야커피", "이디야", "ediya"),
        "twosome" to listOf("투썸플레이스", "투썸", "twosome"), "theventi" to listOf("더벤티", "theventi"),
        "dunkin" to listOf("던킨도너츠", "던킨", "dunkin"),
        "parisbaguette" to listOf("파리바게뜨", "파리바게트", "parisbaguette"),
        "gongcha" to listOf("공차", "gongcha"), "paulbassett" to listOf("폴바셋", "바리스타폴바셋", "paulbassett"),
        "hollys" to listOf("할리스커피", "할리스", "hollys"), "pascucci" to listOf("카페파스쿠찌", "파스쿠찌", "pascucci"),
        "uzi" to listOf("우지커피", "우지", "oozycoffee", "uzi"),
        "mammoth" to listOf("매머드커피", "매머드", "mammothcoffee", "mammoth"),
        "mammothexpress" to listOf("매머드익스프레스", "mammothexpress"),
        "coffeebean" to listOf("커피빈", "coffeebean"), "dalkomm" to listOf("달콤커피", "dalkomm"),
        "coffeebanhada" to listOf("커피에반하다", "coffeebanhada"),
        "yogerpresso" to listOf("요거프레소", "yogerpresso"), "coffeebay" to listOf("커피베이", "coffeebay"),
        "banapresso" to listOf("바나프레소", "바나커피", "banapresso"), "coffeenine" to listOf("커피나인", "coffeenine"),
        "tenpercent" to listOf("텐퍼센트커피", "텐퍼센트", "tenpercent"), "tomntoms" to listOf("탐앤탐스", "tomntoms"),
        "customcoffee" to listOf("커스텀커피", "customcoffee"), "touslesjours" to listOf("뚜레쥬르", "뚜레주르", "touslesjours"),
        "coffeeni" to listOf("커피니", "coffeeni"), "baekeok" to listOf("백억커피", "백억"),
        "angelinus" to listOf("엔제리너스커피", "엔제리너스", "엔젤리너스", "angelinus"), "hasamdong" to listOf("하삼동커피", "하삼동"),
        "theliter" to listOf("더리터", "theliter"),
        "palgongtea" to listOf("팔공티", "palgongtea"),
        "droptop" to listOf("카페드롭탑", "드롭탑", "droptop"),
        "blushaak" to listOf("블루샥", "blushaak"),
        "cafegate" to listOf("카페게이트", "cafegate"),
        "dessert39" to listOf("디저트39", "디저트삼구", "dessert39"),
        "caffetiamo" to listOf("카페띠아모", "까페띠아모", "띠아모", "caffetiamo"),
        "caffebene" to listOf("카페베네", "까페베네", "caffebene"),
    )
    fun matching(query: String): List<String> {
        val q = CafeSearchNames.canonical(query)
        if (q.isBlank()) return emptyList()
        return aliases.filterValues { names -> names.any { CafeSearchNames.canonical(it).contains(q) } }.keys.toList()
    }
    fun split(query: String): Pair<String, String>? {
        val q = CafeSearchNames.canonical(query)
        return aliases.flatMap { (slug, names) -> names.map { slug to CafeSearchNames.canonical(it) } }
            .sortedByDescending { it.second.length }.firstOrNull { q.startsWith(it.second) }
            ?.let { (slug, alias) -> slug to q.removePrefix(alias) }
    }
}
