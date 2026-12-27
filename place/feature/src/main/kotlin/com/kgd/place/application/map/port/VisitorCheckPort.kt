package com.kgd.place.application.map.port

/** 지도를 띄우려는 방문이 사람인지 확인한다. */
fun interface VisitorCheckPort {
    /** [token] 은 화면이 받아 온 1회용 확인 값. 없거나, 틀렸거나, 확인하지 못했으면 false. */
    fun isPerson(token: String?): Boolean
}
