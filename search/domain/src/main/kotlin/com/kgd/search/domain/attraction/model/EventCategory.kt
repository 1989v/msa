package com.kgd.search.domain.attraction.model

/** TourAPI event classifications exposed for explicit selection, using their original hierarchy. */
enum class EventCategory(val code: String, val depth: Int) {
    FESTIVAL("EV01", 2),
    PERFORMANCE("EV02", 2),
    EXHIBITION("EV030100", 3),
    FAIR("EV030200", 3),
    SPORTS("EV030300", 3),
    OTHER("EV030400", 3),
}
